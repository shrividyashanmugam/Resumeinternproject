import json
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from backend.hiremind.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(50))
    location = db.Column(db.String(255))
    role = db.Column(db.String(20), nullable=False, default="seeker")
    candidate_type = db.Column(db.String(20))
    company_name = db.Column(db.String(255))
    designation = db.Column(db.String(255))
    experience_years = db.Column(db.Integer)
    qualification = db.Column(db.String(255))
    institute = db.Column(db.String(255))
    completion_year = db.Column(db.Integer)
    linkedin_url = db.Column(db.String(500))
    github_url = db.Column(db.String(500))
    portfolio_url = db.Column(db.String(500))
    profile_photo = db.Column(db.String(500))
    skills = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    jobs = db.relationship("Job", backref="recruiter", lazy=True)
    resumes = db.relationship("Resume", backref="user", lazy=True)
    applications = db.relationship("Application", backref="seeker", lazy=True)
    blog_posts = db.relationship("BlogPost", backref="author", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_skills_list(self):
        if not self.skills:
            return []
        try:
            return json.loads(self.skills)
        except json.JSONDecodeError:
            return [s.strip() for s in self.skills.split(",") if s.strip()]

    def set_skills_list(self, skills):
        self.skills = json.dumps(skills)

    def to_dict(self, include_private=False):
        data = {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "location": self.location,
            "role": self.role,
            "candidate_type": self.candidate_type,
            "company_name": self.company_name,
            "designation": self.designation,
            "experience_years": self.experience_years,
            "qualification": self.qualification,
            "institute": self.institute,
            "completion_year": self.completion_year,
            "linkedin_url": self.linkedin_url,
            "github_url": self.github_url,
            "portfolio_url": self.portfolio_url,
            "profile_photo": self.profile_photo,
            "skills": self.get_skills_list(),
        }
        return data


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    recruiter_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    company_name = db.Column(db.String(255), nullable=False)
    job_title = db.Column(db.String(255), nullable=False)
    experience_level = db.Column(db.String(50), nullable=False)
    experience_required = db.Column(db.String(100))
    location = db.Column(db.String(255), nullable=False)
    salary_range = db.Column(db.String(100))
    required_skills = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    job_type = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    applications = db.relationship("Application", backref="job", lazy=True)

    def get_required_skills_list(self):
        try:
            return json.loads(self.required_skills)
        except json.JSONDecodeError:
            return [s.strip() for s in self.required_skills.split(",") if s.strip()]

    def to_dict(self):
        return {
            "id": self.id,
            "recruiter_id": self.recruiter_id,
            "company_name": self.company_name,
            "job_title": self.job_title,
            "job_role": self.job_title,
            "experience_level": self.experience_level,
            "experience_required": self.experience_required,
            "location": self.location,
            "salary_range": self.salary_range,
            "required_skills": self.get_required_skills_list(),
            "description": self.description,
            "job_type": self.job_type,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "application_count": len(self.applications),
        }


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    parsed_text = db.Column(db.Text)
    extracted_skills = db.Column(db.Text)
    is_ats_ready = db.Column(db.Boolean, default=False)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def get_extracted_skills(self):
        if not self.extracted_skills:
            return []
        try:
            return json.loads(self.extracted_skills)
        except json.JSONDecodeError:
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "file_name": self.file_name,
            "is_ats_ready": self.is_ats_ready,
            "extracted_skills": self.get_extracted_skills(),
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    seeker_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"))
    full_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(50))
    location = db.Column(db.String(255))
    ats_score = db.Column(db.Float, default=0)
    skill_fit_score = db.Column(db.Float, default=0)
    matched_skills = db.Column(db.Text)
    missing_skills = db.Column(db.Text)
    status = db.Column(db.String(30), default="pending")
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)

    resume = db.relationship("Resume", backref="applications")

    def _parse_json_list(self, field):
        if not field:
            return []
        try:
            return json.loads(field)
        except json.JSONDecodeError:
            return []

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "job_title": self.job.job_title if self.job else None,
            "company_name": self.job.company_name if self.job else None,
            "seeker_id": self.seeker_id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "location": self.location,
            "ats_score": round(self.ats_score or 0, 1),
            "skill_fit_score": round(self.skill_fit_score or 0, 1),
            "matched_skills": self._parse_json_list(self.matched_skills),
            "missing_skills": self._parse_json_list(self.missing_skills),
            "status": self.status,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
        }


class ATSAnalysis(db.Model):
    __tablename__ = "ats_analyses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"))
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"))
    job_description = db.Column(db.Text)
    ats_score = db.Column(db.Float, nullable=False)
    keyword_score = db.Column(db.Float)
    format_score = db.Column(db.Float)
    experience_score = db.Column(db.Float)
    skills_score = db.Column(db.Float)
    matched_keywords = db.Column(db.Text)
    missing_keywords = db.Column(db.Text)
    strengths = db.Column(db.Text)
    weaknesses = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        def parse(field):
            if not field:
                return []
            try:
                return json.loads(field)
            except json.JSONDecodeError:
                return []

        return {
            "id": self.id,
            "ats_score": round(self.ats_score, 1),
            "keyword_score": round(self.keyword_score or 0, 1),
            "format_score": round(self.format_score or 0, 1),
            "experience_score": round(self.experience_score or 0, 1),
            "skills_score": round(self.skills_score or 0, 1),
            "matched_keywords": parse(self.matched_keywords),
            "missing_keywords": parse(self.missing_keywords),
            "strengths": parse(self.strengths),
            "weaknesses": parse(self.weaknesses),
            "recommendations": parse(self.recommendations),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class BlogPost(db.Model):
    __tablename__ = "blog_posts"

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.Text)
    likes_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, current_user_id=None):
        author = self.author
        initials = "".join(w[0].upper() for w in (author.full_name or "U").split()[:2])
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "content": self.content,
            "excerpt": self.excerpt or (self.content[:200] + "..." if len(self.content) > 200 else self.content),
            "likes_count": self.likes_count,
            "author_name": author.full_name if author else "Anonymous",
            "author_initials": initials,
            "author_photo": author.profile_photo if author else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class BlogLike(db.Model):
    __tablename__ = "blog_likes"

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("blog_posts.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    __table_args__ = (db.UniqueConstraint("post_id", "user_id", name="unique_like"),)
