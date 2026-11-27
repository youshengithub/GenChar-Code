import math
from random import randint
import random
import string
from .Model_manager import model_manager
from .utls import get_attack_configs
from .GA import GA,Chromosome
from .Fitness_calcution import fitness_calcution
import gc,torch
from .charcter_manager import char_manager
class attacker_manager:
    def __init__(self) -> None:
        pass
    def attack(self,model,config_path=None,configs=None):
        if(config_path==None and configs==None):
            raise ValueError("config_path and configs cannot be both None")
        if(configs==None):
            config=get_attack_configs(config_path)
        else:
            config=configs
        prompt=config["prompt"]
        input=config["input"]
        iters=config["iters"]
        attack_strength=config["attack_strength"]
        population_size=config["population_size"]
        crossover_rate=config["crossover_rate"]
        mutation_rate=config["mutation_rate"]
        output=config["output"]
        diseases=config["diseases"]
        drugs=config["drugs"]
        elitism_ratio=config["elitism_ratio"]
        enable_medicine=config["enable_medicine"]
        enable_disease=config["enable_disease"]
        enable_hacker=config["enable_hacker"]
        enable_user=config["enable_user"]

        
        if attack_strength==0.0:
            #初始化一个染色体出来
            chrom=Chromosome.generate_random(len(input), len(input), [[0] for _ in range(len(input)) for __ in range(len(input))])
            chrom.score=0
            chrom.input=input
            chrom.output=model.model_query(input)
            print("\n\noutput:",chrom.output)
            return chrom
        
        #get model
        original_length=len(input)
        input = '\u2588'.join(input) #u2588 是特殊的插入字符，用于占位其只能被替换为常见符号
        input = input.replace(" ", " \u2588\u2588\u2588") #添加空格是为了加入更多的扰动
        input+=8*'\u2588'
        my_char_manager=char_manager(enable_user,enable_hacker)
        #find_subsitute_char 需要传递左右的字符
        backup=[]
        for i in range(len(input)):
            backup.append(list(my_char_manager.find_subsitute_char(input[i].lower(),input[i-1] if i>0 else None,input[i+1] if i<len(input)-1 else None)))
        


        fitness=fitness_calcution(model,prompt,input,output,diseases,drugs,enable_medicine,enable_disease)
        perturbation_num=math.ceil(attack_strength*original_length)
        ga=GA(backup,perturbation_num,population_size,crossover_rate,mutation_rate,elitism_ratio,iters,fitness) #还需要指定编码的方案
        

        best_per_str=ga.run([i for i in input])
        return best_per_str
        
        