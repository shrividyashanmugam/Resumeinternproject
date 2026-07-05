import json
from datetime import datetime, timedelta

from backend.hiremind.extensions import db
from backend.hiremind.models import BlogPost, Job, User


def seed_database(app):
    with app.app_context():
        if User.query.first():
            return

        recruiter = User(
            email="recruiter@hiremind.ai",
            full_name="Sarah Kumar",
            phone="+91 9876543210",
            location="Bangalore, India",
            role="recruiter",
            company_name="TechCorp Solutions",
            designation="HR Manager",
        )
        recruiter.set_password("password123")

        seeker = User(
            email="seeker@hiremind.ai",
            full_name="John Doe",
            phone="+91 9876543211",
            location="Hyderabad, India",
            role="seeker",
            candidate_type="experienced",
            qualification="B.Tech Computer Science",
            institute="Indian Institute of Technology",
            completion_year=2022,
        )
        seeker.set_password("password123")
        seeker.set_skills_list(["React", "Node.js", "JavaScript", "Python", "MongoDB", "REST APIs", "Git"])

        db.session.add_all([recruiter, seeker])
        db.session.commit()

        jobs_data = [
            {
                "company_name": "Google India",
                "job_title": "Senior Software Engineer",
                "experience_level": "Experienced",
                "experience_required": "5+ Years",
                "location": "Bangalore",
                "salary_range": "₹25 - 40 LPA",
                "required_skills": ["React", "Node.js", "AWS", "Docker", "CI/CD"],
                "description": "We are looking for a Senior Software Engineer with 5+ years of experience in React, Node.js, AWS, Docker, and CI/CD. Strong knowledge of REST APIs, microservices architecture, and agile methodologies required.",
                "job_type": "experienced",
            },
            {
                "company_name": "Microsoft",
                "job_title": "Frontend Developer",
                "experience_level": "Fresher",
                "experience_required": "Fresher",
                "location": "Hyderabad",
                "salary_range": "₹8 - 12 LPA",
                "required_skills": ["HTML", "CSS", "JavaScript", "React"],
                "description": "Join Microsoft as a Frontend Developer. Skills required: HTML, CSS, JavaScript, React. Great opportunity for fresh graduates.",
                "job_type": "fresher",
            },
            {
                "company_name": "Amazon",
                "job_title": "Data Science Intern",
                "experience_level": "Intern",
                "experience_required": "Intern",
                "location": "Mumbai",
                "salary_range": "₹40,000 / month",
                "required_skills": ["Python", "Machine Learning", "SQL", "Pandas"],
                "description": "Data Science Intern position. Python, Machine Learning, SQL skills required. 6-month internship with conversion opportunity.",
                "job_type": "intern",
            },
        ]

        for jd in jobs_data:
            skills = jd.pop("required_skills")
            job = Job(recruiter_id=recruiter.id, required_skills=json.dumps(skills), **jd)
            db.session.add(job)

        posts = [
            ("10 ATS-Friendly Resume Tips That Actually Work", "Resume Tips",
             "Learn how to optimize your resume for Applicant Tracking Systems and increase your interview callbacks."),
            ("How AI is Transforming the Hiring Process", "AI Recruitment",
             "Discover how artificial intelligence is revolutionizing recruitment from resume screening to candidate matching."),
        ]
        for title, category, content in posts:
            db.session.add(BlogPost(
                author_id=recruiter.id, title=title, category=category,
                content=content, excerpt=content,
            ))

        db.session.commit()
        print("Database seeded with demo users and jobs.")
        print("  Recruiter: recruiter@hiremind.ai / password123")
        print("  Seeker:    seeker@hiremind.ai / password123")
