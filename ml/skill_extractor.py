from docx import Document

skills_db = [
    "python",
    "java",
    "sql",
    "flask",
    "django",
    "html",
    "css",
    "javascript",
    "react",
    "machine learning",
    "data science",
    "power bi",
    "excel",
    "mysql",
    "mongodb"
]

file_path = "dataset/resumes.csv/Abiral_Pandey_Fullstack_Java.docx"

doc = Document(file_path)

text = ""

for para in doc.paragraphs:
    text += para.text.lower() + " "

found_skills = []

for skill in skills_db:
    if skill in text:
        found_skills.append(skill)

print("Skills Found:")
print(found_skills)