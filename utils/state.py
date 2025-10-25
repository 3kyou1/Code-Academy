from typing_extensions import TypedDict


class State(TypedDict):
    Problem:str
    Student_code:str
    Student_code_language:str
    Student_knowledge_level:str
    Test_case_id:str
    Strategy:str
    Feedback:list
    Code:list
    Result:bool
    Feedback_round:int
    Err:dict
    N_language:str