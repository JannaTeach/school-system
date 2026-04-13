"""הגדרת תפקידים והרשאות Scope"""

SCOPE_RULES = {
    "grade_coordinator": {
        "students": "own_grade_level",
        "classes": "own_grade_level",
        "grades": "own_grade_level",
        "attendance": "own_grade_level",
    },
    "subject_coordinator": {
        "grades": "own_subject",
        "exams": "own_subject",
    },
    "teacher": {
        "students": "own_classes",
        "grades": "own_classes",
        "attendance": "own_classes",
    },
    "parent": {
        "students": "own_children",
        "grades": "own_children",
        "attendance": "own_children",
    },
    "student": {
        "grades": "self",
        "attendance": "self",
    },
    "middle_school_manager": {
        "students": "own_track",
        "classes": "own_track",
    },
    "high_school_manager": {
        "students": "own_track",
        "classes": "own_track",
    },
}

# תפקידים עם גישה מלאה
FULL_ACCESS_ROLES = [
    'system_admin', 'principal', 'vice_principal',
    'pedagogical_director', 'counselor'
]

# רמות הרשאה לפי פעולה
ROLE_LEVELS = {
    'system_admin': 1,
    'principal': 2,
    'vice_principal': 3,
    'middle_school_manager': 3,
    'high_school_manager': 3,
    'pedagogical_director': 3,
    'counselor': 4,
    'grade_coordinator': 5,
    'subject_coordinator': 5,
    'teacher': 6,
    'student': 7,
    'parent': 7,
}
