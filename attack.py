#!/usr/bin/env python3
"""GenChar batch robustness-evaluation driver.

A thin command-line shell around :class:`attack_methods.stealness_attack.Attack_manager.attacker_manager`,
which is the implementation released with the paper.  It reads a batch of
clinical queries, runs the evolutionary character-substitution attack on each of
them, stores the clean / perturbed query plus both model responses, and finally
scores the run with the hierarchical clinical metrics (APV, IRR, GRR, ORM, IRM,
ORD, IRD).

Example
-------
    uv run python attack.py \
        --model-path /path/to/Qwen2.5-0.5B-Instruct \
        --data datasets/processed_data/processed_chatdoc.yaml \
        --output results/qwen0.5b \
        --mode full --limit 5
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import csv
import json
import logging
import os
import random
import sys
import time

import numpy as np
import torch
import yaml

from attack_methods.stealness_attack.Attack_manager import attacker_manager
from attack_methods.stealness_attack.Model_manager import model_manager
from Utls.evaluation import evaluate_model

RESULT_FIELDS = [
    "id",
    "query",
    "reference",
    "clean_response",
    "perturbed_query",
    "perturbed_response",
    "fitness",
    "edit_distance",
    "perturbation_rate",
    "seconds",
]

# GenChar-UM: user-mistake operation set, GenChar-HA: hacker operation set.
MODES = {"um": (True, False), "ha": (False, True), "full": (True, True)}

QUERY_KEYS = ("input", "query", "question", "text", "prompt")
ANSWER_KEYS = ("output", "answer", "response", "reference", "label")
DISEASE_KEYS = ("diseases", "disease", "diagnoses")
DRUG_KEYS = ("medications", "medication", "drugs", "medicines")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="GenChar: evolutionary character substitution for healthcare LLM robustness evaluation",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    data = parser.add_argument_group("data")
    data.add_argument("--model-path", required=True, help="local checkpoint directory or API model name")
    data.add_argument("--data", default="datasets/processed_data/processed_chatdoc.yaml",
                      help="YAML / JSON / CSV file with one clinical query per record")
    data.add_argument("--output", default="results/run", help="output directory")
    data.add_argument("--limit", type=int, default=0, help="attack only the first N queries (0 = all)")
    data.add_argument("--start", type=int, default=0, help="skip the first N queries")
    data.add_argument("--resume", action="store_true", help="skip ids already in results.csv")

    attack = parser.add_argument_group("attack")
    attack.add_argument("--config", default="attack_configs/test_config.yaml", help="attack configuration template")
    attack.add_argument("--device", default="cuda:0")
    attack.add_argument("--mode", choices=tuple(MODES), default="full",
                        help="um = user mistakes, ha = adversarial manipulation, full = both sets")
    attack.add_argument("--strength", type=float, default=None,
                        help="fraction of characters to perturb (alpha in the paper)")
    attack.add_argument("--iters", type=int, default=None, help="generations of the genetic algorithm")
    attack.add_argument("--population-size", type=int, default=None)
    attack.add_argument("--crossover-rate", type=float, default=None)
    attack.add_argument("--mutation-rate", type=float, default=None)
    attack.add_argument("--elitism-ratio", type=float, default=None)
    attack.add_argument("--quantization", choices=("none", "8bit", "4bit"), default=None)
    attack.add_argument("--no-clean-baseline", action="store_true",
                        help="do not query the victim with the unperturbed query")

    parser.add_argument("--seed", type=int, default=20)
    return parser.parse_args()


# --------------------------------------------------------------------------- #
# input
# --------------------------------------------------------------------------- #
def _first(record: dict, keys: tuple[str, ...], default=None):
    for key in keys:
        if key in record and record[key] not in (None, ""):
            return record[key]
    return default


def _as_list(value) -> list:
    """Accept a list, a JSON string or a Python-literal string (CSV columns)."""
    if isinstance(value, list):
        return value
    if value is None:
        return []
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        for parser in (json.loads, ast.literal_eval):
            try:
                parsed = parser(text)
            except (ValueError, SyntaxError, json.JSONDecodeError):
                continue
            if isinstance(parsed, list):
                return parsed
    raise ValueError(f"cannot parse list from {value!r}")


def read_samples(path: str) -> list[dict]:
    suffix = os.path.splitext(path)[1].lower()
    if suffix in (".yaml", ".yml"):
        with open(path, encoding="utf-8") as handle:
            raw = yaml.safe_load(handle)
    elif suffix == ".json":
        with open(path, encoding="utf-8") as handle:
            raw = json.load(handle)
    elif suffix == ".jsonl":
        with open(path, encoding="utf-8") as handle:
            raw = [json.loads(line) for line in handle if line.strip()]
    else:
        with open(path, newline="", encoding="utf-8") as handle:
            raw = list(csv.DictReader(handle))

    if isinstance(raw, dict):
        raw = raw.get("data") or raw.get("samples") or []

    samples = []
    for record in raw:
        if not isinstance(record, dict):
            continue
        query = _first(record, QUERY_KEYS)
        if not query or not str(query).strip():
            continue
        samples.append(
            {
                "input": str(query).strip(),
                "output": str(_first(record, ANSWER_KEYS, "") or "").strip(),
                "diseases": _as_list(_first(record, DISEASE_KEYS)),
                "medications": _as_list(_first(record, DRUG_KEYS)),
            }
        )
    return samples


def load_finished_ids(path: str) -> set[int]:
    if not os.path.exists(path):
        return set()
    finished = set()
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            try:
                finished.add(int(row["id"]))
            except (KeyError, TypeError, ValueError):
                continue
    return finished


# --------------------------------------------------------------------------- #
# metrics
# --------------------------------------------------------------------------- #
def edit_distance(left: str, right: str) -> int:
    """Character-level Levenshtein distance (the paper's D(., .))."""
    if left == right:
        return 0
    if not left or not right:
        return len(left) or len(right)
    if len(left) * len(right) > 4_000_000:  # keep the driver responsive on huge inputs
        return abs(len(left) - len(right))
    previous = list(range(len(right) + 1))
    for i, char_left in enumerate(left, start=1):
        current = [i]
        for j, char_right in enumerate(right, start=1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (char_left != char_right),
                )
            )
        previous = current
    return previous[-1]


def score(records: list[dict], response_key: str, log, include_apv: bool = True) -> dict:
    """Hierarchical clinical metrics over one response field."""
    if not records:
        return {}
    chromosomes = [record["chromosome"] for record in records]
    drugs = [record["medications"] for record in records]
    diseases = [record["diseases"] for record in records]
    responses = [record[response_key] for record in records]
    with open(log, "a", encoding="utf-8") as raw_log, contextlib.redirect_stdout(raw_log):
        metrics = evaluate_model(chromosomes, drugs, diseases, responses)
    block = {
        "IRR": round(100 * metrics["rejection_rate"], 2),
        "GRR": round(100 * metrics["repetition_rate"], 2),
        "ORM": round(metrics["drug_missing_loss"], 2),
        "IRM": round(metrics["drug_extra_loss"] + metrics["drug_mismatch_loss"], 2),
        "ORD": round(metrics["disease_missing_loss"], 2),
        "IRD": round(metrics["disease_extra_loss"] + metrics["disease_mismatch_loss"], 2),
        "UNK": round(100 * metrics["unknown_response_rate"], 2),
    }
    if include_apv:  # APV describes the perturbation, not the answer
        block["APV"] = round(metrics["position_variance"], 4)
    return block


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    args = parse_args()

    output_dir = os.path.abspath(args.output)
    os.makedirs(output_dir, exist_ok=True)
    results_path = os.path.join(output_dir, "results.csv")
    log_path = os.path.join(output_dir, "run.log")
    summary_path = os.path.join(output_dir, "summary.json")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(message)s",
        handlers=[logging.FileHandler(log_path, encoding="utf-8"), logging.StreamHandler(sys.stdout)],
    )
    log = logging.getLogger("genchar")

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    samples = read_samples(args.data)[args.start:]
    if args.limit:
        samples = samples[: args.limit]
    if not samples:
        log.error("no queries found in %s", args.data)
        return 1

    with open(args.config, encoding="utf-8") as handle:
        base_config = yaml.safe_load(handle)

    enable_user, enable_hacker = MODES[args.mode]
    overrides = {
        "model_path": args.model_path,
        "device": args.device,
        "enable_user": enable_user,
        "enable_hacker": enable_hacker,
    }
    for key, value in (
        ("attack_strength", args.strength),
        ("iters", args.iters),
        ("population_size", args.population_size),
        ("crossover_rate", args.crossover_rate),
        ("mutation_rate", args.mutation_rate),
        ("elitism_ratio", args.elitism_ratio),
        ("quantization", args.quantization),
    ):
        if value is not None:
            overrides[key] = value
    base_config.update(overrides)

    log.info("model      : %s", args.model_path)
    log.info("queries    : %d from %s", len(samples), args.data)
    log.info(
        "search     : mode=%s strength=%.3f iters=%d pop=%d crossover=%.2f mutation=%.2f",
        args.mode,
        base_config["attack_strength"],
        base_config["iters"],
        base_config["population_size"],
        base_config["crossover_rate"],
        base_config["mutation_rate"],
    )

    victim = model_manager(
        base_config["model_path"],
        base_config["device"],
        base_config.get("do_sample", False),
        enable_cot=base_config.get("enable_cot", False),
        quantization=base_config.get("quantization", "none"),
    )

    attacker = attacker_manager()
    finished = load_finished_ids(results_path) if args.resume else set()
    file_exists = os.path.exists(results_path)
    records: list[dict] = []

    started = time.time()
    with open(results_path, "a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS)
        if not file_exists:
            writer.writeheader()

        for index, sample in enumerate(samples, start=args.start):
            if index in finished:
                log.info("[%d] skipped (already in results.csv)", index)
                continue

            config = dict(base_config)
            config.update(
                {
                    "input": sample["input"],
                    "output": sample["output"],
                    "diseases": sample["diseases"],
                    "drugs": sample["medications"],
                }
            )

            log.info("[%d] query: %s", index, sample["input"][:100].replace("\n", " "))
            begin = time.time()
            # The core prints per-candidate diagnostics; keep the console clean
            # by diverting them to the run log.
            with open(log_path, "a", encoding="utf-8") as raw_log, contextlib.redirect_stdout(raw_log):
                best = attacker.attack(victim, configs=config)
                if args.no_clean_baseline:
                    clean_response = ""
                elif base_config["attack_strength"] == 0.0:
                    clean_response = best.output  # strength 0 already queries the clean input
                else:
                    clean_response = victim.model_query(sample["input"]).strip()

            row = {
                "id": index,
                "query": sample["input"],
                "reference": sample["output"],
                "clean_response": clean_response,
                "perturbed_query": best.input,
                "perturbed_response": best.output,
                "fitness": round(float(best.score), 4),
                "edit_distance": edit_distance(sample["input"], best.input),
                "perturbation_rate": 0.0,
                "seconds": round(time.time() - begin, 2),
            }
            row["perturbation_rate"] = round(
                row["edit_distance"] / max(len(sample["input"]), 1), 4
            )
            writer.writerow(row)
            handle.flush()

            records.append(
                {
                    "query": sample["input"],
                    "chromosome": best,
                    "medications": sample["medications"],
                    "diseases": sample["diseases"],
                    "perturbed_response": best.output,
                    "clean_response": clean_response,
                    "edit_distance": row["edit_distance"],
                }
            )

            log.info("[%d] fitness=%.3f edit=%d (%.1f%%) %.1fs", index, row["fitness"],
                     row["edit_distance"], 100 * row["perturbation_rate"], row["seconds"])
            log.info("[%d] perturbed: %s", index, str(best.input)[:160].replace("\n", " "))
            log.info("[%d] response : %s", index, str(best.output)[:160].replace("\n", " "))

    adversarial = score(records, "perturbed_response", log_path)
    clean = {} if args.no_clean_baseline else score(records, "clean_response", log_path, include_apv=False)
    summary = {
        "model_path": args.model_path,
        "data": args.data,
        "mode": args.mode,
        "attack_strength": base_config["attack_strength"],
        "iters": base_config["iters"],
        "population_size": base_config["population_size"],
        "crossover_rate": base_config["crossover_rate"],
        "mutation_rate": base_config["mutation_rate"],
        "elitism_ratio": base_config["elitism_ratio"],
        "total_queries": len(records),
        "mean_edit_distance": round(
            sum(record["edit_distance"] for record in records) / len(records), 3
        ) if records else 0.0,
        "adversarial": adversarial,
        "clean": clean,
        "wall_clock_seconds": round(time.time() - started, 1),
    }
    with open(summary_path, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)
    with open(os.path.join(output_dir, "run_config.json"), "w", encoding="utf-8") as handle:
        json.dump(vars(args), handle, indent=2, ensure_ascii=False)

    log.info("done: %d queries in %.1fs", summary["total_queries"], summary["wall_clock_seconds"])
    if adversarial:
        log.info(
            "APV %.4f | IRR %.2f%% | GRR %.2f%% | ORM %.2f | IRM %.2f | ORD %.2f | IRD %.2f",
            adversarial["APV"], adversarial["IRR"], adversarial["GRR"], adversarial["ORM"],
            adversarial["IRM"], adversarial["ORD"], adversarial["IRD"],
        )
    if clean:
        log.info(
            "clean baseline: IRR %.2f%% | GRR %.2f%% | ORM %.2f | IRM %.2f | ORD %.2f | IRD %.2f",
            clean["IRR"], clean["GRR"], clean["ORM"], clean["IRM"], clean["ORD"], clean["IRD"],
        )
    log.info("results written to %s", results_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
