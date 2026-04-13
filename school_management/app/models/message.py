"""מודלים: הודעות והתראות"""
from datetime import datetime
from ..extensions import db


class Message(db.Model):
    """הודעות"""
    __tablename__ = 'messages'

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=True)
    grade_level_id = db.Column(db.Integer, db.ForeignKey('grade_levels.id'), nullable=True)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='private')
    # private, class, grade, school, alert
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    parent_message_id = db.Column(db.Integer, db.ForeignKey('messages.id'), nullable=True)

    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_messages')
    target_class = db.relationship('Class', foreign_keys=[class_id])
    target_grade_level = db.relationship('GradeLevel', foreign_keys=[grade_level_id])
    replies = db.relationship('Message', backref=db.backref('parent_message', remote_side=[id]))

    def __repr__(self):
        return f'<Message {self.subject[:30]}>'


class Notification(db.Model):
    """התראות מערכת"""
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    type = db.Column(db.String(20), default='system')
    # grade, absence, message, system
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    link = db.Column(db.String(500), nullable=True)

    def __repr__(self):
        return f'<Notification {self.title[:30]}>'
