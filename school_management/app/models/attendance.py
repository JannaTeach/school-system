"""מודל: נוכחות"""
from datetime import datetime
from ..extensions import db


class Attendance(db.Model):
    """נוכחות ברמת שיעור"""
    __tablename__ = 'attendance'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'), nullable=True)
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False, default='present')
    # present, absent, late, excused
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)

    recorder = db.relationship('User', foreign_keys=[recorded_by])

    __table_args__ = (
        db.UniqueConstraint('student_id', 'schedule_id', 'date', name='uq_attendance_student_schedule_date'),
    )

    @property
    def status_display(self):
        status_map = {
            'present': 'נוכח/ת',
            'absent': 'נעדר/ת',
            'late': 'מאחר/ת',
            'excused': 'היעדרות מוצדקת'
        }
        return status_map.get(self.status, self.status)

    def __repr__(self):
        return f'<Attendance {self.student_id} {self.date} {self.status}>'
