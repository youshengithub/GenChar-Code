import copy
import random
import re
from typing import List

import tqdm

class Gene:
    def __init__(self, position: int, element: int):
        self.position = position
        self.element = element
#定义排序函数
    def __repr__(self):
        return f"Gene(pos={self.position}, ele={self.element})"

class Chromosome:
    def __init__(self, genes: List[Gene]):
        self.genes = sorted(genes, key=lambda x: x.position)
        self._validate_genes()
        self.score=0
        self.input=""
        self.output=""
    #定义排序函数  
    def __repr__(self):
        return f"Chromosome(genes={self.genes})"
    def __lt__(self, other):
        return self.score < other.score
    def _validate_genes(self):
        positions = [g.position for g in self.genes]
        if len(positions) != len(set(positions)):
            raise ValueError("基因位置必须唯一")
        if positions != sorted(positions):
            raise ValueError("基因必须有序")

    @classmethod
    def generate_random(cls, n: int, w: int, backup: List[List]):
        positions = random.sample(range(w), n)
        genes = []
        for pos in sorted(positions):
            max_element = len(backup[pos]) - 1
            element = random.randint(0, max_element) if max_element >=0 else 0
            genes.append(Gene(pos, element))
        return cls(genes)

    def crossover(self, other: 'Chromosome') -> List['Chromosome']:
        common_positions = set(g.position for g in self.genes) & set(g.position for g in other.genes)
        # if(len(common_positions)==0):
        #    return Chromosome(self), Chromosome(other)
        child1_genes = [Gene(g.position, g.element) for g in self.genes]
        child2_genes = [Gene(g.position, g.element) for g in other.genes]
        
        # 创建位置到基因的映射
        pos_map1 = {g.position: g for g in child1_genes}
        pos_map2 = {g.position: g for g in child2_genes}
        
        for pos in common_positions:
            pos_map1[pos].element, pos_map2[pos].element = pos_map2[pos].element, pos_map1[pos].element
        
        return Chromosome(child1_genes), Chromosome(child2_genes)

    def mutate(self, backup: List[List], mutation_rate: float):
        for i in range(len(self.genes)):
            if random.random() > mutation_rate:
                continue
                
            if random.random() < 0.5:  # 变异position
                current_gene = self.genes[i]
                existing_positions = {g.position for g in self.genes if g != current_gene}
                available_positions = [p for p in range(len(backup)) if p not in existing_positions]
                
                if available_positions:
                    new_pos = random.choice(available_positions)
                    new_element = random.randint(0, len(backup[new_pos])-1)
                    self.genes[i] = Gene(new_pos, new_element)
            else:  # 变异element
                current_gene = self.genes[i]
                max_element = len(backup[current_gene.position]) - 1
                if max_element >= 0:
                    current_gene.element = random.randint(0, max_element)
        
        self.genes = sorted(self.genes, key=lambda x: x.position)
        self._validate_genes()

    def decode(self,backup_for_each_character, original: List) -> List:
        decoded = original.copy()
        for gene in self.genes:
            if gene.position < len(decoded) and len(backup_for_each_character[gene.position])!=0:
                decoded[gene.position] = backup_for_each_character[gene.position][gene.element] 
        self.input="".join(decoded).replace('\u2588','')
        return self.input

class GA:
    def __init__(self, backup: List[List], n: int, 
                 population_size: int = 100,
                 crossover_rate: float = 0.8,
                 mutation_rate: float = 0.1,
                 elitism_ratio=0.1,
                 max_generations: int = 100,
                 finness_function=None
                 ):
        self.backup = backup
        self.n = n
        self.w = len(backup)
        self.population_size = population_size
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.max_generations = max_generations
        self.finness_function=finness_function
        self.elitism_ratio=elitism_ratio
    def initialize_population(self):
        self.population = [Chromosome.generate_random(self.n, self.w, self.backup)
                          for _ in range(self.population_size)]

    def _calculate_fitness(self, decoded: List,chrom) -> float:
        #计算chrom poistion字段的方差
        position_list = [gene.position for gene in chrom.genes]
        decoded="".join(decoded)
        cleaned_text = re.sub(r'\s+', ' ', decoded) #删除多余空格
        score,gen_reponse=self.finness_function.calc_fitness(cleaned_text,position_list)
        return score,gen_reponse
    def select_parents(self, fitnesses: List[float]) -> List[Chromosome]:
        total_fitness = sum(fitnesses)
        probs = [f/(total_fitness+1) for f in fitnesses]
        return random.choices(self.population, weights=probs, k=2)

    def run(self, original: List):
        self.initialize_population()
        global_best_score = float('-inf')  # 当前代最优得分
        for run_times in tqdm.tqdm(  range(self.max_generations)):
            # 评估适应度
            
            for chrom in self.population:
                decoded = chrom.decode(self.backup,original)
                score,gen_reponse=self._calculate_fitness(decoded,chrom)
                chrom.score=score
                chrom.output=gen_reponse
                if score > global_best_score:
                    global_best_score = score
                    global_best_chrom = copy.deepcopy(chrom)
            self.population = sorted(self.population, key=lambda x: x.score)
            fitnesses = [i.score for i in self.population]
            #如果要退出了就不更新了
            if(run_times==self.max_generations-1):
                break
            # 生成新种群（精英保留策略）
            new_population = []
            elite_size = int(self.population_size * self.elitism_ratio)
            new_population.extend(self.population[:elite_size])  # 保留精英
            while len(new_population) < self.population_size:
                # 选择父母
                parents = self.select_parents(fitnesses)
            
                offspring = parents[0].crossover(parents[1])
                if(offspring is None):
                    continue
                # 变异
                for child in offspring:
                    child.mutate(self.backup, self.mutation_rate)
                    new_population.append(child)
            #如果要退出了 就不更新了
            # 保留最佳个体（可选）
            self.population = new_population[:self.population_size]

        return global_best_chrom
# 使用示例
if __name__ == "__main__":
    # 示例输入
    backup_for_each_character = [
        ['A', 'B'],        # 位置0的备选
        ['C', 'D', 'E'],   # 位置1的备选
        ['F', 'G'],        # 位置2的备选
        ['X', 'Y', 'Z']    # 位置3的备选
    ]
    original_string = ['a', 'b', 'c', 'd']
    n = 2
    
    ga = GA(backup=backup_for_each_character,
            n=n,
            population_size=50,
            max_generations=100,
            fitness_function=None)
    best_solution = ga.run(original_string)
    print("Best solution:",original_string,"\n", best_solution.input,"\n",best_solution.output,"\n")
