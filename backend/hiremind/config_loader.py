import os
from pathlib import Path

import yaml


ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT_DIR / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_yaml(relative_path):
    path = ROOT_DIR / relative_path
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_database_uri(cfg):
    db_cfg = cfg["database"]
    if db_cfg.get("type") == "mysql":
        mysql = db_cfg["mysql"]
        password = mysql.get("password", "")
        user = mysql["user"]
        host = mysql["host"]
        port = mysql["port"]
        database = mysql["database"]
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4"
    sqlite_path = ROOT_DIR / db_cfg["sqlite"]["path"]
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{sqlite_path.as_posix()}"


def ensure_upload_dirs(cfg):
    upload_root = ROOT_DIR / cfg["uploads"]["folder"]
    for sub in ("resumes", "profiles", "temp"):
        (upload_root / sub).mkdir(parents=True, exist_ok=True)
    return upload_root
