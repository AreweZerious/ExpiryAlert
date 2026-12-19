import os
from pathlib import Path
from flask import Flask
from config import Config
from .extensions import db, login_manager, csrf

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if os.environ.get("FLASK_ENV") == "production" and (
        not app.config.get("SECRET_KEY") or app.config.get("SECRET_KEY") == "dev-only-change-this-secret"
    ):
        raise RuntimeError("Set a strong SECRET_KEY environment variable before production deployment.")
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    # SQLite needs its parent directory to exist.
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app)
    from .auth import auth_bp
    from .main import main_bp
    from .products import products_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(products_bp, url_prefix="/products")
    with app.app_context():
        from . import models
        db.create_all()
    return app
