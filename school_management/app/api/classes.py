"""נתיבי ניהול כיתות"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.academic import Class, GradeLevel, SchoolYear, TeacherSubject, Subject
from ..models.student import Student
from ..models.user import User
from ..permissions.decorators import require_min_level

classes_bp = Blueprint('classes', __name__, url_prefix='/classes')


@classes_bp.route('/')
@login_required
def index():
    """רשימת כיתות"""
    grade_filter = request.args.get('grade_level_id', '')
    query = Class.query

    if grade_filter:
        query = query.filter_by(grade_level_id=int(grade_filter))

    classes = query.order_by(Class.name).all()
    grade_levels = GradeLevel.query.order_by(GradeLevel.grade_number).all()

    return render_template('classes/index.html',
                           classes=classes, grade_levels=grade_levels,
                           grade_filter=grade_filter)


@classes_bp.route('/new', methods=['GET', 'POST'])
@login_required
@require_min_level(3)
def create():
    """הוספת כיתה חדשה"""
    if request.method == 'POST':
        active_year = SchoolYear.query.filter_by(is_active=True).first()
        if not active_year:
            flash('אין שנת לימודים פעילה. יש ליצור שנת לימודים קודם.', 'error')
            return redirect(url_for('classes.index'))

        cls = Class(
            name=request.form['name'],
            grade_level_id=int(request.form['grade_level_id']),
            homeroom_teacher_id=int(request.form['homeroom_teacher_id']) if request.form.get('homeroom_teacher_id') else None,
            school_year_id=active_year.id,
            room_number=request.form.get('room_number'),
            max_students=int(request.form.get('max_students', 35))
        )
        db.session.add(cls)
        try:
            db.session.commit()
            flash(f'כיתה {cls.name} נוצרה בהצלחה', 'success')
            return redirect(url_for('classes.show', id=cls.id))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    grade_levels = GradeLevel.query.order_by(GradeLevel.grade_number).all()
    teachers = User.query.join(User.role).filter(
        db.or_(User.role.has(name='teacher'), User.role.has(level__le=6))
    ).order_by(User.last_name).all()

    return render_template('classes/form.html', cls=None,
                           grade_levels=grade_levels, teachers=teachers)


@classes_bp.route('/<int:id>')
@login_required
def show(id):
    """פרטי כיתה"""
    cls = Class.query.get_or_404(id)
    students = Student.query.filter_by(
        class_id=cls.id, status='active'
    ).order_by(Student.last_name, Student.first_name).all()

    teacher_subjects = TeacherSubject.query.filter_by(class_id=cls.id).all()

    return render_template('classes/show.html',
                           cls=cls, students=students,
                           teacher_subjects=teacher_subjects)


@classes_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@require_min_level(3)
def edit(id):
    """עריכת כיתה"""
    cls = Class.query.get_or_404(id)

    if request.method == 'POST':
        cls.name = request.form['name']
        cls.grade_level_id = int(request.form['grade_level_id'])
        cls.homeroom_teacher_id = int(request.form['homeroom_teacher_id']) if request.form.get('homeroom_teacher_id') else None
        cls.room_number = request.form.get('room_number')
        cls.max_students = int(request.form.get('max_students', 35))

        try:
            db.session.commit()
            flash('הכיתה עודכנה בהצלחה', 'success')
            return redirect(url_for('classes.show', id=cls.id))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    grade_levels = GradeLevel.query.order_by(GradeLevel.grade_number).all()
    teachers = User.query.join(User.role).filter(
        db.or_(User.role.has(name='teacher'), User.role.has(level__le=6))
    ).order_by(User.last_name).all()

    return render_template('classes/form.html', cls=cls,
                           grade_levels=grade_levels, teachers=teachers)
