"""נתיבי אימות: התחברות, התנתקות, שינוי סיסמה"""
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from ..extensions import db
from ..models.user import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """דף התחברות"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            flash('יש למלא אימייל וסיסמה', 'error')
            return render_template('auth/login.html')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password) and user.is_active and user.deleted_at is None:
            login_user(user, remember=request.form.get('remember'))
            user.last_login = datetime.utcnow()
            db.session.commit()
            next_page = request.args.get('next')
            flash(f'שלום {user.first_name}!', 'success')
            return redirect(next_page or url_for('dashboard.index'))
        else:
            flash('אימייל או סיסמה שגויים', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """התנתקות"""
    logout_user()
    flash('התנתקת בהצלחה', 'success')
    return redirect(url_for('auth.login'))


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """שינוי סיסמה"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not current_user.check_password(current_password):
            flash('הסיסמה הנוכחית שגויה', 'error')
        elif len(new_password) < 6:
            flash('הסיסמה החדשה חייבת להכיל לפחות 6 תווים', 'error')
        elif new_password != confirm_password:
            flash('הסיסמאות החדשות אינן תואמות', 'error')
        else:
            current_user.set_password(new_password)
            db.session.commit()
            flash('הסיסמה שונתה בהצלחה', 'success')
            return redirect(url_for('dashboard.index'))

    return render_template('auth/change_password.html')
