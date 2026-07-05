import json
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from backend.hiremind.extensions import db
from backend.hiremind.models import ATSAnalysis, Job, Resume, User
from backend.hiremind.services.ats_engine import ATSEngine
from backend.hiremind.services.resume_parser import ResumeParser
from backend.hiremind.services.skill_analyzer import SkillAnalyzer

ats_bp = Blueprint("ats", __name__, url_prefix="/api/ats")
skills_bp = Blueprint("skills", __name__, url_prefix="/api/skills")


@ats_bp.post("/analyze")
@jwt_required()
def analyze_ats():
    user = User.query.get(int(get_jwt_identity()))
    job_description = ""
    required_skills = []
    job_id = None
    resume_text = ""
    resume_skills = []

    if request.content_type and "multipart/form-data" in request.content_type:
        job_description = request.form.get("job_description", "")
        job_id = request.form.get("job_id", type=int)
        required_raw = request.form.get("required_skills", "")
        if required_raw:
            try:
                required_skills = json.loads(required_raw)
            except json.JSONDecodeError:
                required_skills = [s.strip() for s in required_raw.split(",") if s.strip()]

        if "resume" in request.files and request.files["resume"].filename:
            file = request.files["resume"]
            ext = file.filename.rsplit(".", 1)[-1].lower()
            save_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "temp"
            save_dir.mkdir(parents=True, exist_ok=True)
            temp_path = save_dir / f"temp_{uuid.uuid4().hex}.{ext}"
            file.save(temp_path)
            parsed = ResumeParser().parse_file(temp_path)
            resume_text = parsed["text"]
            resume_skills = parsed["skills"]
            temp_path.unlink(missing_ok=True)
        else:
            resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.last_updated.desc()).first()
            if resume:
                resume_text = resume.parsed_text or ""
                resume_skills = resume.get_extracted_skills()
    else:
        data = request.get_json() or {}
        job_description = data.get("job_description", "")
        job_id = data.get("job_id")
        required_skills = data.get("required_skills", [])
        resume_text = data.get("resume_text", "")
        resume_skills = data.get("resume_skills", [])

    if job_id:
        job = Job.query.get(job_id)
        if job:
            job_description = job.description
            required_skills = job.get_required_skills_list()

    if not job_description:
        return jsonify({"error": "Job description is required"}), 400

    if not resume_text:
        resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.last_updated.desc()).first()
        if resume:
            resume_text = resume.parsed_text or ""
            resume_skills = resume.get_extracted_skills()
        else:
            return jsonify({"error": "Upload a resume first"}), 400

    engine = ATSEngine()
    result = engine.analyze(resume_text, job_description, required_skills, resume_skills)

    analysis = ATSAnalysis(
        user_id=user.id,
        job_id=job_id,
        job_description=job_description,
        ats_score=result["ats_score"],
        keyword_score=result["keyword_score"],
        format_score=result["format_score"],
        experience_score=result["experience_score"],
        skills_score=result["skills_score"],
        matched_keywords=json.dumps(result["matched_keywords"]),
        missing_keywords=json.dumps(result["missing_keywords"]),
        strengths=json.dumps(result["strengths"]),
        weaknesses=json.dumps(result["weaknesses"]),
        recommendations=json.dumps(result["recommendations"]),
    )
    db.session.add(analysis)
    db.session.commit()

    return jsonify({"analysis": {**result, "id": analysis.id}})


@ats_bp.get("/latest")
@jwt_required()
def latest_ats():
    user = User.query.get(int(get_jwt_identity()))
    analysis = ATSAnalysis.query.filter_by(user_id=user.id).order_by(ATSAnalysis.created_at.desc()).first()
    if not analysis:
        return jsonify({"analysis": None})
    return jsonify({"analysis": analysis.to_dict()})


@skills_bp.post("/gap")
@jwt_required()
def skill_gap():
    data = request.get_json() or {}
    resume_skills = data.get("resume_skills", [])
    job_skills = data.get("job_skills", [])

    if isinstance(resume_skills, str):
        resume_skills = [s.strip() for s in resume_skills.split(",") if s.strip()]
    if isinstance(job_skills, str):
        job_skills = [s.strip() for s in job_skills.split(",") if s.strip()]

    user = User.query.get(int(get_jwt_identity()))
    if not resume_skills:
        resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.last_updated.desc()).first()
        if resume:
            resume_skills = resume.get_extracted_skills()
        else:
            resume_skills = user.get_skills_list()

    analyzer = SkillAnalyzer()
    result = analyzer.analyze_gap(resume_skills, job_skills)
    return jsonify(result)
