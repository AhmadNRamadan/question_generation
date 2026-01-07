from agent_state import AgentState
from rag.assignment import embed_texts,retrieve_relevant_chunks,get_db_collection

def rag_retrieve_agent(state: AgentState) -> AgentState:
    """Agent responsible for retrieving context from VDB"""
    print("entered to rag_retrieve_agent")
    choice = state["human_choice"] if state.get("human_choice") is not None else None
    print("choice is", choice)
    if choice is not None:
        query = embed_texts(choice)
        collection = get_db_collection()
        result = retrieve_relevant_chunks(query_embedding=query,collection=collection,top_k=5)
        return {**state, "context": result["documents"][0]}
    return {**state, "needs_human_choice": True}