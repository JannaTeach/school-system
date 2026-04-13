"""מודלים: משתמשים ותפקידים"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from ..extensions import db


class Role(db.Model):
    """תפקידים במערכת"""
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    level = db.Column(db.Integer, nullable=False)  # 1=הכי גבוה

    users = db.relationship('User', backref='role', lazy='dynamic')

    def __repr__(self):
        return f'<Role {self.name}>'


class User(UserMixin, db.Model):
    """משתמשי המערכת"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    sent_messages = db.relationship('Message', foreign_keys='Message.sender_id', backref='sender', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def has_role(self, role_name):
        return self.role.name == role_name

    def has_min_level(self, level):
        """בדיקה אם לתפקיד יש רמה שווה או גבוהה (מספר נמוך = רמה גבוהה)"""
        return self.role.level <= level

    @property
    def is_admin(self):
        return self.role.name in ('system_admin', 'principal', 'vice_principal')

    @property
    def is_teacher(self):
        return self.role.name == 'teacher'

    @property
    def is_student(self):
        return self.role.name == 'student'

    @property
    def is_parent(self):
        return self.role.name == 'parent'

    def __repr__(self):
        return f'<User {self.email}>'
