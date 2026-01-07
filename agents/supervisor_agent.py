from agent_state import AgentState
from llm import get_deepseek

llm = get_deepseek()
def supervisor_agent(state: AgentState) -> AgentState:
    print("entered to supervisor_agent\n")
    if state.get("current_step", "") == "Finish":
        return state
    if state.get("human_choice") is not None:
        return {**state, "current_step":"retreive"}
    if state["needs_human_review"]:
        return {**state, "current_step": "review"}
    return {**state, "current_step": "load"}