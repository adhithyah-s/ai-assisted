from datetime import date
from functools import wraps
import re

from flask import request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Student
from app.routes.auth_routes import current_user, error
from app.utils.responses import success


def restricted(role=None):
    def decorate(fn):
        @wraps(fn)
        @jwt_required()
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user:
                return error('UNAUTHENTICATED', 'Invalid or expired token', 401)
            if role and user.role != role:
                return error('FORBIDDEN', 'You do not have permission to access this resource', 403)
            return fn(*args, **kwargs)
        return wrapped
    return decorate


def body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


def bad_body():
    return error('BAD_REQUEST', 'Expected a JSON object', 400)


def not_found():
    return error('NOT_FOUND', 'Resource not found', 404)


def department_data(d):
    return {'id': d.id, 'code': d.code, 'name': d.name}


def student_data(s):
    return {'id': s.id, 'roll_number': s.roll_number, 'first_name': s.first_name,
            'last_name': s.last_name, 'email': s.user.email, 'dob': s.dob.isoformat(),
            'gender': s.gender, 'phone': s.phone, 'address': s.address,
            'department': department_data(s.department), 'semester': s.semester,
            'admission_year': s.admission_year, 'status': s.status,
            'created_at': s.created_at.isoformat() + 'Z'}


def course_data(c):
    return {'id': c.id, 'code': c.code, 'title': c.title, 'credits': c.credits,
            'semester': c.semester, 'description': c.description,
            'department': department_data(c.department), 'enrollment_count': len(c.enrollments)}


def page(query, serializer):
    try:
        number = int(request.args.get('page', 1))
        size = int(request.args.get('per_page', 10))
        if number < 1 or not 1 <= size <= 50:
            raise ValueError
    except ValueError:
        return error('BAD_REQUEST', 'Invalid pagination parameters', 400)
    result = db.paginate(query, page=number, per_page=size, error_out=False)
    return {'data': [serializer(item) for item in result.items],
            'meta': {'page': number, 'per_page': size, 'total': result.total, 'pages': result.pages}}


def current_student():
    user = current_user()
    return db.session.execute(db.select(Student).filter_by(user_id=user.id)).scalar_one_or_none()


def iso_date(value):
    try:
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            return None
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None
