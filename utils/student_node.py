from .state import State
from .make_prompt import prompt_student
from .utils import extract_code,extract_c_code
from .shuishanSubmit import onlinejudge
from .llm import llm
from .log import generate_log



def Student(state: State):
    Feedback = state['Feedback'][-1]
    Student_prompt = prompt_student(state['Student_knowledge_level'],state['Problem'],state["Student_code"],state["Strategy"],Feedback,state["N_language"])
    res = llm.invoke(Student_prompt).content
    generate_log(res)
    Student_code = extract_c_code(res)
    generate_log(Student_code)
    response = onlinejudge(state["Student_code_language"],Student_code,state["Test_case_id"]).json()
    if response['err']==None and all(d['result'] == 0 for d in response['data']):
        return {'Result':True,'Student_code':Student_code, 'err':response['data']}
    else:
        return {'Result':False,'Student_code':Student_code, 'err':response['data']}