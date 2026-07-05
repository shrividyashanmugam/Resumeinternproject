from docx import Document
import os

resume_folder = "dataset/resumes.csv"

for file in os.listdir(resume_folder):

    if file.endswith(".docx"):

        path = os.path.join(resume_folder, file)

        try:
            doc = Document(path)

            text = ""

            for para in doc.paragraphs:
                text += para.text + "\n"

            print("\n")
            print("="*50)
            print(file)
            print("="*50)
            print(text[:1000])

        except Exception as e:
            print("Error:", file, e)