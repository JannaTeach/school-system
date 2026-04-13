"""בדיקות ולידטורים"""
import pytest
from app.validators.student_validator import validate_student_form, _valid_israeli_id
from app.validators.grade_validator import (
    validate_exam_form, validate_grade_entry, validate_all_grades
)


# ─── student validator ────────────────────────────────────────────────────────

class TestStudentValidator:

    def _valid_data(self, **overrides):
        data = {
            'student_id': 'STU100',
            'first_name': 'שרה',
            'last_name': 'לוי',
            'id_number': '',
            'gender': 'F',
            'date_of_birth': '2012-05-10',
            'status': 'active',
        }
        data.update(overrides)
        return data

    def test_valid_form_passes(self):
        result = validate_student_form(self._valid_data())
        assert result['is_valid']
        assert result['errors'] == {}

    def test_missing_student_id(self):
        result = validate_student_form(self._valid_data(student_id=''))
        assert not result['is_valid']
        assert 'student_id' in result['errors']

    def test_student_id_too_long(self):
        result = validate_student_form(self._valid_data(student_id='A' * 21))
        assert not result['is_valid']
        assert 'student_id' in result['errors']

    def test_student_id_invalid_chars(self):
        result = validate_student_form(self._valid_data(student_id='STU 100'))
        assert not result['is_valid']
        assert 'student_id' in result['errors']

    def test_missing_first_name(self):
        result = validate_student_form(self._valid_data(first_name=''))
        assert not result['is_valid']
        assert 'first_name' in result['errors']

    def test_missing_last_name(self):
        result = validate_student_form(self._valid_data(last_name=''))
        assert not result['is_valid']
        assert 'last_name' in result['errors']

    def test_valid_israeli_id(self):
        # מספרים תקינים (ספרת ביקורת נכונה)
        assert _valid_israeli_id('123456782')
        assert _valid_israeli_id('039337423')

    def test_invalid_israeli_id_wrong_check_digit(self):
        assert not _valid_israeli_id('123456789')  # ספרת ביקורת שגויה

    def test_invalid_israeli_id_wrong_length(self):
        result = validate_student_form(self._valid_data(id_number='12345'))
        assert not result['is_valid']
        assert 'id_number' in result['errors']

    def test_invalid_gender(self):
        result = validate_student_form(self._valid_data(gender='X'))
        assert not result['is_valid']
        assert 'gender' in result['errors']

    def test_valid_genders(self):
        for gender in ('M', 'F'):
            result = validate_student_form(self._valid_data(gender=gender))
            assert result['is_valid'], f'gender={gender} should be valid'

    def test_future_date_of_birth(self):
        result = validate_student_form(self._valid_data(date_of_birth='2099-01-01'))
        assert not result['is_valid']
        assert 'date_of_birth' in result['errors']

    def test_invalid_date_format(self):
        result = validate_student_form(self._valid_data(date_of_birth='10/05/2012'))
        assert not result['is_valid']
        assert 'date_of_birth' in result['errors']

    def test_invalid_status(self):
        result = validate_student_form(self._valid_data(status='unknown'))
        assert not result['is_valid']
        assert 'status' in result['errors']

    def test_valid_statuses(self):
        for status in ('active', 'inactive', 'transferred'):
            result = validate_student_form(self._valid_data(status=status))
            assert result['is_valid'], f'status={status} should be valid'

    def test_empty_optional_fields_are_ok(self):
        data = self._valid_data(id_number='', gender='', date_of_birth='')
        result = validate_student_form(data)
        assert result['is_valid']

    def test_multiple_errors_collected(self):
        result = validate_student_form({
            'student_id': '',
            'first_name': '',
            'last_name': '',
            'status': 'bad',
        })
        assert not result['is_valid']
        assert len(result['errors']) >= 3


# ─── grade validator ──────────────────────────────────────────────────────────

class TestGradeValidator:

    def _valid_exam_data(self, **overrides):
        data = {
            'name': 'מבחן אמצע שנה',
            'subject_id': '1',
            'class_id': '1',
            'exam_date': '2025-12-01',
            'exam_type': 'test',
            'max_score': '100',
            'weight': '1.0',
        }
        data.update(overrides)
        return data

    def test_valid_exam_passes(self):
        result = validate_exam_form(self._valid_exam_data())
        assert result['is_valid']

    def test_missing_name(self):
        result = validate_exam_form(self._valid_exam_data(name=''))
        assert not result['is_valid']
        assert 'name' in result['errors']

    def test_name_too_long(self):
        result = validate_exam_form(self._valid_exam_data(name='א' * 101))
        assert not result['is_valid']
        assert 'name' in result['errors']

    def test_missing_subject_id(self):
        result = validate_exam_form(self._valid_exam_data(subject_id=''))
        assert not result['is_valid']
        assert 'subject_id' in result['errors']

    def test_missing_class_id(self):
        result = validate_exam_form(self._valid_exam_data(class_id=''))
        assert not result['is_valid']
        assert 'class_id' in result['errors']

    def test_missing_exam_date(self):
        result = validate_exam_form(self._valid_exam_data(exam_date=''))
        assert not result['is_valid']
        assert 'exam_date' in result['errors']

    def test_invalid_exam_date_format(self):
        result = validate_exam_form(self._valid_exam_data(exam_date='01/12/2025'))
        assert not result['is_valid']
        assert 'exam_date' in result['errors']

    def test_invalid_exam_type(self):
        result = validate_exam_form(self._valid_exam_data(exam_type='unknown'))
        assert not result['is_valid']
        assert 'exam_type' in result['errors']

    def test_valid_exam_types(self):
        for t in ('test', 'quiz', 'project', 'bagrut', 'participation', 'other'):
            result = validate_exam_form(self._valid_exam_data(exam_type=t))
            assert result['is_valid'], f'exam_type={t} should be valid'

    def test_negative_max_score(self):
        result = validate_exam_form(self._valid_exam_data(max_score='-5'))
        assert not result['is_valid']
        assert 'max_score' in result['errors']

    def test_max_score_too_high(self):
        result = validate_exam_form(self._valid_exam_data(max_score='200'))
        assert not result['is_valid']
        assert 'max_score' in result['errors']

    def test_negative_weight(self):
        result = validate_exam_form(self._valid_exam_data(weight='-1'))
        assert not result['is_valid']
        assert 'weight' in result['errors']

    def test_weight_too_high(self):
        result = validate_exam_form(self._valid_exam_data(weight='11'))
        assert not result['is_valid']
        assert 'weight' in result['errors']


class TestGradeEntryValidator:

    def test_valid_score(self):
        score, error = validate_grade_entry('85', False, 100.0)
        assert score == 85.0
        assert error is None

    def test_empty_score_is_ok(self):
        score, error = validate_grade_entry('', False, 100.0)
        assert score is None
        assert error is None

    def test_exempt_no_score(self):
        score, error = validate_grade_entry('', True, 100.0)
        assert score is None
        assert error is None

    def test_exempt_with_score_is_error(self):
        score, error = validate_grade_entry('80', True, 100.0)
        assert error is not None

    def test_score_exceeds_max(self):
        score, error = validate_grade_entry('110', False, 100.0)
        assert error is not None

    def test_negative_score(self):
        score, error = validate_grade_entry('-5', False, 100.0)
        assert error is not None

    def test_non_numeric_score(self):
        score, error = validate_grade_entry('abc', False, 100.0)
        assert error is not None

    def test_zero_score_valid(self):
        score, error = validate_grade_entry('0', False, 100.0)
        assert score == 0.0
        assert error is None

    def test_max_score_exactly_valid(self):
        score, error = validate_grade_entry('100', False, 100.0)
        assert score == 100.0
        assert error is None

    def test_float_score_valid(self):
        score, error = validate_grade_entry('87.5', False, 100.0)
        assert score == 87.5
        assert error is None
