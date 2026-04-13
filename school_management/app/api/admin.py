"""נתיבי ניהול מערכת"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ..extensions import db
from ..models.user import User, Role
from ..models.academic import SchoolYear, Semester, Track, GradeLevel
from ..models.incident import AuditLog
from ..permissions.decorators import require_min_level, require_role

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
@login_required
@require_min_level(3)
def index():
    """דף ניהול ראשי"""
    return render_template('dashboard/admin.html')


@admin_bp.route('/users')
@login_required
@require_min_level(2)
def users():
    """ניהול משתמשים"""
    users = User.query.filter(User.deleted_at.is_(None)).order_by(User.last_name).all()
    return render_template('dashboard/users.html', users=users)


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@login_required
@require_min_level(2)
def create_user():
    """הוספת משתמש"""
    if request.method == 'POST':
        user = User(
            email=request.form['email'],
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            phone=request.form.get('phone'),
            role_id=int(request.form['role_id']),
            is_active=True
        )
        user.set_password(request.form['password'])
        db.session.add(user)
        try:
            db.session.commit()
            flash(f'המשתמש {user.full_name} נוצר בהצלחה', 'success')
            return redirect(url_for('admin.users'))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    roles = Role.query.order_by(Role.level).all()
    return render_template('dashboard/user_form.html', user=None, roles=roles)


@admin_bp.route('/users/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@require_min_level(2)
def edit_user(id):
    """עריכת משתמש"""
    user = User.query.get_or_404(id)

    if request.method == 'POST':
        user.first_name = request.form['first_name']
        user.last_name = request.form['last_name']
        user.email = request.form['email']
        user.phone = request.form.get('phone')
        user.role_id = int(request.form['role_id'])
        user.is_active = bool(request.form.get('is_active'))

        new_password = request.form.get('new_password')
        if new_password:
            user.set_password(new_password)

        try:
            db.session.commit()
            flash('המשתמש עודכן בהצלחה', 'success')
            return redirect(url_for('admin.users'))
        except Exception as e:
            db.session.rollback()
            flash(f'שגיאה: {str(e)}', 'error')

    roles = Role.query.order_by(Role.level).all()
    return render_template('dashboard/user_form.html', user=user, roles=roles)


@admin_bp.route('/school-years')
@login_required
@require_min_level(2)
def school_years():
    """ניהול שנות לימודים"""
    years = SchoolYear.query.order_by(SchoolYear.start_date.desc()).all()
    return render_template('dashboard/school_years.html', years=years)


@admin_bp.route('/audit-log')
@login_required
@require_role('system_admin')
def audit_log():
    """יומן פעולות"""
    page = request.args.get('page', 1, type=int)
    logs = AuditLog.query.order_by(
        AuditLog.timestamp.desc()
    ).paginate(page=page, per_page=50, error_out=False)

    return render_template('dashboard/audit_log.html', logs=logs)
