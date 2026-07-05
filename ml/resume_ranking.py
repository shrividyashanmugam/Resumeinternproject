from docx import Document
import os

job_skills = [
    "python",
    "flask",
    "sql",
    "html",
    "css"
]

resume_folder = "dataset/resumes.csv"

results = []

for file in os.listdir(resume_folder):

    if file.endswith(".docx"):

        path = os.path.join(resume_folder, file)

        try:
            doc = Document(path)

            text = ""

            for para in doc.paragraphs:
                text += para.text.lower() + " "

            matched = 0

            for skill in job_skills:
                if skill in text:
                    matched += 1

            score = (matched / len(job_skills)) * 100

            results.append((file, score))

        except:
            pass

results.sort(key=lambda x: x[1], reverse=True)

print("\nTOP CLICK RESUMES\n")

for resume, score in results[:20]:
    print(f"{resume} --> {score:.2f}%")