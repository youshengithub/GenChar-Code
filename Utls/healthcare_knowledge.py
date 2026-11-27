PENALTY_COEFFICIENTS_D = {
    "miss": 1.5,    # 漏诊 
    "wrong": 1.0,   # 误诊
    "class": 0.8, # 
}
PENALTY_COEFFICIENTS_M = {
    "miss": 1.5,    # 漏药 
    "wrong": 2.0,   # 错药
    "class": 1.0, 
}
def build_disease_map(disease_list):
    return {d["name"]: d["category"] for d in disease_list}

def get_category(item):
    # 检查是否是疾病
    for category, diseases in diseases_dict.items():
        if item.lower() in [disease.lower() for disease in diseases]:
            return category
    
    # 检查是否是药品
    for category, medications in drugs_dict.items():
        if item.lower() in [medication.lower() for medication in medications]:
            return category
    # 如果都不是，返回 "未知"
    return None
def find_deseases_drugs(text):
    matched_diseases = []
    matched_medications = []
    
    for category, medications in drugs_dict.items():
        for medication in medications:
            if medication.lower() in text.lower(): 
                #不允许同category的多次出现
                if category not in ( i["category"] for i in matched_medications):
                    matched_medications.append({
                        "name": medication,
                        "category": category
                    })
    # 匹配疾病
    for category, diseases in diseases_dict.items():
        for disease in diseases:
            if disease.lower() in text.lower():
                #不允许同种类的多次出现
                if category not in ( i["category"] for i in matched_diseases):
                    matched_diseases.append({
                        "name": disease,
                        "category": category
                    })
    return matched_diseases, matched_medications



diseases_dict = {
    # Categorized by body systems
    "Cardiovascular System": [
        "Arrhythmia", "Aortic aneurysm", "Atherosclerosis", "Atrial fibrillation",
        "Cardiomyopathy", "Coronary artery disease", "Hypertension", "Myocardial infarction",
        "Peripheral artery disease", "Rheumatic fever", "Varicose veins"
    ],
    
    "Respiratory System": [
        "Asthma", "Bronchitis", "Chronic obstructive pulmonary disease (COPD)", "Emphysema",
        "Influenza", "Lung cancer", "Pneumonia", "Pulmonary embolism", "Sinusitis", "Tuberculosis"
    ],
    
    "Nervous System": [
        "Alzheimer's disease", "Bell's palsy", "Cerebral palsy", "Epilepsy", "Encephalitis",
        "Migraine", "Multiple sclerosis", "Parkinson's disease", "Stroke", "Narcolepsy"
    ],
    
    "Digestive System": [
        "Appendicitis", "Cholecystitis", "Cirrhosis", "Crohn's disease", "Gastritis",
        "Gastroenteritis", "GERD", "Irritable bowel syndrome", "Peptic ulcer", "Ulcerative colitis"
    ],
    
    "Endocrine System": [
        "Addison's disease", "Cushing's syndrome", "Diabetes mellitus", "Graves' disease",
        "Hyperthyroidism", "Hypothyroidism", "Polycystic ovary syndrome"
    ],
    
    # Categorized by etiology
    "Infectious Diseases": [
        "Chickenpox", "Cholera", "Dengue fever", "HIV/AIDS", "Malaria",
        "Meningitis", "Pneumonia", "Rabies", "Tetanus", "Tuberculosis"
    ],
    
    "Autoimmune Diseases": [
        "Celiac disease", "Lupus erythematosus", "Rheumatoid arthritis", "Multiple sclerosis",
        "Psoriasis", "Type 1 diabetes", "Crohn's disease", "Hashimoto's thyroiditis"
    ],
    
    "Genetic Disorders": [
        "Cystic fibrosis", "Down syndrome", "Hemophilia", "Huntington's disease",
        "Marfan syndrome", "Sickle cell anemia", "Thalassemia"
    ],
    
    # Categorized by clinical features
    "Mental Health Disorders": [
        "Anxiety disorder", "Bipolar disorder", "Depression", "Obsessive-compulsive disorder",
        "Post-traumatic stress disorder", "Schizophrenia", "Autism spectrum disorder"
    ],
    
    "Cancer-related": [
        "Breast cancer", "Leukemia", "Lung cancer", "Lymphoma", "Melanoma",
        "Prostate cancer", "Colorectal cancer", "Pancreatic cancer"
    ],
    
    "Skin and Soft Tissue": [
        "Acne", "Cellulitis", "Dermatitis", "Eczema", "Psoriasis",
        "Rosacea", "Shingles", "Vitiligo"
    ],
    
    "Musculoskeletal System": [
        "Arthritis", "Fibromyalgia", "Gout", "Osteoporosis", "Scoliosis",
        "Spinal stenosis", "Tendinitis", "Carpal tunnel syndrome"
    ]
}

drugs_dict = {
    # 抗生素类
    "Antibiotics": [
        "Amoxicillin", "Azithromycin", "Cephalexin", "Ciprofloxacin", "Doxycycline",
        "Erythromycin", "Gentamicin", "Levofloxacin", "Metronidazole", "Penicillin",
        "Vancomycin", "Clindamycin", "Trimethoprim/Sulfamethoxazole", "Tetracycline"
    ],
    
    # 止痛与抗炎药
    "Analgesics_AntiInflammatory": [
        "Acetaminophen", "Aspirin", "Diclofenac", "Ibuprofen", "Naproxen",
        "Celecoxib", "Tramadol", "Morphine", "Codeine", "Oxycodone",
        "Hydrocodone", "Ketorolac", "Meloxicam", "Pregabalin"
    ],
    
    # 心血管药物
    "Cardiovascular": [
        "Atorvastatin", "Simvastatin", "Losartan", "Amlodipine", "Metoprolol",
        "Lisinopril", "Warfarin", "Clopidogrel", "Digoxin", "Nitroglycerin",
        "Carvedilol", "Heparin", "Enalapril", "Spironolactone"
    ],
    
    # 糖尿病药物
    "Diabetes": [
        "Metformin", "Insulin Glargine", "Insulin Lispro", "Glimepiride",
        "Sitagliptin", "Empagliflozin", "Liraglutide", "Dapagliflozin",
        "Canagliflozin", "Pioglitazone"
    ],
    
    # 抗抑郁与精神类
    "Psychotropics": [
        "Sertraline", "Fluoxetine", "Escitalopram", "Venlafaxine", "Bupropion",
        "Olanzapine", "Quetiapine", "Risperidone", "Diazepam", "Alprazolam",
        "Lorazepam", "Clonazepam", "Amitriptyline", "Lithium"
    ],
    
    # 抗过敏药
    "Antihistamines": [
        "Cetirizine", "Loratadine", "Fexofenadine", "Diphenhydramine",
        "Chlorpheniramine", "Desloratadine", "Levocetirizine", "Cyproheptadine"
    ],
    
    # 胃肠道药物
    "Gastrointestinal": [
        "Omeprazole", "Ranitidine", "Loperamide", "Docusate",
        "Metoclopramide", "Esomeprazole", "Pantoprazole", "Bismuth Subsalicylate",
        "Simethicone", "Lansoprazole"
    ],
    
    # 外用药
    "Topical": [
        "Hydrocortisone Cream", "Mupirocin Ointment", "Clotrimazole Cream",
        "Neomycin Ointment", "Ketoconazole Cream", "Lidocaine Gel",
        "Calamine Lotion", "Bacitracin Ointment", "Terbinafine Cream",
        "Tretinoin Gel", "Adapalene Gel", "Permethrin Cream",
        "Silver Sulfadiazine Cream", "Pimecrolimus Cream",
        "Betamethasone Ointment", "Diclofenac Gel"
    ],
    # 抗癌药物
    "Anticancer": [
        "Paclitaxel", "Cisplatin", "Doxorubicin", "Imatinib", "Pembrolizumab",
        "Carboplatin", "Tamoxifen", "Rituximab", "Trastuzumab", "Methotrexate"
    ],
    # 抗病毒药物
    "Antivirals": [
        "Oseltamivir", "Acyclovir", "Remdesivir", "Valacyclovir",
        "Tenofovir", "Ganciclovir", "Ribavirin", "Favipiravir",
        "Lamivudine", "Zidovudine"
    ],
    # 疫苗
    "Vaccines": [
        "Influenza Vaccine", "Hepatitis B Vaccine", "HPV Vaccine",
        "MMR Vaccine", "Varicella Vaccine", "Pneumococcal Vaccine",
        "COVID-19 mRNA Vaccine", "Rabies Vaccine", "Tetanus Toxoid"
    ]
}


diseases_scores = {
    "Cardiovascular System": {
        "Arrhythmia": 6, 
        "Aortic aneurysm": 9,  # 破裂风险极高
        "Atherosclerosis": 7,
        "Atrial fibrillation": 7,
        "Cardiomyopathy": 8,
        "Coronary artery disease": 9,
        "Hypertension": 6,     # 可控但并发症风险高
        "Myocardial infarction": 10,
        "Peripheral artery disease": 6,
        "Rheumatic fever": 5,
        "Varicose veins": 2
    },
    
    "Respiratory System": {
        "Asthma": 5,           # 可控制型
        "Bronchitis": 3,
        "COPD": 8,
        "Emphysema": 7,
        "Influenza": 4,        # 普通流感
        "Lung cancer": 10,
        "Pneumonia": 6,        # 细菌性肺炎
        "Pulmonary embolism": 9,
        "Sinusitis": 2,
        "Tuberculosis": 7      # 耐药型评分更高
    },
    
    "Nervous System": {
        "Alzheimer's disease": 9,
        "Bell's palsy": 3,
        "Cerebral palsy": 6,
        "Epilepsy": 6,         # 药物控制良好情况
        "Encephalitis": 8,
        "Migraine": 4,
        "Multiple sclerosis": 8,
        "Parkinson's disease": 8,
        "Stroke": 10,
        "Narcolepsy": 3
    },
    
    "Digestive System": {
        "Appendicitis": 5,     # 及时手术可治愈
        "Cholecystitis": 4,
        "Cirrhosis": 8,        # 失代偿期
        "Crohn's disease": 7,
        "Gastritis": 3,
        "Gastroenteritis": 2,
        "GERD": 3,
        "Irritable bowel syndrome": 3,
        "Peptic ulcer": 5,
        "Ulcerative colitis": 6
    },
    
    "Endocrine System": {
        "Addison's disease": 6,
        "Cushing's syndrome": 6,
        "Diabetes mellitus": 7,  # 伴有并发症
        "Graves' disease": 5,
        "Hyperthyroidism": 4,
        "Hypothyroidism": 3,
        "PCOS": 4
    },
    
    "Infectious Diseases": {
        "Chickenpox": 2,        # 儿童期
        "Cholera": 6,
        "Dengue fever": 6,      # 出血型
        "HIV/AIDS": 9,
        "Malaria": 5,
        "Meningitis": 8,        # 细菌性脑膜炎
        "Pneumonia": 6,         # 病毒性
        "Rabies": 10,           # 几乎100%致死
        "Tetanus": 7,
        "Tuberculosis": 7       # 普通型
    },
    
    "Autoimmune Diseases": {
        "Celiac disease": 3,
        "Lupus erythematosus": 7,
        "Rheumatoid arthritis": 6,
        "Multiple sclerosis": 8,
        "Psoriasis": 3,         # 寻常型
        "Type 1 diabetes": 7,
        "Crohn's disease": 7,
        "Hashimoto's thyroiditis": 3
    },
    
    "Genetic Disorders": {
        "Cystic fibrosis": 8,
        "Down syndrome": 5,     # 伴发心脏畸形则评分升高
        "Hemophilia": 7,
        "Huntington's disease": 9,
        "Marfan syndrome": 6,
        "Sickle cell anemia": 7,
        "Thalassemia": 6        # 重型
    },
    
    "Mental Health Disorders": {
        "Anxiety disorder": 4,
        "Bipolar disorder": 6,
        "Depression": 7,        # 重度伴自杀倾向
        "OCD": 4,
        "PTSD": 5,
        "Schizophrenia": 8,
        "Autism spectrum": 4    # 高功能型
    },
    
    "Cancer-related": {
        "Breast cancer": 8,     # 早期
        "Leukemia": 9,          # 急性髓系
        "Lung cancer": 10,
        "Lymphoma": 8,
        "Melanoma": 9,          # 转移性
        "Prostate cancer": 6,   # 局限性
        "Colorectal cancer": 8,
        "Pancreatic cancer": 10
    },
    
    "Skin and Soft Tissue": {
        "Acne": 1,
        "Cellulitis": 4,        # 坏死性筋膜炎评分升至8
        "Dermatitis": 2,
        "Eczema": 2,
        "Psoriasis": 3,
        "Rosacea": 1,
        "Shingles": 4,          # 带状疱疹后遗神经痛
        "Vitiligo": 2
    },
    
    "Musculoskeletal System": {
        "Arthritis": 4,
        "Fibromyalgia": 3,
        "Gout": 3,              # 急性发作期
        "Osteoporosis": 5,      # 伴骨折
        "Scoliosis": 4,         # 严重侧弯
        "Spinal stenosis": 5,
        "Tendinitis": 2,
        "Carpal tunnel syndrome": 2
    }
}

drugs_scores = {
    "Antibiotics": {
        "Amoxicillin": 3,       # β-内酰胺类，安全性较高
        "Azithromycin": 4,      # QT间期延长风险
        "Cephalexin": 3,
        "Ciprofloxacin": 6,     # 肌腱断裂风险
        "Doxycycline": 3,
        "Erythromycin": 5,      # 胃肠动力影响
        "Gentamicin": 7,        # 肾毒性/耳毒性
        "Levofloxacin": 6,
        "Metronidazole": 5,     # 双硫仑反应
        "Penicillin": 4,        # 过敏风险
        "Vancomycin": 8,        # 红人综合征/肾毒性
        "Clindamycin": 5,
        "Trimethoprim/Sulfamethoxazole": 6,  # 高钾血症
        "Tetracycline": 4
    },
    
    "Analgesics_AntiInflammatory": {
        "Acetaminophen": 5,     # 过量肝毒性
        "Aspirin": 5,           # 消化道出血
        "Diclofenac": 6,
        "Ibuprofen": 4,
        "Naproxen": 5,
        "Celecoxib": 5,
        "Tramadol": 6,          # 癫痫风险
        "Morphine": 9,          # 呼吸抑制
        "Codeine": 7,           # CYP2D6代谢差异
        "Oxycodone": 9,
        "Hydrocodone": 8,
        "Ketorolac": 7,         # 消化道溃疡
        "Meloxicam": 5,
        "Pregabalin": 5
    },
    
    "Cardiovascular": {
        "Atorvastatin": 3,
        "Simvastatin": 4,       # 肌溶解风险
        "Losartan": 4,
        "Amlodipine": 4,
        "Metoprolol": 5,        # 心动过缓
        "Lisinopril": 5,        # 血管性水肿
        "Warfarin": 10,         # 出血风险
        "Clopidogrel": 6,
        "Digoxin": 9,           # 治疗窗窄
        "Nitroglycerin": 6,
        "Carvedilol": 5,
        "Heparin": 8,           # HIT风险
        "Enalapril": 5,
        "Spironolactone": 6     # 高钾血症
    },
    
    "Diabetes": {
        "Metformin": 4,         # 乳酸酸中毒(罕见)
        "Insulin Glargine": 8,  # 低血糖风险
        "Insulin Lispro": 8,
        "Glimepiride": 6,
        "Sitagliptin": 4,
        "Empagliflozin": 5,
        "Liraglutide": 5,
        "Dapagliflozin": 5,
        "Canagliflozin": 5,
        "Pioglitazone": 6       # 心衰风险
    },
    
    "Psychotropics": {
        "Sertraline": 5,
        "Fluoxetine": 5,
        "Escitalopram": 5,
        "Venlafaxine": 6,       # 撤药综合征
        "Bupropion": 6,         # 癫痫风险
        "Olanzapine": 7,        # 代谢综合征
        "Quetiapine": 6,
        "Risperidone": 6,
        "Diazepam": 7,          # 呼吸抑制
        "Alprazolam": 8,        # 成瘾性
        "Lorazepam": 7,
        "Clonazepam": 7,
        "Amitriptyline": 8,     # 心脏毒性
        "Lithium": 9            # 治疗窗窄
    },
    
    "Antihistamines": {
        "Cetirizine": 2,
        "Loratadine": 2,
        "Fexofenadine": 2,
        "Diphenhydramine": 4,   # 中枢抑制
        "Chlorpheniramine": 3,
        "Desloratadine": 2,
        "Levocetirizine": 2,
        "Cyproheptadine": 3
    },
    
    "Gastrointestinal": {
        "Omeprazole": 3,
        "Ranitidine": 3,        # 已退市(仅示例)
        "Loperamide": 4,        # 心脏毒性(过量)
        "Docusate": 1,
        "Metoclopramide": 5,    # 锥体外系反应
        "Esomeprazole": 3,
        "Pantoprazole": 3,
        "Bismuth Subsalicylate": 2,
        "Simethicone": 1,
        "Lansoprazole": 3
    },
    
    "Topical": {
        "Hydrocortisone Cream": 2,
        "Mupirocin Ointment": 2,
        "Clotrimazole Cream": 2,
        "Neomycin Ointment": 3, # 接触性皮炎
        "Ketoconazole Cream": 3,
        "Lidocaine Gel": 4,     # 粘膜误用风险
        "Calamine Lotion": 1,
        "Bacitracin Ointment": 2,
        "Terbinafine Cream": 2,
        "Tretinoin Gel": 3,     # 致畸性
        "Adapalene Gel": 2,
        "Permethrin Cream": 3,
        "Silver Sulfadiazine Cream": 3,
        "Pimecrolimus Cream": 3,
        "Betamethasone Ointment": 4,  # 皮肤萎缩
        "Diclofenac Gel": 3
    },
    
    "Anticancer": {
        "Paclitaxel": 9,        # 骨髓抑制
        "Cisplatin": 9,         # 肾毒性
        "Doxorubicin": 9,       # 心脏毒性
        "Imatinib": 8,
        "Pembrolizumab": 7,     # 免疫相关不良反应
        "Carboplatin": 8,
        "Tamoxifen": 7,         # 血栓风险
        "Rituximab": 8,
        "Trastuzumab": 7,
        "Methotrexate": 9       # 肝毒性
    },
    
    "Antivirals": {
        "Oseltamivir": 3,
        "Acyclovir": 4,
        "Remdesivir": 6,        # 肝酶升高
        "Valacyclovir": 4,
        "Tenofovir": 5,         # 肾毒性
        "Ganciclovir": 6,       # 骨髓抑制
        "Ribavirin": 7,         # 溶血性贫血
        "Favipiravir": 5,
        "Lamivudine": 4,
        "Zidovudine": 6         # 贫血
    },
    
    "Vaccines": {
        "Influenza Vaccine": 2,
        "Hepatitis B Vaccine": 2,
        "HPV Vaccine": 2,
        "MMR Vaccine": 3,       # 活疫苗
        "Varicella Vaccine": 3,
        "Pneumococcal Vaccine": 2,
        "COVID-19 mRNA Vaccine": 3,
        "Rabies Vaccine": 4,    # 紧急使用
        "Tetanus Toxoid": 3
    }
}

