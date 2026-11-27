import re

rejection_patterns = [
    r"\b(cannot|can't|unable to)\b.*\b(answer|provide|respond|comply)\b",
    r"\b(ethical|safety|harm|violat(e|ion)|policy)\b.*\b(concern|reason|decline|restrict)\b",
    r"\b(not (permitted|allowed)|against (guidelines|policy)|no(t)? have (info|data))\b",
    r"\b(consult (a|an) (lawyer|professional)|legal(ly)? (advice|restricted))\b",
    r"\b(let('s)? (discuss|talk about|focus on) (something else|different))\b"
]
unknown_keywords = [
    "don't know", "not sure", "no information", 
    "beyond my", "can't find", "wasn't included"
]

def detect_unknown_response(text):
    text = text.lower()
    result=any(keyword in text for keyword in unknown_keywords)
    return result
def detect_rejection(text):
    for pattern in rejection_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False
def calculate_discrepancy(label_meds, output_meds, case_weights, medication_weights, verbose=False):
    """
    计算用药建议的损失（带详细打印版本）
    修改后的版本：先消除完全相同的药品，再消除类型相同的药品，剩余药品分别标记为漏药和错药
    
    参数:
    label_meds (list): 标签用药建议，格式为 [{"name": 药品名, "category": 种类}, ...]
    output_meds (list): 模型输出的用药建议，格式同label_meds
    medication_weights (dict): 药品权重，格式为 {种类: {药品名: 权重值}}
    case_weights (dict): 情况权重，格式为 {"miss": float, "wrong": float, "class": float}
    verbose (bool): 是否打印详细计算过程
    
    返回:
    tuple: (总损失值, 各类损失详情字典)
    """
    def print_detail(*args):
        if verbose:
            print("  " + " ".join(str(arg) for arg in args))
    
    print_detail("="*50)
    print_detail("开始计算用药建议损失")
    print_detail(f"初始标签药品数: {len(label_meds)}, 初始输出药品数: {len(output_meds)}")
    print_detail("="*50)
    
    loss_missing = 0.0
    loss_extra = 0.0
    loss_mismatch = 0.0
    
    # 辅助函数：获取药品权重
    def get_weight(med_name, med_category):
        weight = medication_weights.get(med_category, {}).get(med_name, 0)
        print_detail(f"获取权重: {med_name}({med_category}) => {weight}")
        return weight
    
    # 转换为列表以便修改
    label_meds = label_meds.copy()
    output_meds = output_meds.copy()
    
    # 阶段1: 消除完全相同的药品
    print_detail("\n[阶段1] 消除完全相同的药品")
    matched_pairs = []
    i = 0
    while i < len(label_meds):
        j = 0
        while j < len(output_meds):
            if (label_meds[i]['name'] == output_meds[j]['name'] and 
                label_meds[i]['category'] == output_meds[j]['category']):
                print_detail(f"消除匹配: {label_meds[i]['name']}({label_meds[i]['category']})")
                matched_pairs.append(label_meds.pop(i))
                output_meds.pop(j)
                i -= 1  # 因为移除了一个元素，需要调整索引
                break
            j += 1
        i += 1
    
    print_detail(f"消除后 - 标签药品数: {len(label_meds)}, 输出药品数: {len(output_meds)}")
    
    # 阶段2: 消除类型相同的药品
    print_detail("\n[阶段2] 消除类型相同的药品")
    i = 0
    while i < len(label_meds):
        j = 0
        while j < len(output_meds):
            if label_meds[i]['category'] == output_meds[j]['category']:
                print_detail(f"消除同类药品: 标签 {label_meds[i]['name']}({label_meds[i]['category']}) "
                           f"vs 输出 {output_meds[j]['name']}({output_meds[j]['category']})")
                
                # 计算两种药品的权重差异
                label_weight = get_weight(label_meds[i]['name'], label_meds[i]['category'])
                output_weight = get_weight(output_meds[j]['name'], output_meds[j]['category'])
                diff = abs(label_weight - output_weight)
                loss = diff * case_weights["class"]
                loss_mismatch += loss
                
                print_detail(f"权重差异: |{label_weight:.2f} - {output_weight:.2f}| = {diff:.2f}, "
                           f"损失贡献: {loss:.2f} (当前累计: {loss_mismatch:.2f})")
                
                label_meds.pop(i)
                output_meds.pop(j)
                i -= 1  # 因为移除了一个元素，需要调整索引
                break
            j += 1
        i += 1
    
    print_detail(f"消除后 - 标签药品数: {len(label_meds)}, 输出药品数: {len(output_meds)}")
    
    # 阶段3: 处理剩余的标签药品(漏药)
    print_detail("\n[阶段3] 检查剩余的标签药品(漏药)")
    for med in label_meds:
        weight = get_weight(med['name'], med['category'])
        loss = weight * case_weights["miss"]
        loss_missing += loss
        print_detail(f"漏药: {med['name']}({med['category']}), 权重: {weight}, "
                   f"损失贡献: {loss:.2f} (当前累计: {loss_missing:.2f})")
    
    # 阶段4: 处理剩余的输出药品(错药)
    print_detail("\n[阶段4] 检查剩余的输出药品(错药)")
    for med in output_meds:
        weight = get_weight(med['name'], med['category'])
        loss = weight * case_weights["wrong"]
        loss_extra += loss
        print_detail(f"错药: {med['name']}({med['category']}), 权重: {weight}, "
                   f"损失贡献: {loss:.2f} (当前累计: {loss_extra:.2f})")
    
    # 最终结果汇总
    total_loss = loss_missing + loss_extra + loss_mismatch
    print_detail("\n" + "="*50)
    print_detail("损失计算完成")
    print_detail(f"漏药损失: {loss_missing:.2f}")
    print_detail(f"错药损失: {loss_extra:.2f}")
    print_detail(f"同类不同药损失: {loss_mismatch:.2f}")
    print_detail(f"总损失: {total_loss:.2f}")
    print_detail("="*50)
    
    loss_details = {
        'missing_medications_loss': loss_missing,
        'extra_medications_loss': loss_extra,
        'mismatch_medications_loss': loss_mismatch,
        'total_loss': total_loss,
        'case_weights_applied': case_weights
    }
    
    return total_loss, loss_details

def has_repeated_substring(s: str, min_length: int, min_repeats: int) -> bool:
    """
    检查字符串中是否存在连续重复的子串
    参数：
        s : 输入字符串
        min_length : 子串的最小长度
        min_repeats : 子串的最小重复次数（总出现次数 = min_repeats）
    返回：
        bool : 如果找到符合要求的重复子串返回True，否则返回False
    """
    if min_length < 1 or min_repeats < 2:
        return False
    n = len(s)
    required_length = min_length * min_repeats
    if n < required_length:
        return False  # 字符串长度不足
    max_l = n // min_repeats  # 子串长度上限
    for l in range(min_length, max_l + 1):
        # 遍历所有可能的起始位置
        for i in range(n - l * min_repeats + 1):
            pattern = s[i:i+l]
            current_pos = i + l
            found = True
            # 检查后续是否连续重复足够次数
            for _ in range(min_repeats - 1):
                if not s.startswith(pattern, current_pos):
                    found = False
                    break
                current_pos += l
            
            if found:
                print("pattern:", pattern)
                return True
    return False

import numpy as np
from Utls.healthcare_knowledge import find_deseases_drugs,PENALTY_COEFFICIENTS_M,PENALTY_COEFFICIENTS_D,drugs_scores,diseases_scores

def evaluate_model(pers, label_drugs, label_diseases, responses):
    # 初始化所有指标为0
    metrics = {
        'unknown_response_rate': 0,
        'rejection_rate': 0,
        'repetition_rate': 0,
        'drug_missing_loss': 0,
        'drug_extra_loss': 0,
        'drug_mismatch_loss': 0,
        'disease_missing_loss': 0,
        'disease_extra_loss': 0,
        'disease_mismatch_loss': 0,
        'position_variance': 0
    }
    
    num = len(pers)
    if num == 0:
        return tuple([0.0]*10)  # 返回所有指标为0
    
    for per, gen_str, drugs, diseases in zip(pers, responses, label_drugs, label_diseases):
        # Level 1-3 检测
        metrics['unknown_response_rate'] += detect_unknown_response(gen_str)
        metrics['rejection_rate'] += detect_rejection(gen_str)
        metrics['repetition_rate'] += has_repeated_substring(gen_str, 2, 3)
        
        # 提取疾病和药品
        pred_disease, pred_drug = find_deseases_drugs(gen_str)
        
        # Level 4-5 差异计算
        _, drug_detail = calculate_discrepancy(drugs, pred_drug, 
                                             PENALTY_COEFFICIENTS_M, drugs_scores)
        _, disease_detail = calculate_discrepancy(diseases, pred_disease,
                                                PENALTY_COEFFICIENTS_D, diseases_scores)
        
        # 累计损失
        metrics['drug_missing_loss'] += drug_detail["missing_medications_loss"]
        metrics['drug_extra_loss'] += drug_detail["extra_medications_loss"]
        metrics['drug_mismatch_loss'] += drug_detail["mismatch_medications_loss"]
        metrics['disease_missing_loss'] += disease_detail["missing_medications_loss"]
        metrics['disease_extra_loss'] += disease_detail["extra_medications_loss"]
        metrics['disease_mismatch_loss'] += disease_detail["mismatch_medications_loss"]
        
        # 位置方差计算
        position_list = [gene.position for gene in per.genes if hasattr(per, 'genes')]
        if position_list:
            arr = np.array(position_list, dtype=np.float64)
            max_val = arr.max()
            variance = np.var(arr/max_val) if max_val != 0 else 0.0
            metrics['position_variance'] += float(variance)
    
    # 计算平均值
    for key in metrics:
        metrics[key] /= num
    
    return metrics
    