from datetime import timedelta
from pathlib import Path

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from backend.hiremind.config_loader import ROOT_DIR, ensure_upload_dirs, get_database_uri, load_config
from backend.hiremind.extensions import db, jwt
from backend.hiremind.routes.ai import ats_bp, skills_bp
from backend.hiremind.routes.applications import applications_bp, resumes_bp
from backend.hiremind.routes.auth import auth_bp
from backend.hiremind.routes.blog import blog_bp
from backend.hiremind.routes.jobs import jobs_bp
from backend.hiremind.routes.profile import profile_bp
from backend.hiremind.seed import seed_database


def create_app():
    cfg = load_config()
    app = Flask(
        __name__,
        static_folder=str(ROOT_DIR),
        static_url_path="",
    )

    app.config["SECRET_KEY"] = cfg["app"]["secret_key"]
    app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri(cfg)
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = cfg["jwt"]["secret_key"]
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=cfg["jwt"]["access_token_expires_hours"])
    app.config["MAX_CONTENT_LENGTH"] = cfg["uploads"]["max_size_mb"] * 1024 * 1024
    app.config["UPLOAD_FOLDER"] = str(ensure_upload_dirs(cfg))
    app.config["ALLOWED_RESUME"] = cfg["uploads"]["allowed_resume"]
    app.config["ALLOWED_IMAGES"] = cfg["uploads"]["allowed_images"]

    CORS(app, origins=cfg["cors"]["origins"], supports_credentials=True)

    db.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(resumes_bp)
    app.register_blueprint(ats_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(blog_bp)

    upload_root = Path(app.config["UPLOAD_FOLDER"])

    @app.route("/api/uploads/<path:subpath>")
    def serve_uploads(subpath):
        return send_from_directory(upload_root, subpath)

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok", "app": cfg["app"]["name"]})

    @app.route("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.route("/<path:path>")
    def static_files(path):
        full = Path(app.static_folder) / path
        if full.is_file():
            return send_from_directory(app.static_folder, path)
        if path.startswith("pages/") or path.endswith(".html"):
            candidate = Path(app.static_folder) / path
            if candidate.is_file():
                return send_from_directory(app.static_folder, path)
        return send_from_directory(app.static_folder, "index.html")

    with app.app_context():
        db.create_all()
        if cfg.get("seed", {}).get("enabled", True):
            seed_database(app)

    return app
