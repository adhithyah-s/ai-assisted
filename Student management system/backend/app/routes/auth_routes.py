import re

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db
from app.models import User
from app.utils.responses import success

auth_bp = Blueprint("auth", __name__)


def error(code, message, status, details=None):
    result = {"code": code, "message": message}
    if details:
        result["details"] = details
    return jsonify(error=result), status


def validation(details):
    return error("VALIDATION_ERROR", "Please fix the highlighted fields", 422, details)


def user_data(user):
    return {"id": user.id, "email": user.email, "role": user.role,
            "name": user.display_name, "student_id": user.student.id if user.student else None}


def current_user():
    identity = get_jwt_identity()
    if not isinstance(identity, str) or not identity.isdigit():
        return None
    user = db.session.get(User, int(identity))
    return user if user and user.is_active else None


@auth_bp.post('/auth/login')
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return error("BAD_REQUEST", "Expected a JSON object", 400)
    email, password = payload.get("email"), payload.get("password")
    details = {}
    if not isinstance(email, str) or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email.strip()):
        details["email"] = "Enter a valid email address"
    if not isinstance(password, str) or not password:
        details["password"] = "Password is required"
    if details:
        return validation(details)
    user = db.session.execute(db.select(User).filter_by(email=email.strip().lower())).scalar_one_or_none()
    if not user or not user.is_active or not check_password_hash(user.password_hash, password):
        return error("UNAUTHENTICATED", "Invalid email or password", 401)
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return success({"access_token": token, "user": user_data(user)})


@auth_bp.get('/auth/me')
@jwt_required()
def me():
    user = current_user()
    if not user:
        return error("UNAUTHENTICATED", "Invalid or expired token", 401)
    return success(user_data(user))


@auth_bp.post('/auth/change-password')
@jwt_required()
def change_password():
    user = current_user()
    if not user:
        return error("UNAUTHENTICATED", "Invalid or expired token", 401)
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return error("BAD_REQUEST", "Expected a JSON object", 400)
    current, new = payload.get("current_password"), payload.get("new_password")
    details = {}
    if not isinstance(current, str) or not check_password_hash(user.password_hash, current):
        details["current_password"] = "Current password is incorrect"
    if not isinstance(new, str) or len(new) < 8 or not re.search(r"[A-Za-z]", new) or not re.search(r"[0-9]", new):
        details["new_password"] = "Password must be 8+ characters with a letter and a number"
    if details:
        return validation(details)
    user.password_hash = generate_password_hash(new)
    db.session.commit()
    return success({"message": "Password updated"})
