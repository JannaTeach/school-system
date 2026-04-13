"""ולידציה לנתוני תלמידים"""
import re
from datetime import date, datetime


VALID_GENDERS = {'M', 'F'}
VALID_STATUSES = {'active', 'inactive', 'transferred'}
MIN_AGE = 5
MAX_AGE = 25


def validate_student_form(data, existing_student=None):
    """ולידציה לטופס תלמיד (יצירה ועריכה).

    data          - dict עם שדות הטופס (request.form)
    existing_student - אובייקט Student קיים בעת עריכה (None ביצירה)

    מחזיר: {'errors': {field: message}, 'is_valid': bool}
    """
    errors = {}

    # student_id
    student_id = (data.get('student_id') or '').strip()
    if not student_id:
        errors['student_id'] = 'מספר תלמיד הוא שדה חובה'
    elif len(student_id) > 20:
        errors['student_id'] = 'מספר תלמיד לא יכול להיות ארוך מ-20 תווים'
    elif not re.fullmatch(r'[A-Za-z0-9\-]+', student_id):
        errors['student_id'] = 'מספר תלמיד יכול להכיל רק אותיות, ספרות ומקף'
    else:
        # בדיקת ייחודיות (דורשת DB, נעשית ב-route)
        pass

    # first_name
    first_name = (data.get('first_name') or '').strip()
    if not first_name:
        errors['first_name'] = 'שם פרטי הוא שדה חובה'
    elif len(first_name) > 50:
        errors['first_name'] = 'שם פרטי לא יכול להיות ארוך מ-50 תווים'

    # last_name
    last_name = (data.get('last_name') or '').strip()
    if not last_name:
        errors['last_name'] = 'שם משפחה הוא שדה חובה'
    elif len(last_name) > 50:
        errors['last_name'] = 'שם משפחה לא יכול להיות ארוך מ-50 תווים'

    # id_number (תעודת זהות ישראלית - אופציונלי)
    id_number = (data.get('id_number') or '').strip() or None
    if id_number:
        if not re.fullmatch(r'\d{9}', id_number):
            errors['id_number'] = 'תעודת זהות חייבת להכיל בדיוק 9 ספרות'
        elif not _valid_israeli_id(id_number):
            errors['id_number'] = 'תעודת זהות לא תקינה (ספרת ביקורת שגויה)'

    # gender
    gender = (data.get('gender') or '').strip() or None
    if gender and gender not in VALID_GENDERS:
        errors['gender'] = 'מגדר חייב להיות M או F'

    # date_of_birth
    dob_str = (data.get('date_of_birth') or '').strip() or None
    if dob_str:
        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            today = date.today()
            age = (today - dob).days // 365
            if dob > today:
                errors['date_of_birth'] = 'תאריך לידה לא יכול להיות בעתיד'
            elif age < MIN_AGE:
                errors['date_of_birth'] = f'גיל התלמיד/ה חייב להיות לפחות {MIN_AGE}'
            elif age > MAX_AGE:
                errors['date_of_birth'] = f'גיל התלמיד/ה נראה גבוה מדי (מקסימום {MAX_AGE})'
        except ValueError:
            errors['date_of_birth'] = 'פורמט תאריך לא תקין (YYYY-MM-DD)'

    # status
    status = (data.get('status') or 'active').strip()
    if status not in VALID_STATUSES:
        errors['status'] = f'סטטוס חייב להיות אחד מ: {", ".join(VALID_STATUSES)}'

    return {'errors': errors, 'is_valid': len(errors) == 0}


def check_student_id_unique(student_id, existing_student=None):
    """בדיקת ייחודיות מספר תלמיד (קוראת ל-DB).
    מחזיר None אם תקין, string שגיאה אם כפול.
    """
    from ..models.student import Student
    query = Student.query.filter_by(student_id=student_id)
    if existing_student:
        query = query.filter(Student.id != existing_student.id)
    if query.first():
        return f'מספר תלמיד "{student_id}" כבר קיים במערכת'
    return None


def check_id_number_unique(id_number, existing_student=None):
    """בדיקת ייחודיות תעודת זהות.
    מחזיר None אם תקין, string שגיאה אם כפול.
    """
    if not id_number:
        return None
    from ..models.student import Student
    query = Student.query.filter_by(id_number=id_number)
    if existing_student:
        query = query.filter(Student.id != existing_student.id)
    if query.first():
        return 'תעודת זהות זו כבר רשומה במערכת'
    return None


def _valid_israeli_id(id_str):
    """בדיקת ספרת ביקורת לת.ז. ישראלית (אלגוריתם לון)"""
    if len(id_str) != 9 or not id_str.isdigit():
        return False
    total = 0
    for i, digit in enumerate(id_str):
        val = int(digit) * (1 if i % 2 == 0 else 2)
        if val > 9:
            val -= 9
        total += val
    return total % 10 == 0
