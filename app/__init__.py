from pathlib import Path

from flask import Flask

from app.config import Config
from app.db import close_db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    for sub in ("images", "videos", "files"):
        (Config.UPLOAD_FOLDER / sub).mkdir(parents=True, exist_ok=True)

    from app.routes.auth_routes import bp as auth_bp
    from app.routes.main_routes import bp as main_bp
    from app.routes.book_routes import bp as book_bp
    from app.routes.borrow_routes import bp as borrow_bp
    from app.routes.reserve_routes import bp as reserve_bp
    from app.routes.overdue_routes import bp as overdue_bp, media_bp
    from app.routes.user_routes import bp as user_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(borrow_bp)
    app.register_blueprint(reserve_bp)
    app.register_blueprint(overdue_bp)
    app.register_blueprint(media_bp)
    app.register_blueprint(user_bp)

    app.teardown_appcontext(close_db)

    return app
