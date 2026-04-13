"""שירות ציונים - לוגיקה עסקית"""
from ..extensions import db
from ..models.grade import GradeRecord, Exam
from ..models.student import Student


def calc_student_average(student_id, subject_id=None, semester_id=None):
    """חישוב ממוצע ציונים של תלמיד, אפשרות לסנן לפי מקצוע/מחצית"""
    query = (
        db.session.query(GradeRecord)
        .join(Exam)
        .filter(
            GradeRecord.student_id == student_id,
            GradeRecord.is_exempt == False,
            GradeRecord.score.isnot(None)
        )
    )
    if subject_id:
        query = query.filter(Exam.subject_id == subject_id)
    if semester_id:
        query = query.filter(Exam.semester_id == semester_id)

    records = query.all()
    if not records:
        return None

    total_weight = sum(r.exam.weight for r in records)
    if total_weight == 0:
        return None

    weighted_sum = sum(r.score * r.exam.weight for r in records)
    return round(weighted_sum / total_weight, 1)


def calc_class_stats(exam_id):
    """סטטיסטיקות מבחן לכיתה: ממוצע, מינימום, מקסימום, התפלגות"""
    records = GradeRecord.query.filter_by(
        exam_id=exam_id, is_exempt=False
    ).filter(GradeRecord.score.isnot(None)).all()

    if not records:
        return None

    scores = [r.score for r in records]
    count = len(scores)
    avg = round(sum(scores) / count, 1)

    distribution = {
        '90-100': 0, '80-89': 0, '70-79': 0,
        '60-69': 0, '50-59': 0, 'below_50': 0
    }
    for s in scores:
        if s >= 90:   distribution['90-100'] += 1
        elif s >= 80: distribution['80-89'] += 1
        elif s >= 70: distribution['70-79'] += 1
        elif s >= 60: distribution['60-69'] += 1
        elif s >= 50: distribution['50-59'] += 1
        else:         distribution['below_50'] += 1

    return {
        'count': count,
        'average': avg,
        'min': round(min(scores), 1),
        'max': round(max(scores), 1),
        'passing_rate': round(len([s for s in scores if s >= 55]) / count * 100, 1),
        'distribution': distribution,
    }


def get_subject_averages_for_class(class_id, semester_id):
    """ממוצעי מקצועות לכיתה במחצית נתונה"""
    exams = Exam.query.filter_by(class_id=class_id, semester_id=semester_id).all()
    subject_map = {}
    for exam in exams:
        stats = calc_class_stats(exam.id)
        if stats:
            sid = exam.subject_id
            if sid not in subject_map:
                subject_map[sid] = {
                    'subject': exam.subject,
                    'total': 0,
                    'weight': 0
                }
            subject_map[sid]['total'] += stats['average'] * exam.weight
            subject_map[sid]['weight'] += exam.weight

    result = []
    for sid, data in subject_map.items():
        if data['weight']:
            result.append({
                'subject': data['subject'],
                'average': round(data['total'] / data['weight'], 1)
            })
    return sorted(result, key=lambda x: x['subject'].name)
