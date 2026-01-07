from typing import Dict, List, TypedDict, Literal, Optional,Any

class AgentState(TypedDict):
    uploaded_file: Optional[bytes]
    file_preffix: Optional[str]
    file_suffix: Optional[str]
    document_text: Optional[Dict[str, Any]]
    question_type: Literal["multiple choice", "true/false", "open ended"]
    num_questions: int
    context: str
    questions: List[Dict[str, str]]
    question_str: Optional[str]
    current_question_index: int
    formatted_question: Optional[str]
    main_ideas: List[str]
    needs_human_review: bool
    needs_human_choice: bool 
    human_choice: Optional[str]
    human_feedback: Optional[str]
    current_step: Optional[str]