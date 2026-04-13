"""נתיבי ניהול תלמידים"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.student import Student, Guardian, StudentGuardian
from ..models.academic import Class, GradeLevel
from ..models.grade import GradeRecord, Exam
from ..models.attendance import Attendance
from ..permissions.decorators import require_min_level
from ..validators.student_validator import (
    validate_student_form, check_student_id_unique, check_id_number_unique
)

students_bp = Blueprint('students', __name__, url_prefix='/students')


@students_bp.route('/')
@login_required
def index():
    """רשימת תלמידים"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    class_filter = request.args.get('class_id', '', type=str)

    query = Student.query.filter(Student.deleted_at.is_(None))

    if search:
        query = query.filter(
            db.or_(
                Student.first_name.contains(search),
                Student.last_name.contains(search),
                Student.student_id.contains(search)
            )
        )

    if class_filter:
        query = query.filter_by(class_id=int(class_filter))

    # הגבלת scope לפי תפקיד
    if current_user.is_teacher:
        from ..models.academic import TeacherSubject
        my_class_ids = [ts.class_id for ts in
                        TeacherSubject.query.filter_by(teacher_id=current_user.id).all()]
        query = query.filter(Student.class_id.in_(my_class_ids))

    students = query.order_by(Student.last_name, Student.first_name).paginate(
        page=page, per_page=25, error_out=False
    )

    classes = Class.query.order_by(Class.name).all()

    return render_template('students/index.html',
                           students=students, classes=classes,
                           search=search, class_filter=class_filter)


@students_bp.route('/new', methods=['GET', 'POST'])
@login_required
@require_min_level(3)
def create():
    """הוספת תלמיד חדש"""
    classes = Class.query.order_by(Class.name).all()

    if request.method == 'POST':
        result = validate_student_form(request.form)
        if not result['is_valid']:
            for msg in result['errors'].values():
                flash(msg, 'error')
            return render_template('students/form.html', student=None, classes=classes)

        id_number = request.form.get('id_number', '').strip() or None

        dup = check_student_id_unique(request.form['student_id'].strip())
        if dup:
            flash(dup, 'error')
            return render_template('students/form.html', student=None, classes=classes)

        dup_id = check_id_number_unique(id_number)
        if dup_id:
            flash(dup_id, 'error')
            return render_template('students/form.html', student=None, classes=classes)

        student = Student(
            student_id=request.form['student_id'].strip(),
            first_name=request.form['first_name'].strip(),
            last_name=request.form['last_name'].strip(),
            id_number=id_number,
            gender=request.form.get('gender') or None,
            class_id=int(request.form['class_id']) if request.form.get('class_id') else None,
            address=request.form.get('address'),
            special_needs=bool(request.form.get('special_needs')),
            enrollment_date=datetime.utcnow().date(),
            status='active'
        )

        dob = request.form.get('date_of_birth', '').strip()
        if dob:
            student.date_of_birth = datetime.strptime(dob, '%Y-%m-%d').date()

        db.session.add(student)
        try:
            db.session.commit()
            flash(f'התלמיד/ה {student.full_name} נוסף/ה בהצלחה', 'success')
            return redirect(url_for('students.show', id=student.id))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה בהוספת תלמיד: {str(e)}', 'error')

    return render_template('students/form.html', student=None, classes=classes)


@students_bp.route('/<int:id>')
@login_required
def show(id):
    """פרופיל תלמיד"""
    student = Student.query.get_or_404(id)

    recent_grades = GradeRecord.query.filter_by(
        student_id=student.id
    ).order_by(GradeRecord.entered_at.desc()).limit(10).all()

    recent_attendance = Attendance.query.filter_by(
        student_id=student.id
    ).order_by(Attendance.date.desc()).limit(10).all()

    guardians = StudentGuardian.query.filter_by(student_id=student.id).all()

    return render_template('students/show.html',
                           student=student,
                           recent_grades=recent_grades,
                           recent_attendance=recent_attendance,
                           guardians=guardians)


@students_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@require_min_level(3)
def edit(id):
    """עריכת תלמיד"""
    student = Student.query.get_or_404(id)
    classes = Class.query.order_by(Class.name).all()

    if request.method == 'POST':
        result = validate_student_form(request.form, existing_student=student)
        if not result['is_valid']:
            for msg in result['errors'].values():
                flash(msg, 'error')
            return render_template('students/form.html', student=student, classes=classes)

        id_number = request.form.get('id_number', '').strip() or None

        dup_id = check_id_number_unique(id_number, existing_student=student)
        if dup_id:
            flash(dup_id, 'error')
            return render_template('students/form.html', student=student, classes=classes)

        student.first_name = request.form['first_name'].strip()
        student.last_name = request.form['last_name'].strip()
        student.id_number = id_number
        student.gender = request.form.get('gender') or None
        student.class_id = int(request.form['class_id']) if request.form.get('class_id') else None
        student.address = request.form.get('address')
        student.special_needs = bool(request.form.get('special_needs'))
        student.status = request.form.get('status', 'active')

        dob = request.form.get('date_of_birth', '').strip()
        if dob:
            student.date_of_birth = datetime.strptime(dob, '%Y-%m-%d').date()

        try:
            db.session.commit()
            flash('פרטי התלמיד/ה עודכנו בהצלחה', 'success')
            return redirect(url_for('students.show', id=student.id))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה בעדכון: {str(e)}', 'error')

    return render_template('students/form.html', student=student, classes=classes)


@students_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@require_min_level(2)
def delete(id):
    """מחיקה רכה של תלמיד"""
    student = Student.query.get_or_404(id)
    student.deleted_at = datetime.utcnow()
    student.status = 'inactive'
    db.session.commit()
    flash(f'התלמיד/ה {student.full_name} הוסר/ה מהמערכת', 'success')
    return redirect(url_for('students.index'))
