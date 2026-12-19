from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db, jwt
from app.routes.health_routes import health_bp
from app.routes.auth_routes import auth_bp
from app.routes.records import records_bp
from app.routes.academics import academics_bp
from app.utils.errors import register_error_handlers


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=[app.config["CORS_ORIGIN"]])
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(auth_bp, url_prefix="/api/v1")
    app.register_blueprint(records_bp, url_prefix="/api/v1")
    app.register_blueprint(academics_bp, url_prefix="/api/v1")
    @jwt.unauthorized_loader
    @jwt.invalid_token_loader
    def invalid_token(_reason):
        from flask import jsonify
        return jsonify(error={"code": "UNAUTHENTICATED", "message": "Invalid or expired token"}), 401

    @jwt.expired_token_loader
    def expired_token(_header, _payload):
        from flask import jsonify
        return jsonify(error={"code": "UNAUTHENTICATED", "message": "Invalid or expired token"}), 401
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    return app
