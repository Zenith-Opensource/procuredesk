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
