"""מודל: מערכת שעות"""
from ..extensions import db


class Schedule(db.Model):
    """מערכת שעות"""
    __tablename__ = 'schedules'

    id = db.Column(db.Integer, primary_key=True)
    teacher_subject_id = db.Column(db.Integer, db.ForeignKey('teacher_subjects.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # 0=ראשון, 5=שישי
    period_id = db.Column(db.Integer, db.ForeignKey('periods.id'), nullable=False)
    room_number = db.Column(db.String(10))

    period = db.relationship('Period', foreign_keys=[period_id])
    attendance_records = db.relationship('Attendance', backref='schedule', lazy='dynamic')

    def __repr__(self):
        days = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי']
        day_name = days[self.day_of_week] if self.day_of_week < 6 else '?'
        return f'<Schedule יום {day_name} שעה {self.period_id}>'
