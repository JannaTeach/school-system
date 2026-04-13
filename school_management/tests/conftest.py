"""הגדרות בדיקות - fixtures משותפות"""
import pytest
from datetime import date
from app import create_app
from app.extensions import db as _db
from app.models.user import User, Role
from app.models.student import Student
from app.models.academic import (
    SchoolYear, Semester, Track, GradeLevel, Class, Subject, TeacherSubject
)
from app.models.grade import Exam, GradeRecord


@pytest.fixture(scope='session')
def app():
    """אפליקציה לבדיקות עם DB זמני בזיכרון.
    ה-app_context נסגר לפני ה-yield כדי למנוע שיתוף flask.g בין בדיקות
    (Flask-Login מאחסן את המשתמש ב-g._login_user ו-g מוגדר ל-app context).
    StaticPool משמש כדי שכל הבקשות יראו את אותו DB בזיכרון.
    """
    app = create_app('testing')
    with app.app_context():
        _db.create_all()
        _seed_base_data()
    # yield ה-app לאחר סגירת ה-context כדי שכל בקשה תנהל context משלה
    yield app
    with app.app_context():
        _db.drop_all()


@pytest.fixture(scope='session')
def db(app):
    """מחזיר את אובייקט ה-db (SQLAlchemy extension)"""
    return _db


@pytest.fixture(scope='function')
def client(app):
    return app.test_client()


# ── helpers לכניסה ──────────────────────────────────────────────────────────

def login(client, email, password='Test1234!'):
    return client.post('/login', data={'email': email, 'password': password},
                       follow_redirects=True)


def logout(client):
    return client.get('/logout', follow_redirects=True)


# ── נתוני בסיס ───────────────────────────────────────────────────────────────

def _seed_base_data():
    """יוצר נתוני בסיס לבדיקות"""
    # תפקידים
    roles_data = [
        ('system_admin', 'מנהלת מערכות', 1),
        ('principal',    'מנהלת',         2),
        ('teacher',      'מורה',          6),
        ('student',      'תלמיד/ה',       7),
        ('parent',       'הורה',          7),
    ]
    roles = {}
    for name, display, level in roles_data:
        role = Role(name=name, display_name=display, level=level)
        _db.session.add(role)
        roles[name] = role
    _db.session.flush()

    # משתמשים
    users = {
        'admin': _make_user('admin@test.com', 'ריבה', 'כהן', roles['system_admin']),
        'principal': _make_user('principal@test.com', 'דנה', 'לוי', roles['principal']),
        'teacher': _make_user('teacher@test.com', 'יוסף', 'מזרחי', roles['teacher']),
        'student_user': _make_user('student@test.com', 'אמיר', 'ברק', roles['student']),
        'parent': _make_user('parent@test.com', 'רחל', 'ברק', roles['parent']),
    }
    for u in users.values():
        _db.session.add(u)
    _db.session.flush()

    # שנת לימודים
    year = SchoolYear(
        name='2025-2026',
        start_date=date(2025, 9, 1),
        end_date=date(2026, 6, 30),
        is_active=True
    )
    _db.session.add(year)
    _db.session.flush()

    semester = Semester(
        school_year_id=year.id,
        name="מחצית א'",
        number=1,
        start_date=date(2025, 9, 1),
        end_date=date(2026, 1, 31)
    )
    _db.session.add(semester)
    _db.session.flush()

    # מסלול, שכבה, כיתה
    track = Track(name='חט"ב', type='middle')
    _db.session.add(track)
    _db.session.flush()

    grade_level = GradeLevel(
        name="שכבה ז'", grade_number=7, track_id=track.id
    )
    _db.session.add(grade_level)
    _db.session.flush()

    class_ = Class(
        name="ז'1",
        grade_level_id=grade_level.id,
        school_year_id=year.id,
        max_students=35
    )
    _db.session.add(class_)
    _db.session.flush()

    # מקצוע
    subject = Subject(name='מתמטיקה', code='MATH', weekly_hours=5)
    _db.session.add(subject)
    _db.session.flush()

    # שיבוץ מורה
    ts = TeacherSubject(
        teacher_id=users['teacher'].id,
        subject_id=subject.id,
        class_id=class_.id,
        school_year_id=year.id,
        weekly_hours=5
    )
    _db.session.add(ts)

    # תלמיד
    student = Student(
        student_id='STU001',
        first_name='אמיר',
        last_name='ברק',
        id_number='123456782',  # ת.ז. תקינה (ספרת ביקורת)
        gender='M',
        class_id=class_.id,
        enrollment_date=date(2025, 9, 1),
        status='active'
    )
    _db.session.add(student)
    _db.session.flush()

    # מבחן
    exam = Exam(
        name='מבחן אמצע',
        subject_id=subject.id,
        class_id=class_.id,
        teacher_id=users['teacher'].id,
        semester_id=semester.id,
        exam_date=date(2025, 11, 15),
        exam_type='test',
        max_score=100.0,
        weight=1.0
    )
    _db.session.add(exam)
    _db.session.flush()

    # ציון
    grade_record = GradeRecord(
        student_id=student.id,
        exam_id=exam.id,
        score=85.0,
        is_exempt=False,
        entered_by=users['teacher'].id
    )
    _db.session.add(grade_record)

    _db.session.commit()


def _make_user(email, first_name, last_name, role):
    u = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        role=role,
        is_active=True
    )
    u.set_password('Test1234!')
    return u
