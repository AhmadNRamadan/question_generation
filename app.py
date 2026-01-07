from typing import Dict
import streamlit as st
import os
from IPython.display import Image, display
from workflow.workflow import create_workflow

def display_question(question: Dict, index: int, total: int) -> None:
    """Display a question in the Streamlit UI."""
    st.subheader(f"Question {index + 1} of {total}")
    st.markdown(f"**{question['question']}**")
    
    if question['type'] in ["multiple choice", "true/false"]:
        options = question.get('options', [])
        if not options and question['type'] == "true/false":
            options = ["True", "False"]
        
        if options:
            selected = st.radio("Select an answer:", options, key=f"q{index}")
            if selected in question['correct_answer']:
                st.success("Correct!")
            else:
                st.error(f"Incorrect. The correct answer is: {question['correct_answer']}")
    else:
        user_answer = st.text_area("Your answer:", key=f"q{index}")
        if user_answer:
            st.info("Note: This is an open-ended question. Please check with your instructor for the correct answer.")

def main():
    st.set_page_config(page_title="Exam Question Generator", layout="wide")
    st.title("📝 Exam Question Generator")
    
    if 'workflow' not in st.session_state:
        st.session_state.workflow = None
        st.session_state.state = None
        st.session_state.questions = []
        st.session_state.is_revising = False
        st.session_state.is_generating = False
        st.session_state.fetching_ideas = False
        st.session_state.current_question = 0
    
    with st.sidebar:
        st.header("Settings")
        
        uploaded_file = st.file_uploader("Upload Lecture Notes", 
                                      type=["pdf", "docx", "txt"])
        
        question_type = st.selectbox(
            "Question Type",
            ["multiple choice", "true/false", "open ended"]
        )
        
        num_questions = st.number_input(
            "Number of Questions", 
            min_value=1, 
            max_value=20, 
            value=5
        )
        
        if st.button("Generate Questions", disabled=st.session_state.fetching_ideas) and uploaded_file is not None:
            st.session_state.fetching_ideas = True
            with st.status("Analyzing the context...", expanded=True):
                st.session_state.state = {
                    "uploaded_file": uploaded_file.getvalue(),
                    "file_preffix": os.path.splitext(uploaded_file.name)[0],
                    "file_suffix": os.path.splitext(uploaded_file.name)[1],
                    "question_type": question_type,
                    "num_questions": num_questions,
                    "document_text": "",
                    "context": "",
                    "questions": [],
                    "current_question_index": 0,
                    "needs_human_review": False,
                    "human_feedback": None,
                    "human_choice": None,
                    "current_step": None,
                }
                if st.session_state.workflow is None:
                    st.session_state.workflow = create_workflow()
            st.session_state.fetching_ideas = False
            st.rerun()
    
    if st.session_state.state is None:
        st.info("Please upload a document and configure the settings to get started.")
        return
    
    if st.session_state.state.get('needs_human_review', False):
        current_index = st.session_state.state['current_question_index']
        current_question = st.session_state.state['questions'][current_index]
        
        st.subheader("Review Question")
        st.markdown(f"**{current_question['question']}**")
        st.markdown(f"**Answer:** {current_question['correct_answer']}")
        
        if current_question['type'] in ["multiple choice", "true/false"]:
            options = current_question.get('options', [])
            if options:
                st.write("Options:")
                for i, option in enumerate(options, 1):
                    st.write(f"{i}. {option}")

        st.subheader("Your Feedback")
        feedback = st.text_area("Enter your feedback or type 'approve' to keep as is:")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Approve"):
                st.session_state.state['human_feedback'] = "approve"
                st.session_state.state['current_step'] = "review"
                new_state = st.session_state.workflow.invoke(st.session_state.state)
                st.session_state.state = new_state
                st.rerun()
        
        with col2:
            if st.button("Revise", disabled=st.session_state.is_revising):
                if feedback and feedback.strip().lower() != "approve":
                    st.session_state.is_revising = True

                    with st.status("Revising workflow...", expanded=True):
                        st.session_state.state["human_feedback"] = feedback
                        st.session_state.state["current_step"] = "review"
                        st.session_state.state = st.session_state.workflow.invoke(
                            st.session_state.state
                        )

                    st.session_state.is_revising = False
                    st.rerun()
                else:
                    st.warning("Please provide specific feedback for revision.")
    elif st.session_state.state.get("needs_human_choice", False):
        st.subheader("📌 Select the Lecture Main Idea")

        ideas = st.session_state.state.get("main_ideas", [])

        if not ideas:
            st.warning("No main ideas available.")
            st.stop()

        selected = st.radio(
            "Choose which main idea the question should be about:",
            options=ideas,
            key="main_idea_choice"
        )

        col1, col2 = st.columns([1, 3])

        with col1:
            submit = st.button("✅ Submit Selection",)

        if submit and selected:
            st.session_state.is_generating = True

            with st.status("Processing your selection...", expanded=True):
                st.session_state.state = {
                    **st.session_state.state,
                    "human_choice": selected,
                    "needs_human_choice": False,
                }
                st.session_state.state = st.session_state.workflow.invoke(
                    st.session_state.state
                )
            st.session_state.is_generating = False
            st.rerun()
    else:
        questions = st.session_state.state.get('questions', [])
        if questions:
            st.progress(len(questions) / st.session_state.state['num_questions'])
            st.write(f"Generated {len(questions)} of {st.session_state.state['num_questions']} questions")
            
            current_idx = st.session_state.state.get('current_question_index', 0)
            if current_idx < len(questions):
                display_question(questions[current_idx], current_idx, len(questions))
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if current_idx > 0:
                    if st.button("Previous"):
                        st.session_state.state['current_question_index'] -= 1
                        st.rerun()
            
            with col2:
                if current_idx < len(questions) - 1:
                    if st.button("Next"):
                        st.session_state.state['current_question_index'] += 1
                        st.rerun()
            
            if len(questions) < st.session_state.state['num_questions']:
                st.session_state.state = st.session_state.workflow.invoke(st.session_state.state)
                st.rerun()
        else:
            st.session_state.state = st.session_state.workflow.invoke(st.session_state.state)
            st.rerun()

if __name__ == "__main__":
    main()
