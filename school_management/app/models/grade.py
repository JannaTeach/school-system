"""מודלים: מבחנים וציונים"""
from datetime import datetime
from ..extensions import db


class Exam(db.Model):
    """מבחנים"""
    __tablename__ = 'exams'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.id'), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    exam_type = db.Column(db.String(20), default='test')
    # test, quiz, project, bagrut, participation, other
    max_score = db.Column(db.Float, default=100.0)
    weight = db.Column(db.Float, default=1.0)

    teacher = db.relationship('User', foreign_keys=[teacher_id])
    class_ = db.relationship('Class', foreign_keys=[class_id])
    grade_records = db.relationship('GradeRecord', backref='exam', lazy='dynamic')

    @property
    def exam_type_display(self):
        type_map = {
            'test': 'מבחן',
            'quiz': 'בוחן',
            'project': 'פרויקט',
            'bagrut': 'בגרות',
            'participation': 'השתתפות',
            'other': 'אחר'
        }
        return type_map.get(self.exam_type, self.exam_type)

    @property
    def average_score(self):
        records = self.grade_records.filter_by(is_exempt=False).all()
        if not records:
            return None
        return sum(r.score for r in records if r.score is not None) / len(records)

    def __repr__(self):
        return f'<Exam {self.name}>'


class GradeRecord(db.Model):
    """ציונים"""
    __tablename__ = 'grade_records'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    score = db.Column(db.Float, nullable=True)
    is_exempt = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text)
    entered_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    entered_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    enterer = db.relationship('User', foreign_keys=[entered_by])

    __table_args__ = (
        db.UniqueConstraint('student_id', 'exam_id', name='uq_grade_student_exam'),
    )

    def __repr__(self):
        return f'<GradeRecord student={self.student_id} exam={self.exam_id} score={self.score}>'
