import json
import os
from typing_extensions import TypedDict
from tqdm import tqdm

from langgraph.graph import StateGraph, START, END

from utils.state import State
from utils.teacher_node import Teacher
from utils.student_node import Student
from utils.config import config
import argparse






def is_accept(state: State):
    if state["Result"] :
        return END
    else:
        return "Student"
    
def is_end(state: State):
    if state["Feedback_round"]>=3 or state["Result"]:
        return END
    else:
        return "Teacher"
    
def buildgraph():
    graph_builder = StateGraph(State)
    graph_builder.add_node("Teacher", Teacher)
    graph_builder.add_node("Student", Student)
    graph_builder.add_edge(START, "Teacher")
    graph_builder.add_edge("Teacher", "Student")
    graph_builder.add_conditional_edges(source="Student", path=is_end)
    graph_builder.add_edge("Student", END)
    graph = graph_builder.compile()
    return graph


def configure_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument('--problems_path', type=str, default='/home/hang_su/Code-Academy/data/problems.json',
                        help='problems')
    parser.add_argument('--submissions_path', type=str, default='/home/hang_su/Code-Academy/data/submissions.json',
                        help='submissions')
    parser.add_argument('--output_path', type=str, default='/home/hang_su/Code-Academy/output',
                        help='output')
    parser.add_argument('--language', type=str, default='zh',
                        help='Language to describe the problem')
    parser.add_argument('--knowledge_level', type=str, default='high_level')
    return parser

def app(args):
    
    graph = buildgraph()

    problems_path = args.problems_path
    submissions_path =args.submissions_path
    output_path = args.output_path
    n_language = args.language
    knowledge_level = args.knowledge_level
    output_path = f'{output_path}/{knowledge_level}.json'
    with open(problems_path , 'r') as f:
        problems = json.load(f)
    with open(submissions_path , 'r') as f:
        submissions = json.load(f)
    if os.path.exists(output_path):
        with open(output_path, 'r') as f:
            output = json.load(f)
    else:
        output = {}

    for k,item in tqdm(submissions.items(), desc="Feedback Generation"):
        if k in output:
            continue
        if len(output)>=200:
            break
        problem_id = str(object=item['problem_id'])
        if problem_id not in problems:
            continue
        student_code = item['code']
        language = item['language']
        problem =problems[problem_id][f"{n_language}_description"]
        test_case_id = problems[problem_id]['test_case_id']
        strategy = problems[problem_id][f"{n_language}_strategy"]


        input = {
                "Problem":problem,
                 "Student_code": student_code ,
                 "Student_code_language":language,
                 "Student_knowledge_level":knowledge_level,
                 "Test_case_id":test_case_id,
                 "Strategy":strategy,
                 "Feedback": [], 
                 "Result": False,  
                 "Feedback_round":0, 
                 "error":{},
                 "N_language":n_language
                 }
        res = graph.invoke(input)
        output[k] = res
        json_string = json.dumps(output, indent=4)
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as json_file:
            json_file.write(json_string)
        
    

if __name__ == "__main__":
    parser = configure_parser()
    args = parser.parse_args()
    # for knowledge_level in ['low_level', 'mid_level', 'high_level']:
    knowledge_level = "low_level"
    args.knowledge_level = knowledge_level 
    app(args)  
