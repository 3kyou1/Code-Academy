from .shuishanSubmit import onlinejudge
from .state import State
from .make_prompt import prompt_teacher
from .llm import llm
from .log import generate_log


def Teacher(state: State):
    Teacher_prompt = prompt_teacher(state["Problem"],state["Student_code"],state["N_language"])
    Feedback = state["Feedback"]
    res = llm.invoke(Teacher_prompt).content
    generate_log(res)
    Feedback.append(res)
    return {"Feedback":Feedback,"Feedback_round":state["Feedback_round"]+1}
