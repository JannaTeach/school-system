"""נתיבי ניהול מקצועות"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from ..extensions import db
from ..models.academic import Subject, Track
from ..permissions.decorators import require_min_level

subjects_bp = Blueprint('subjects', __name__, url_prefix='/subjects')


@subjects_bp.route('/')
@login_required
def index():
    """רשימת מקצועות"""
    subjects = Subject.query.order_by(Subject.name).all()
    return render_template('subjects/index.html', subjects=subjects)


@subjects_bp.route('/new', methods=['GET', 'POST'])
@login_required
@require_min_level(3)
def create():
    """הוספת מקצוע"""
    if request.method == 'POST':
        subject = Subject(
            name=request.form['name'],
            code=request.form.get('code') or None,
            weekly_hours=int(request.form.get('weekly_hours', 0)) or None,
            is_bagrut=bool(request.form.get('is_bagrut')),
            bagrut_units=int(request.form.get('bagrut_units', 0)) or None,
        )
        db.session.add(subject)
        try:
            db.session.commit()
            flash(f'מקצוע "{subject.name}" נוסף בהצלחה', 'success')
            return redirect(url_for('subjects.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    return render_template('subjects/form.html', subject=None)
