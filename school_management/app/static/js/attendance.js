/**
 * attendance.js - ניהול נוכחות יומית
 */

document.addEventListener('DOMContentLoaded', function () {
    initAttendanceForm();
    initBulkActions();
    updateStats();
});

function initAttendanceForm() {
    const form = document.getElementById('attendance-form');
    if (!form) return;

    // Listen for any status change
    form.addEventListener('change', function (e) {
        if (e.target.matches('select[name^="status_"], input[name^="status_"]')) {
            updateRowHighlight(e.target);
            updateStats();
        }
    });

    // Initialize row highlights
    form.querySelectorAll('select[name^="status_"]').forEach(updateRowHighlight);
}

function updateRowHighlight(select) {
    const row = select.closest('tr');
    if (!row) return;
    row.classList.remove('row-absent', 'row-late', 'row-excused', 'row-present');
    row.classList.add('row-' + select.value);
}

function initBulkActions() {
    document.getElementById('mark-all-present')?.addEventListener('click', function () {
        setAllStatus('present');
    });
    document.getElementById('mark-all-absent')?.addEventListener('click', function () {
        setAllStatus('absent');
    });
}

function setAllStatus(status) {
    document.querySelectorAll('select[name^="status_"]').forEach(function (sel) {
        sel.value = status;
        updateRowHighlight(sel);
    });
    updateStats();
}

function updateStats() {
    const selects = document.querySelectorAll('select[name^="status_"]');
    if (!selects.length) return;

    const counts = { present: 0, absent: 0, late: 0, excused: 0 };
    selects.forEach(function (sel) {
        counts[sel.value] = (counts[sel.value] || 0) + 1;
    });

    const total = selects.length;

    setEl('stat-present', counts.present);
    setEl('stat-absent', counts.absent);
    setEl('stat-late', counts.late);
    setEl('stat-excused', counts.excused);
    setEl('stat-total', total);

    const rateEl = document.getElementById('stat-rate');
    if (rateEl && total > 0) {
        const present = counts.present + counts.late + counts.excused;
        rateEl.textContent = Math.round(present / total * 100) + '%';
    }
}

function setEl(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
}
