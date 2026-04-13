"""כלי עזר לתאריכים"""
from datetime import date, timedelta


HEBREW_MONTHS = [
    '', 'ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני',
    'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר'
]

HEBREW_DAYS = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת']


def format_date_hebrew(d):
    """פורמט תאריך בעברית: 12 באפריל 2026"""
    if d is None:
        return ''
    return f'{d.day} ב{HEBREW_MONTHS[d.month]} {d.year}'


def format_date_short(d):
    """פורמט קצר: 12/04/2026"""
    if d is None:
        return ''
    return d.strftime('%d/%m/%Y')


def day_name_hebrew(d):
    """שם יום בשבוע בעברית"""
    return HEBREW_DAYS[d.weekday() % 7]


def current_school_year_name():
    """שם שנת הלימודים הנוכחית: '2025-2026'"""
    today = date.today()
    if today.month >= 9:
        return f'{today.year}-{today.year + 1}'
    return f'{today.year - 1}-{today.year}'


def week_range(d=None):
    """תחילת וסוף שבוע לימודים (ראשון-שישי)"""
    if d is None:
        d = date.today()
    # weekday(): Sunday=6, Monday=0 in Python
    # We want Sunday as start of week
    weekday = d.weekday()
    # In Python, Monday=0...Sunday=6
    days_since_sunday = (weekday + 1) % 7
    start = d - timedelta(days=days_since_sunday)
    end = start + timedelta(days=5)  # Friday
    return start, end


def school_days_in_range(start_date, end_date):
    """מספר ימי לימוד (ראשון-שישי) בטווח תאריכים"""
    count = 0
    current = start_date
    while current <= end_date:
        if current.weekday() != 5:  # not Saturday
            count += 1
        current += timedelta(days=1)
    return count
