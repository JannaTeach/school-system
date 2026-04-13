"""סקריפט זריעת נתונים ראשוניים למערכת"""
import os
import sys
from datetime import date, time

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.extensions import db
from app.models.user import User, Role
from app.models.academic import (
    Track, GradeLevel, Subject, SchoolYear, Semester, Period
)

app = create_app()


def seed_roles():
    """יצירת תפקידים"""
    roles_data = [
        {'name': 'system_admin',    'display_name': 'מנהל מערכת',       'level': 1},
        {'name': 'principal',       'display_name': 'מנהל בית ספר',      'level': 2},
        {'name': 'vice_principal',  'display_name': 'סגן מנהל',          'level': 3},
        {'name': 'coordinator',     'display_name': 'רכז/ת',             'level': 4},
        {'name': 'secretary',       'display_name': 'מזכיר/ה',           'level': 5},
        {'name': 'teacher',         'display_name': 'מורה',              'level': 6},
        {'name': 'student',         'display_name': 'תלמיד/ה',          'level': 7},
        {'name': 'parent',          'display_name': 'הורה',              'level': 8},
    ]
    created = 0
    for rd in roles_data:
        if not Role.query.filter_by(name=rd['name']).first():
            db.session.add(Role(**rd))
            created += 1
    db.session.commit()
    print(f'  תפקידים: נוצרו {created} חדשים')


def seed_admin_user():
    """יצירת משתמש מנהל ראשי"""
    admin_role = Role.query.filter_by(name='system_admin').first()
    if not User.query.filter_by(email='admin@school.ac.il').first():
        admin = User(
            email='admin@school.ac.il',
            first_name='מנהל',
            last_name='מערכת',
            role_id=admin_role.id,
            is_active=True
        )
        admin.set_password('Admin123!')
        db.session.add(admin)
        db.session.commit()
        print('  משתמש מנהל: admin@school.ac.il / Admin123!')
    else:
        print('  משתמש מנהל: כבר קיים')


def seed_school_year():
    """יצירת שנת לימודים פעילה"""
    if SchoolYear.query.filter_by(is_active=True).first():
        print('  שנת לימודים: כבר קיימת')
        return

    year = SchoolYear(
        name='2025-2026',
        start_date=date(2025, 9, 1),
        end_date=date(2026, 6, 30),
        is_active=True
    )
    db.session.add(year)
    db.session.flush()

    sem1 = Semester(
        school_year_id=year.id, name='מחצית א',
        number=1, start_date=date(2025, 9, 1), end_date=date(2026, 1, 31)
    )
    sem2 = Semester(
        school_year_id=year.id, name='מחצית ב',
        number=2, start_date=date(2026, 2, 1), end_date=date(2026, 6, 30)
    )
    db.session.add_all([sem1, sem2])
    db.session.commit()
    print('  שנת לימודים 2025-2026 + 2 מחציות נוצרו')


def seed_tracks_and_grades():
    """יצירת חטיבות ושכבות"""
    if Track.query.count() > 0:
        print('  חטיבות/שכבות: כבר קיימות')
        return

    middle = Track(name='חטיבת ביניים', type='middle')
    high = Track(name='תיכון', type='high')
    db.session.add_all([middle, high])
    db.session.flush()

    grade_levels = [
        GradeLevel(name="שכבת ז'",  grade_number=7,  track_id=middle.id),
        GradeLevel(name="שכבת ח'",  grade_number=8,  track_id=middle.id),
        GradeLevel(name="שכבת ט'",  grade_number=9,  track_id=middle.id),
        GradeLevel(name="שכבת י'",  grade_number=10, track_id=high.id),
        GradeLevel(name="שכבת י\"א", grade_number=11, track_id=high.id),
        GradeLevel(name="שכבת י\"ב", grade_number=12, track_id=high.id),
    ]
    db.session.add_all(grade_levels)
    db.session.commit()
    print('  2 חטיבות + 6 שכבות נוצרו')


def seed_subjects():
    """יצירת מקצועות בסיסיים"""
    if Subject.query.count() > 0:
        print('  מקצועות: כבר קיימים')
        return

    subjects_data = [
        {'name': 'מתמטיקה',        'code': 'MATH', 'weekly_hours': 5, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'אנגלית',         'code': 'ENG',  'weekly_hours': 5, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'עברית',          'code': 'HEB',  'weekly_hours': 5, 'is_bagrut': True,  'bagrut_units': 2},
        {'name': 'תנ"ך',           'code': 'BIB',  'weekly_hours': 3, 'is_bagrut': True,  'bagrut_units': 2},
        {'name': 'היסטוריה',       'code': 'HIST', 'weekly_hours': 3, 'is_bagrut': True,  'bagrut_units': 2},
        {'name': 'אזרחות',         'code': 'CIV',  'weekly_hours': 2, 'is_bagrut': True,  'bagrut_units': 1},
        {'name': 'ספרות',          'code': 'LIT',  'weekly_hours': 3, 'is_bagrut': True,  'bagrut_units': 2},
        {'name': 'פיזיקה',         'code': 'PHY',  'weekly_hours': 4, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'כימיה',          'code': 'CHEM', 'weekly_hours': 4, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'ביולוגיה',       'code': 'BIO',  'weekly_hours': 4, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'מדעי המחשב',     'code': 'CS',   'weekly_hours': 4, 'is_bagrut': True,  'bagrut_units': 5},
        {'name': 'גיאוגרפיה',      'code': 'GEO',  'weekly_hours': 3, 'is_bagrut': True,  'bagrut_units': 2},
        {'name': 'חינוך גופני',    'code': 'PE',   'weekly_hours': 3, 'is_bagrut': False, 'bagrut_units': None},
        {'name': 'אמנות',          'code': 'ART',  'weekly_hours': 2, 'is_bagrut': False, 'bagrut_units': None},
        {'name': 'מוזיקה',         'code': 'MUS',  'weekly_hours': 2, 'is_bagrut': False, 'bagrut_units': None},
    ]
    for sd in subjects_data:
        db.session.add(Subject(**sd))
    db.session.commit()
    print(f'  {len(subjects_data)} מקצועות נוצרו')


def seed_periods():
    """יצירת שעות שיעור"""
    if Period.query.count() > 0:
        print('  שעות שיעור: כבר קיימות')
        return

    periods = [
        Period(number=1, name='שעה 1', start_time=time(8, 0),  end_time=time(8, 45),  is_break=False),
        Period(number=2, name='שעה 2', start_time=time(8, 50), end_time=time(9, 35),  is_break=False),
        Period(number=3, name='הפסקה גדולה', start_time=time(9, 35), end_time=time(9, 55), is_break=True),
        Period(number=4, name='שעה 3', start_time=time(9, 55), end_time=time(10, 40), is_break=False),
        Period(number=5, name='שעה 4', start_time=time(10, 45), end_time=time(11, 30), is_break=False),
        Period(number=6, name='הפסקה', start_time=time(11, 30), end_time=time(11, 45), is_break=True),
        Period(number=7, name='שעה 5', start_time=time(11, 45), end_time=time(12, 30), is_break=False),
        Period(number=8, name='שעה 6', start_time=time(12, 35), end_time=time(13, 20), is_break=False),
        Period(number=9, name='שעה 7', start_time=time(13, 25), end_time=time(14, 10), is_break=False),
        Period(number=10, name='שעה 8', start_time=time(14, 15), end_time=time(15, 0),  is_break=False),
    ]
    db.session.add_all(periods)
    db.session.commit()
    print(f'  {len(periods)} שעות שיעור נוצרו')


def main():
    print('מתחיל זריעת נתונים ראשוניים...')
    with app.app_context():
        seed_roles()
        seed_admin_user()
        seed_school_year()
        seed_tracks_and_grades()
        seed_subjects()
        seed_periods()
    print('\nהזריעה הושלמה בהצלחה!')
    print('\nכניסה לאפליקציה:')
    print('  URL:      http://localhost:5000')
    print('  אימייל:   admin@school.ac.il')
    print('  סיסמה:    Admin123!')


if __name__ == '__main__':
    main()
