import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from config import config_by_name

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Por favor, faça login para acessar esta página."
login_manager.login_message_category = "warning"


def create_app(config_name: str = None) -> Flask:
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")


    app_kwargs = {}

    if os.environ.get("VERCEL"):
        app_kwargs["instance_path"] = "/tmp/instance"

    app = Flask(__name__, **app_kwargs)
    app.config.from_object(
        config_by_name.get(config_name, config_by_name["default"])
    )


    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app import models  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(models.User, int(user_id))

    @app.context_processor
    def inject_global_context():
        try:
            categories = models.Category.query.order_by(models.Category.name.asc()).all()
        except Exception:
            categories = []
        return {
            "global_categories": categories,
            "lgpd_purpose": app.config.get("LGPD_DATA_PURPOSE"),
            "lgpd_version": app.config.get("LGPD_POLICY_VERSION"),
        }

    _register_blueprints_if_available(app)

    return app


def _register_blueprints_if_available(app: Flask) -> None:
    blueprint_specs = [
        ("app.blueprints.main.routes", "main_bp", ""),
        ("app.blueprints.auth.routes", "auth_bp", "/auth"),
        ("app.blueprints.buyer.routes", "buyer_bp", "/comprador"),
        ("app.blueprints.seller.routes", "seller_bp", "/vendedor"),
        ("app.blueprints.admin.routes", "admin_bp", "/admin"),
        ("app.blueprints.api.routes", "api_bp", "/api/v1"),
    ]
    for module_path, bp_name, url_prefix in blueprint_specs:
        try:
            module = __import__(module_path, fromlist=[bp_name])
            blueprint = getattr(module, bp_name)
            app.register_blueprint(blueprint, url_prefix=url_prefix)
        except (ImportError, AttributeError):
            pass