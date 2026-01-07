from agent_state import AgentState
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import re
from typing import List
from agents.supervisor_agent import llm

def parse_ideas(text: str) -> List[str]:
    """
    Parse exactly 3 main ideas from LLM output.
    Designed to be resilient to minor formatting errors.
    """

    if not text:
        return []

    text = text.strip()

    text = re.sub(
        r"(?i)^.*main ideas\s*:?",
        "",
        text
    ).strip()

    lines = text.splitlines()

    ideas = []

    for line in lines:
        match = re.match(r"^\s*(?:\d+[\.\)]|-)\s*(.+)$", line)
        if match:
            idea = match.group(1).strip()
            if idea:
                ideas.append(idea)

    if len(ideas) < 3:
        sentences = re.split(r"[.;]\s+", text)
        ideas = [s.strip() for s in sentences if s.strip()][:3]

    ideas = ideas[:3]

    return ideas

def main_ideas_agent(state: AgentState) -> AgentState:
    """Extract 3 RAG-optimized main ideas from a lecture."""
    print("entered to main_ideas_agent\n")
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
                You are an expert lecture analyzer.

                TASK:
                - Extract exactly THREE main ideas from the lecture.
                - Each idea must be:
                • concise (max 12 words)
                • self-contained
                • suitable as a vector database retrieval query

                OUTPUT FORMAT (MANDATORY):
                1. <main idea one>
                2. <main idea two>
                3. <main idea three>

                Do NOT add explanations, headings, or extra text.
            """
        ),
        (
            "human",
            "Lecture content:\n{lecture}"
        )
    ])
    chain = prompt | llm | StrOutputParser()
    raw_output = chain.invoke({
        "lecture": state["document_text"]
    })
    print("raw output", raw_output)
    ideas = parse_ideas(raw_output)
    for i,idea in enumerate(ideas):
        print(f"idea {i + 1} : {idea} \n")
    return {
        **state,
        "main_ideas": ideas,
    }