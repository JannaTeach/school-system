"""נתיבי ניהול נוכחות"""
from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.attendance import Attendance
from ..models.student import Student
from ..models.academic import Class, TeacherSubject
from ..permissions.decorators import require_min_level

attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')


@attendance_bp.route('/')
@login_required
def index():
    """סקירת נוכחות"""
    selected_date = request.args.get('date', date.today().isoformat())
    class_filter = request.args.get('class_id', '')

    try:
        selected_date_obj = datetime.strptime(selected_date, '%Y-%m-%d').date()
    except ValueError:
        selected_date_obj = date.today()

    classes = Class.query.order_by(Class.name).all()

    # For teachers, filter to their classes
    if current_user.is_teacher:
        my_class_ids = [ts.class_id for ts in
                        TeacherSubject.query.filter_by(teacher_id=current_user.id).all()]
        classes = [c for c in classes if c.id in my_class_ids]

    attendance_data = []
    if class_filter:
        records = Attendance.query.filter_by(
            date=selected_date_obj
        ).join(Student).filter(
            Student.class_id == int(class_filter),
            Student.status == 'active'
        ).all()
        attendance_data = records

    return render_template('attendance/index.html',
                           classes=classes, attendance_data=attendance_data,
                           selected_date=selected_date, class_filter=class_filter)


@attendance_bp.route('/daily/<int:class_id>', methods=['GET', 'POST'])
@login_required
@require_min_level(6)
def daily(class_id):
    """רישום נוכחות יומי לכיתה"""
    cls = Class.query.get_or_404(class_id)
    selected_date = request.args.get('date', date.today().isoformat())

    try:
        selected_date_obj = datetime.strptime(selected_date, '%Y-%m-%d').date()
    except ValueError:
        selected_date_obj = date.today()

    students = Student.query.filter_by(
        class_id=cls.id, status='active'
    ).order_by(Student.last_name, Student.first_name).all()

    if request.method == 'POST':
        for student in students:
            status = request.form.get(f'status_{student.id}', 'present')
            notes = request.form.get(f'notes_{student.id}', '').strip()

            record = Attendance.query.filter_by(
                student_id=student.id,
                date=selected_date_obj,
                schedule_id=None  # Daily attendance (not per-lesson)
            ).first()

            if record:
                record.status = status
                record.notes = notes
            else:
                record = Attendance(
                    student_id=student.id,
                    date=selected_date_obj,
                    status=status,
                    notes=notes,
                    recorded_by=current_user.id
                )
                db.session.add(record)

        try:
            db.session.commit()
            flash('הנוכחות נשמרה בהצלחה', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    # Load existing attendance
    existing = {}
    for record in Attendance.query.filter_by(date=selected_date_obj, schedule_id=None).filter(
        Attendance.student_id.in_([s.id for s in students])
    ).all():
        existing[record.student_id] = record

    return render_template('attendance/daily.html',
                           cls=cls, students=students,
                           existing=existing,
                           selected_date=selected_date)


@attendance_bp.route('/student/<int:student_id>')
@login_required
def student_attendance(student_id):
    """היסטוריית נוכחות תלמיד"""
    student = Student.query.get_or_404(student_id)
    records = Attendance.query.filter_by(
        student_id=student.id
    ).order_by(Attendance.date.desc()).all()

    # Calculate summary
    total = len(records)
    present = sum(1 for r in records if r.status == 'present')
    absent = sum(1 for r in records if r.status == 'absent')
    late = sum(1 for r in records if r.status == 'late')
    excused = sum(1 for r in records if r.status == 'excused')

    summary = {
        'total': total,
        'present': present,
        'absent': absent,
        'late': late,
        'excused': excused,
        'attendance_rate': round(present / total * 100, 1) if total > 0 else 0
    }

    return render_template('attendance/student_attendance.html',
                           student=student, records=records, summary=summary)
