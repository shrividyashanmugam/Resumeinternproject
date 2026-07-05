import json
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from backend.hiremind.extensions import db
from backend.hiremind.models import Job, User
from backend.hiremind.routes.auth import recruiter_required

jobs_bp = Blueprint("jobs", __name__, url_prefix="/api/jobs")


@jobs_bp.get("")
def list_jobs():
    job_type = request.args.get("type")
    role_q = request.args.get("role", "").lower()
    skill_q = request.args.get("skill", "").lower()
    location_q = request.args.get("location", "").lower()

    query = Job.query.filter_by(is_active=True)
    if job_type and job_type != "all":
        query = query.filter_by(job_type=job_type)

    jobs = query.order_by(Job.created_at.desc()).all()
    results = []
    for job in jobs:
        d = job.to_dict()
        if role_q and role_q not in d["job_title"].lower():
            continue
        if skill_q and not any(skill_q in s.lower() for s in d["required_skills"]):
            continue
        if location_q and location_q not in d["location"].lower():
            continue
        results.append(d)
    return jsonify({"jobs": results})


@jobs_bp.get("/<int:job_id>")
def get_job(job_id):
    job = Job.query.get_or_404(job_id)
    return jsonify({"job": job.to_dict()})


@jobs_bp.post("")
@recruiter_required
def create_job(user):
    data = request.get_json() or {}
    required = ["company_name", "job_title", "experience_level", "location", "required_skills", "description"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    level = data["experience_level"]
    type_map = {"Fresher": "fresher", "Experienced": "experienced", "Intern": "intern"}
    job_type = type_map.get(level, "experienced")

    skills = data["required_skills"]
    if isinstance(skills, list):
        skills = json.dumps(skills)
    elif isinstance(skills, str) and not skills.startswith("["):
        skills = json.dumps([s.strip() for s in skills.split(",") if s.strip()])

    job = Job(
        recruiter_id=user.id,
        company_name=data["company_name"],
        job_title=data["job_title"],
        experience_level=level,
        experience_required=data.get("experience_required", ""),
        location=data["location"],
        salary_range=data.get("salary_range", ""),
        required_skills=skills,
        description=data["description"],
        job_type=job_type,
    )
    db.session.add(job)
    db.session.commit()
    return jsonify({"message": "Job posted successfully", "job": job.to_dict()}), 201


@jobs_bp.get("/mine/list")
@recruiter_required
def my_jobs(user):
    jobs = Job.query.filter_by(recruiter_id=user.id).order_by(Job.created_at.desc()).all()
    return jsonify({"jobs": [j.to_dict() for j in jobs]})
