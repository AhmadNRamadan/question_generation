from agent_state import AgentState
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agents.supervisor_agent import llm

def question_generator_agent(state: AgentState) -> AgentState:
    """Agent responsible for generating exam questions."""
    print("entered to question_generator_agent\n")
    if state.get('questions') is None:
        state['questions'] = []
    
    question_prompt = ChatPromptTemplate.from_messages([
          ("system", 
                """You are an expert exam question writer. Based on the provided context,
                generate a {question_type} question. 
                The question should be clear and test understanding of the material.

                Do NOT generate anything similar to this previous question:
                {previous_question}

                Include the correct answer at the end.
                """
          ),
        ("human", 
            """Context:
            {context}

            Generate a {question_type} question based on the context."""
        ),
    ])
    
    question_chain = question_prompt | llm | StrOutputParser()
    previous_question = "no previos yet" if not state["questions"] else "\n".join(
        f"Question: {q['question']}\nOption: {q['options']}"
        for q in state["questions"]
    )
    question_str = question_chain.invoke({
        "context": state["context"],
        "question_type": state["question_type"],
        "previous_question": previous_question
    })
    print("question str\n", question_str)
    return {**state, "question_str": question_str, "human_choice": None}