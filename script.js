const configurations = {
    quotes: {
    columns: ["Supplier", "Quantity", "Unit price (paise)", "Delivery (paise)"],
    types: ["text", "number", "number", "number"],
    defaults: ["", "1", "0", "0"],
    button: "+ Add supplier"
    },

    orders: {
        columns: ["Order ID", "Today", "Due day", "Outstanding", "Active"],
        types: ["text", "number", "number", "number", "select"],
        defaults: ["", "1", "1", "0", "yes"],
        button: "+ Add order"
    },

    history: {
        columns: ["Supplier", "On-time", "Completed", "Pending"],
        types: ["text", "number", "number", "number"],
        defaults: ["", "0", "0", "0"],
        button: "+ Add delivery history"
    },

    stock: {
    columns: ["Supplier", "Available stock"],
    types: ["text", "number"],
    defaults: ["", "0"],
    button: "+ Add supplier stock"
    },
};


function parseCSV(text) {
    const rows = [];
    let row = [];
    let value = "";
    let quoted = false;

    for (let i = 0; i < text.length; i++) {
        const char = text[i];

        if (char === '"') {
            if (quoted && text[i + 1] === '"') {
                value += '"';
                i++;
            } else {
                quoted = !quoted;
            }
        } else if (char === "," && !quoted) {
            row.push(value);
            value = "";
        } else if (char === "\n" && !quoted) {
            row.push(value);
            rows.push(row);
            row = [];
            value = "";
        } else if (char !== "\r" || quoted) {
            value += char;
        }
    }

    row.push(value);
    rows.push(row);

    return rows;
}


function escapeCSV(value) {
    if (/[",\n\r]/.test(value)) {
        return '"' + value.replace(/"/g, '""') + '"';
    }

    return value;
}


function createEditor(id, config) {
    const textarea = document.getElementById(id);

    if (!textarea) return;

    const container = document.createElement("div");
    container.className = "input-editor";

    const rowsContainer = document.createElement("div");

    container.appendChild(rowsContainer);


    function addRow(values) {
        const row = document.createElement("div");
        row.className = "editor-row";

        config.columns.forEach((column, index) => {
            const field = document.createElement("div");
            field.className = "editor-field";

            const label = document.createElement("span");
            label.textContent = column;

            let input;

            if (config.types[index] === "select") {
                input = document.createElement("select");

                ["yes", "no"].forEach(value => {
                    const option = document.createElement("option");

                    option.value = value;
                    option.textContent = value === "yes" ? "Yes" : "No";

                    input.appendChild(option);
                });
            } else {
                input = document.createElement("input");
                input.type = config.types[index];

                if (input.type === "number") {
                    input.min = "0";
                    input.step = "1";
                }
            }

            input.value = values[index] ?? "";
            input.required = true;

            input.setAttribute("aria-label", column);

            field.appendChild(label);
            field.appendChild(input);
            row.appendChild(field);
        });

        const removeButton = document.createElement("button");

        removeButton.type = "button";
        removeButton.textContent = "Remove";
        removeButton.className = "remove-row";

        removeButton.addEventListener("click", () => {
            row.remove();
        });

        row.appendChild(removeButton);
        rowsContainer.appendChild(row);
    }


    const initialRows = parseCSV(textarea.value);

    initialRows.forEach(values => {
        addRow(values);
    });


    const addButton = document.createElement("button");

    addButton.type = "button";
    addButton.textContent = config.button;
    addButton.className = "add-row";

    addButton.addEventListener("click", () => {
        addRow(config.defaults);
    });

    container.appendChild(addButton);

    textarea.after(container);

    textarea.hidden = true;
    textarea.required = false;


    textarea.form.addEventListener("submit", () => {
        const rows = rowsContainer.querySelectorAll(".editor-row");

        const data = Array.from(rows).map(row => {
            const inputs = row.querySelectorAll("input, select");

            return Array.from(inputs)
                .map(input => escapeCSV(input.value))
                .join(",");
        });

        textarea.value = data.join("\n");
    });
}


document.addEventListener("DOMContentLoaded", () => {
    Object.entries(configurations).forEach(([id, config]) => {
        createEditor(id, config);
    });
});
