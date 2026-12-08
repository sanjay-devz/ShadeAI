"""Application factory and entry point for shadeAI."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify, request

from shadeai.db import init_db
from shadeai.routes import bp


def create_app(test_config: dict | None = None) -> Flask:
    root_dir = Path(__file__).resolve().parent
    app = Flask(
        __name__,
        template_folder=str(root_dir / "templates"),
        static_folder=str(root_dir / "static"),
    )
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SHADEAI_SECRET_KEY", "shadeai-dev-secret-change-in-prod"),
        MAX_CONTENT_LENGTH=25 * 1024 * 1024,  # 25 MB max upload
    )

    if test_config:
        app.config.update(test_config)

    db_path = app.config.get("DATABASE")
    if db_path:
        os.environ["SHADEAI_DB_PATH"] = str(db_path)

    init_db(Path(db_path) if db_path else None)
    app.register_blueprint(bp)

    @app.errorhandler(413)
    def handle_too_large(_err):
        msg = "Image is larger than 25 MB. Please choose a smaller photo."
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": msg}), 413
        return msg, 413

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
