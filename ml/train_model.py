import os

resume_folder = "dataset/resumes.csv"

resumes = []

for file in os.listdir(resume_folder):
    resumes.append(file)

print("Total resumes found:", len(resumes))

# Save all resume names

with open("ml/resume_names.txt", "w") as f:
    for resume in resumes:
        f.write(resume + "\n")

print("Resume list saved successfully!")