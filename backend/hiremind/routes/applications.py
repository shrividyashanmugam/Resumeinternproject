import json
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from backend.hiremind.extensions import db
from backend.hiremind.models import Application, Job, Resume, User
from backend.hiremind.routes.auth import recruiter_required, seeker_required
from backend.hiremind.services.ats_engine import ATSEngine
from backend.hiremind.services.resume_parser import ResumeParser

applications_bp = Blueprint("applications", __name__, url_prefix="/api/applications")
resumes_bp = Blueprint("resumes", __name__, url_prefix="/api/resumes")


def _save_resume_file(user_id, file):
    ext = file.filename.rsplit(".", 1)[-1].lower()
    allowed = current_app.config["ALLOWED_RESUME"]
    if ext not in allowed:
        raise ValueError(f"Allowed types: {', '.join(allowed)}")
    filename = f"{user_id}_{uuid.uuid4().hex[:8]}.{ext}"
    save_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "resumes"
    save_dir.mkdir(parents=True, exist_ok=True)
    path = save_dir / filename
    file.save(path)
    return filename, path


@resumes_bp.post("/upload")
@jwt_required()
def upload_resume():
    user = User.query.get(int(get_jwt_identity()))
    if "resume" not in request.files:
        return jsonify({"error": "No resume file"}), 400
    file = request.files["resume"]
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    try:
        filename, path = _save_resume_file(user.id, file)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    parser = ResumeParser()
    parsed = parser.parse_file(path)

    resume = Resume(
        user_id=user.id,
        file_name=file.filename,
        file_path=str(path),
        parsed_text=parsed["text"],
        extracted_skills=json.dumps(parsed["skills"]),
        is_ats_ready=len(parsed["text"]) > 100,
    )
    db.session.add(resume)
    db.session.commit()
    return jsonify({"message": "Resume uploaded", "resume": resume.to_dict()}), 201


@applications_bp.post("")
@jwt_required()
def apply_job():
    user = User.query.get(int(get_jwt_identity()))
    data = request.get_json() or {}
    job_id = data.get("job_id")
    if not job_id:
        return jsonify({"error": "job_id is required"}), 400

    job = Job.query.get_or_404(job_id)
    existing = Application.query.filter_by(job_id=job_id, seeker_id=user.id).first()
    if existing:
        return jsonify({"error": "Already applied to this job", "application": existing.to_dict()}), 409

    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.last_updated.desc()).first()
    resume_text = resume.parsed_text if resume else ""
    resume_skills = resume.get_extracted_skills() if resume else user.get_skills_list()

    engine = ATSEngine()
    analysis = engine.analyze(
        resume_text,
        job.description,
        job.get_required_skills_list(),
        resume_skills,
    )

    application = Application(
        job_id=job_id,
        seeker_id=user.id,
        resume_id=resume.id if resume else None,
        full_name=data.get("full_name", user.full_name),
        email=data.get("email", user.email),
        phone=data.get("phone", user.phone),
        location=data.get("location", user.location),
        ats_score=analysis["ats_score"],
        skill_fit_score=analysis["skill_fit_score"],
        matched_skills=json.dumps(analysis["matched_skills"]),
        missing_skills=json.dumps(analysis["missing_skills"]),
        status="under_review" if analysis["ats_score"] >= 70 else "pending",
    )
    db.session.add(application)
    db.session.commit()
    return jsonify({"message": "Application submitted", "application": application.to_dict()}), 201


@applications_bp.get("/mine")
@jwt_required()
def my_applications():
    user = User.query.get(int(get_jwt_identity()))
    apps = Application.query.filter_by(seeker_id=user.id).order_by(Application.applied_at.desc()).all()
    return jsonify({"applications": [a.to_dict() for a in apps]})


@applications_bp.get("/recruiter/review")
@recruiter_required
def recruiter_review(user):
    job_id = request.args.get("job_id", type=int)
    sort = request.args.get("sort", "ats-desc")

    query = Application.query.join(Job).filter(Job.recruiter_id == user.id)
    if job_id:
        query = query.filter(Application.job_id == job_id)

    apps = query.all()
    if sort == "ats-desc":
        apps.sort(key=lambda a: a.ats_score or 0, reverse=True)
    elif sort == "skill-desc":
        apps.sort(key=lambda a: a.skill_fit_score or 0, reverse=True)

    candidates = []
    for i, app in enumerate(apps):
        d = app.to_dict()
        d["rank"] = i + 1
        seeker = User.query.get(app.seeker_id)
        d["candidate_initials"] = "".join(w[0].upper() for w in (app.full_name or "U").split()[:2])
        candidates.append(d)

    return jsonify({"candidates": candidates})


@applications_bp.patch("/<int:app_id>/status")
@recruiter_required
def update_status(user, app_id):
    app = Application.query.get_or_404(app_id)
    if app.job.recruiter_id != user.id:
        return jsonify({"error": "Not authorized"}), 403
    status = (request.get_json() or {}).get("status")
    if status not in ("pending", "under_review", "shortlisted", "rejected"):
        return jsonify({"error": "Invalid status"}), 400
    app.status = status
    db.session.commit()
    return jsonify({"message": "Status updated", "application": app.to_dict()})
