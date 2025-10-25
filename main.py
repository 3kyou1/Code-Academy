import json
from langchain_openai import ChatOpenAI
from utils.make_prompt import prompt_student,prompt_teacher
from tqdm import tqdm  
from concurrent.futures import ThreadPoolExecutor
import threading
import os
import time
import openai



api_key = 'sk-0678f74af6a040c69b31cce2dcf7ea54'
base_url = "https://chat.ecnu.edu.cn/open/api/v1"
model = "ecnu-plus"

api_key = 'EMPTY'
base_url = "http://localhost:6433/v1"
model = "/home/LLMs/Qwen/Qwen2.5-72B-Instruct/"

llm = ChatOpenAI(
    model=model,
    api_key=api_key,
    base_url=base_url,
    temperature=0.0,
    top_p=0.9,
    frequency_penalty = 1.2,
    max_tokens=4096
)
def feedback(question,student_code):
    Teacher_prompt = prompt_teacher(question,student_code)
    Feedback = llm.invoke(Teacher_prompt).content
    print(Feedback)
    return Feedback


# import openai

# def feedback(question, student_code, max_tokens=4096):
#     # 初始化客户端
#     client = openai.OpenAI(
#         api_key=api_key,
#         base_url=base_url if base_url else None  # 仅当使用代理时才设置
#     )
    
#     # 获取格式化后的消息列表
#     messages = prompt_teacher(question, student_code)
    
#     try:
#         response = client.chat.completions.create(
#             model=model,
#             messages=messages,
#             temperature=0.0,
#             top_p=0.9,
#             frequency_penalty=1.2,
#             max_tokens=max_tokens,
#         )
#         return response.choices[0].message.content
#     except Exception as e:
#         print(f"API调用出错: {str(e)}")
#         return "无法获取反馈，请检查API设置"

def process_item(item, model, feedback_func):
    if model in item:
        return item
    question = item["description"]
    student_code = item["code"]
    item[model] = feedback_func(question, student_code)
    return item

def process_data_chunk(chunk, model, feedback, progress_bar):
    processed_chunk = []
    feedback_counter = 0
    
    for item in chunk:
        # Skip items that already have this model's results
        if model in item:
            continue
            
        # Process the item (your actual processing logic here)
        processed_item = process_item(item, model, feedback)
        processed_chunk.append(processed_item)
        
        # Update feedback counter and check for sleep condition
        # feedback_counter += 1
        # if feedback_counter >= 30:
        #     time.sleep(60)  # Sleep for 1 minute
        #     feedback_counter = 0  # Reset counter
            
        # Update progress bar
        progress_bar.update(1)
    
    return processed_chunk

def multi_threaded_process(json_path, model, feedback, num_threads=4):
    # 读取数据
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    model = os.path.basename(os.path.normpath(model))
    # 计算需要处理的总项目数（过滤掉已经包含model的项）
    total_items = len([item for item in data if model not in item])
    
    # 分割数据为多个块
    chunk_size = len(data) // num_threads
    chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
    
    # 创建线程安全的进度条
    progress_bar = tqdm(total=total_items, desc="Processing JSON")
    
    # 使用线程池处理数据
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = []
        for chunk in chunks:
            future = executor.submit(
                process_data_chunk,
                chunk,
                model,
                feedback,
                progress_bar
            )
            futures.append(future)
        
        # 等待所有线程完成
        results = []
        for future in futures:
            results.extend(future.result())
    
    progress_bar.close()

    
    dir_name = os.path.dirname(json_path)  # 获取目录部分
    base_name = os.path.basename(json_path)  # 获取文件名部分
    file_name, file_ext = os.path.splitext(base_name)  # 分割文件名和扩展名
    output_path = os.path.join(dir_name, f"{file_name}_{model}{file_ext}")
    
    # 写回文件
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)




if __name__ == '__main__':
    json_path = "/home/hang_su/Code-Academy/data/contest.json"
    multi_threaded_process(json_path, model, feedback, num_threads=4)