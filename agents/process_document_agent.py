import tempfile
import os
from agent_state import AgentState
from rag.assignment import store
from document_processer import extract_text_from_file

def process_document_agent(state: AgentState) -> AgentState:
    """Process the uploaded document and extract text."""
    print("entered to process_document_agent")
    if state.get('uploaded_file') is None:
        raise ValueError("No file was uploaded")
    with tempfile.NamedTemporaryFile(delete=False,prefix= state["file_preffix"],suffix=state["file_suffix"]) as tmp_file:
        tmp_file.write(state['uploaded_file'])
        tmp_file_path = tmp_file.name
    
    document_text = extract_text_from_file(tmp_file_path)
    os.unlink(tmp_file_path)
    store(document_text)
    if not document_text:
        raise ValueError("Could not extract text from the uploaded file")
    
    return {
        **state,    
        "document_text": document_text,
        "needs_human_review": False,
    }