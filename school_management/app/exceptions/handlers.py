"""טיפול שגיאות אחיד לכל האפליקציה"""
from flask import render_template, jsonify, request


def register_error_handlers(app):
    """רישום כל מטפלי השגיאות"""

    @app.errorhandler(400)
    def bad_request(e):
        if _wants_json():
            return jsonify(error='בקשה שגויה', message=str(e)), 400
        return render_template('errors/400.html', error=e), 400

    @app.errorhandler(403)
    def forbidden(e):
        if _wants_json():
            return jsonify(error='אין הרשאה', message='אין לך הרשאה לבצע פעולה זו'), 403
        return render_template('errors/403.html', error=e), 403

    @app.errorhandler(404)
    def not_found(e):
        if _wants_json():
            return jsonify(error='לא נמצא', message='הדף המבוקש לא קיים'), 404
        return render_template('errors/404.html', error=e), 404

    @app.errorhandler(500)
    def internal_error(e):
        from ..extensions import db
        db.session.rollback()
        if _wants_json():
            return jsonify(error='שגיאת שרת', message='אירעה שגיאה פנימית'), 500
        return render_template('errors/500.html', error=e), 500


def _wants_json():
    return (
        request.is_json or
        'application/json' in request.headers.get('Accept', '')
    )
