"""נתיבי ניהול ציונים ומבחנים"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from ..extensions import db
from ..models.grade import Exam, GradeRecord
from ..models.student import Student
from ..models.academic import Class, Subject, TeacherSubject, Semester, SchoolYear
from ..permissions.decorators import require_min_level
from ..validators.grade_validator import validate_exam_form, validate_all_grades

grades_bp = Blueprint('grades', __name__, url_prefix='/grades')


@grades_bp.route('/')
@login_required
def index():
    """רשימת מבחנים"""
    class_filter = request.args.get('class_id', '')
    subject_filter = request.args.get('subject_id', '')

    query = Exam.query

    if class_filter:
        query = query.filter_by(class_id=int(class_filter))
    if subject_filter:
        query = query.filter_by(subject_id=int(subject_filter))

    # Scope filtering for teachers
    if current_user.is_teacher:
        query = query.filter_by(teacher_id=current_user.id)

    exams = query.order_by(Exam.exam_date.desc()).all()
    classes = Class.query.order_by(Class.name).all()
    subjects = Subject.query.order_by(Subject.name).all()

    return render_template('grades/index.html',
                           exams=exams, classes=classes, subjects=subjects,
                           class_filter=class_filter, subject_filter=subject_filter)


@grades_bp.route('/exams/new', methods=['GET', 'POST'])
@login_required
@require_min_level(6)
def create_exam():
    """יצירת מבחן חדש"""
    if request.method == 'POST':
        result = validate_exam_form(request.form)
        if not result['is_valid']:
            for msg in result['errors'].values():
                flash(msg, 'error')
            classes = Class.query.order_by(Class.name).all()
            subjects = Subject.query.order_by(Subject.name).all()
            return render_template('grades/exam_form.html',
                                   exam=None, classes=classes, subjects=subjects)

        active_year = SchoolYear.query.filter_by(is_active=True).first()
        semester = None
        if active_year:
            semester = Semester.query.filter_by(school_year_id=active_year.id).first()

        if not semester:
            flash('אין מחצית פעילה. יש להגדיר שנת לימודים ומחציות.', 'error')
            return redirect(url_for('grades.index'))

        exam = Exam(
            name=request.form['name'].strip(),
            subject_id=int(request.form['subject_id']),
            class_id=int(request.form['class_id']),
            teacher_id=current_user.id,
            semester_id=semester.id,
            exam_date=datetime.strptime(request.form['exam_date'], '%Y-%m-%d').date(),
            exam_type=request.form.get('exam_type', 'test'),
            max_score=float(request.form.get('max_score', 100)),
            weight=float(request.form.get('weight', 1.0))
        )
        db.session.add(exam)
        try:
            db.session.commit()
            flash(f'המבחן "{exam.name}" נוצר בהצלחה', 'success')
            return redirect(url_for('grades.enter_grades', exam_id=exam.id))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    classes = Class.query.order_by(Class.name).all()
    subjects = Subject.query.order_by(Subject.name).all()

    # For teachers, filter to their assigned classes/subjects
    if current_user.is_teacher:
        ts_list = TeacherSubject.query.filter_by(teacher_id=current_user.id).all()
        class_ids = list(set(ts.class_id for ts in ts_list))
        subject_ids = list(set(ts.subject_id for ts in ts_list))
        classes = Class.query.filter(Class.id.in_(class_ids)).order_by(Class.name).all()
        subjects = Subject.query.filter(Subject.id.in_(subject_ids)).order_by(Subject.name).all()

    return render_template('grades/exam_form.html',
                           exam=None, classes=classes, subjects=subjects)


@grades_bp.route('/exams/<int:exam_id>/enter', methods=['GET', 'POST'])
@login_required
@require_min_level(6)
def enter_grades(exam_id):
    """הזנת ציונים למבחן"""
    exam = Exam.query.get_or_404(exam_id)
    students = Student.query.filter_by(
        class_id=exam.class_id, status='active'
    ).order_by(Student.last_name, Student.first_name).all()

    if request.method == 'POST':
        grade_result = validate_all_grades(students, request.form, exam.max_score)
        if not grade_result['is_valid']:
            for msg in grade_result['errors'].values():
                flash(msg, 'error')
            existing_grades = {}
            for record in GradeRecord.query.filter_by(exam_id=exam.id).all():
                existing_grades[record.student_id] = record
            return render_template('grades/enter_grades.html',
                                   exam=exam, students=students,
                                   existing_grades=existing_grades)

        for student in students:
            score = grade_result['grades'].get(student.id)
            is_exempt = bool(request.form.get(f'exempt_{student.id}'))
            notes = request.form.get(f'notes_{student.id}', '').strip()

            record = GradeRecord.query.filter_by(
                student_id=student.id, exam_id=exam.id
            ).first()

            if record:
                record.score = score
                record.is_exempt = is_exempt
                record.notes = notes
                record.updated_at = datetime.utcnow()
            else:
                if score is not None or is_exempt:
                    record = GradeRecord(
                        student_id=student.id,
                        exam_id=exam.id,
                        score=score,
                        is_exempt=is_exempt,
                        notes=notes,
                        entered_by=current_user.id
                    )
                    db.session.add(record)

        try:
            db.session.commit()
            flash('הציונים נשמרו בהצלחה', 'success')
            return redirect(url_for('grades.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה בשמירה: {str(e)}', 'error')

    # Load existing grades
    existing_grades = {}
    for record in GradeRecord.query.filter_by(exam_id=exam.id).all():
        existing_grades[record.student_id] = record

    return render_template('grades/enter_grades.html',
                           exam=exam, students=students,
                           existing_grades=existing_grades)


@grades_bp.route('/student/<int:student_id>')
@login_required
def student_grades(student_id):
    """ציוני תלמיד"""
    student = Student.query.get_or_404(student_id)
    grades = GradeRecord.query.filter_by(
        student_id=student.id
    ).join(Exam).order_by(Exam.exam_date.desc()).all()

    return render_template('grades/student_grades.html',
                           student=student, grades=grades)
