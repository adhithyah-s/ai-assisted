from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Blueprint, request

from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student
from app.routes.auth_routes import error, validation
from app.routes.common import bad_body, body, course_data, current_student, iso_date, not_found, restricted, student_data
from app.utils.responses import success

academics_bp = Blueprint('academics', __name__)
EXAMS = ('internal_1', 'internal_2', 'assignment', 'final')


def compact_course(course):
    return {'id': course.id, 'code': course.code, 'title': course.title}


def attendance_summary(enrollment):
    held = len(enrollment.attendance)
    present = sum(a.status == 'present' for a in enrollment.attendance)
    ratio = present * 100 / held if held else None
    return {'course': compact_course(enrollment.course), 'classes_held': held, 'present': present,
            'percentage': round(ratio, 1) if ratio is not None else None, 'is_low': ratio is not None and ratio < 75}


def marks_summary(enrollment):
    marks = {exam: None for exam in EXAMS}
    for mark in enrollment.marks:
        marks[mark.exam_type] = {'obtained': float(mark.obtained_marks), 'max': mark.max_marks}
    total = sum(m.max_marks for m in enrollment.marks)
    ratio = float(sum(m.obtained_marks for m in enrollment.marks)) * 100 / total if total else None
    grade, points = None, None
    if ratio is not None:
        grade, points = next((g, p) for threshold, g, p in ((90, 'O', 10), (80, 'A+', 9), (70, 'A', 8), (60, 'B+', 7), (50, 'B', 6), (40, 'C', 5), (0, 'F', 0)) if ratio >= threshold)
    return {'course': compact_course(enrollment.course), 'marks': marks, 'percentage': round(ratio, 1) if ratio is not None else None, 'grade': grade, 'grade_points': points}


def student_view(student, section):
    if section == 'profile':
        return success(student_data(student))
    if section == 'courses':
        return success([{'enrollment_id': e.id, 'course': course_data(e.course)} for e in student.enrollments])
    if section in ('attendance', 'attendance-summary'):
        return success([attendance_summary(e) for e in student.enrollments])
    if section == 'marks':
        return success([marks_summary(e) for e in student.enrollments])
    return not_found()


@academics_bp.get('/me/<section>')
@restricted('student')
def my_data(section):
    student = current_student()
    return student_view(student, section) if student else not_found()


@academics_bp.get('/students/<int:student_id>/<section>')
@restricted('admin')
def student_academics(student_id, section):
    student = db.session.get(Student, student_id)
    return student_view(student, section) if student and section in ('courses', 'attendance-summary', 'marks') else not_found()


@academics_bp.get('/courses/<int:course_id>/students')
@restricted('admin')
def roster(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return not_found()
    return success([{'enrollment_id': e.id, 'student': {'id': e.student.id, 'roll_number': e.student.roll_number, 'first_name': e.student.first_name, 'last_name': e.student.last_name}} for e in course.enrollments])


@academics_bp.post('/enrollments')
@restricted('admin')
def enroll():
    data = body()
    if data is None:
        return bad_body()
    if set(data) != {'student_id', 'course_id'} or any(type(data[k]) is not int for k in data):
        return validation({'student_id': 'Select a student and course'})
    student, course = db.session.get(Student, data['student_id']), db.session.get(Course, data['course_id'])
    if not student or not course:
        return not_found()
    if student.status != 'active':
        return error('VALIDATION_ERROR', 'Inactive students cannot be enrolled', 422)
    if db.session.execute(db.select(Enrollment).filter_by(student_id=student.id, course_id=course.id)).scalar_one_or_none():
        return error('CONFLICT', 'Student is already enrolled in this course', 409)
    enrollment = Enrollment(student=student, course=course)
    db.session.add(enrollment)
    db.session.commit()
    return success({'id': enrollment.id, 'student_id': student.id, 'course_id': course.id, 'enrolled_on': enrollment.enrolled_on.isoformat()}, 201)


@academics_bp.delete('/enrollments/<int:enrollment_id>')
@restricted('admin')
def unenroll(enrollment_id):
    enrollment = db.session.get(Enrollment, enrollment_id)
    if not enrollment:
        return not_found()
    db.session.delete(enrollment)
    db.session.commit()
    return success({'id': enrollment_id})


def active_roster(course):
    return [e for e in course.enrollments if e.student.status == 'active']


def roster_item(enrollment):
    student = enrollment.student
    return {'student_id': student.id, 'roll_number': student.roll_number, 'name': f'{student.first_name} {student.last_name}'}


@academics_bp.route('/attendance', methods=['GET', 'PUT'])
@restricted('admin')
def attendance():
    data = request.args if request.method == 'GET' else body()
    if data is None:
        return bad_body()
    try:
        course_id = int(data.get('course_id', ''))
    except (TypeError, ValueError):
        return error('BAD_REQUEST', 'Invalid course', 400)
    course = db.session.get(Course, course_id)
    if not course:
        return not_found()
    day = iso_date(data.get('date'))
    if not day or day > date.today():
        return validation({'date': 'Date must not be in the future'})
    roster = active_roster(course)
    if request.method == 'GET':
        return success([{**roster_item(e), 'status': next((a.status for a in e.attendance if a.date == day), None)} for e in roster])
    if set(data) != {'course_id', 'date', 'records'}:
        return validation({'records': 'Unexpected or missing fields'})
    records = data.get('records')
    if not isinstance(records, list) or any(not isinstance(r, dict) or set(r) != {'student_id', 'status'} or r.get('status') not in ('present', 'absent') or type(r.get('student_id')) is not int for r in records):
        return validation({'records': 'Enter a valid status for every active student'})
    by_id = {e.student_id: e for e in roster}
    if len(records) != len(by_id) or {r['student_id'] for r in records} != set(by_id):
        return validation({'records': 'Enter a valid status for every active student'})
    for record in records:
        enrollment = by_id[record['student_id']]
        entry = next((a for a in enrollment.attendance if a.date == day), None)
        if entry is None:
            entry = Attendance(enrollment=enrollment, date=day)
            db.session.add(entry)
        entry.status = record['status']
    db.session.commit()
    return success({'saved': len(records)})


@academics_bp.route('/marks', methods=['GET', 'PUT'])
@restricted('admin')
def marks():
    data = request.args if request.method == 'GET' else body()
    if data is None:
        return bad_body()
    try:
        course_id = int(data.get('course_id', ''))
    except (TypeError, ValueError):
        return error('BAD_REQUEST', 'Invalid course', 400)
    course = db.session.get(Course, course_id)
    if not course:
        return not_found()
    roster = active_roster(course)
    if request.method == 'GET':
        return success([{**roster_item(e), **{k: v for k, v in marks_summary(e).items() if k != 'course'}} for e in roster])
    if set(data) != {'course_id', 'exam_type', 'max_marks', 'records'}:
        return validation({'records': 'Unexpected or missing fields'})
    exam, maximum, records = data.get('exam_type'), data.get('max_marks'), data.get('records')
    errors = {}
    if exam not in EXAMS:
        errors['exam_type'] = 'Select an assessment'
    if type(maximum) is not int or not 1 <= maximum <= 100:
        errors['max_marks'] = 'Max marks must be 1-100'
    if not isinstance(records, list) or any(not isinstance(r, dict) or set(r) != {'student_id', 'obtained_marks'} or type(r.get('student_id')) is not int for r in records):
        errors['records'] = 'Enter marks for every active student'
        records = []
    by_id = {e.student_id: e for e in roster}
    if len(records) != len(by_id) or {r.get('student_id') for r in records} != set(by_id):
        errors['records'] = 'Enter marks for every active student'
    parsed = []
    for index, record in enumerate(records):
        try:
            value = Decimal(str(record.get('obtained_marks')))
            if not value.is_finite() or not isinstance(maximum, int) or not 0 <= value <= maximum:
                raise ValueError
            parsed.append(value)
        except (ValueError, InvalidOperation):
            errors[f'records.{index}.obtained_marks'] = f'Marks must be between 0 and {maximum}'
    if errors:
        return validation(errors)
    for record, value in zip(records, parsed):
        enrollment = by_id[record['student_id']]
        mark = next ( (m for m in enrollment.marks if m.exam_type == exam), None)
        if mark is None:
            mark = Mark(enrollment=enrollment, exam_type=exam)
            db.session.add(mark)
        mark.max_marks, mark.obtained_marks = maximum, value
    db.session.commit()
    return success({'saved': len(records)})


@academics_bp.get('/dashboard/stats')
@restricted('admin')
def dashboard():
    students = db.session.execute(db.select(Student).where(Student.status == 'active')).scalars().all()
    departments = db.session.execute(db.select(Department).order_by(Department.code)).scalars().all()
    recent = db.session.execute(db.select(Student).order_by(Student.created_at.desc(), Student.id.desc()).limit(5)).scalars().all()
    return success({'total_students': len(students), 'total_courses': db.session.query(Course).count(),
                    'total_enrollments': db.session.query(Enrollment).count(), 'total_departments': len(departments),
                    'students_by_department': [{'code': d.code, 'count': sum(s.department_id == d.id for s in students)} for d in departments],
                    'recent_students': [{'id': s.id, 'roll_number': s.roll_number, 'name': f'{s.first_name} {s.last_name}', 'department_code': s.department.code, 'created_at': s.created_at.isoformat() + 'Z'} for s in recent]})
