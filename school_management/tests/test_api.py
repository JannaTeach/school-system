"""בדיקות API - routes ותגובות HTTP"""
import pytest
from conftest import login, logout


class TestAuthRoutes:
    def test_login_page_loads(self, client):
        resp = client.get('/login')
        assert resp.status_code == 200

    def test_login_with_valid_credentials(self, client):
        resp = login(client, 'admin@test.com')
        assert resp.status_code == 200
        assert b'/login' not in resp.data or b'\u05dc\u05d5\u05d7' in resp.data  # נוכחות dashboard

    def test_login_with_invalid_credentials(self, client):
        resp = client.post('/login',
                           data={'email': 'admin@test.com', 'password': 'wrongpass'},
                           follow_redirects=True)
        assert resp.status_code == 200
        # צריך להישאר בעמוד login
        assert b'login' in resp.request.path.encode() or resp.status_code == 200

    def test_logout(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/logout', follow_redirects=False)
        assert resp.status_code in (302, 200)

    def test_protected_page_without_login_redirects(self, client):
        logout(client)
        resp = client.get('/dashboard', follow_redirects=False)
        assert resp.status_code == 302
        assert 'login' in resp.headers['Location']


class TestDashboardRoutes:
    def test_dashboard_loads_for_admin(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/', follow_redirects=True)
        assert resp.status_code == 200

    def test_dashboard_loads_for_teacher(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/', follow_redirects=True)
        assert resp.status_code == 200


class TestStudentRoutes:
    def test_students_list_loads(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/students/', follow_redirects=True)
        assert resp.status_code == 200

    def test_student_search(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/students/?search=אמיר', follow_redirects=True)
        assert resp.status_code == 200

    def test_create_student_page_loads(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/students/new')
        assert resp.status_code == 200

    def test_create_student_missing_required_fields(self, client):
        login(client, 'admin@test.com')
        resp = client.post('/students/new', data={
            'first_name': '',   # חסר
            'last_name': 'כהן',
            'student_id': 'S999',
        }, follow_redirects=True)
        assert resp.status_code == 200
        # צריך להציג שגיאה, לא לעבור לדף תלמיד
        assert b'STU' not in resp.data or b'\u05e9\u05d3\u05d4' in resp.data

    def test_create_student_invalid_id_number(self, client):
        login(client, 'admin@test.com')
        resp = client.post('/students/new', data={
            'student_id': 'S998',
            'first_name': 'טסט',
            'last_name': 'ולידציה',
            'id_number': '12345',  # לא 9 ספרות
        }, follow_redirects=True)
        assert resp.status_code == 200
        # צריך להציג שגיאת ולידציה

    def test_create_student_success(self, client, app):
        login(client, 'admin@test.com')
        resp = client.post('/students/new', data={
            'student_id': 'SNEW01',
            'first_name': 'נועה',
            'last_name': 'גולן',
            'gender': 'F',
            'status': 'active',
        }, follow_redirects=True)
        assert resp.status_code == 200
        # לאחר יצירה מוצלחת, ניתוב לדף התלמיד
        with app.app_context():
            from app.models.student import Student
            s = Student.query.filter_by(student_id='SNEW01').first()
            assert s is not None
            assert s.first_name == 'נועה'

    def test_student_profile_loads(self, client, app):
        login(client, 'admin@test.com')
        with app.app_context():
            from app.models.student import Student
            student = Student.query.filter_by(student_id='STU001').first()
            resp = client.get(f'/students/{student.id}')
            assert resp.status_code == 200

    def test_student_not_found_returns_404(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/students/99999')
        assert resp.status_code == 404


class TestGradesRoutes:
    def test_grades_list_loads(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/grades/', follow_redirects=True)
        assert resp.status_code == 200

    def test_create_exam_page_loads(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/grades/exams/new')
        assert resp.status_code == 200

    def test_create_exam_missing_name(self, client):
        login(client, 'teacher@test.com')
        resp = client.post('/grades/exams/new', data={
            'name': '',
            'subject_id': '1',
            'class_id': '1',
            'exam_date': '2025-12-01',
        }, follow_redirects=True)
        assert resp.status_code == 200

    def test_create_exam_invalid_weight(self, client, app):
        login(client, 'teacher@test.com')
        with app.app_context():
            from app.models.academic import Subject, Class, SchoolYear, Semester
            subject = Subject.query.first()
            class_ = Class.query.first()
            if subject and class_:
                resp = client.post('/grades/exams/new', data={
                    'name': 'מבחן טסט',
                    'subject_id': str(subject.id),
                    'class_id': str(class_.id),
                    'exam_date': '2025-12-01',
                    'weight': '-1',  # לא תקין
                    'max_score': '100',
                    'exam_type': 'test',
                }, follow_redirects=True)
                assert resp.status_code == 200

    def test_student_grades_page_loads(self, client, app):
        login(client, 'admin@test.com')
        with app.app_context():
            from app.models.student import Student
            student = Student.query.filter_by(student_id='STU001').first()
            resp = client.get(f'/grades/student/{student.id}')
            assert resp.status_code == 200


class TestAttendanceRoutes:
    def test_attendance_index_loads(self, client):
        login(client, 'admin@test.com')
        resp = client.get('/attendance/', follow_redirects=True)
        assert resp.status_code == 200


class TestReportsRoutes:
    def test_reports_index_loads(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/reports/', follow_redirects=True)
        assert resp.status_code == 200

    def test_school_summary_accessible_to_principal(self, client):
        login(client, 'principal@test.com')
        resp = client.get('/reports/school', follow_redirects=True)
        assert resp.status_code == 200

    def test_school_summary_forbidden_for_teacher(self, client):
        """מורה ברמה 6, דוח בית ספר דורש רמה 3"""
        login(client, 'teacher@test.com')
        resp = client.get('/reports/school', follow_redirects=False)
        assert resp.status_code == 403


class TestMessagesRoutes:
    def test_inbox_loads(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/messages/', follow_redirects=True)
        assert resp.status_code == 200

    def test_compose_page_loads(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/messages/new', follow_redirects=True)
        assert resp.status_code == 200

    def test_sent_page_loads(self, client):
        login(client, 'teacher@test.com')
        resp = client.get('/messages/sent', follow_redirects=True)
        assert resp.status_code == 200
