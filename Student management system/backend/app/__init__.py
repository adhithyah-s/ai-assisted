from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt
from app.routes.health_routes import health_bp
from app.utils.errors import register_error_handlers


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=[app.config["CORS_ORIGIN"]])
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    return app
