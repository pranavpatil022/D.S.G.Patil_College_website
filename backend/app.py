from __future__ import annotations

from pathlib import Path

from flask import Flask

from .database import DATABASE_PATH, init_app
from .routes import main


def create_app() -> Flask:
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
        static_folder=str(base_dir / "static"),
    )
    app.config["SECRET_KEY"] = "D.S.G.Patil-college-secret-key"
    app.config["DATABASE"] = str(DATABASE_PATH)
    init_app(app)
    app.register_blueprint(main)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
