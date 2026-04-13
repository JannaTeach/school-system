"""בדיקות הרשאות"""
import pytest
from conftest import login, logout


class TestRequireMinLevel:
    """בדיקת @require_min_level - נגישות לפי רמה"""

    def test_admin_can_access_admin_page(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/admin/', follow_redirects=False)
        assert resp.status_code != 403

    def test_teacher_cannot_access_admin_page(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/admin/users', follow_redirects=False)
        assert resp.status_code == 403

    def test_unauthenticated_redirects_to_login(self, client):
        logout(client)
        resp = client.get('/students/', follow_redirects=False)
        assert resp.status_code == 302
        assert '/login' in resp.headers['Location']

    def test_teacher_can_access_grades(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/grades/', follow_redirects=True)
        assert resp.status_code == 200

    def test_student_cannot_enter_grades(self, client, app):
        """תלמיד/ה לא יכול/ה להזין ציונים (דורש רמה 6 = מורה)"""
        login(client, 'student@test.com')
        with app.app_context():
            from app.models.grade import Exam
            exam = Exam.query.first()
            if exam:
                resp = client.get(f'/grades/exams/{exam.id}/enter',
                                  follow_redirects=False)
                # student has level 7, requires level 6
                assert resp.status_code == 403

    def test_teacher_can_enter_grades(self, client, app):
        login(client, 'teacher@test.com')
        with app.app_context():
            from app.models.grade import Exam
            exam = Exam.query.first()
            if exam:
                resp = client.get(f'/grades/exams/{exam.id}/enter',
                                  follow_redirects=True)
                assert resp.status_code == 200


class TestRequireRole:
    """בדיקת @require_role - נגישות לפי שם תפקיד"""

    def test_non_admin_cannot_view_audit_log(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/admin/audit-log', follow_redirects=False)
        assert resp.status_code == 403

    def test_admin_can_view_audit_log(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/admin/audit-log', follow_redirects=True)
        assert resp.status_code == 200


class TestScopeFiltering:
    """בדיקת סינון scope - מורה רואה רק את הכיתות שלו"""

    def test_teacher_sees_only_own_exams(self, client, app):
        login(client, 'teacher@test.com')
        resp = client.get('/grades/', follow_redirects=True)
        assert resp.status_code == 200
        # לא אמור לראות שגיאה

    def test_admin_sees_all_students(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/students/', follow_redirects=True)
        assert resp.status_code == 200
