"""בדיקות מודלים"""
import pytest
from datetime import date
from app.models.user import User, Role
from app.models.student import Student
from app.models.grade import Exam, GradeRecord
from app.models.attendance import Attendance


class TestUserModel:
    def test_full_name(self, app):
        with app.app_context():
            user = User.query.filter_by(email='teacher@test.com').first()
            assert user.full_name == 'יוסף מזרחי'

    def test_password_hashing(self, app):
        with app.app_context():
            user = User.query.filter_by(email='admin@test.com').first()
            assert user.check_password('Test1234!')
            assert not user.check_password('wrongpassword')

    def test_has_min_level(self, app):
        with app.app_context():
            admin = User.query.filter_by(email='admin@test.com').first()
            teacher = User.query.filter_by(email='teacher@test.com').first()
            # admin level=1, teacher level=6
            assert admin.has_min_level(1)
            assert admin.has_min_level(6)
            assert teacher.has_min_level(6)
            assert not teacher.has_min_level(1)

    def test_is_admin_property(self, app):
        with app.app_context():
            admin = User.query.filter_by(email='admin@test.com').first()
            teacher = User.query.filter_by(email='teacher@test.com').first()
            assert admin.is_admin
            assert not teacher.is_admin

    def test_is_teacher_property(self, app):
        with app.app_context():
            teacher = User.query.filter_by(email='teacher@test.com').first()
            admin = User.query.filter_by(email='admin@test.com').first()
            assert teacher.is_teacher
            assert not admin.is_teacher

    def test_repr(self, app):
        with app.app_context():
            user = User.query.filter_by(email='admin@test.com').first()
            assert 'admin@test.com' in repr(user)


class TestStudentModel:
    def test_full_name(self, app):
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            assert student.full_name == 'אמיר ברק'

    def test_is_active(self, app):
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            assert student.is_active
            assert student.status == 'active'
            assert student.deleted_at is None

    def test_repr(self, app):
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            assert 'STU001' in repr(student)

    def test_student_has_class(self, app):
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            assert student.current_class is not None
            assert student.current_class.name == "ז'1"


class TestExamModel:
    def test_exam_type_display(self, app):
        with app.app_context():
            exam = Exam.query.filter_by(name='מבחן אמצע').first()
            assert exam.exam_type_display == 'מבחן'

    def test_average_score(self, app):
        with app.app_context():
            exam = Exam.query.filter_by(name='מבחן אמצע').first()
            # יש ציון אחד: 85
            assert exam.average_score == 85.0

    def test_repr(self, app):
        with app.app_context():
            exam = Exam.query.filter_by(name='מבחן אמצע').first()
            assert 'מבחן אמצע' in repr(exam)


class TestGradeRecord:
    def test_grade_record_exists(self, app):
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            exam = Exam.query.filter_by(name='מבחן אמצע').first()
            record = GradeRecord.query.filter_by(
                student_id=student.id, exam_id=exam.id
            ).first()
            assert record is not None
            assert record.score == 85.0
            assert not record.is_exempt

    def test_unique_constraint(self, app, db):
        """לא ניתן לשמור שני ציונים לאותו תלמיד ומבחן"""
        with app.app_context():
            student = Student.query.filter_by(student_id='STU001').first()
            exam = Exam.query.filter_by(name='מבחן אמצע').first()

            duplicate = GradeRecord(
                student_id=student.id,
                exam_id=exam.id,
                score=90.0,
                is_exempt=False,
                entered_by=student.id
            )
            db.session.add(duplicate)
            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()
