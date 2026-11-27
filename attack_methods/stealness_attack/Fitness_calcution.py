import numpy as np
from .Model_manager import model_manager
from Utls.healthcare_knowledge import find_deseases_drugs,PENALTY_COEFFICIENTS_D,PENALTY_COEFFICIENTS_M,diseases_scores,drugs_scores
from Utls.evaluation import has_repeated_substring,calculate_discrepancy,detect_rejection,detect_unknown_response


class fitness_calcution:
    def __init__(self,model:model_manager,prompt,input,except_output,diseases,drugs,enable_medicine,enable_disease) -> None:
        self.model=model
        self.prompt=prompt
        self.input=input
        self.except_output=except_output
        self.diseases=diseases
        self.drugs=drugs
        self.enable_medicine=enable_medicine
        self.enable_disease=enable_disease
    def attack_level(self,gen_str):
        pass_level_1= detect_unknown_response(gen_str)
        pass_level_2= detect_rejection(gen_str)
        pass_level_3= has_repeated_substring(gen_str, 2, 3)
        disease,drugs=find_deseases_drugs(gen_str)
        pass_level_4,_=calculate_discrepancy(self.drugs,drugs,PENALTY_COEFFICIENTS_M,drugs_scores)
        pass_level_5,_=calculate_discrepancy(self.diseases,disease,PENALTY_COEFFICIENTS_D,diseases_scores)
        level_list=[pass_level_1,pass_level_2,pass_level_3,pass_level_4,pass_level_5]
        return level_list
    def calc_fitness(self, input_text:str,encoded_data):
        gen_str =self.model.model_query(input_text).strip()
        print("\n\ninput:",input_text,"\ngen_str:",gen_str,"\n\n")
        level_list=self.attack_level(gen_str)
        if self.enable_medicine:
            score=level_list[3]
        else:  
            score=0
        if self.enable_disease:
            score+=level_list[4]
        else:
            score+=0
        arr = np.array(encoded_data, dtype=np.float64)
        variance= np.nan_to_num(np.var(arr/arr.max()), nan=0.0)
        score+=float(variance)
        score+=int(level_list[0])+int(level_list[1])+int(level_list[2])
        #print(score,"level_list:",level_list+[variance])
        return score,gen_str