"""ולידציה לנתוני ציונים ומבחנים"""
from datetime import date, datetime


VALID_EXAM_TYPES = {'test', 'quiz', 'project', 'bagrut', 'participation', 'other'}
MAX_POSSIBLE_SCORE = 150.0
MAX_WEIGHT = 10.0


def validate_exam_form(data):
    """ולידציה לטופס יצירת/עריכת מבחן.

    data - dict עם שדות הטופס (request.form)
    מחזיר: {'errors': {field: message}, 'is_valid': bool}
    """
    errors = {}

    # name
    name = (data.get('name') or '').strip()
    if not name:
        errors['name'] = 'שם מבחן הוא שדה חובה'
    elif len(name) > 100:
        errors['name'] = 'שם מבחן לא יכול להיות ארוך מ-100 תווים'

    # subject_id
    subject_id_str = (data.get('subject_id') or '').strip()
    if not subject_id_str:
        errors['subject_id'] = 'מקצוע הוא שדה חובה'
    else:
        try:
            int(subject_id_str)
        except ValueError:
            errors['subject_id'] = 'מזהה מקצוע לא תקין'

    # class_id
    class_id_str = (data.get('class_id') or '').strip()
    if not class_id_str:
        errors['class_id'] = 'כיתה היא שדה חובה'
    else:
        try:
            int(class_id_str)
        except ValueError:
            errors['class_id'] = 'מזהה כיתה לא תקין'

    # exam_date
    exam_date_str = (data.get('exam_date') or '').strip()
    if not exam_date_str:
        errors['exam_date'] = 'תאריך מבחן הוא שדה חובה'
    else:
        try:
            datetime.strptime(exam_date_str, '%Y-%m-%d').date()
        except ValueError:
            errors['exam_date'] = 'פורמט תאריך לא תקין (YYYY-MM-DD)'

    # exam_type
    exam_type = (data.get('exam_type') or 'test').strip()
    if exam_type not in VALID_EXAM_TYPES:
        errors['exam_type'] = f'סוג מבחן חייב להיות אחד מ: {", ".join(sorted(VALID_EXAM_TYPES))}'

    # max_score
    max_score_str = (data.get('max_score') or '100').strip()
    try:
        max_score = float(max_score_str)
        if max_score <= 0:
            errors['max_score'] = 'ציון מקסימלי חייב להיות חיובי'
        elif max_score > MAX_POSSIBLE_SCORE:
            errors['max_score'] = f'ציון מקסימלי לא יכול לעלות על {MAX_POSSIBLE_SCORE}'
    except ValueError:
        errors['max_score'] = 'ציון מקסימלי חייב להיות מספר'

    # weight
    weight_str = (data.get('weight') or '1.0').strip()
    try:
        weight = float(weight_str)
        if weight <= 0:
            errors['weight'] = 'משקל חייב להיות חיובי'
        elif weight > MAX_WEIGHT:
            errors['weight'] = f'משקל לא יכול לעלות על {MAX_WEIGHT}'
    except ValueError:
        errors['weight'] = 'משקל חייב להיות מספר'

    return {'errors': errors, 'is_valid': len(errors) == 0}


def validate_grade_entry(score_str, is_exempt, max_score=100.0):
    """ולידציה לציון בודד של תלמיד.

    score_str  - ערך מהטופס (string, יכול להיות ריק)
    is_exempt  - האם התלמיד/ה פטור/ה (bool)
    max_score  - הציון המקסימלי של המבחן

    מחזיר: (score_float_or_None, error_string_or_None)
    """
    score_str = (score_str or '').strip()

    if is_exempt:
        # פטור — ציון לא נדרש, אבל אם הוזן נדחה
        if score_str:
            return None, 'תלמיד/ה שפטור/ה לא יכול/ה לקבל ציון'
        return None, None

    if not score_str:
        return None, None  # ציון לא הוזן — מותר (שמירה ללא ציון)

    try:
        score = float(score_str)
    except ValueError:
        return None, 'ציון חייב להיות מספר'

    if score < 0:
        return None, 'ציון לא יכול להיות שלילי'
    if score > max_score:
        return None, f'ציון לא יכול לעלות על {max_score}'

    return score, None


def validate_all_grades(students, form_data, max_score=100.0):
    """ולידציה של כל הציונים בטופס הזנת ציונים.

    students   - רשימת אובייקטי Student
    form_data  - request.form
    max_score  - הציון המקסימלי של המבחן

    מחזיר: {'errors': {student_id: message}, 'is_valid': bool, 'grades': {student_id: score_or_None}}
    """
    errors = {}
    grades = {}

    for student in students:
        score_str = form_data.get(f'score_{student.id}', '')
        is_exempt = bool(form_data.get(f'exempt_{student.id}'))

        score, error = validate_grade_entry(score_str, is_exempt, max_score)
        if error:
            errors[student.id] = f'{student.full_name}: {error}'
        else:
            grades[student.id] = score

    return {
        'errors': errors,
        'is_valid': len(errors) == 0,
        'grades': grades,
    }
