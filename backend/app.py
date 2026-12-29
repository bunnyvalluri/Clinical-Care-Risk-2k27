import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR).startswith("\\\\?\\"):
    ROOT_DIR = Path.cwd()
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from jinja2 import ChoiceLoader, FileSystemLoader
import app as legacy_app
from api.health import health_bp
from config.settings import Config, DATA_DIR, DB_PATH, MODEL_DIR, OUT_DIR


def create_app():
    flask_app = legacy_app.app
    flask_app.config.from_object(Config)
    flask_app.static_folder = str(ROOT_DIR / "frontend" / "static")
    loader = ChoiceLoader([
        FileSystemLoader(str(ROOT_DIR / "frontend" / "templates")),
        FileSystemLoader(str(ROOT_DIR / "admin-panel" / "templates")),
    ])
    flask_app.jinja_loader = loader
    flask_app.jinja_env.loader = loader

    legacy_app.DATA_DIR = DATA_DIR
    legacy_app.MODEL_DIR = MODEL_DIR
    legacy_app.OUT_DIR = OUT_DIR
    legacy_app.DB_PATH = DB_PATH

    if "health" not in flask_app.blueprints:
        flask_app.register_blueprint(health_bp)

    return flask_app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
