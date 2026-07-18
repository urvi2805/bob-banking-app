import os
from pathlib import Path

from flask import Flask

from .database import close_db, initialize_database


def create_app(test_config=None):
    root = Path(__file__).resolve().parents[2]
    app = Flask(
        __name__,
        template_folder=str(root / "FRONTEND" / "templates"),
        static_folder=str(root / "FRONTEND" / "static"),
    )
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("BANKING_SECRET_KEY", "development-only-change-me"),
        DATABASE=os.environ.get("BANKING_DATABASE", str(root / "BACKEND" / "data" / "banking.db")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("FLASK_ENV") == "production",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    initialize_database(app)
    app.teardown_appcontext(close_db)

    from .routes import bp
    app.register_blueprint(bp)
    return app
