# ארכיטקטורת מערכת ניהול בית ספר

> **גרסה:** 1.0  
> **טכנולוגיה:** Python + Flask + SQLite → Firebase (שלב שני)  
> **שפה:** עברית, RTL

---

## 1. מבנה תיקיות הפרויקט

```
school_management/
├── app/
│   ├── __init__.py                  # יצירת אפליקציית Flask, רישום blueprints
│   ├── config.py                    # הגדרות סביבה (dev/prod/firebase)
│   ├── extensions.py                # אתחול SQLAlchemy, Login Manager
│   │
│   ├── models/                      # מודלי SQLAlchemy
│   │   ├── __init__.py
│   │   ├── user.py                  # User, Role
│   │   ├── student.py               # Student, Guardian
│   │   ├── academic.py              # Class, GradeLevel, Subject, Track, SchoolYear, Semester
│   │   ├── schedule.py              # Schedule, Period, TeacherSubject
│   │   ├── attendance.py            # Attendance
│   │   ├── grade.py                 # GradeRecord, Exam
│   │   ├── message.py               # Message, Notification
│   │   └── incident.py              # BehaviorIncident, ParentMeeting, Document
│   │
│   ├── repositories/                # Repository Pattern (לצורך מעבר ל-Firebase)
│   │   ├── __init__.py
│   │   ├── base.py                  # BaseRepository
│   │   ├── student_repository.py
│   │   ├── grade_repository.py
│   │   └── attendance_repository.py
│   │
│   ├── api/                         # Blueprint ל-REST API
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── students.py
│   │   ├── classes.py
│   │   ├── grades.py
│   │   ├── attendance.py
│   │   ├── subjects.py
│   │   ├── schedules.py
│   │   ├── messages.py
│   │   └── reports.py
│   │
│   ├── templates/                   # דפי HTML (server-rendered)
│   │   ├── base.html                # תבנית אב עם RTL
│   │   ├── auth/
│   │   ├── dashboard/
│   │   ├── students/
│   │   ├── grades/
│   │   ├── attendance/
│   │   ├── classes/
│   │   ├── subjects/
│   │   ├── messages/
│   │   └── reports/
│   │
│   ├── static/
│   │   ├── css/
│   │   │   ├── base.css             # עיצוב בסיסי RTL
│   │   │   └── components.css
│   │   └── js/
│   │       ├── api.js
│   │       ├── grades.js
│   │       └── attendance.js
│   │
│   ├── permissions/                 # מנגנון הרשאות
│   │   ├── __init__.py
│   │   ├── roles.py                 # הגדרת תפקידים
│   │   ├── scope.py                 # בדיקת scope לפי תפקיד (object-level)
│   │   └── decorators.py            # @require_role, @require_scope
│   │
│   ├── services/                    # לוגיקה עסקית
│   │   ├── grade_service.py
│   │   ├── attendance_service.py
│   │   ├── report_service.py
│   │   └── notification_service.py
│   │
│   ├── validators/                  # ולידציה נפרדת
│   │   ├── student_validator.py
│   │   └── grade_validator.py
│   │
│   ├── utils/                       # פונקציות עזר
│   │   ├── date_utils.py
│   │   └── export_utils.py
│   │
│   └── exceptions/                  # טיפול שגיאות אחיד
│       └── handlers.py
│
├── migrations/                      # Flask-Migrate / Alembic
├── tests/
│   ├── test_models.py
│   ├── test_api.py
│   ├── test_permissions.py
│   └── test_scope.py
├── instance/
│   └── school.db                    # קובץ SQLite (gitignore)
├── .env
├── requirements.txt
├── run.py
└── README.md
```

---

## 2. סכמת בסיס הנתונים

### `school_years` - שנות לימודים *(חובה לפני הכל)*

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(9) | "2025-2026" |
| `start_date` | DATE | תחילת השנה |
| `end_date` | DATE | סוף השנה |
| `is_active` | BOOLEAN | השנה הנוכחית |

---

### `semesters` - מחציות/רבעונים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `school_year_id` | FK → school_years.id | שנת לימודים |
| `name` | VARCHAR(50) | "מחצית א'" |
| `number` | INTEGER | 1 / 2 |
| `start_date` | DATE | תחילה |
| `end_date` | DATE | סיום |

---

### `roles` - תפקידים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(50) UNIQUE | system_admin, principal וכו' |
| `display_name` | VARCHAR(100) | שם לתצוגה בעברית |
| `level` | INTEGER | רמת הרשאה (1=הכי גבוה) |

**תפקידים במערכת:**
| name | display_name | level |
|------|-------------|-------|
| system_admin | מנהלת מערכות | 1 |
| principal | מנהלת בית ספר | 2 |
| vice_principal | סגנית מנהלת | 3 |
| middle_school_manager | מנהלת חט"ב | 3 |
| high_school_manager | מנהלת תיכון | 3 |
| pedagogical_director | מנהלת פדגוגית | 3 |
| counselor | יועצת חינוכית | 4 |
| grade_coordinator | רכזת שכבה | 5 |
| subject_coordinator | רכזת מקצוע | 5 |
| teacher | מורה | 6 |
| student | תלמיד | 7 |
| parent | הורה | 7 |

---

### `users` - משתמשים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `email` | VARCHAR(120) UNIQUE NOT NULL | אימייל |
| `password_hash` | VARCHAR(256) NOT NULL | סיסמה (bcrypt) |
| `first_name` | VARCHAR(50) NOT NULL | שם פרטי |
| `last_name` | VARCHAR(50) NOT NULL | שם משפחה |
| `phone` | VARCHAR(20) | טלפון |
| `role_id` | FK → roles.id | תפקיד |
| `is_active` | BOOLEAN DEFAULT TRUE | פעיל |
| `created_at` | DATETIME | תאריך יצירה |
| `last_login` | DATETIME | כניסה אחרונה |
| `deleted_at` | DATETIME NULLABLE | soft delete |

---

### `tracks` - חטיבות (חט"ב / תיכון)

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(50) | "חטיבת ביניים" / "תיכון" |
| `type` | ENUM('middle','high') | סוג |
| `manager_id` | FK → users.id | מנהלת החטיבה |

---

### `grade_levels` - שכבות (ז' עד יב')

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(20) | "כיתה ז'" |
| `grade_number` | INTEGER | 7–12 |
| `track_id` | FK → tracks.id | חטיבה |
| `coordinator_id` | FK → users.id | רכזת שכבה |

---

### `classes` - כיתות (ז'1, ז'2...)

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(20) | "ז'1" |
| `grade_level_id` | FK → grade_levels.id | שכבה |
| `homeroom_teacher_id` | FK → users.id | מחנכת |
| `school_year_id` | FK → school_years.id | שנת לימודים |
| `room_number` | VARCHAR(10) | מספר חדר |
| `max_students` | INTEGER DEFAULT 35 | מקסימום |

---

### `periods` - שעות ביום

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `number` | INTEGER | מספר שעה (1-11) |
| `name` | VARCHAR(20) | "שעה 1", "הפסקה" |
| `start_time` | TIME | שעת התחלה |
| `end_time` | TIME | שעת סיום |
| `is_break` | BOOLEAN | הפסקה |

---

### `subjects` - מקצועות

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(100) NOT NULL | שם מקצוע |
| `code` | VARCHAR(20) UNIQUE | קוד |
| `weekly_hours` | INTEGER | שעות שבועיות |
| `is_bagrut` | BOOLEAN | מקצוע בגרות |
| `bagrut_units` | INTEGER | יחידות (1-5) |
| `coordinator_id` | FK → users.id | רכזת מקצוע |
| `track_id` | FK → tracks.id NULLABLE | לחטיבה ספציפית |

---

### `teacher_subjects` - שיבוץ מורה-מקצוע-כיתה

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `teacher_id` | FK → users.id | מורה |
| `subject_id` | FK → subjects.id | מקצוע |
| `class_id` | FK → classes.id | כיתה |
| `school_year_id` | FK → school_years.id | שנת לימודים |
| `weekly_hours` | INTEGER | שעות בשבוע |

---

### `schedules` - מערכת שעות

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `teacher_subject_id` | FK → teacher_subjects.id | שיבוץ |
| `day_of_week` | INTEGER | 0=ראשון, 6=שבת |
| `period_id` | FK → periods.id | שעה |
| `room_number` | VARCHAR(10) | חדר |

---

### `students` - תלמידים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | VARCHAR(20) UNIQUE | מספר תלמיד |
| `first_name` | VARCHAR(50) NOT NULL | שם פרטי |
| `last_name` | VARCHAR(50) NOT NULL | שם משפחה |
| `id_number` | VARCHAR(9) UNIQUE | תעודת זהות |
| `date_of_birth` | DATE | תאריך לידה |
| `gender` | ENUM('M','F') | מין |
| `class_id` | FK → classes.id | כיתה נוכחית |
| `address` | TEXT | כתובת |
| `medical_notes_encrypted` | TEXT | הערות רפואיות (מוצפן) |
| `special_needs` | BOOLEAN DEFAULT FALSE | צרכים מיוחדים |
| `special_needs_notes_encrypted` | TEXT | פרטי צרכים (מוצפן) |
| `enrollment_date` | DATE | תאריך רישום |
| `status` | ENUM('active','inactive','transferred') | סטטוס |
| `user_id` | FK → users.id NULLABLE | חשבון משתמש |
| `deleted_at` | DATETIME NULLABLE | soft delete |

---

### `class_transfers` - מעברי כיתה

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `from_class_id` | FK → classes.id | כיתה מקורית |
| `to_class_id` | FK → classes.id | כיתה חדשה |
| `transfer_date` | DATE | תאריך |
| `reason` | TEXT | סיבה |
| `approved_by` | FK → users.id | אושר ע"י |

---

### `guardians` - הורים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `user_id` | FK → users.id | חשבון משתמש |
| `first_name` | VARCHAR(50) | שם פרטי |
| `last_name` | VARCHAR(50) | שם משפחה |
| `relation` | VARCHAR(30) | אב/אם/אפוטרופוס |
| `phone_primary` | VARCHAR(20) | טלפון ראשי |
| `phone_secondary` | VARCHAR(20) | טלפון נוסף |
| `email` | VARCHAR(120) | אימייל |

---

### `student_guardians` - קשר תלמיד-הורה

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `student_id` | FK → students.id | תלמיד |
| `guardian_id` | FK → guardians.id | הורה |
| `is_primary_contact` | BOOLEAN | איש קשר ראשי |
| `custody_type` | VARCHAR(30) | סוג משמורת |

---

### `exams` - מבחנים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `name` | VARCHAR(100) | שם |
| `subject_id` | FK → subjects.id | מקצוע |
| `class_id` | FK → classes.id | כיתה |
| `teacher_id` | FK → users.id | מורה |
| `semester_id` | FK → semesters.id | מחצית |
| `exam_date` | DATE | תאריך |
| `exam_type` | ENUM('test','quiz','project','bagrut','participation','other') | סוג |
| `max_score` | FLOAT DEFAULT 100 | ציון מקסימלי |
| `weight` | FLOAT DEFAULT 1.0 | משקל בממוצע |

---

### `grade_records` - ציונים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `exam_id` | FK → exams.id | מבחן |
| `score` | FLOAT | ציון |
| `is_exempt` | BOOLEAN DEFAULT FALSE | פטור |
| `notes` | TEXT | הערות |
| `entered_by` | FK → users.id | הוזן ע"י |
| `entered_at` | DATETIME | מועד הזנה |
| `updated_at` | DATETIME | עדכון |
| UNIQUE(`student_id`, `exam_id`) | | ציון אחד לתלמיד למבחן |

---

### `attendance` - נוכחות (ברמת שיעור)

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `schedule_id` | FK → schedules.id | שיעור ספציפי |
| `date` | DATE NOT NULL | תאריך |
| `status` | ENUM('present','absent','late','excused') | נוכח/נעדר/מאחר/מוצדק |
| `notes` | TEXT | הערות |
| `recorded_by` | FK → users.id | הוזן ע"י |
| `recorded_at` | DATETIME | מועד הזנה |
| UNIQUE(`student_id`, `schedule_id`, `date`) | | |

---

### `behavior_incidents` - אירועי משמעת

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `reported_by` | FK → users.id | מדווח |
| `incident_date` | DATE | תאריך |
| `description_encrypted` | TEXT | תיאור (מוצפן) |
| `severity` | ENUM('low','medium','high') | חומרה |
| `action_taken` | TEXT | פעולה שננקטה |
| `parent_notified` | BOOLEAN | הורה קיבל הודעה |

---

### `parent_meetings` - פגישות הורים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `guardian_id` | FK → guardians.id | הורה |
| `staff_id` | FK → users.id | מורה/יועצת |
| `meeting_date` | DATETIME | מועד |
| `summary_encrypted` | TEXT | סיכום (מוצפן) |
| `next_steps` | TEXT | צעדים הבאים |

---

### `documents` - מסמכים

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `student_id` | FK → students.id | תלמיד |
| `uploaded_by` | FK → users.id | הועלה ע"י |
| `doc_type` | ENUM('medical','exemption','special_ed','other') | סוג |
| `filename` | VARCHAR(255) | שם קובץ |
| `file_path` | VARCHAR(500) | נתיב |
| `uploaded_at` | DATETIME | מועד העלאה |
| `valid_until` | DATE NULLABLE | תוקף |

---

### `messages` - הודעות

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `sender_id` | FK → users.id | שולח |
| `recipient_id` | FK → users.id NULLABLE | נמען יחיד |
| `class_id` | FK → classes.id NULLABLE | נמען כיתה |
| `grade_level_id` | FK → grade_levels.id NULLABLE | נמען שכבה |
| `subject` | VARCHAR(200) | נושא |
| `body` | TEXT | תוכן |
| `message_type` | ENUM('private','class','grade','school','alert') | סוג |
| `sent_at` | DATETIME | נשלח ב |
| `parent_message_id` | FK → messages.id NULLABLE | תגובה ל |

---

### `notifications` - התראות מערכת

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `user_id` | FK → users.id | נמען |
| `title` | VARCHAR(200) | כותרת |
| `body` | TEXT | תוכן |
| `type` | ENUM('grade','absence','message','system') | סוג |
| `is_read` | BOOLEAN DEFAULT FALSE | נקרא |
| `created_at` | DATETIME | נוצר ב |
| `link` | VARCHAR(500) NULLABLE | קישור רלוונטי |

---

### `audit_log` - יומן פעולות

| עמודה | סוג | תיאור |
|-------|-----|--------|
| `id` | INTEGER PK | מזהה |
| `user_id` | FK → users.id | מי עשה |
| `action` | VARCHAR(100) | פעולה |
| `resource_type` | VARCHAR(50) | סוג ישות |
| `resource_id` | INTEGER | מזהה ישות |
| `old_value` | JSON | לפני |
| `new_value` | JSON | אחרי |
| `ip_address` | VARCHAR(45) | IP |
| `timestamp` | DATETIME | מועד |

---

## 3. הרשאות לפי תפקיד

### עיקרון חשוב: Role + Scope

כל הרשאה בנויה משני חלקים:
- **Role** — מה מותר לתפקיד הזה לעשות
- **Scope** — על אילו ישויות (הכיתה שלה? השכבה שלה? כל בית הספר?)

```python
# permissions/scope.py

SCOPE_RULES = {
    "grade_coordinator": {
        "students":   "own_grade_level",   # רק תלמידי השכבה שלה
        "classes":    "own_grade_level",
        "grades":     "own_grade_level",
        "attendance": "own_grade_level",
    },
    "subject_coordinator": {
        "grades":     "own_subject",       # רק המקצוע שלה
        "exams":      "own_subject",
    },
    "teacher": {
        "students":   "own_classes",       # רק הכיתות שמלמדת
        "grades":     "own_classes",
        "attendance": "own_classes",
    },
    "parent": {
        "students":   "own_children",      # רק ילדיה
        "grades":     "own_children",
        "attendance": "own_children",
    },
    "student": {
        "grades":     "self",              # רק עצמה
        "attendance": "self",
    },
    "middle_school_manager": {
        "students":   "own_track",         # רק חט"ב
        "classes":    "own_track",
    },
    "high_school_manager": {
        "students":   "own_track",         # רק תיכון
        "classes":    "own_track",
    },
    # principal, vice_principal, pedagogical_director, counselor, system_admin → all
}
```

### מטריצת הרשאות

| פעולה | system_admin | principal | vice | managers | pedagogical | counselor | grade_coord | subject_coord | teacher | student | parent |
|-------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| ניהול משתמשים | ✅ | ➕ | 👁 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| הוספת תלמיד | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| עריכת תלמיד | ✅ | ✅ | ✅ | 🔒scope | ❌ | ✅ | 📝notes | ❌ | ❌ | ❌ | ❌ |
| קריאת ציונים | ✅ | ✅ | ✅ | 🔒scope | ✅ | ✅ | 🔒scope | 🔒scope | 🔒scope | 👤self | 👶kids |
| הזנת ציונים | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | 🔒scope | 🔒scope | ❌ | ❌ |
| קריאת נוכחות | ✅ | ✅ | ✅ | 🔒scope | ✅ | ✅ | 🔒scope | ❌ | 🔒scope | 👤self | 👶kids |
| רישום נוכחות | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | 🔒scope | ❌ | 🔒scope | ❌ | ❌ |
| מידע רפואי | ✅ | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| אירועי משמעת | ✅ | ✅ | ✅ | 🔒scope | ❌ | ✅ | 🔒scope | ❌ | ✅ | ❌ | ❌ |
| דוחות כלליים | ✅ | ✅ | ✅ | 🔒scope | ✅ | 🔒scope | 🔒scope | 🔒scope | 🔒scope | ❌ | ❌ |

**מקרא:** ✅ גישה מלאה | 🔒scope גישה מוגבלת לטווח תפקיד | 👁 קריאה בלבד | ➕ יצירה בלבד | 📝 עדכון הערות | 👤 עצמו בלבד | 👶 ילדיו בלבד | ❌ אין גישה

---

## 4. מסכים / דפים

### אימות
| מסך | נתיב |
|-----|------|
| התחברות | `/login` |
| שינוי סיסמה | `/change-password` |
| שחזור סיסמה | `/forgot-password` |

### לוחות מחוונים
> נתיב אחד `/dashboard` — מרונדר לפי תפקיד

| תפקיד | תוכן הדשבורד |
|-------|-------------|
| מנהלת מערכות | סטטיסטיקות מערכת, ניהול משתמשים, לוג פעולות |
| מנהלת | סיכום כל ביה"ס, התראות, דוחות מהירים |
| מנהלות חטיבה | סיכום החטיבה שלהן |
| מנהלת פדגוגית | מגמות ציונים, בחינות קרובות |
| יועצת | תלמידים בסיכון, פגישות קרובות |
| רכזת שכבה | שכבתה — נוכחות, ציונים, אירועים |
| רכזת מקצוע | ממוצעי מקצועה |
| מורה | הכיתות שלה, שיעורים היום |
| תלמיד | ציונים, נוכחות, הודעות |
| הורה | פרטי ילד/ים, הודעות |

### ניהול תלמידים
| מסך | נתיב |
|-----|------|
| רשימת תלמידים | `/students` |
| פרופיל תלמיד | `/students/<id>` |
| הוספה/עריכה | `/students/new` , `/students/<id>/edit` |
| חיפוש | `/students/search` |
| העברת כיתה | `/students/<id>/transfer` |
| תעודה | `/students/<id>/report-card` |

### ציונים
| מסך | נתיב |
|-----|------|
| הזנת ציונים | `/grades/entry/<class_id>/<subject_id>` |
| ציוני תלמיד | `/students/<id>/grades` |
| ציוני שלי | `/my/grades` |
| ניהול מבחנים | `/exams` |
| סיכום ציונים לכיתה | `/grades/summary/<class_id>` |

### נוכחות
| מסך | נתיב |
|-----|------|
| רישום נוכחות | `/attendance/daily/<class_id>` |
| נוכחות לשיעור | `/attendance/lesson/<schedule_id>` |
| היסטוריית תלמיד | `/students/<id>/attendance` |
| נוכחות שלי | `/my/attendance` |
| אישור היעדרות | `/attendance/<id>/approve` |

### כיתות ומערכת שעות
| מסך | נתיב |
|-----|------|
| רשימת כיתות | `/classes` |
| פרטי כיתה | `/classes/<id>` |
| מערכת שעות | `/classes/<id>/schedule` |
| מערכת שעות שלי | `/my/schedule` |

### הודעות
| מסך | נתיב |
|-----|------|
| תיבת דואר | `/messages` |
| כתיבת הודעה | `/messages/new` |
| הודעה לכיתה/שכבה | `/messages/new?target=class&id=X` |

### דוחות
| מסך | נתיב |
|-----|------|
| סיכום ביה"ס | `/reports/school` |
| דוח שכבה | `/reports/grade/<id>` |
| דוח כיתה | `/reports/class/<id>` |
| מגמות ציונים | `/reports/trends` |
| תלמידים בסיכון | `/reports/at-risk` |
| ייצוא נתונים | `/reports/export` |

### ניהול מערכת
| מסך | נתיב |
|-----|------|
| ניהול משתמשים | `/admin/users` |
| ניהול תפקידים | `/admin/roles` |
| שנות לימודים | `/admin/school-years` |
| הגדרות | `/admin/settings` |
| יומן פעולות | `/admin/audit-log` |

---

## 5. API Endpoints

**Base URL:** `/api/v1`

### Auth
```
POST   /auth/login
POST   /auth/logout
POST   /auth/refresh-token
POST   /auth/change-password
POST   /auth/forgot-password
GET    /auth/me
```

### Users
```
GET    /users
POST   /users
GET    /users/<id>
PUT    /users/<id>
DELETE /users/<id>
PATCH  /users/<id>/activate
GET    /users/<id>/classes
```

### Students
```
GET    /students                       # מסונן לפי scope
POST   /students
GET    /students/<id>
PUT    /students/<id>
DELETE /students/<id>
GET    /students/<id>/grades
GET    /students/<id>/attendance
GET    /students/<id>/report-card
GET    /students/<id>/timeline         # היסטוריה כרונולוגית מלאה
GET    /students/<id>/at-risk          # סיכום סיכון
POST   /students/<id>/transfer
GET    /students/search?q=
GET    /students/export
GET    /students/<id>/guardians
POST   /students/<id>/guardians
```

### Classes & Schedules
```
GET    /classes
POST   /classes
GET    /classes/<id>
PUT    /classes/<id>
GET    /classes/<id>/students
GET    /classes/<id>/schedule
POST   /classes/<id>/teachers
DELETE /classes/<id>/teachers/<tid>
GET    /grade-levels
GET    /grade-levels/<id>/students
GET    /schedules/class/<id>
GET    /schedules/teacher/<id>
```

### Grades
```
GET    /grades                         # מסונן לפי scope
POST   /grades
PUT    /grades/<id>
DELETE /grades/<id>
POST   /grades/bulk                    # הזנת כל הכיתה בבת אחת
GET    /grades/class/<id>/subject/<id>
GET    /grades/averages?class_id=&subject_id=

GET    /exams
POST   /exams
GET    /exams/<id>
PUT    /exams/<id>
DELETE /exams/<id>
GET    /exams/<id>/grades
POST   /exams/<id>/grades/bulk
```

### Attendance
```
GET    /attendance                     # מסונן לפי scope
POST   /attendance
PUT    /attendance/<id>
DELETE /attendance/<id>
POST   /attendance/bulk                # כל הכיתה לשיעור אחד
GET    /attendance/class/<id>/date/<d>
GET    /attendance/student/<id>/summary
PATCH  /attendance/<id>/excuse
```

### Messages & Notifications
```
GET    /messages/inbox
GET    /messages/sent
POST   /messages
POST   /messages/broadcast             # הודעה לכיתה/שכבה שלמה
GET    /messages/<id>
PATCH  /messages/<id>/read
DELETE /messages/<id>
GET    /messages/unread-count
GET    /notifications
PATCH  /notifications/<id>/read
PATCH  /notifications/read-all
```

### Reports
```
GET    /reports/school-summary
GET    /reports/class/<id>
GET    /reports/grade-level/<id>
GET    /reports/teacher/<id>
GET    /reports/student/<id>/full
GET    /reports/attendance/summary
GET    /reports/grades/trends
GET    /reports/at-risk
GET    /reports/export/students        # CSV
GET    /reports/export/grades          # Excel
```

---

## 6. הערות ארכיטקטורה חשובות

### Repository Pattern (לקראת Firebase)
כל גישה ל-DB עוברת דרך `repositories/`. כשמעברים ל-Firebase — מחליפים רק את ה-repositories, שאר הקוד נשאר ללא שינוי.

### הצפנת שדות רגישים
השדות הבאים יוצפנו ברמת שדה (לא רק HTTPS):
- `medical_notes_encrypted`
- `special_needs_notes_encrypted`
- `description_encrypted` (אירועי משמעת)
- `summary_encrypted` (פגישות הורים)

### Soft Delete
כל טבלה ראשית כוללת `deleted_at`. מחיקה לא מוחקת שורות — רק מסמנת אותן.

### Audit Log אוטומטי
Middleware אחיד כותב לטבלת `audit_log` על כל פעולת CREATE/UPDATE/DELETE. לא מסתמכים על קריאות ידניות.

### RTL ועברית
- כל HTML עם `dir="rtl"` ו-`lang="he"`
- CSS גלובלי עם `text-align: right`

### SQLite → Firebase
- שלב א': SQLite עם WAL mode (לביצועים טובים יותר)
- שלב ב': Firebase Firestore + Firebase Auth + Firebase Security Rules
- המעבר דורש תכנון מחדש של ה-data model (NoSQL שונה מ-SQL)

---

## 7. שלבי פיתוח מוצעים

| שלב | תוכן |
|-----|------|
| 1 | מבנה פרויקט, models, DB, migrations |
| 2 | מערכת אימות (login/logout/roles) |
| 3 | ניהול תלמידים (CRUD + חיפוש) |
| 4 | ניהול ציונים + מבחנים |
| 5 | נוכחות |
| 6 | מסכים לפי תפקיד (דשבורדים) |
| 7 | הודעות ותקשורת |
| 8 | דוחות וייצוא |
| 9 | מעבר ל-GitHub |
| 10 | מעבר ל-Firebase |
