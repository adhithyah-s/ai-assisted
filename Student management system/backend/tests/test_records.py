from datetime import date, timedelta

import pytest
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User


@pytest.fixture
def records(client):
    with client.application.app_context():
        department = Department(code='CSE', name='Computer Science')
        admin = User(email='admin@test.com', password_hash=generate_password_hash('Password1'), role='admin', display_name='Admin')
        user = User(email='student@test.com', password_hash=generate_password_hash('Password1'), role='student', display_name='Asha Rao')
        student = Student(user=user, roll_number='CS24001', first_name='Asha', last_name='Rao', dob=date(2005, 1, 1), gender='female', department=department, semester=3, admission_year=2024)
        course = Course(code='CS301', title='Data Structures', credits=4, semester=3, department=department)
        db.session.add_all([admin, student, course])
        db.session.commit()
    def login(email):
        token = client.post('/api/v1/auth/login', json={'email': email, 'password': 'Password1'}).json['data']['access_token']
        return {'Authorization': f'Bearer {token}'}
    return {'admin': login('admin@test.com'), 'student': login('student@test.com')}


def test_role_boundaries_and_identity(client, records):
    assert client.get('/api/v1/students').status_code == 401
    for path in ('/students', '/courses', '/dashboard/stats', '/attendance?course_id=1&date=2024-01-01', '/marks?course_id=1'):
        assert client.get('/api/v1' + path, headers=records['student']).status_code == 403
    assert client.get('/api/v1/me/profile', headers=records['admin']).status_code == 403
    assert client.get('/api/v1/auth/me', headers=records['student']).json['data']['student_id'] == 1
    assert client.get('/api/v1/me/profile', headers=records['student']).json['data']['email'] == 'student@test.com'


def test_create_student_and_conflicts(client, records):
    payload = {'roll_number': 'CS24002', 'first_name': 'Meera', 'last_name': 'Rao', 'email': 'MEERA@test.com', 'dob': '2005-01-01', 'gender': 'female', 'phone': '9876543210', 'address': '', 'department_id': 1, 'semester': 3, 'admission_year': 2024}
    response = client.post('/api/v1/students', headers=records['admin'], json=payload)
    assert response.status_code == 201
    assert response.json['data']['email'] == 'meera@test.com'
    password = response.json['data']['temp_password']
    assert client.post('/api/v1/auth/login', json={'email': 'meera@test.com', 'password': password}).status_code == 200
    assert 'temp_password' not in client.get('/api/v1/students/2', headers=records['admin']).json['data']
    assert client.post('/api/v1/students', headers=records['admin'], json=payload).status_code == 409
    payload['roll_number'] = 'CS24003'
    assert client.post('/api/v1/students', headers=records['admin'], json=payload).json['error']['details']['email'] == 'Email already exists'


def test_student_validation_and_protected_fields(client, records):
    response = client.post('/api/v1/students', headers=records['admin'], json={'role': 'admin', 'semester': 99})
    assert response.status_code == 422
    assert 'role' in response.json['error']['details']
    assert 'dob' in response.json['error']['details']


def test_search_filter_and_pagination(client, records):
    headers = records['admin']
    assert client.get('/api/v1/students?q=ASHA&semester=3', headers=headers).json['meta']['total'] == 1
    assert client.get('/api/v1/students?q=ASHA&semester=2', headers=headers).json['meta']['total'] == 0
    assert client.get('/api/v1/students?per_page=51', headers=headers).status_code == 400


def test_deactivation_preserves_data_and_revokes_token(client, records):
    headers = records['admin']
    assert client.delete('/api/v1/students/1', headers=headers).status_code == 200
    assert client.get('/api/v1/me/profile', headers=records['student']).status_code == 401
    assert client.post('/api/v1/auth/login', json={'email': 'student@test.com', 'password': 'Password1'}).status_code == 401
    assert client.get('/api/v1/students/1', headers=headers).json['data']['status'] == 'inactive'
    assert client.post('/api/v1/students/1/reactivate', headers=headers).status_code == 200
    assert client.get('/api/v1/me/profile', headers=records['student']).status_code == 200


def test_course_creation_edit_and_code_immutable(client, records):
    headers = records['admin']
    payload = {'code': 'CS302', 'title': 'Databases', 'department_id': 1, 'semester': 3, 'credits': 4, 'description': ''}
    assert client.post('/api/v1/courses', headers=headers, json=payload).status_code == 201
    assert client.post('/api/v1/courses', headers=headers, json=payload).status_code == 409
    assert client.put('/api/v1/courses/2', headers=headers, json=payload).status_code == 422
    del payload['code']
    assert client.put('/api/v1/courses/2', headers=headers, json=payload).status_code == 200
    assert client.delete('/api/v1/courses/2', headers=headers).status_code == 200


def test_enrollment_guards(client, records):
    headers = records['admin']
    data = {'student_id': 1, 'course_id': 1}
    assert client.post('/api/v1/enrollments', headers=headers, json=data).status_code == 201
    assert client.post('/api/v1/enrollments', headers=headers, json=data).status_code == 409
    assert client.delete('/api/v1/courses/1', headers=headers).status_code == 409
    assert client.get('/api/v1/me/courses', headers=records['student']).json['data'][0]['course']['code'] == 'CS301'
    assert client.delete('/api/v1/enrollments/1', headers=headers).status_code == 200
    client.delete('/api/v1/students/1', headers=headers)
    assert client.post('/api/v1/enrollments', headers=headers, json=data).status_code == 422


@pytest.fixture
def enrolled(client, records):
    client.post('/api/v1/enrollments', headers=records['admin'], json={'student_id': 1, 'course_id': 1})
    return records


def test_attendance_upsert_and_future_date(client, enrolled):
    headers = enrolled['admin']
    day = date.today().isoformat()
    data = {'course_id': 1, 'date': day, 'records': [{'student_id': 1, 'status': 'present'}]}
    assert client.put('/api/v1/attendance', headers=headers, json=data).status_code == 200
    data['records'][0]['status'] = 'absent'
    assert client.put('/api/v1/attendance', headers=headers, json=data).status_code == 200
    summary = client.get('/api/v1/me/attendance', headers=enrolled['student']).json['data'][0]
    assert summary['classes_held'] == 1 and summary['percentage'] == 0 and summary['is_low']
    data['date'] = (date.today() + timedelta(days=1)).isoformat()
    assert client.put('/api/v1/attendance', headers=headers, json=data).status_code == 422
    with client.application.app_context():
        assert db.session.query(Attendance).count() == 1


def test_marks_complete_batch_zero_and_grades(client, enrolled):
    headers = enrolled['admin']
    data = {'course_id': 1, 'exam_type': 'internal_1', 'max_marks': 25, 'records': []}
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 422
    data['records'] = [{'student_id': 1, 'obtained_marks': 26}]
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 422
    data['records'][0]['obtained_marks'] = 0
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 200
    summary = client.get('/api/v1/me/marks', headers=enrolled['student']).json['data'][0]
    assert summary['percentage'] == 0 and summary['grade'] == 'F'
    data['records'][0]['obtained_marks'] = 20
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 200
    assert client.get('/api/v1/me/marks', headers=enrolled['student']).json['data'][0]['grade'] == 'A+'
    with client.application.app_context():
        assert db.session.query(Mark).count() == 1


def test_unenrollment_removes_child_records(client, enrolled):
    headers = enrolled['admin']
    client.put('/api/v1/attendance', headers=headers, json={'course_id': 1, 'date': date.today().isoformat(), 'records': [{'student_id': 1, 'status': 'present'}]})
    client.put('/api/v1/marks', headers=headers, json={'course_id': 1, 'exam_type': 'final', 'max_marks': 100, 'records': [{'student_id': 1, 'obtained_marks': 90}]})
    assert client.delete('/api/v1/enrollments/1', headers=headers).status_code == 200
    with client.application.app_context():
        assert db.session.query(Enrollment).count() == db.session.query(Attendance).count() == db.session.query(Mark).count() == 0


def test_empty_academic_history_and_inactive_roster(client, enrolled):
    summary = client.get('/api/v1/me/attendance', headers=enrolled['student']).json['data'][0]
    assert summary['classes_held'] == 0 and summary['percentage'] is None and summary['is_low'] is False
    marks = client.get('/api/v1/me/marks', headers=enrolled['student']).json['data'][0]
    assert marks['percentage'] is None and marks['grade'] is None
    client.delete('/api/v1/students/1', headers=enrolled['admin'])
    assert client.get('/api/v1/marks?course_id=1', headers=enrolled['admin']).json['data'] == []
    assert client.get(f'/api/v1/attendance?course_id=1&date={date.today()}', headers=enrolled['admin']).json['data'] == []


@pytest.mark.parametrize(('score', 'grade'), [(90, 'O'), (80, 'A+'), (70, 'A'), (60, 'B+'), (50, 'B'), (40, 'C'), (39.99, 'F')])
def test_grade_boundaries(client, enrolled, score, grade):
    data = {'course_id': 1, 'exam_type': 'final', 'max_marks': 100, 'records': [{'student_id': 1, 'obtained_marks': score}]}
    assert client.put('/api/v1/marks', headers=enrolled['admin'], json=data).status_code == 200
    assert client.get('/api/v1/me/marks', headers=enrolled['student']).json['data'][0]['grade'] == grade


def test_rejected_batches_do_not_change_existing_results(client, enrolled):
    headers = enrolled['admin']
    data = {'course_id': 1, 'exam_type': 'internal_1', 'max_marks': 25, 'records': [{'student_id': 1, 'obtained_marks': 20}]}
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 200
    data['records'][0]['obtained_marks'] = 26
    assert client.put('/api/v1/marks', headers=headers, json=data).status_code == 422
    assert client.get('/api/v1/me/marks', headers=enrolled['student']).json['data'][0]['marks']['internal_1']['obtained'] == 20
    attendance = {'course_id': 1, 'date': date.today().isoformat(), 'records': [{'student_id': 1, 'status': 'present', 'id': 8}]}
    assert client.put('/api/v1/attendance', headers=headers, json=attendance).status_code == 422
