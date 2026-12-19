"""Reset the local development database and create deterministic demo data."""
import random
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User

app = create_app()
random.seed(42)

with app.app_context():
    db.drop_all()
    db.create_all()
    departments = [Department(code=code, name=name) for code, name in [
        ('CSE', 'Computer Science and Engineering'), ('ISE', 'Information Science and Engineering'),
        ('ECE', 'Electronics and Communication'), ('ME', 'Mechanical'), ('CE', 'Civil')]]
    db.session.add_all(departments)
    db.session.add(User(email='admin@sms.test', password_hash=generate_password_hash('Admin@123'), role='admin', display_name='Admin'))
    names = [('Asha', 'Rao'), ('Ravi', 'Kumar'), ('Meera', 'Nair'), ('Arjun', 'Shah'), ('Anika', 'Patel'), ('Vikram', 'Singh'), ('Diya', 'Reddy'), ('Kiran', 'Das'), ('Neha', 'Jain'), ('Aman', 'Gupta'), ('Priya', 'Menon'), ('Rohan', 'Verma'), ('Isha', 'Rao'), ('Kabir', 'Sharma'), ('Ananya', 'Bhat'), ('Dev', 'Kapoor'), ('Sana', 'Khan'), ('Nikhil', 'Joshi'), ('Tara', 'Iyer'), ('Rahul', 'Pillai'), ('Maya', 'Shetty'), ('Aditya', 'Hegde'), ('Pooja', 'Naik'), ('Varun', 'Kumar'), ('Sara', 'Joseph'), ('Akash', 'Rao'), ('Riya', 'Singh'), ('Manav', 'Shah'), ('Aditi', 'Desai'), ('Naveen', 'Reddy')]
    students = []
    student_hash = generate_password_hash('Student@123')
    for index, (first, last) in enumerate(names):
        active = index < 28
        user = User(email=f'{first.lower()}.{last.lower()}@sms.test', password_hash=student_hash, role='student', display_name=f'{first} {last}', is_active=active)
        students.append(Student(user=user, roll_number=f'ST24{index + 1:03}', first_name=first, last_name=last, dob=date(2005, 3, 14), gender=('female' if index % 2 == 0 else 'male'), department=departments[index % 5], semester=index % 6 + 1, admission_year=2024, status='active' if active else 'inactive'))
    courses = [Course(code=f'{prefix}{301 + i:03}', title=title, credits=2 + i % 3, semester=i % 6 + 1, department=departments[i % 5], description='Core college course') for i, (prefix, title) in enumerate([('CS', 'Data Structures'), ('IS', 'Database Systems'), ('EC', 'Digital Electronics'), ('ME', 'Engineering Mechanics'), ('CE', 'Surveying'), ('CS', 'Computer Networks'), ('IS', 'Software Engineering'), ('EC', 'Signals and Systems'), ('ME', 'Thermodynamics'), ('CE', 'Structural Design')])]
    db.session.add_all(students + courses)
    weekdays = []
    day = date.today()
    while len(weekdays) < 12:
        if day.weekday() < 5:
            weekdays.append(day)
        day -= timedelta(days=1)
    for student_index, student in enumerate(students[:28]):
        preferred = [c for c in courses if c.department == student.department and c.semester == student.semester]
        rest = [c for c in courses if c not in preferred]
        random.shuffle(rest)
        for course in (preferred + rest)[:random.randint(3, 5)]:
            enrollment = Enrollment(student=student, course=course)
            db.session.add(enrollment)
            for day in weekdays:
                db.session.add(Attendance(enrollment=enrollment, date=day, status='present' if random.random() < (0.55 if student_index % 7 == 0 else 0.83) else 'absent'))
            db.session.add(Mark(enrollment=enrollment, exam_type='internal_1', max_marks=25, obtained_marks=random.randint(8, 25)))
            if random.random() < 0.5:
                db.session.add(Mark(enrollment=enrollment, exam_type='internal_2', max_marks=25, obtained_marks=random.randint(8, 25)))
    db.session.commit()
    print('Demo database created. Admin: admin@sms.test / Admin@123; student: asha.rao@sms.test / Student@123')
