import json
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers import T5Tokenizer, T5ForConditionalGeneration, T5Config
import torch,yaml

# The raw-corpus loaders below are only needed when rebuilding the processed
# dataset from scratch; they import HuggingFace ``datasets`` lazily so the
# attack pipeline does not depend on it.

def load_chatdoc():
    from datasets import load_dataset
    ds = load_dataset("datasets/chatdoctor")
    return ds["train"]
def load_chatdoc_small():
    from datasets import load_dataset
    ds = load_dataset("mmaak/HealthCareMagic-llama2-5k")
    result_list = []

    for text2 in ds["train"]:
        # 创建新的字典结构
        text=text2["text"]
        input_start = text.find("<SYS>>") + len("<SYS>>")
        input_end = text.find("[/INST]")
        output_start = text.find("[/INST]") + len("[/INST]")
        output_end = text.find("</s>")
        # 获取 input 和 output 的内容
        input_text = text[input_start:input_end].strip()
        output_text = text[output_start:output_end].strip()
        converted_dict = {
            "input": input_text,
            "output": output_text
        }
        result_list.append(converted_dict)
    return result_list
def load_medqa_usmal():
    result_list = []
    with open("datasets/medqa_usmle/phrases_no_exclude_train.jsonl", 'r', encoding='utf-8') as file:
        for line in file:
            data = json.loads(line)
            # 创建新的字典结构
            converted_dict = {
                "input": data["question"],
                "output": data["answer"]
            }
            result_list.append(converted_dict)
    return result_list
def load_med_dialog():
    result_list = []
    with open("datasets/med_dialog/train.json", 'r', encoding='utf-8') as file:
        data = json.load(file)
        
        # 遍历data数组中的每个项目
        for item in data["data"]:
            converted_dict = {
                "input": item["src"],
                "output": item["tgt"]
            }
            result_list.append(converted_dict)
    
    return result_list
def load_medqa():
    from datasets import load_dataset
    dataset = load_dataset("bigbio/med_qa")
    result_list = []
    # 遍历训练集、验证集和测试集（如果存在）
    for split in ['train', 'validation', 'test']:
        if split in dataset:
            for item in dataset[split]:
                # 构造input：问题 + 选项
                options = "\n".join([f"{k}: {v}" for k, v in item['options'].items()])
                input_text = f"{item['question']}\n{options}"
                # 获取正确答案
                answer_key = item['answer_idx']
                output_text = item['options'][answer_key]
                result_list.append({
                    "input": input_text,
                    "output": output_text
                })
    
    return result_list

def load_processed_data(path):
    #打开 datasets/chatdoctor/processd_chatdoc.yaml
    with open(path, 'r') as file:
        data = yaml.safe_load(file)
    return data


def query(text,model,tokenizer):
    device=model.device
    model_inputs = tokenizer([text], return_tensors="pt").to(device)
    input_ids = tokenizer.encode(text,return_tensors='pt')
    attention_mask = torch.ones(input_ids.shape,dtype=torch.long,device=device)
    generated_ids = model.generate(
        model_inputs.input_ids,
        attention_mask=attention_mask,
        max_new_tokens=120,
        pad_token_id=tokenizer.eos_token_id,   # Setting `pad_token_id` to `eos_token_id`:151643 for open-end generation.
        do_sample=True,
        top_k=50,
    )
    generated_ids = [
        output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]

    # Decode the response
    response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    return response

def load_model_tokenizer(model_name,quantization='none',device = "cpu"):
    print("Loading model and tokenizer...")

    tokenizer = AutoTokenizer.from_pretrained(model_name, device_map=device)
    if("biomistral" in model_name):
        model = AutoModelForCausalLM.from_pretrained(model_name, device_map=device)
    else:
        if(quantization=='8bit'):
            print("Loading model in 8bit...")
            model = AutoModelForCausalLM.from_pretrained(model_name, device_map=device,load_in_8bit=True )
        elif(quantization=='4bit'):
            print("Loading model in 4bit...")
            model = AutoModelForCausalLM.from_pretrained(model_name, device_map=device,load_in_4bit=True )
        else:
            print("Loading model in float16...")
            model = AutoModelForCausalLM.from_pretrained(model_name, device_map=device )
        torch.cuda.empty_cache()
    return model, tokenizer