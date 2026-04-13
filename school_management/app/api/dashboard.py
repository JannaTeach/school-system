"""דשבורד - לוח מחוונים לפי תפקיד"""
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from ..extensions import db
from ..models.student import Student
from ..models.academic import Class, Subject, TeacherSubject
from ..models.attendance import Attendance
from ..models.grade import GradeRecord, Exam
from ..models.message import Notification
from sqlalchemy import func
from datetime import date

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    """דשבורד ראשי - מרונדר לפי תפקיד"""
    role_name = current_user.role.name

    # נתונים כלליים
    unread_notifications = Notification.query.filter_by(
        user_id=current_user.id, is_read=False
    ).count()

    context = {
        'unread_notifications': unread_notifications,
    }

    if role_name in ('system_admin', 'principal', 'vice_principal'):
        # דשבורד מנהלים
        context['total_students'] = Student.query.filter_by(status='active').count()
        context['total_classes'] = Class.query.count()
        context['total_teachers'] = db.session.query(func.count()).select_from(
            db.session.query(TeacherSubject.teacher_id).distinct().subquery()
        ).scalar() or 0
        context['today_absences'] = Attendance.query.filter_by(
            date=date.today(), status='absent'
        ).count()
        context['recent_exams'] = Exam.query.order_by(Exam.exam_date.desc()).limit(5).all()

    elif role_name == 'teacher':
        # דשבורד מורה
        teacher_subjects = TeacherSubject.query.filter_by(
            teacher_id=current_user.id
        ).all()
        context['my_classes'] = teacher_subjects
        class_ids = [ts.class_id for ts in teacher_subjects]
        context['my_student_count'] = Student.query.filter(
            Student.class_id.in_(class_ids),
            Student.status == 'active'
        ).count() if class_ids else 0
        context['my_exams'] = Exam.query.filter_by(
            teacher_id=current_user.id
        ).order_by(Exam.exam_date.desc()).limit(5).all()

    elif role_name == 'student':
        # דשבורד תלמיד
        student = Student.query.filter_by(user_id=current_user.id).first()
        if student:
            context['student'] = student
            context['my_grades'] = GradeRecord.query.filter_by(
                student_id=student.id
            ).order_by(GradeRecord.entered_at.desc()).limit(10).all()
            context['my_attendance'] = Attendance.query.filter_by(
                student_id=student.id
            ).order_by(Attendance.date.desc()).limit(10).all()

    elif role_name == 'parent':
        # דשבורד הורה - placeholder
        context['children'] = []

    return render_template('dashboard/index.html', **context)
