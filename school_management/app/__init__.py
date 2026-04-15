"""יצירת אפליקציית Flask"""
import os
from flask import Flask
from .config import config
from .extensions import db, login_manager, migrate, csrf


def create_app(config_name='default'):
    """Factory function ליצירת האפליקציה"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # אתחול הרחבות
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # ייבוא מודלים (חשוב לפני יצירת טבלאות)
    from .models import user, student, academic, schedule, attendance, grade, message, incident

    # רישום Blueprints
    from .api.auth import auth_bp
    app.register_blueprint(auth_bp)

    from .api.dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp)

    from .api.students import students_bp
    app.register_blueprint(students_bp)

    from .api.classes import classes_bp
    app.register_blueprint(classes_bp)

    from .api.grades import grades_bp
    app.register_blueprint(grades_bp)

    from .api.attendance_routes import attendance_bp
    app.register_blueprint(attendance_bp)

    from .api.subjects import subjects_bp
    app.register_blueprint(subjects_bp)

    from .api.messages import messages_bp
    app.register_blueprint(messages_bp)

    from .api.reports import reports_bp
    app.register_blueprint(reports_bp)

    from .api.admin import admin_bp
    app.register_blueprint(admin_bp)

    # רישום מטפלי שגיאות
    from .exceptions.handlers import register_error_handlers
    register_error_handlers(app)

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        from .models.user import User
        return db.session.get(User, int(user_id))

    # יצירת טבלאות
    with app.app_context():
        # וידוא שתיקיית instance קיימת (נדרש ב-Render ובסביבות ייצור)
        db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
        if db_uri.startswith('sqlite:///'):
            db_path = db_uri[len('sqlite:///'):]
            if db_path and db_path != ':memory:':
                os.makedirs(os.path.dirname(db_path), exist_ok=True)
        db.create_all()

    return app
