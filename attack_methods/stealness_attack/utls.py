import string
import yaml    
def get_attack_configs(yaml_path="configs/attack_conf.yaml"):
    with open(yaml_path, 'r') as file:
        data = yaml.safe_load(file)
    return data





def load_confusable_characters(file_path):
    """
    加载并解析 confusables.txt 文件，生成字符混淆映射。
    
    Args:
        file_path (str): confusables.txt 文件路径。
        
    Returns:
        dict: {基准字符: [相似字符列表]}
    """
    confusables = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith('#') or line.strip() == '':
                continue  # 跳过注释行和空行
            parts = line.strip().split(';')
            if len(parts) < 2:
                continue
            # 提取基准字符的 Unicode 编码
            base_char_hex = parts[0].strip()
            base_char = chr(int(base_char_hex, 16))
            
            # 提取相似字符的 Unicode 编码
            similar_hex_list = parts[1].split()
            similar_chars = []
            for hex_code in similar_hex_list:
                if hex_code.endswith('.'):
                    hex_code = hex_code[:-1]  # 去除可能的尾部点号（如 FF49.）
                try:
                    similar_char = chr(int(hex_code, 16))
                    similar_chars.append(similar_char)
                except ValueError:
                    continue  # 忽略无效编码
            if base_char not in confusables:
                confusables[base_char] = []
            # 添加相似字符到基准字符的映射
            for similar_char in similar_chars:
                if similar_char not in confusables:
                    confusables[similar_char] = []
                confusables[base_char].append(similar_char)
                confusables[similar_char].append(base_char)
    return confusables

if __name__ == "__main__":

    similar_chars_map = load_confusable_characters('confusables.txt')
    print(similar_chars_map)
    for ch in string.ascii_letters:
        print(f'{ch}:',similar_chars_map.get(ch, []))
    for ch in string.digits:
        print(f'\'{ch}\':',similar_chars_map.get(ch, []))
    for ch in string.punctuation:
        print(f'\'{ch}\':',similar_chars_map.get(ch, []))

