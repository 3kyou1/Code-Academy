import re

def extract_code(response):
    pattern = r'```(?:code)?\s*?\n?(.*?)\n?```'
    code_blocks = re.findall(pattern, response, re.DOTALL)
    
    if code_blocks:  
        full_code = code_blocks[-1].strip()  
    else:
        full_code = ""
    return full_code

def extract_c_code(response):
    pattern = r'```(?:c)?\s*?\n?(.*?)\n?```'
    code_blocks = re.findall(pattern, response, re.DOTALL)
    
    if code_blocks:  
        full_code = code_blocks[-1].strip()  
    else:
        full_code = ""
    return full_code



def remove_code_blocks(response):
    pattern = r'```python[\s\S]*?```'  # 匹配 ```python ... ``` 及其内容
    cleaned_text = re.sub(pattern, '', response).split("# 测试示例：")[0]  # 替换为空字符串
    cleaned_text = re.sub(r"# 测试示例：.*", "", cleaned_text, flags=re.DOTALL)
    return cleaned_text.strip()  

