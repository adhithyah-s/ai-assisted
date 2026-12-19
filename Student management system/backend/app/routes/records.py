import re
import secrets
import string
from datetime import date

from flask import Blueprint, request
from sqlalchemy import or_
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Course, Department, Student, User
from app.routes.auth_routes import error, validation
from app.routes.common import bad_body, body, course_data, department_data, iso_date, not_found, page, restricted, student_data
from app.utils.responses import success

records_bp = Blueprint('records', __name__)


def valid_int(value, low, high):
    return type(value) is int and low <= value <= high


def validate_student(data, creating):
    errors = {}
    allowed = {'first_name', 'last_name', 'email', 'dob', 'gender', 'phone', 'address', 'department_id', 'semester', 'admission_year'} | ({'roll_number'} if creating else set())
    for key in data.keys() - allowed:
        errors[key] = 'Field is not allowed'
    if creating and not re.fullmatch(r'[A-Z0-9]{6,15}', str(data.get('roll_number', ''))):
        errors['roll_number'] = 'Roll number must be 6-15 characters (A-Z, 0-9)'
    for key in ('first_name', 'last_name'):
        if not isinstance(data.get(key), str) or not re.fullmatch(r"[A-Za-z .'-]{1,50}", data[key]) or not data[key].strip():
            errors[key] = 'Enter a valid name'
    email = data.get('email')
    if not isinstance(email, str) or len(email.strip()) > 120 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email.strip()):
        errors['email'] = 'Enter a valid email address'
    dob = iso_date(data.get('dob'))
    today = date.today()
    if not dob or not 16 <= today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day)) <= 60:
        errors['dob'] = 'Date of birth must give an age between 16 and 60'
    if data.get('gender') not in ('male', 'female', 'other'):
        errors['gender'] = 'Select a gender'
    if data.get('phone') not in (None, '') and not re.fullmatch(r'[6-9][0-9]{9}', str(data['phone'])):
        errors['phone'] = 'Enter a 10-digit mobile number'
    if data.get('address') is not None and (not isinstance(data['address'], str) or len(data['address']) > 255):
        errors['address'] = 'Address is too long'
    if type(data.get('department_id')) is not int or not db.session.get(Department, data['department_id']):
        errors['department_id'] = 'Select a department'
    if not valid_int(data.get('semester'), 1, 8):
        errors['semester'] = 'Semester must be between 1 and 8'
    if not valid_int(data.get('admission_year'), 2000, today.year):
        errors['admission_year'] = 'Enter a valid admission year'
    return errors


@records_bp.get('/departments')
@restricted()
def departments():
    return success([department_data(d) for d in db.session.execute(db.select(Department).order_by(Department.code)).scalars()])


@records_bp.route('/students', methods=['GET', 'POST'])
@restricted('admin')
def students():
    if request.method == 'GET':
        query = db.select(Student).join(User)
        q = request.args.get('q', '').strip()
        if q:
            pattern = f'%{q}%'
            query = query.where(or_(Student.first_name.ilike(pattern), Student.last_name.ilike(pattern), Student.roll_number.ilike(pattern), User.email.ilike(pattern)))
        for key in ('department_id', 'semester', 'status'):
            value = request.args.get(key)
            if value:
                if key != 'status':
                    if not value.isdigit() or int(value) < 1 or (key == 'semester' and int(value) > 8):
                        return error('BAD_REQUEST', 'Invalid filter', 400)
                    value = int(value)
                elif value not in ('active', 'inactive'):
                    return error('BAD_REQUEST', 'Invalid filter', 400)
                query = query.where(getattr(Student, key) == value)
        sort = request.args.get('sort', 'name')
        column = {'name': Student.first_name, 'roll_number': Student.roll_number, 'semester': Student.semester}.get(sort.lstrip('-'))
        if column is None:
            return error('BAD_REQUEST', 'Invalid sort', 400)
        return page(query.order_by(column.desc() if sort.startswith('-') else column, Student.id), student_data)
    data = body()
    if data is None:
        return bad_body()
    errors = validate_student(data, True)
    if errors:
        return validation(errors)
    if db.session.execute(db.select(Student).filter_by(roll_number=data['roll_number'])).scalar_one_or_none():
        return error('CONFLICT', 'Roll number already exists', 409, {'roll_number': 'Roll number already exists'})
    email = data['email'].strip().lower()
    if db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none():
        return error('CONFLICT', 'Email already exists', 409, {'email': 'Email already exists'})
    password = 'A1' + ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
    user = User(email=email, password_hash=generate_password_hash(password), role='student', display_name=f"{data['first_name']} {data['last_name']}")
    student = Student(user=user, roll_number=data['roll_number'], first_name=data['first_name'].strip(), last_name=data['last_name'].strip(), dob=iso_date(data['dob']), gender=data['gender'], phone=data.get('phone'), address=data.get('address'), department_id=data['department_id'], semester=data['semester'], admission_year=data['admission_year'])
    db.session.add(student)
    db.session.commit()
    result = student_data(student)
    result['temp_password'] = password
    return success(result, 201)


@records_bp.route('/students/<int:student_id>', methods=['GET', 'PUT', 'DELETE'])
@records_bp.post('/students/<int:student_id>/reactivate')
@restricted('admin')
def student_detail(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return not_found()
    if request.method in ('DELETE', 'POST'):
        student.status = 'inactive' if request.method == 'DELETE' else 'active'
        student.user.is_active = student.status == 'active'
        db.session.commit()
        return success({'id': student.id, 'status': student.status})
    if request.method == 'PUT':
        data = body()
        if data is None:
            return bad_body()
        errors = validate_student(data, False)
        if errors:
            return validation(errors)
        email = data['email'].strip().lower()
        other = db.session.execute(db.select(User).filter(User.email == email, User.id != student.user_id)).scalar_one_or_none()
        if other:
            return error('CONFLICT', 'Email already exists', 409, {'email': 'Email already exists'})
        for key in ('first_name', 'last_name', 'gender', 'phone', 'address', 'department_id', 'semester', 'admission_year'):
            setattr(student, key, data.get(key))
        student.dob = iso_date(data['dob'])
        student.user.email = email
        student.user.display_name = f'{student.first_name} {student.last_name}'
        db.session.commit()
    return success(student_data(student))


def validate_course(data, creating):
    errors = {}
    allowed = {'title', 'credits', 'department_id', 'semester', 'description'} | ({'code'} if creating else set())
    for key in data.keys() - allowed:
        errors[key] = 'Field is not allowed'
    if creating and not re.fullmatch(r'[A-Z]{2,4}[0-9]{3}', str(data.get('code', ''))):
        errors['code'] = 'Code looks like CS301'
    if not isinstance(data.get('title'), str) or not 3 <= len(data['title'].strip()) <= 100:
        errors['title'] = 'Title must be 3-100 characters'
    if not valid_int(data.get('credits'), 1, 6):
        errors['credits'] = 'Credits must be between 1 and 6'
    if not valid_int(data.get('semester'), 1, 8):
        errors['semester'] = 'Semester must be between 1 and 8'
    if type(data.get('department_id')) is not int or not db.session.get(Department, data['department_id']):
        errors['department_id'] = 'Select a department'
    if data.get('description') is not None and (not isinstance(data['description'], str) or len(data['description']) > 500):
        errors['description'] = 'Description is too long'
    return errors


@records_bp.route('/courses', methods=['GET', 'POST'])
@restricted('admin')
def courses():
    if request.method == 'GET':
        query = db.select(Course)
        q = request.args.get('q', '').strip()
        if q:
            query = query.where(or_(Course.code.ilike(f'%{q}%'), Course.title.ilike(f'%{q}%')))
        for key in ('department_id', 'semester'):
            value = request.args.get(key)
            if value:
                if not value.isdigit() or int(value) < 1 or (key == 'semester' and int(value) > 8):
                    return error('BAD_REQUEST', 'Invalid filter', 400)
                query = query.where(getattr(Course, key) == int(value))
        return page(query.order_by(Course.code), course_data)
    data = body()
    if data is None:
        return bad_body()
    errors = validate_course(data, True)
    if errors:
        return validation(errors)
    if db.session.execute(db.select(Course).filter_by(code=data['code'])).scalar_one_or_none():
        return error('CONFLICT', 'Course code already exists', 409, {'code': 'Course code already exists'})
    course = Course(**data)
    db.session.add(course)
    db.session.commit()
    return success(course_data(course), 201)


@records_bp.route('/courses/<int:course_id>', methods=['GET', 'PUT', 'DELETE'])
@restricted('admin')
def course_detail(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return not_found()
    if request.method == 'DELETE':
        if course.enrollments:
            return error('CONFLICT', 'Cannot delete a course that has enrolled students', 409)
        db.session.delete(course)
        db.session.commit()
        return success({'id': course_id})
    if request.method == 'PUT':
        data = body()
        if data is None:
            return bad_body()
        errors = validate_course(data, False)
        if errors:
            return validation(errors)
        for key, value in data.items():
            setattr(course, key, value)
        db.session.commit()
    return success(course_data(course))
