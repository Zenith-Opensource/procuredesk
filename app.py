"""Local classroom server for ProcureDesk. Run from the folder containing workflows.py."""

import argparse
import csv
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import StringIO
from pathlib import Path
from string import Template
from typing import Dict, List, Optional
from urllib.parse import parse_qs

from journal import (
    DEFAULT_JOURNAL_PATH,
    delete_decision,
    format_reliability,
    load_decisions,
    record_decision,
)
from product import FIELDS, PROMPT, TITLE, evaluate_dashboard

ROOT = Path(__file__).resolve().parent

JOURNAL_FIELD_DEFAULTS = {
    "selected_supplier": "",
    "quoted_cost": "",
    "supplier_reliability": "",
    "compared_supplier": "",
    "cheapest_cost": "",
    "reason": "",
}


def _parse_datasets(values: Dict[str, str]) -> Dict[str, List[List[str]]]:
    """Extract and validate CSV blocks for the three core workflows."""
    datasets: Dict[str, List[List[str]]] = {}
    for key, label, _, example in FIELDS:
        raw_text = values.get(key, example).strip()
        rows = list(csv.reader(StringIO(raw_text), strict=True))
        if not rows or len(rows) > 200 or any(not row or any(not v.strip() for v in row) for row in rows):
            raise ValueError(f"{label}: enter 1 to 200 complete rows.")
        datasets[key] = rows
    return datasets


def _render_inputs(values: Dict[str, str]) -> str:
    """Render the three workflow CSV textareas."""
    parts = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        rows = min(6, max(2, example.count("\n") + 2))
        parts.append(
            f'<label for="{key}">{escape(label)}</label>'
            f'<small>{escape(hint)}</small>'
            f'<textarea id="{key}" name="{key}" rows="{rows}" required>{escape(value)}</textarea>'
        )
    return "".join(parts)


def _render_summary_cards(dashboard: Dict, journal_count: int) -> str:
    """Render top-level KPI summary cards for the buyer."""
    preferred = dashboard["preferred"]
    overdue = dashboard["overdue_items"]
    overdue_count = len(overdue)
    due_today_count = dashboard["due_today_count"]

    if overdue_count:
        overdue_headline = f"{overdue_count} overdue"
        overdue_sub = ", ".join(f"{o['order']} ({o['left']} due)" for o in overdue[:2])
        overdue_cls = "kpi-alert"
    else:
        overdue_headline = "0 overdue"
        overdue_sub = (
            f"{due_today_count} due today (on time)" if due_today_count else "No follow-ups needed"
        )
        overdue_cls = "kpi-ok"

    return (
        '<div class="kpi-grid">'
        '<div class="kpi-card kpi-preferred">'
        '<span class="kpi-label">Preferred quote</span>'
        f'<strong class="kpi-value">{escape(preferred["supplier"])} · {preferred["total"]:,} paise</strong>'
        f'<span class="kpi-sub">{escape(dashboard["preferred_note"])}</span>'
        "</div>"
        f'<div class="kpi-card {overdue_cls}">'
        '<span class="kpi-label">Order follow-ups</span>'
        f'<strong class="kpi-value">{escape(overdue_headline)}</strong>'
        f'<span class="kpi-sub">{escape(overdue_sub)}</span>'
        "</div>"
        '<div class="kpi-card">'
        '<span class="kpi-label">Suppliers tracked</span>'
        f'<strong class="kpi-value">{len(dashboard["reliability_rows"])}</strong>'
        f'<span class="kpi-sub">{due_today_count} order(s) due today</span>'
        "</div>"
        '<div class="kpi-card">'
        '<span class="kpi-label">Decision journal</span>'
        f'<strong class="kpi-value">{journal_count} saved</strong>'
        '<span class="kpi-sub">Persistent buyer log</span>'
        "</div>"
        "</div>"
    )


def _render_quote_table(dashboard: Dict) -> str:
    """Render the quote ranking table with arithmetic and journal quick-fill buttons."""
    cheapest_supplier = dashboard["cheapest_supplier"]
    lowest_total = dashboard["lowest_total"]
    rows_html = []
    for item in dashboard["ranked_quotes"]:
        badge_cls = "badge-preferred" if item["badge"] == "preferred" else "badge-neutral"
        rel_value = item["reliability"]
        compared = "" if item["supplier"] == cheapest_supplier else cheapest_supplier
        compared_cost = "" if item["supplier"] == cheapest_supplier else str(lowest_total)
        rows_html.append(
            "<tr>"
            f'<td><span class="badge {badge_cls}">{escape(item["rank_label"])}</span></td>'
            f'<td><strong>{escape(item["supplier"])}</strong></td>'
            f'<td>{item["units"]}</td>'
            f'<td>{item["unit_price"]:,}</td>'
            f'<td>{item["delivery"]:,}</td>'
            f'<td><code>{escape(item["arithmetic"])}</code></td>'
            f'<td><strong>{item["total"]:,}</strong></td>'
            "<td>"
            '<button type="button" class="btn-mini js-prefill" '
            f'data-supplier="{escape(item["supplier"])}" '
            f'data-cost="{item["total"]}" '
            f'data-reliability="{escape(rel_value)}" '
            f'data-compared="{escape(compared)}" '
            f'data-compared-cost="{escape(compared_cost)}">'
            "Log decision</button>"
            "</td>"
            "</tr>"
        )
    return (
        "<section>"
        '<div class="section-head"><h2>Quote ranking (lowest total first)</h2>'
        f'<span class="pill">Preferred: {escape(cheapest_supplier)} ({lowest_total:,} paise)</span></div>'
        '<div class="scroll"><table><thead><tr>'
        "<th>Rank</th><th>Supplier</th><th>Units</th><th>Unit price (paise)</th>"
        "<th>Delivery (paise)</th><th>Calculation</th><th>Delivered total (paise)</th><th>Action</th>"
        "</tr></thead><tbody>"
        + "".join(rows_html)
        + "</tbody></table></div></section>"
    )


def _render_order_table(dashboard: Dict) -> str:
    """Render order follow-up table highlighting overdue vs due-today orders."""
    rows_html = []
    for item in dashboard["order_items"]:
        tag = item["tag"]
        badge_cls = {
            "overdue": "badge-overdue",
            "due-today": "badge-due-today",
            "ok": "badge-ok",
            "muted": "badge-muted",
        }.get(tag, "badge-neutral")
        rows_html.append(
            "<tr>"
            f'<td><strong>{escape(item["order"])}</strong></td>'
            f'<td>{item["today"]}</td>'
            f'<td>{item["due"]}</td>'
            f'<td>{item["left"]}</td>'
            f'<td>{"Yes" if item["active"] else "No"}</td>'
            f'<td>{"Yes" if item["is_late"] else "No"}</td>'
            f'<td><span class="badge {badge_cls}">{escape(item["status"])}</span></td>'
            "</tr>"
        )
    return (
        "<section>"
        "<h2>Order follow-up</h2>"
        '<div class="scroll"><table><thead><tr>'
        "<th>Order</th><th>Today</th><th>Due day</th><th>Units due</th>"
        "<th>Active</th><th>Overdue?</th><th>Follow-up status</th>"
        "</tr></thead><tbody>"
        + "".join(rows_html)
        + "</tbody></table></div></section>"
    )


def _render_reliability_table(dashboard: Dict) -> str:
    """Render supplier reliability table using completed orders only."""
    rows_html = []
    for name, on_time, completed, pending, rate_text in dashboard["reliability_rows"]:
        badge_cls = "badge-muted" if rate_text == "No completed orders" else "badge-ok"
        rows_html.append(
            "<tr>"
            f'<td><strong>{escape(name)}</strong></td>'
            f"<td>{on_time}</td>"
            f"<td>{completed}</td>"
            f"<td>{pending}</td>"
            f'<td><span class="badge {badge_cls}">{escape(rate_text)}</span></td>'
            "</tr>"
        )
    return (
        "<section>"
        "<h2>Supplier reliability</h2>"
        '<div class="scroll"><table><thead><tr>'
        "<th>Supplier</th><th>On-time</th><th>Completed</th>"
        "<th>Pending (excluded)</th><th>On-time reliability</th>"
        "</tr></thead><tbody>"
        + "".join(rows_html)
        + "</tbody></table></div></section>"
    )


def _render_journal_section(
    values: Dict[str, str],
    journal_values: Dict[str, str],
    entries: List[Dict],
    journal_notice: Optional[str] = None,
    journal_error: Optional[str] = None,
) -> str:
    """Render the Supplier Decision Journal form and saved entries list."""
    hidden_workflows = "".join(
        f'<input type="hidden" name="{key}" class="js-sync-{key}" value="{escape(values.get(key, example))}">'
        for key, _, _, example in FIELDS
    )

    banner = ""
    if journal_error:
        banner = f'<div class="banner banner-error" role="alert">{escape(journal_error)}</div>'
    elif journal_notice:
        banner = f'<div class="banner banner-success" role="status">{escape(journal_notice)}</div>'

    if entries:
        entry_rows = []
        for entry in entries:
            rel_text = format_reliability(entry.get("supplier_reliability"))
            cost = entry.get("quoted_cost", 0)
            alt_supplier = entry.get("compared_supplier", "")
            alt_cost = entry.get("cheapest_cost")
            comparison = "—"
            if alt_supplier and alt_cost is not None:
                diff = cost - alt_cost
                sign = "+" if diff > 0 else ""
                comparison = f"vs {alt_supplier} ({alt_cost:,} paise, {sign}{diff:,})"
            elif alt_supplier:
                comparison = f"vs {alt_supplier}"

            entry_rows.append(
                "<tr>"
                f'<td><small>{escape(str(entry.get("created_at", "")))}</small></td>'
                f'<td><strong>{escape(str(entry.get("selected_supplier", "")))}</strong></td>'
                f"<td>{cost:,} paise</td>"
                f'<td><span class="badge badge-ok">{escape(rel_text)}</span></td>'
                f"<td>{escape(comparison)}</td>"
                f'<td class="reason-cell">{escape(str(entry.get("reason", "")))}</td>'
                "<td>"
                '<form method="post" action="/" class="inline-form">'
                '<input type="hidden" name="action" value="delete_decision">'
                f'<input type="hidden" name="entry_id" value="{escape(str(entry.get("id", "")))}">'
                f"{hidden_workflows}"
                '<button type="submit" class="btn-danger-mini">Delete</button>'
                "</form>"
                "</td>"
                "</tr>"
            )
        entries_html = (
            '<div class="scroll"><table><thead><tr>'
            "<th>Saved</th><th>Selected</th><th>Delivered cost</th>"
            "<th>Reliability</th><th>Comparison</th><th>Decision reason</th><th></th>"
            "</tr></thead><tbody>"
            + "".join(entry_rows)
            + "</tbody></table></div>"
        )
    else:
        entries_html = (
            '<div class="empty-state">'
            "No supplier decisions recorded yet. Click <strong>Log decision</strong> on any quote row "
            "above or fill the form below to record why you picked a supplier."
            "</div>"
        )

    return (
        '<section id="decision-journal">'
        '<div class="section-head"><h2>Supplier Decision Journal</h2>'
        '<span class="pill">Original Feature</span></div>'
        '<p class="section-intro">Record why you chose a supplier — especially when higher reliability '
        "justifies a higher delivered cost.</p>"
        f"{banner}"
        '<form method="post" action="/" class="journal-form" novalidate>'
        '<input type="hidden" name="action" value="add_decision">'
        f"{hidden_workflows}"
        '<div class="form-grid">'
        '<div><label for="selected_supplier">Selected supplier</label>'
        f'<input id="selected_supplier" name="selected_supplier" type="text" placeholder="e.g. A" value="{escape(journal_values["selected_supplier"])}" required></div>'
        '<div><label for="quoted_cost">Quoted delivered cost (paise)</label>'
        f'<input id="quoted_cost" name="quoted_cost" type="text" placeholder="e.g. 1200" value="{escape(journal_values["quoted_cost"])}" required></div>'
        '<div><label for="supplier_reliability">Supplier reliability (%)</label>'
        f'<input id="supplier_reliability" name="supplier_reliability" type="text" placeholder="e.g. 75.0 or No completed orders" value="{escape(journal_values["supplier_reliability"])}" required></div>'
        '<div><label for="compared_supplier">Compared against (optional)</label>'
        f'<input id="compared_supplier" name="compared_supplier" type="text" placeholder="e.g. B" value="{escape(journal_values["compared_supplier"])}"></div>'
        '<div><label for="cheapest_cost">Cheapest alternative cost (paise, optional)</label>'
        f'<input id="cheapest_cost" name="cheapest_cost" type="text" placeholder="e.g. 1100" value="{escape(journal_values["cheapest_cost"])}"></div>'
        "</div>"
        '<label for="reason">Decision reason</label>'
        '<small>Explain why this supplier was selected (minimum 5 characters).</small>'
        f'<textarea id="reason" name="reason" rows="2" placeholder="e.g. Chose Supplier A (+100 paise) for 75.0% proven on-time reliability over Supplier B with no completed history." required>{escape(journal_values["reason"])}</textarea>'
        '<button type="submit">Save decision to journal</button>'
        "</form>"
        '<h3 class="subheading">Saved decisions</h3>'
        f"{entries_html}"
        "</section>"
    )


def render(
    values: Dict[str, str],
    journal_values: Optional[Dict[str, str]] = None,
    journal_notice: Optional[str] = None,
    journal_error: Optional[str] = None,
    journal_path: Path = DEFAULT_JOURNAL_PATH,
) -> str:
    """Render the full ProcureDesk HTML dashboard."""
    j_vals = {**JOURNAL_FIELD_DEFAULTS, **(journal_values or {})}
    entries = load_decisions(journal_path)
    inputs_html = _render_inputs(values)

    try:
        datasets = _parse_datasets(values)
        dashboard = evaluate_dashboard(datasets)
        result_html = (
            _render_summary_cards(dashboard, len(entries))
            + _render_quote_table(dashboard)
            + _render_order_table(dashboard)
            + _render_reliability_table(dashboard)
        )
    except (ValueError, csv.Error) as exc:
        result_html = (
            '<section class="banner-error-card" role="alert">'
            "<h2>Check your workflow input</h2>"
            f"<p>{escape(str(exc))}</p>"
            "</section>"
        )

    result_html += _render_journal_section(
        values=values,
        journal_values=j_vals,
        entries=entries,
        journal_notice=journal_notice,
        journal_error=journal_error,
    )
    return Template((ROOT / "index.html").read_text(encoding="utf-8")).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields=inputs_html,
        result=result_html,
    )


def handle_post_data(
    form_values: Dict[str, str],
    journal_path: Path = DEFAULT_JOURNAL_PATH,
) -> str:
    """Process POST parameters for workflow evaluation and decision journal actions."""
    action = form_values.get("action", "evaluate")
    workflow_values = {
        key: form_values[key] for key, _, _, _ in FIELDS if key in form_values
    }

    if action == "add_decision":
        journal_inputs = {
            field: form_values.get(field, "") for field in JOURNAL_FIELD_DEFAULTS
        }
        try:
            saved = record_decision(
                selected_supplier=journal_inputs["selected_supplier"],
                quoted_cost=journal_inputs["quoted_cost"],
                supplier_reliability=journal_inputs["supplier_reliability"],
                reason=journal_inputs["reason"],
                compared_supplier=journal_inputs["compared_supplier"],
                cheapest_cost=journal_inputs["cheapest_cost"],
                path=journal_path,
            )
            return render(
                workflow_values,
                journal_values=JOURNAL_FIELD_DEFAULTS,
                journal_notice=(
                    f"Saved decision for supplier {saved['selected_supplier']} "
                    f"({saved['quoted_cost']:,} paise)."
                ),
                journal_path=journal_path,
            )
        except ValueError as exc:
            return render(
                workflow_values,
                journal_values=journal_inputs,
                journal_error=str(exc),
                journal_path=journal_path,
            )

    if action == "delete_decision":
        entry_id = form_values.get("entry_id", "")
        removed = delete_decision(entry_id, path=journal_path)
        notice = "Removed decision entry from journal." if removed else None
        error = None if removed else "Decision entry was not found."
        return render(
            workflow_values,
            journal_notice=notice,
            journal_error=error,
            journal_path=journal_path,
        )

    return render(workflow_values, journal_path=journal_path)


class Handler(BaseHTTPRequestHandler):
    """HTTP request handler for the ProcureDesk local web app."""

    journal_path = DEFAULT_JOURNAL_PATH

    def respond(self, data: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/style.css":
            self.respond((ROOT / "style.css").read_bytes(), "text/css; charset=utf-8")
        elif self.path == "/":
            self.respond(
                render({}, journal_path=self.journal_path).encode("utf-8"),
                "text/html; charset=utf-8",
            )
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        if self.path != "/":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 64000:
                self.send_error(413)
                return
            raw_body = self.rfile.read(size).decode("utf-8")
            parsed = parse_qs(raw_body, keep_blank_values=True)
        except (ValueError, UnicodeError):
            self.send_error(400)
            return
        flat_values = {key: vals[0] for key, vals in parsed.items()}
        html = handle_post_data(flat_values, journal_path=self.journal_path)
        self.respond(html.encode("utf-8"), "text/html; charset=utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    port = parser.parse_args().port
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.", flush=True)
    server.serve_forever()
