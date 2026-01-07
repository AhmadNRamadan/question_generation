from agent_state import AgentState
from typing import Any,Dict
import re

HEADER_PATTERN = re.compile(
    r"^\*{0,2}(question|options|correct_answer|correct answer)\*{0,2}\s*:\s*(.*)$",
    re.I
)

OPTION_PATTERN = re.compile(r"^\d+\.\s*(.+)$")


def parse_question(question_str: str, question_type: str) -> Dict[str, Any]:
    """Deterministic, markdown-tolerant parser. Safe for Streamlit + LLM output."""

    question = {
        "question": "",
        "type": question_type,
        "options": [],
        "correct_answer": ""
    }

    current_section = None

    lines = [line.strip() for line in question_str.splitlines() if line.strip()]

    for line in lines:
        header_match = HEADER_PATTERN.match(line)

        if header_match:
            section = header_match.group(1).lower().replace(" ", "_")
            content = header_match.group(2).strip()

            current_section = section

            if section == "question":
                question["question"] = content
            elif section == "correct_answer":
                question["correct_answer"] = content
            continue

        if current_section == "options":
            opt_match = OPTION_PATTERN.match(line)
            if opt_match:
                question["options"].append(opt_match.group(1).strip())
            continue

        if current_section == "question":
            question["question"] += " " + line
        elif current_section == "correct_answer":
            question["correct_answer"] += " " + line

    question["question"] = question["question"].strip()
    question["correct_answer"] = question["correct_answer"].strip()

    return question

def parse_question_agent(state: AgentState) -> AgentState:
    """
    LangGraph node that parses the formatted question into a structured dict.
    Deterministic (no LLM calls). Safe for Streamlit.
    """
    print("entered to parser_agent\n")

    formatted = state.get("formatted_question")
    q_type = state.get("question_type")

    if not formatted:
        raise ValueError("formatted_question missing from state in parse_question_agent")

    parsed = parse_question(formatted, q_type)

    state['questions'].append(parsed)
    
    if len(state['questions']) >= state['num_questions']:
        return {**state, "needs_human_review": True, }
    
    return {**state, "current_step":"Finish"}