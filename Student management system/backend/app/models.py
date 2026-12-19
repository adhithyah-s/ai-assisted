from datetime import datetime, timezone

from app.extensions import db


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    __table_args__ = (db.CheckConstraint("role IN ('admin', 'student', 'teacher')"),)


class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)


class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    roll_number = db.Column(db.String(15), nullable=False, unique=True, index=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(10))
    address = db.Column(db.String(255))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False, index=True)
    semester = db.Column(db.Integer, nullable=False)
    admission_year = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(10), nullable=False, default='active', index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    user = db.relationship('User', backref=db.backref('student', uselist=False))
    department = db.relationship('Department')
    enrollments = db.relationship('Enrollment', back_populates='student')
    __table_args__ = (db.CheckConstraint("gender IN ('male','female','other')"), db.CheckConstraint('semester BETWEEN 1 AND 8'), db.CheckConstraint("status IN ('active','inactive')"))


class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), nullable=False, unique=True)
    title = db.Column(db.String(100), nullable=False)
    credits = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(500))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    department = db.relationship('Department')
    enrollments = db.relationship('Enrollment', back_populates='course')
    __table_args__ = (db.CheckConstraint('credits BETWEEN 1 AND 6'), db.CheckConstraint('semester BETWEEN 1 AND 8'))


class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enrolled_on = db.Column(db.Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    student = db.relationship('Student', back_populates='enrollments')
    course = db.relationship('Course', back_populates='enrollments')
    attendance = db.relationship('Attendance', cascade='all, delete-orphan', back_populates='enrollment')
    marks = db.relationship('Mark', cascade='all, delete-orphan', back_populates='enrollment')
    __table_args__ = (db.UniqueConstraint('student_id', 'course_id'),)


class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id', ondelete='CASCADE'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)
    enrollment = db.relationship('Enrollment', back_populates='attendance')
    __table_args__ = (db.UniqueConstraint('enrollment_id', 'date'), db.CheckConstraint("status IN ('present','absent')"))


class Mark(db.Model):
    __tablename__ = 'marks'
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey('enrollments.id', ondelete='CASCADE'), nullable=False)
    exam_type = db.Column(db.String(15), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    obtained_marks = db.Column(db.Numeric(5, 2), nullable=False)
    enrollment = db.relationship('Enrollment', back_populates='marks')
    __table_args__ = (db.UniqueConstraint('enrollment_id', 'exam_type'), db.CheckConstraint("exam_type IN ('internal_1','internal_2','assignment','final')"), db.CheckConstraint('max_marks BETWEEN 1 AND 100'), db.CheckConstraint('obtained_marks >= 0 AND obtained_marks <= max_marks'))
