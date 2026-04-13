"""שירות נוכחות - לוגיקה עסקית"""
from datetime import date, timedelta
from ..extensions import db
from ..models.attendance import Attendance
from ..models.student import Student


def get_student_attendance_stats(student_id, start_date=None, end_date=None):
    """סטטיסטיקות נוכחות לתלמיד"""
    query = Attendance.query.filter_by(student_id=student_id)
    if start_date:
        query = query.filter(Attendance.date >= start_date)
    if end_date:
        query = query.filter(Attendance.date <= end_date)

    records = query.all()
    total = len(records)
    if total == 0:
        return {'total': 0, 'present': 0, 'absent': 0, 'late': 0, 'excused': 0, 'rate': 0}

    counts = {'present': 0, 'absent': 0, 'late': 0, 'excused': 0}
    for r in records:
        counts[r.status] = counts.get(r.status, 0) + 1

    present_total = counts['present'] + counts['late'] + counts['excused']
    rate = round(present_total / total * 100, 1)

    return {
        'total': total,
        **counts,
        'rate': rate,
    }


def get_class_attendance_for_date(class_id, target_date=None):
    """נוכחות כיתה לתאריך מסוים"""
    if target_date is None:
        target_date = date.today()

    students = Student.query.filter_by(class_id=class_id, status='active').order_by(
        Student.last_name, Student.first_name
    ).all()

    records_map = {}
    records = Attendance.query.filter(
        Attendance.date == target_date,
        Attendance.student_id.in_([s.id for s in students])
    ).all()
    for r in records:
        records_map[r.student_id] = r

    return students, records_map


def save_daily_attendance(class_id, target_date, attendance_data, recorded_by):
    """שמירת נוכחות יומית לכיתה.

    attendance_data: dict {student_id: {'status': str, 'notes': str}}
    מחזיר: (created, updated)
    """
    created = updated = 0
    for student_id_str, data in attendance_data.items():
        student_id = int(student_id_str)
        status = data.get('status', 'present')
        notes = data.get('notes', '')

        existing = Attendance.query.filter_by(
            student_id=student_id, date=target_date, schedule_id=None
        ).first()

        if existing:
            existing.status = status
            existing.notes = notes
            updated += 1
        else:
            record = Attendance(
                student_id=student_id,
                date=target_date,
                status=status,
                notes=notes,
                recorded_by=recorded_by,
                schedule_id=None
            )
            db.session.add(record)
            created += 1

    db.session.commit()
    return created, updated


def get_class_monthly_summary(class_id, year, month):
    """סיכום נוכחות חודשי לכיתה"""
    from calendar import monthrange
    _, days_in_month = monthrange(year, month)
    start = date(year, month, 1)
    end = date(year, month, days_in_month)

    students = Student.query.filter_by(class_id=class_id, status='active').order_by(
        Student.last_name, Student.first_name
    ).all()

    records = Attendance.query.filter(
        Attendance.date >= start,
        Attendance.date <= end,
        Attendance.student_id.in_([s.id for s in students])
    ).all()

    summary = {}
    for student in students:
        summary[student.id] = {
            'student': student,
            'present': 0, 'absent': 0, 'late': 0, 'excused': 0
        }

    for r in records:
        if r.student_id in summary:
            summary[r.student_id][r.status] = summary[r.student_id].get(r.status, 0) + 1

    return list(summary.values())
