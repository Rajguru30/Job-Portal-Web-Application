import io
from pdfminer.high_level import extract_text
from docx import Document

def parse_pdf(file_path):
    # Using pdfminer.six
    text = extract_text(file_path)
    return text

def parse_docx(file_path):
    doc = Document(file_path)
    text = "\n".join([p.text for p in doc.paragraphs])
    return text

def extract_skills(text):
    # naive skills extraction: look for known keywords (you can replace with spaCy or more advanced)
    skills_list = ["python","java","flask","django","react","sql","mysql","mongodb","docker","aws","git","c++","javascript","html","css","ml","ai"]
    found = set()
    lower = text.lower()
    for s in skills_list:
        if s in lower:
            found.add(s)
    return ",".join(sorted(found))
