import os
import PyPDF2
import docx2txt
from typing import Optional, Dict, Any


def extract_text_from_file(file_path: str) -> Optional[Dict[str, Any]]:
    """Extract text from a file (PDF, DOCX, TXT)."""
    try:
        document = {
            "content": "",
            "source": file_path,
            "length": 0,
            "file_type": os.path.splitext(file_path)[1]
        }

        if file_path.lower().endswith('.pdf'):
            document["content"] = extract_text_from_pdf(file_path)

        elif file_path.lower().endswith(('.docx', '.doc')):
            document["content"] = extract_text_from_docx(file_path)

        elif file_path.lower().endswith('.txt'):
            document["content"] = extract_text_from_txt(file_path)

        else:
            return None

        document["length"] = len(document["content"])

        return document
    
    except Exception as e:
        print(f"Error processing file: {e}")
        return None

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file."""
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file."""
    return docx2txt.process(file_path)

def extract_text_from_txt(file_path: str) -> str:
    """Extract text from a TXT file."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        return file.read()