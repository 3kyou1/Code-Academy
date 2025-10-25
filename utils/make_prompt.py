import json
import os
import re
from tqdm import tqdm
from argparse import ArgumentParser
from langchain_core.messages import HumanMessage, SystemMessage





def prompt_student(level,Problem,Student_code,Strategy,Feedback,n_language):
    assert level in ['low_level', 'mid_level', 'high_level']
    systemTemplate = open(f'prompt/{n_language}/systemPrompt/student_{level}.txt', 'r').read()
    humanTemplate = open(f'prompt/{n_language}/humanPrompt/student_{level}.txt', 'r').read()
    systemPrompt = systemTemplate
    # if level =='high_level':
    #     humanPrompt = humanTemplate.replace("{Problem}",Problem).replace("{Student_code}",Student_code).replace("{Feedback}",Feedback).replace("{Strategy}",Strategy)
    # else:
    #     humanPrompt = humanTemplate.replace("{Problem}",Problem).replace("{Student_code}",Student_code).replace("{Feedback}",Feedback)
    humanPrompt = humanTemplate.replace("{Problem}",Problem).replace("{Student_code}",Student_code).replace("{Feedback}",Feedback)
    messages = [
        SystemMessage(content=systemPrompt ),
        HumanMessage(content=humanPrompt)
    ]
    return messages

def prompt_teacher(Problem,Student_code,n_language):
    systemTemplate = open(f'prompt/{n_language}/systemPrompt/tutor.txt', 'r').read()
    humanTemplate = open(f'prompt/{n_language}/humanPrompt/tutor.txt', 'r').read()
    systemPrompt = systemTemplate
    humanPrompt = humanTemplate.replace("{Problem}",Problem).replace("{Student_code}",Student_code)
    messages = [
        SystemMessage(content=systemPrompt ),
        HumanMessage(content=humanPrompt)
    ]    
    return messages

# def prompt_teacher(question, student_code):
#     """将提示转换为OpenAI API所需的messages格式"""
#     system_template = open('prompt/systemPrompt/tutor.txt', 'r').read()
#     human_template = open('prompt/humanPrompt/tutor.txt', 'r').read()
    
#     human_prompt = human_template.replace("{Question}", question).replace("{Student_code}", student_code)
    
#     return [
#         {"role": "system", "content": system_template},
#         {"role": "user", "content": human_prompt}
#     ]