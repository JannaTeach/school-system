"""כלי ייצוא נתונים ל-CSV"""
import csv
import io
from flask import make_response


def export_to_csv(filename, headers, rows):
    """מחזיר Flask response עם קובץ CSV

    headers: רשימת כותרות עמודות
    rows: רשימת רשימות/טאפלים עם הנתונים
    """
    output = io.StringIO()
    # BOM for Excel compatibility with Hebrew
    output.write('\ufeff')
    writer = csv.writer(output)
    writer.writerow(headers)
    for row in rows:
        writer.writerow(row)

    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def grades_to_csv(exam, grade_records, students_map):
    """ייצוא ציונים למבחן ל-CSV"""
    headers = ['שם תלמיד', 'מספר תלמיד', 'ציון', 'פטור', 'הערות']
    rows = []
    for record in grade_records:
        student = students_map.get(record.student_id)
        if student:
            rows.append([
                student.full_name,
                student.student_id,
                record.score if record.score is not None else '',
                'כן' if record.is_exempt else 'לא',
                record.notes or ''
            ])
    filename = f'grades_{exam.name}_{exam.exam_date}.csv'.replace(' ', '_')
    return export_to_csv(filename, headers, rows)


def attendance_to_csv(class_name, target_date, students, records_map):
    """ייצוא נוכחות יומית ל-CSV"""
    headers = ['שם תלמיד', 'מספר תלמיד', 'סטטוס', 'הערות']
    rows = []
    status_labels = {
        'present': 'נוכח/ת',
        'absent': 'נעדר/ת',
        'late': 'מאחר/ת',
        'excused': 'היעדרות מוצדקת'
    }
    for student in students:
        record = records_map.get(student.id)
        status = status_labels.get(record.status, record.status) if record else 'לא נרשם'
        notes = record.notes if record else ''
        rows.append([student.full_name, student.student_id, status, notes or ''])

    filename = f'attendance_{class_name}_{target_date}.csv'.replace(' ', '_').replace('/', '-')
    return export_to_csv(filename, headers, rows)
