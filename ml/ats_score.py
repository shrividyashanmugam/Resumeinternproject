from docx import Document

# Job required skills
job_skills = [
    "python",
    "flask",
    "sql",
    "html",
    "css"
]

file_path = "dataset/resumes.csv/Abiral_Pandey_Fullstack_Java.docx"

doc = Document(file_path)

text = ""

for para in doc.paragraphs:
    text += para.text.lower() + " "

matched_skills = []

for skill in job_skills:
    if skill in text:
        matched_skills.append(skill)

ats_score = (len(matched_skills) / len(job_skills)) * 100

print("Matched Skills:", matched_skills)
print("ATS Score:", round(ats_score, 2), "%")