const form = document.querySelector('#procuredesk-form');

function updateRows(list) {
    const rows = [...list.querySelectorAll('.record-row')];
    rows.forEach((row, index) => {
        row.querySelector('legend').textContent =
            `${list.dataset.recordName} ${index + 1}`;
        row.querySelector('.remove-button').disabled = rows.length === 1;
    });
}

document.querySelectorAll('[data-record-list]').forEach((list) => {
    updateRows(list);
    list.addEventListener('click', (event) => {
        if (!event.target.closest('.remove-button') || list.children.length <= 1) {
            return;
        }
        event.target.closest('.record-row').remove();
        updateRows(list);
    });
});

document.querySelectorAll('[data-add-record]').forEach((button) => {
    button.addEventListener('click', () => {
        const key = button.dataset.addRecord;
        const template = document.querySelector(`[data-row-template="${key}"]`);
        const list = document.querySelector(`[data-record-list="${key}"]`);
        list.append(template.content.cloneNode(true));
        updateRows(list);
        list.lastElementChild.querySelector('input, select').focus();
    });
});

function csvCell(value) {
    const text = value.trim();
    return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

form.addEventListener('submit', () => {
    document.querySelectorAll('[data-record-list]').forEach((list) => {
        const records = [...list.querySelectorAll('.record-row')].map((row) =>
            [...row.querySelectorAll('[data-column]')]
                .map((field) => csvCell(field.value))
                .join(',')
        );
        document.querySelector(`#${list.dataset.recordList}`).value = records.join('\n');
    });
});

/* Themes */
const themeButtons = document.querySelectorAll('[data-theme-option]');
function setTheme(name) {
    document.documentElement.dataset.theme = name;
    try { localStorage.setItem('pd-theme', name); } catch (e) { /* storage unavailable */ }
    themeButtons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.themeOption === name)));
}
themeButtons.forEach((b) => b.addEventListener('click', () => setTheme(b.dataset.themeOption)));
setTheme(document.documentElement.dataset.theme || 'noir');

/* Dashboard summary built from the result tables */
function tableRows(title) {
    const heading = [...document.querySelectorAll('article[aria-label=Results] h2')].find((h) => h.textContent === title);
    if (!heading) return [];
    return [...heading.closest('section').querySelectorAll('tbody tr')]
        .map((tr) => [...tr.cells].map((c) => c.textContent));
}

function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

function drawBars(target, items, emptyText) {
    target.replaceChildren();
    if (!items.length) { target.append(el('p', 'bar-empty', emptyText)); return; }
    items.forEach(({ label, share, text }) => {
        const row = el('div', 'bar-row');
        const track = el('div', 'bar-track');
        const fill = el('div', 'bar-fill');
        fill.style.width = '0%';
        requestAnimationFrame(() => requestAnimationFrame(() => {
            fill.style.width = `${Math.max(0, Math.min(100, share))}%`;
        }));
        track.append(fill);
        row.append(el('span', '', label), track, el('strong', '', text));
        target.append(row);
    });
}

function rupees(paise) {
    return `${(paise).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
}

function countUp(selector, target, format) {
    const node = document.querySelector(selector);
    if (!Number.isFinite(target)) { node.textContent = '-'; return; }
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const start = performance.now();
    const duration = reduce ? 0 : 1100;
    (function frame(now) {
        const t = duration ? Math.min(1, (now - start) / duration) : 1;
        node.textContent = format(Math.round(target * (1 - Math.pow(1 - t, 3))));
        if (t < 1) requestAnimationFrame(frame);
    })(start);
}

function updateDashboard() {
    const ranking = tableRows('Quote ranking');
    const orders = tableRows('Order follow-up');
    const reliability = tableRows('Supplier reliability');
    const totals = ranking.map((r) => Number(r[4]));
    countUp('#kpi-quotes', ranking.length || NaN, String);
    countUp('#kpi-best', totals.length ? Math.min(...totals) : NaN, rupees);
    countUp('#kpi-overdue', orders.length ? orders.filter((r) => r[1] === 'Yes').length : NaN, String);
    countUp('#kpi-suppliers', reliability.length || NaN, String);

    const top = Math.max(...totals, 1);
    drawBars(document.querySelector('#chart-totals'),
        ranking.map((r, i) => ({ label: r[0], share: (totals[i] / top) * 100, text: rupees(totals[i]) })),
        'Fix the inputs to see totals.');
    drawBars(document.querySelector('#chart-reliability'),
        reliability.map((r) => ({ label: r[0], share: parseFloat(r[1]) || 0, text: r[1] })),
        'Fix the inputs to see reliability.');
}
updateDashboard();

/* Search filters rows in the result tables */
document.querySelector('#search').addEventListener('input', (event) => {
    const term = event.target.value.trim().toLowerCase();
    document.querySelectorAll('article[aria-label=Results] tbody tr').forEach((tr) => {
        tr.hidden = term !== '' && !tr.textContent.toLowerCase().includes(term);
    });
});


/* Animated background: drifting light lines and wireframe ridges */
(function buildBackground() {
    const ns = 'http://www.w3.org/2000/svg';
    const lines = document.querySelector('.lines');
    for (let i = 0; i < 7; i++) {
        const line = document.createElement('i');
        line.style.left = `${8 + i * 14 + (i % 2) * 3}%`;
        line.style.setProperty('--d', `${10 + (i * 3) % 9}s`);
        line.style.setProperty('--dl', `-${i * 2}s`);
        lines.append(line);
    }
    document.querySelectorAll('.ridge').forEach((svg, side) => {
        for (let k = 0; k < 22; k++) {
            let d = '';
            for (let x = 0; x <= 600; x += 10) {
                const peak = 150 * Math.exp(-Math.pow((x - 220) / 170, 2)) + 60 * Math.sin(x / 38 + k * 0.18 + side);
                const y = 130 + k * 13 - peak + 14 * Math.sin(x / 9 + k);
                d += `${x ? 'L' : 'M'}${x} ${y.toFixed(1)}`;
            }
            const path = document.createElementNS(ns, 'path');
            path.setAttribute('d', d);
            path.style.animationDelay = `-${(k * 0.35).toFixed(2)}s`;
            svg.append(path);
        }
    });
})();

/* Scroll reveal and cursor glow on cards */
(function motion() {
    const targets = document.querySelectorAll('.kpi, .insights section, .workspace > section, article[aria-label=Results] > section');
    targets.forEach((node, i) => { node.classList.add('reveal'); node.style.transitionDelay = `${(i % 4) * 80}ms`; });
    if (!('IntersectionObserver' in window)) { targets.forEach((n) => n.classList.add('in')); return; }
    const seen = new IntersectionObserver((entries) => entries.forEach((entry) => {
        if (entry.isIntersecting) { entry.target.classList.add('in'); seen.unobserve(entry.target); }
    }), { threshold: 0.08 });
    targets.forEach((node) => seen.observe(node));
    document.addEventListener('pointermove', (event) => {
        const card = event.target.closest && event.target.closest('section, .kpi');
        if (!card) return;
        const box = card.getBoundingClientRect();
        card.style.setProperty('--mx', `${event.clientX - box.left}px`);
        card.style.setProperty('--my', `${event.clientY - box.top}px`);
    });
})();
