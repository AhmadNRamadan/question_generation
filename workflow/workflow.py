from langgraph.graph import StateGraph, END
from agent_state import AgentState
from agents.process_document_agent import process_document_agent
from agents.rag_retrieve_agent import rag_retrieve_agent
from agents.supervisor_agent import supervisor_agent
from agents.formatter_agent import formatter_agent
from agents.main_ideas_agent import main_ideas_agent
from agents.question_generator_agent import question_generator_agent
from agents.parse_question_agent import parse_question_agent
from agents.review_agent import review_agent


def create_workflow():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("process_document", process_document_agent)
    workflow.add_node("generate_questions", question_generator_agent)
    workflow.add_node("review_questions", review_agent)
    workflow.add_node("supervisor_agent", supervisor_agent)
    workflow.add_node("formatter_agent", formatter_agent)
    workflow.add_node("parser_agent", parse_question_agent)
    workflow.add_node("ideas_agent", main_ideas_agent)
    workflow.add_node("rag_retrieve_agent", rag_retrieve_agent)

    workflow.add_edge(
        "process_document",
        "ideas_agent")
    workflow.add_edge("ideas_agent", "rag_retrieve_agent")
    workflow.add_conditional_edges("rag_retrieve_agent", lambda state: "generate_questions" if state["human_choice"] is not None else END)
    
    def should_review(state):
        if state.get('needs_human_review', False):
            return "review_questions"
        elif len(state.get('questions', [])) < state.get('num_questions', 1):
            return "generate_questions"
        return "supervisor_agent"
    
    workflow.add_edge(
        "generate_questions",
        "formatter_agent",
    )

    workflow.add_edge("formatter_agent", "parser_agent")
    workflow.add_conditional_edges("parser_agent", should_review)
    workflow.add_conditional_edges(
        "review_questions",
        lambda state: "generate_questions" if len(state.get('questions', [])) < state.get('num_questions', 1) else END
    )
    
    workflow.set_entry_point("supervisor_agent")
    workflow.add_conditional_edges(
        "supervisor_agent",
        lambda state: state["current_step"],
        {
            "review" : "review_questions",
            "load":"process_document",
            "retreive": "rag_retrieve_agent",
            "Finish": END
        }
    )

    return workflow.compile()