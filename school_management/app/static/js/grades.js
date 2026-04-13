/**
 * grades.js - ניהול הזנת ציונים
 */

document.addEventListener('DOMContentLoaded', function () {
    initGradeEntry();
    initGradeStats();
});

function initGradeEntry() {
    const form = document.getElementById('grade-entry-form');
    if (!form) return;

    const maxScore = parseFloat(form.dataset.maxScore || 100);
    const inputs = form.querySelectorAll('input[name^="score_"]');

    inputs.forEach(function (input) {
        const studentId = input.name.replace('score_', '');
        const exemptCheckbox = form.querySelector(`input[name="exempt_${studentId}"]`);

        // Toggle input disabled state based on exempt checkbox
        if (exemptCheckbox) {
            exemptCheckbox.addEventListener('change', function () {
                input.disabled = this.checked;
                input.value = this.checked ? '' : input.value;
                updateRowStyle(input, this.checked);
            });
            // Initialize state
            if (exemptCheckbox.checked) {
                input.disabled = true;
                updateRowStyle(input, true);
            }
        }

        // Validate score range on input
        input.addEventListener('input', function () {
            const val = parseFloat(this.value);
            if (this.value !== '' && (isNaN(val) || val < 0 || val > maxScore)) {
                this.classList.add('input-error');
                showFieldError(this, `ציון חייב להיות בין 0 ל-${maxScore}`);
            } else {
                this.classList.remove('input-error');
                clearFieldError(this);
            }
        });
    });

    // Keyboard navigation: Enter/Tab moves to next score field
    inputs.forEach(function (input, index) {
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                const nextInput = inputs[index + 1];
                if (nextInput) nextInput.focus();
            }
        });
    });

    // Live class average calculation
    inputs.forEach(function (input) {
        input.addEventListener('input', updateLiveAverage);
    });
    updateLiveAverage();
}

function updateLiveAverage() {
    const form = document.getElementById('grade-entry-form');
    if (!form) return;

    const avgEl = document.getElementById('live-average');
    if (!avgEl) return;

    const inputs = form.querySelectorAll('input[name^="score_"]:not(:disabled)');
    const scores = [];
    inputs.forEach(function (input) {
        const val = parseFloat(input.value);
        if (!isNaN(val) && input.value !== '') scores.push(val);
    });

    if (scores.length === 0) {
        avgEl.textContent = '-';
    } else {
        const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
        avgEl.textContent = avg.toFixed(1);
    }
    document.getElementById('live-count').textContent = scores.length;
}

function updateRowStyle(input, isExempt) {
    const row = input.closest('tr');
    if (!row) return;
    row.classList.toggle('exempt-row', isExempt);
}

function initGradeStats() {
    const canvas = document.getElementById('grade-distribution-chart');
    if (!canvas) return;

    // Simple bar chart using Canvas API (no external libs needed)
    const dataStr = canvas.dataset.distribution;
    if (!dataStr) return;

    try {
        const distribution = JSON.parse(dataStr);
        drawDistributionChart(canvas, distribution);
    } catch (e) {
        console.error('Failed to parse distribution data', e);
    }
}

function drawDistributionChart(canvas, distribution) {
    const ctx = canvas.getContext('2d');
    const labels = Object.keys(distribution);
    const values = Object.values(distribution);
    const maxVal = Math.max(...values, 1);
    const w = canvas.width;
    const h = canvas.height;
    const padding = 40;
    const barWidth = (w - padding * 2) / labels.length - 8;

    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = '#f3f4f6';
    ctx.fillRect(0, 0, w, h);

    const colors = ['#16a34a', '#2563eb', '#0891b2', '#d97706', '#dc2626', '#7c3aed'];

    labels.forEach(function (label, i) {
        const barH = ((values[i] / maxVal) * (h - padding * 2));
        const x = padding + i * (barWidth + 8);
        const y = h - padding - barH;

        ctx.fillStyle = colors[i % colors.length];
        ctx.fillRect(x, y, barWidth, barH);

        ctx.fillStyle = '#374151';
        ctx.font = '11px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(label, x + barWidth / 2, h - padding + 14);
        ctx.fillText(values[i], x + barWidth / 2, y - 4);
    });
}

function showFieldError(input, message) {
    let errEl = input.parentNode.querySelector('.field-error');
    if (!errEl) {
        errEl = document.createElement('span');
        errEl.className = 'field-error';
        input.parentNode.appendChild(errEl);
    }
    errEl.textContent = message;
}

function clearFieldError(input) {
    const errEl = input.parentNode.querySelector('.field-error');
    if (errEl) errEl.remove();
}
