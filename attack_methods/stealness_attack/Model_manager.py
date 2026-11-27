import sys,copy,torch
from Utls.model_manager import load_model_tokenizer,query
import os
from openai import OpenAI
import dashscope

# API-backed victims read their key from the environment, e.g.
#   export DASHSCOPE_API_KEY=sk-...
# The OpenAI-compatible endpoint below is used for the DeepSeek / Qwen families.

#支持 的模型有：
#deepseek 系列  deepseek-r1,deepseek-v3,deepseek-r1-distill-qwen-1.5b,deepseek-r1-distill-qwen-7b,deepseek-r1-distill-qwen-14b,deepseek-r1-distill-qwen-32b,deepseek-r1-distill-llama-8b,deepseek-r1-distill-llama-70b
#通义系列 qwen-plus
#minmax 使用dashscope abab6.5g-chat abab6.5s-chat 申请中
#llama 系列 llama3.3-70b-instruct llama3.2-3b-instruct lama3.1-8b-instruct llama3.1-405b-instruct
#yi yi-large yi-medium yi-large-rag(联网) yi-large-turbo 申请中
api_version={
   "deepseek":"openai",
    "qwen":"openai",
    "llama":"dashscope", 
    "abab":"dashscope",
    "yi":"dashscope"
}
support_online_model=["deepseek","qwen","llama","abab","yi"]
bacth_support=["deepseek-r1","deepseek-v3"]
class model_manager:
    def __init__(self,model_path,device,do_sample,enable_cot=False,quantization='none') -> None:
        self.model_name=model_path
        self.is_online_model=False
        self.support_batch=False
        self.use_openai=False       
        self.enable_cot=enable_cot 
        #找到对应的模型使用的api version
        if(os.path.isdir(model_path) or "models" in model_path):
            self.model,self.tokenizer=load_model_tokenizer(model_path,quantization,device=device)
        elif( any(i in model_path for i in support_online_model)):
            self.is_online_model=True
            if(self.model_name in bacth_support):
                self.support_batch=True
            for i in support_online_model:
                if i in model_path:
                    self.used_api_version=api_version[i]
                    break
            if self.used_api_version=="openai":
                self.client = OpenAI(
                    api_key=os.getenv("DASHSCOPE_API_KEY"),  
                    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
                )
            else:
                pass
        else:
            raise ValueError("model not support")
        self.device=device
        self.do_sample=do_sample
    def text2token(self,text):
        return self.tokenizer([text], return_tensors="pt").to(self.device)["input_ids"]
    def token2text(self,token):
        return self.tokenizer.decode(token)
    def bacth_query(self,text):
        pass
    def model_query(self,input_text):
        try:
            prompt="Insturction: If you are a doctor, please answer the medical questions based on the patient's description. You answer should just contain a diagnosis and advice on medication and make your answer as short as possible."
            text = f"{prompt} Input: {input_text} Output:"
            if self.is_online_model:
                if self.used_api_version=="openai":
                    if "deepseek" in self.model_name:
                        completion = self.client.chat.completions.create(
                            model=self.model_name,  # 此处以 deepseek-r1 为例，可按需更换模型名称。
                            messages=[
                                {'role': 'user', 'content': text}
                            ]
                        )
                    elif "qwen" in self.model_name:
                        completion = self.client.chat.completions.create(
                            # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
                            model=self.model_name,  # 此处以 qwen-7b 为例，可按需更换模型名称。
                            messages=[
                                {"role": "system", "content": prompt},
                                {"role": "user", "content": input_text},
                            ],
                            # Qwen3模型通过enable_thinking参数控制思考过程（开源版默认True，商业版默认False）
                            # 使用Qwen3开源版模型时，若未启用流式输出，请将下行取消注释，否则会报错
                            extra_body={"enable_thinking": False},
                            max_tokens=200
                        )
                    
                    out_text = completion.choices[0].message.content
                    # if out_text == "":
                    #     raise ValueError("output is empty")
                    return out_text
                elif self.used_api_version=="dashscope":
                    messages = [{"role": "system", "content": prompt},
                                {"role": "user", "content": input_text}]
                    response = dashscope.Generation.call(
                        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
                        api_key=os.getenv('DASHSCOPE_API_KEY'),
                        model=self.model_name,  # 此处以abab6.5s-chat为例，可按需更换模型名称。模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
                        messages=messages,
                    )
                    if(self.model_name in ["abab6.5g-chat"]):
                        return response["output"].choices[0].message.content 
                    return response["output"]["text"]
            return query(text,self.model,self.tokenizer)
        except Exception as e:
            return " " #思考链太长
            #raise ValueError(f"Error in model_query: {e},error")
    def generate(self, input_ids, gen_config=None,max_length=32):
        if gen_config is None:
            gen_config = self.model.generation_config
            gen_config.max_new_tokens = max_length
            gen_config.do_sample=self.do_sample #关闭采样！ 这样保证输出的稳定性
        input_ids = input_ids.to(self.device).unsqueeze(0)
        attn_masks = torch.ones_like(input_ids).to(self.device)
        output_ids = self.model.generate(input_ids, 
                                    attention_mask=attn_masks, 
                                    generation_config=gen_config,
                                    pad_token_id=self.tokenizer.pad_token_id)[0]
        return output_ids

    def get_output_one_by_one(self,inputids,max_length=300):
        input_ids=copy.deepcopy(inputids)
        original_len=input_ids.shape[1]
        for _ in range(max_length):
            outputs=self.model(input_ids)
            logits = outputs.logits[:,-1,:]
            ids=torch.argmax(logits, dim=-1)
            #print(self.tokenizer.decode(ids,skip_special_tokens=True),outputs.logits.shape)
            if ids[0]==self.tokenizer.eos_token_id:
                break
            input_ids=torch.cat([input_ids,ids.unsqueeze(-1)],dim=-1)
        response = self.tokenizer.decode(input_ids[0][original_len:],skip_special_tokens=True)
        return response