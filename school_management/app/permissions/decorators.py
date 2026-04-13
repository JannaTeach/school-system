"""דקורטורים להרשאות"""
from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def require_role(*role_names):
    """דקורטור שמוודא שלמשתמש יש אחד מהתפקידים הנדרשים"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('יש להתחבר כדי לגשת לעמוד זה', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role.name not in role_names:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def require_min_level(level):
    """דקורטור שמוודא רמת הרשאה מינימלית (מספר נמוך = רמה גבוהה)"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('יש להתחבר כדי לגשת לעמוד זה', 'warning')
                return redirect(url_for('auth.login'))
            if not current_user.has_min_level(level):
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator
