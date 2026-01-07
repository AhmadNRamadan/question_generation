from langchain_core.tools import tool
from agent_state import AgentState
from typing import Any
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from agents.supervisor_agent import llm

def formatter_agent(state: AgentState) -> AgentState:
    """Format a question based on a spcific question type template"""
    print("entered to formatter_agent\n")

    @tool
    def get_true_false_template() -> dict[str, Any]:
        """Return the template that the true/false question should follows"""
        dict = {
            "question" : "only the prompt without any chars like * or any non realted chars",
            "options": ["1. True", "2. False"],
            "correct_answer": "True or False",
            "exapmle_response": """
                                question: Tokyo is the capital of Japan
                                options:
                                1. True
                                2. False
                                correct_answer: True
                                no explanation
                                let the headers be normalized avoid **question** or **correct_answer** or **options**
                                """
        }
        return dict

    @tool
    def get_open_ended_template() -> dict[str, Any]:
        """Return the template that the open/ended question should follows"""
        dict = {
            "question": "only the prompt without any chars like * or any non related chars",
            "correct_answer": "the answer for the open question",
            "example_response": """
                                question: Explain how RAG addresses two fundemental limitations in LLMs
                                correct_answer: RAG addresses the knowledge cut-off limitation by retrieving up-to-date information from external 
                                        sources (e.g., databases, documents, or the web) and the lack of private/domain-specific knowledge 
                                        by incorporating proprietary or specialized data into the LLM’s context. 
                                no explanation
                                let the headers be normalized avoid **question** or **correct_answer**
                                """
        }
        return dict

    @tool 
    def get_mcq_template() -> dict[str, Any]:
        """Return the template that the mcq question should follows"""
        dict = {
            "question" : "only the prompt without any chars like * or any non related chars",
            "options": ["1. option one", "2. option two", "3. option three", "4. option 4"],
            "correct_answer": "only the answer content e.g option two ",
            "example_response": """
                                question: What is the value of x in the equation?
                                options:
                                1. x = 3
                                2. x = 4
                                3. x = 5
                                4. x = 6
                                correct answer: x = 5
                                no explanation
                                let the headers be normalized avoid **question** or **correct_answer** or **options**
                                """
        }
        return dict

    instuctor_quesion =  f'Format this question according to the template: {state.get("question_str", "")}'
    messages = [HumanMessage(instuctor_quesion)]

    system_prompt = f""" You are an expert question formater. you take the question from the user 
                        and format it based on the question type

                        question type:
                        {state["question_type"]}

                        if the type is mcq use get_mcq_template tool to follow the format template
                        if the type is open_ended use get_open_ended_template tool to follow the format template
                        if the type is true/false use get_true_false_template tool to follow the format template
                        responed based on the template"""

    node = create_agent(model=llm, system_prompt=system_prompt, middleware=[], tools=[get_mcq_template,get_open_ended_template, get_true_false_template])

    result = node.invoke({"messages": messages})

    for i,message in enumerate(result.get("messages")):
        print(f"message {i} is {message}\n")
    print("result is \n", result["messages"][-1].content)
    return {**state, "formatted_question":result["messages"][-1].content}
