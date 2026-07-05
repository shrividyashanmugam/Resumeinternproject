"""HireMind AI - Flask application entry point."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.hiremind import create_app
from backend.hiremind.config_loader import load_config

app = create_app()

if __name__ == "__main__":
    cfg = load_config()
    app.run(
        host=cfg["app"]["host"],
        port=cfg["app"]["port"],
        debug=cfg["app"]["debug"],
    )
