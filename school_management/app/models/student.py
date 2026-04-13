"""מודלים: תלמידים, הורים, מעברי כיתה"""
from datetime import datetime
from ..extensions import db


class Student(db.Model):
    """תלמידים"""
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    id_number = db.Column(db.String(9), unique=True, nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(1))  # 'M' or 'F'
    class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=True)
    address = db.Column(db.Text)
    medical_notes_encrypted = db.Column(db.Text, nullable=True)
    special_needs = db.Column(db.Boolean, default=False)
    special_needs_notes_encrypted = db.Column(db.Text, nullable=True)
    enrollment_date = db.Column(db.Date, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, inactive, transferred
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    deleted_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    user = db.relationship('User', foreign_keys=[user_id])
    grade_records = db.relationship('GradeRecord', backref='student', lazy='dynamic')
    attendance_records = db.relationship('Attendance', backref='student', lazy='dynamic')
    guardians_link = db.relationship('StudentGuardian', backref='student', lazy='dynamic')
    behavior_incidents = db.relationship('BehaviorIncident', backref='student', lazy='dynamic')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def is_active(self):
        return self.status == 'active' and self.deleted_at is None

    def __repr__(self):
        return f'<Student {self.student_id} {self.full_name}>'


class Guardian(db.Model):
    """הורים/אפוטרופוסים"""
    __tablename__ = 'guardians'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    relation = db.Column(db.String(30))  # אב/אם/אפוטרופוס
    phone_primary = db.Column(db.String(20))
    phone_secondary = db.Column(db.String(20))
    email = db.Column(db.String(120))

    user = db.relationship('User', foreign_keys=[user_id])
    students_link = db.relationship('StudentGuardian', backref='guardian', lazy='dynamic')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    def __repr__(self):
        return f'<Guardian {self.full_name}>'


class StudentGuardian(db.Model):
    """קשר תלמיד-הורה"""
    __tablename__ = 'student_guardians'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    guardian_id = db.Column(db.Integer, db.ForeignKey('guardians.id'), nullable=False)
    is_primary_contact = db.Column(db.Boolean, default=False)
    custody_type = db.Column(db.String(30))


class ClassTransfer(db.Model):
    """מעברי כיתה"""
    __tablename__ = 'class_transfers'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    from_class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    to_class_id = db.Column(db.Integer, db.ForeignKey('classes.id'), nullable=False)
    transfer_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))

    student = db.relationship('Student', foreign_keys=[student_id])
    from_class = db.relationship('Class', foreign_keys=[from_class_id])
    to_class = db.relationship('Class', foreign_keys=[to_class_id])
    approver = db.relationship('User', foreign_keys=[approved_by])
