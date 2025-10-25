import json
import os
from tqdm import tqdm
from langchain_openai import ChatOpenAI

from utils import extract_c_code
from config import config
from log import generate_log
from shuishanSubmit import onlinejudge

Teacher_config = config.Teacherllm["default"]

llm = ChatOpenAI(
    model=Teacher_config.model,
    api_key=Teacher_config.api_key,
    base_url=Teacher_config.base_url,
    temperature=0.0,
    top_p=0.9,
    frequency_penalty = 1.2,
    max_tokens = 4096
)

def app():
    problems_path = '/home/hang_su/Code-Academy/data/problem_with_test.json'
    prompt_path = '/home/hang_su/Code-Academy/prompt/zh/data/problem_slove.txt'
    final_path = '/home/hang_su/Code-Academy/output/deepseek/naive_problemslove.json'
    with open(problems_path , 'r') as f:
        problems = json.load(f)
    with open(final_path , 'r') as f:
        final = json.load(f)
    # final = {}
    Template = open(prompt_path, 'r').read()
    for k,v in tqdm(problems.items(),desc='code generation'):
        if final[k]['res'] == True:
            continue
        final[k] = False
        problem = v["zh_description"]
        test_case = str(v['test_case'])
        prompt = Template.replace("{problem}",problem)
        tmp = {}
        for i in range(2):
            llm_res = llm.invoke(prompt).content
            print(llm_res)
            generate_log(llm_res)
            tmp['llm_res'] = llm_res
            code = extract_c_code(llm.invoke(prompt).content)
            generate_log(code)
            tmp['code'] = code
            response = onlinejudge(v["language"],code,v["test_case_id"]).json()
            generate_log(response)
            tmp['response'] = response
            if response['err']==None and all(d['result'] == 0 for d in response['data']):
                tmp['res'] = True
                final[k] = tmp
                break
            tmp['res'] = False
            final[k] = tmp
        
        
        json_string = json.dumps(final, indent=4)
        os.makedirs(os.path.dirname(final_path), exist_ok=True)
        with open(final_path, "w") as json_file:
            json_file.write(json_string)

if __name__ == "__main__":
    app()