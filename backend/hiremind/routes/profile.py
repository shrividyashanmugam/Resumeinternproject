import os
import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from flask_jwt_extended import get_jwt_identity, jwt_required
from werkzeug.utils import secure_filename

from backend.hiremind.config_loader import ROOT_DIR
from backend.hiremind.extensions import db
from backend.hiremind.models import Application, ATSAnalysis, Job, Resume, User

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")


def _current_user():
    return User.query.get(int(get_jwt_identity()))


@profile_bp.get("")
@jwt_required()
def get_profile():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found"}), 404

    latest_ats = ATSAnalysis.query.filter_by(user_id=user.id).order_by(ATSAnalysis.created_at.desc()).first()
    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.last_updated.desc()).first()
    app_count = Application.query.filter_by(seeker_id=user.id).count()

    stats = {
        "latest_ats_score": latest_ats.ats_score if latest_ats else 0,
        "total_applications": app_count,
        "recommended_jobs": 0,
    }
    if user.role == "recruiter":
        stats = {
            "active_jobs": Job.query.filter_by(recruiter_id=user.id, is_active=True).count(),
            "resumes_received": db.session.query(Application).join(Job).filter(
                Job.recruiter_id == user.id
            ).count(),
            "top_matches": db.session.query(Application).join(Job).filter(
                Job.recruiter_id == user.id, Application.ats_score >= 80
            ).count(),
        }

    return jsonify({
        "user": user.to_dict(),
        "stats": stats,
        "resume": resume.to_dict() if resume else None,
    })


@profile_bp.put("")
@jwt_required()
def update_profile():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json() or {}
    for field in (
        "full_name", "phone", "location", "candidate_type", "company_name",
        "designation", "qualification", "institute", "linkedin_url",
        "github_url", "portfolio_url",
    ):
        if field in data:
            setattr(user, field, data[field])
    if "experience_years" in data:
        user.experience_years = data["experience_years"]
    if "completion_year" in data:
        user.completion_year = data["completion_year"]
    if "skills" in data:
        user.set_skills_list(data["skills"] if isinstance(data["skills"], list) else [])

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()})


@profile_bp.post("/photo")
@jwt_required()
def upload_photo():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found"}), 404
    if "photo" not in request.files:
        return jsonify({"error": "No photo file provided"}), 400

    file = request.files["photo"]
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    allowed = current_app.config["ALLOWED_IMAGES"]
    if ext not in allowed:
        return jsonify({"error": f"Allowed image types: {', '.join(allowed)}"}), 400

    filename = f"{user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    save_dir = Path(current_app.config["UPLOAD_FOLDER"]) / "profiles"
    save_dir.mkdir(parents=True, exist_ok=True)
    file.save(save_dir / filename)

    user.profile_photo = f"/api/uploads/profiles/{filename}"
    db.session.commit()
    return jsonify({"message": "Photo uploaded", "profile_photo": user.profile_photo})
