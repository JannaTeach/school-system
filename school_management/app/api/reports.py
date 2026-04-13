"""נתיבי דוחות"""
from flask import Blueprint, render_template
from flask_login import login_required
from ..extensions import db
from ..models.student import Student
from ..models.academic import Class, GradeLevel, Subject
from ..models.grade import GradeRecord, Exam
from ..models.attendance import Attendance
from ..permissions.decorators import require_min_level
from sqlalchemy import func

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
@login_required
@require_min_level(6)
def index():
    """דף דוחות ראשי"""
    return render_template('reports/index.html')


@reports_bp.route('/school')
@login_required
@require_min_level(3)
def school_summary():
    """סיכום כללי של בית הספר"""
    total_students = Student.query.filter_by(status='active').count()
    total_classes = Class.query.count()

    # Average grades per subject
    subject_averages = db.session.query(
        Subject.name,
        func.avg(GradeRecord.score).label('avg_score'),
        func.count(GradeRecord.id).label('count')
    ).join(Exam, GradeRecord.exam_id == Exam.id
    ).join(Subject, Exam.subject_id == Subject.id
    ).filter(GradeRecord.is_exempt == False, GradeRecord.score.isnot(None)
    ).group_by(Subject.name).all()

    # Attendance summary
    total_attendance = Attendance.query.count()
    absent_count = Attendance.query.filter_by(status='absent').count()

    return render_template('reports/school_summary.html',
                           total_students=total_students,
                           total_classes=total_classes,
                           subject_averages=subject_averages,
                           total_attendance=total_attendance,
                           absent_count=absent_count)


@reports_bp.route('/class/<int:class_id>')
@login_required
@require_min_level(6)
def class_report(class_id):
    """דוח כיתה"""
    cls = Class.query.get_or_404(class_id)
    students = Student.query.filter_by(
        class_id=cls.id, status='active'
    ).order_by(Student.last_name).all()

    # Gather grades and attendance per student
    student_data = []
    for student in students:
        grades = GradeRecord.query.filter_by(student_id=student.id).filter(
            GradeRecord.score.isnot(None), GradeRecord.is_exempt == False
        ).all()
        avg_grade = sum(g.score for g in grades) / len(grades) if grades else None

        att_total = Attendance.query.filter_by(student_id=student.id).count()
        att_present = Attendance.query.filter_by(student_id=student.id, status='present').count()
        att_rate = round(att_present / att_total * 100, 1) if att_total > 0 else None

        student_data.append({
            'student': student,
            'avg_grade': round(avg_grade, 1) if avg_grade else None,
            'attendance_rate': att_rate,
            'grade_count': len(grades)
        })

    return render_template('reports/class_report.html',
                           cls=cls, student_data=student_data)
