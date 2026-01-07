from agent_state import AgentState
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agents.parse_question_agent import parse_question
from agents.supervisor_agent import llm

def review_agent(state: AgentState) -> AgentState:
    """Agent responsible for reviewing the generated questions."""
    
    print("enetered to review_agent\n")
    if state["human_feedback"] is None:
        return {**state, "needs_human_review":True}
    
    if state.get('human_feedback') and state['human_feedback'].strip().lower() != 'approve':
        current_idx = state['current_question_index']
        current_question = state['questions'][current_idx]
        question_type = state.get("question_type", "").lower()
        is_open_ended = (question_type == "open ended")

        original_question = f"question: {current_question.get('question', '')}\n"

        if not is_open_ended:
            question_options = current_question.get('options', [])
            options_str = (
                "\n".join(f"{i}. {opt}" for i, opt in enumerate(question_options, start=1))
                if question_options else "no options"
            )
            original_question += f"options:\n{options_str}\n"

        original_question += f"correct_answer: {current_question.get('correct_answer', '')}"

        if is_open_ended:
            format_instructions = """
            Please provide an improved version of this question **exactly in the same format**:

            question: <text>
            correct_answer: <ideal answer or empty if not applicable>

            Do NOT add options.
            Do NOT invent choices.
            Do NOT add extra text.
            """
        else:
            format_instructions = """
            Please provide an improved version of this question **exactly in the same format**:

            question: <text>
            options:
            1. <option 1>
            2. <option 2>
            ...
            correct_answer: <correct option>

            Do not add any extra text or headings.
            """

        improvement_prompt = ChatPromptTemplate.from_messages([
                (
                    "system",
                    "You are an expert question writer. Revise the question based on human feedback."
                ),
                (
                    "human",
                    f"Original Question:\n{original_question}\n\n"
                    f"Original Question Type:\n{state.get('question_type')}\n\n"
                    f"Human Feedback: {state['human_feedback']}\n\n"
                    f"{format_instructions}"
                )
        ])
        improvement_chain = improvement_prompt | llm | StrOutputParser()
        improved_question = improvement_chain.invoke({})

        print(f"Improved question:\n{improved_question}\n")

        state['questions'][current_idx] = parse_question(improved_question, state["question_type"])

        state['human_feedback'] = None

        return {**state, "needs_human_review": True, }
    
    if state['current_question_index'] >= len(state['questions']) - 1:
        return {**state, "needs_human_review": False, "current_question_index": len(state["questions"]) - 1, "current_step":"Finish"}
    
    return {
        **state,
        "current_question_index": state['current_question_index'] + 1,
        "needs_human_review": True,
    }