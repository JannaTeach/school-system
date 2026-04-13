"""מודלים: שנות לימודים, שכבות, כיתות, מקצועות"""
from datetime import datetime
from ..extensions import db


class SchoolYear(db.Model):
    """שנות לימודים"""
    __tablename__ = 'school_years'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(9), nullable=False)  # "2025-2026"
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=False)

    semesters = db.relationship('Semester', backref='school_year', lazy='dynamic')
    classes = db.relationship('Class', backref='school_year', lazy='dynamic')

    def __repr__(self):
        return f'<SchoolYear {self.name}>'


class Semester(db.Model):
    """מחציות"""
    __tablename__ = 'semesters'

    id = db.Column(db.Integer, primary_key=True)
    school_year_id = db.Column(db.Integer, db.ForeignKey('school_years.id'), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    number = db.Column(db.Integer, nullable=False)  # 1 or 2
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    exams = db.relationship('Exam', backref='semester', lazy='dynamic')

    def __repr__(self):
        return f'<Semester {self.name}>'


class Track(db.Model):
    """חטיבות (חט"ב / תיכון)"""
    __tablename__ = 'tracks'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'middle' or 'high'
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    grade_levels = db.relationship('GradeLevel', backref='track', lazy='dynamic')
    manager = db.relationship('User', foreign_keys=[manager_id])

    def __repr__(self):
        return f'<Track {self.name}>'


class GradeLevel(db.Model):
    """שכבות (ז' עד יב')"""
    __tablename__ = 'grade_levels'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False)
    grade_number = db.Column(db.Integer, nullable=False)  # 7-12
    track_id = db.Column(db.Integer, db.ForeignKey('tracks.id'), nullable=False)
    coordinator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    classes = db.relationship('Class', backref='grade_level', lazy='dynamic')
    coordinator = db.relationship('User', foreign_keys=[coordinator_id])

    def __repr__(self):
        return f'<GradeLevel {self.name}>'


class Class(db.Model):
    """כיתות (ז'1, ז'2...)"""
    __tablename__ = 'classes'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable=False)
    grade_level_id = db.Column(db.Integer, db.ForeignKey('grade_levels.id'), nullable=False)
    homeroom_teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    school_year_id = db.Column(db.Integer, db.ForeignKey('school_years.id'), nullable=False)
    room_number = db.Column(db.String(10))
    max_students = db.Column(db.Integer, default=35)

    students = db.relationship('Student', backref='current_class', lazy='dynamic')
    homeroom_teacher = db.relationship('User', foreign_keys=[homeroom_teacher_id])
    teacher_subjects = db.relationship('TeacherSubject', backref='class_', lazy='dynamic')

    @property
    def student_count(self):
        return self.students.filter_by(status='active').count()

    def __repr__(self):
        return f'<Class {self.name}>'


class Subject(db.Model):
    """מקצועות"""
    __tablename__ = 'subjects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True)
    weekly_hours = db.Column(db.Integer)
    is_bagrut = db.Column(db.Boolean, default=False)
    bagrut_units = db.Column(db.Integer, nullable=True)  # 1-5
    coordinator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    track_id = db.Column(db.Integer, db.ForeignKey('tracks.id'), nullable=True)

    coordinator = db.relationship('User', foreign_keys=[coordinator_id])
    teacher_subjects = db.relationship('TeacherSubject', backref='subject', lazy='dynamic')
    exams = db.relationship('Exam', backref='subject', lazy='dynamic')

    def __repr__(self):
        return f'<Subject {self.name}>'


class Period(db.Model):
    """שעות ביום"""
    __tablename__ = 'periods'

    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    name = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    is_break = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f'<Period {self.name}>'


class TeacherSubject(db.Model):
    """שיבוץ מורה-מקצוע-כיתה"""
    __tablename__ = 'teacher_subjects'

    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    school_year_id = db.Column(db.Integer, db.ForeignKey('school_years.id'), nullable=False)
    weekly_hours = db.Column(db.Integer)

    teacher = db.relationship('User', foreign_keys=[teacher_id])
    schedules = db.relationship('Schedule', backref='teacher_subject', lazy='dynamic')

    def __repr__(self):
        return f'<TeacherSubject {self.teacher_id}-{self.subject_id}-{self.class_id}>'
