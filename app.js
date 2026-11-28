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
setTheme(document.documentElement.dataset.theme || 'light');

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
        fill.style.width = `${Math.max(0, Math.min(100, share))}%`;
        track.append(fill);
        row.append(el('span', '', label), track, el('strong', '', text));
        target.append(row);
    });
}

function rupees(paise) {
    return `${(paise).toLocaleString('en-IN', { maximumFractionDigits: 2 })}`;
}

function updateDashboard() {
    const ranking = tableRows('Quote ranking');
    const orders = tableRows('Order follow-up');
    const reliability = tableRows('Supplier reliability');
    const totals = ranking.map((r) => Number(r[4]));
    const set = (id, value) => { document.querySelector(id).textContent = value; };
    set('#kpi-quotes', ranking.length || '-');
    set('#kpi-best', totals.length ? rupees(Math.min(...totals)) : '-');
    set('#kpi-overdue', orders.length ? orders.filter((r) => r[1] === 'Yes').length : '-');
    set('#kpi-suppliers', reliability.length || '-');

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

