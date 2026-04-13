"""מודלים: אירועי משמעת, פגישות, מסמכים, יומן פעולות"""
from datetime import datetime
from ..extensions import db


class BehaviorIncident(db.Model):
    """אירועי משמעת"""
    __tablename__ = 'behavior_incidents'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    incident_date = db.Column(db.Date, nullable=False)
    description_encrypted = db.Column(db.Text)
    severity = db.Column(db.String(10), default='low')  # low, medium, high
    action_taken = db.Column(db.Text)
    parent_notified = db.Column(db.Boolean, default=False)

    reporter = db.relationship('User', foreign_keys=[reported_by])

    def __repr__(self):
        return f'<BehaviorIncident {self.id} student={self.student_id}>'


class ParentMeeting(db.Model):
    """פגישות הורים"""
    __tablename__ = 'parent_meetings'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    guardian_id = db.Column(db.Integer, db.ForeignKey('guardians.id'), nullable=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    meeting_date = db.Column(db.DateTime, nullable=False)
    summary_encrypted = db.Column(db.Text)
    next_steps = db.Column(db.Text)

    student = db.relationship('Student', foreign_keys=[student_id])
    guardian = db.relationship('Guardian', foreign_keys=[guardian_id])
    staff = db.relationship('User', foreign_keys=[staff_id])


class Document(db.Model):
    """מסמכים"""
    __tablename__ = 'documents'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    doc_type = db.Column(db.String(20))  # medical, exemption, special_ed, other
    filename = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    valid_until = db.Column(db.Date, nullable=True)

    student = db.relationship('Student', foreign_keys=[student_id])
    uploader = db.relationship('User', foreign_keys=[uploaded_by])


class AuditLog(db.Model):
    """יומן פעולות"""
    __tablename__ = 'audit_log'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.Integer)
    old_value = db.Column(db.Text)  # JSON
    new_value = db.Column(db.Text)  # JSON
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', foreign_keys=[user_id])

    def __repr__(self):
        return f'<AuditLog {self.action} {self.resource_type}>'
