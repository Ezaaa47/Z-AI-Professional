import os
from flask import Flask
from dotenv import load_dotenv
from app.extensions import csrf, limiter
from app.database import init_app as init_database

def create_app():
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-this-secret"),
        DATABASE=os.getenv("DATABASE_PATH", os.path.join(app.instance_path, "z_ai.sqlite3")),
        DEBUG=os.getenv("FLASK_DEBUG", "false").lower() == "true",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        MAX_CONTENT_LENGTH=2 * 1024 * 1024,
        GEMINI_MODEL=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
    )

    csrf.init_app(app)
    limiter.init_app(app)
    init_database(app)

    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.chat import chat_bp
    from app.routes.tools import tools_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp, url_prefix="/api")
    app.register_blueprint(tools_bp, url_prefix="/tools")

    @app.errorhandler(404)
    def not_found(error):
        from flask import render_template
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        from flask import render_template
        return render_template("errors/500.html"), 500

    return app
