"""Zero-dependency SVG financial comparison card renderer for 6-column QoQ/YoY tables."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any


def _fmt_num(val: float | None, decimals: int = 2) -> str:
    """Format a floating-point metric with Turkish comma decimal separator."""
    if val is None:
        return "-"
    formatted = f"{val:,.{decimals}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def _fmt_pct(curr: float | None, prev: float | None) -> tuple[str, str]:
    """Return formatted percentage delta string and semantic badge color."""
    if curr is None or prev is None or prev == 0:
        return "-", "#64748b"
    pct = ((curr - prev) / abs(prev)) * 100.0
    sign = "+" if pct > 0 else ("-" if pct < 0 else "")
    color = "#00875a" if pct > 0 else ("#d32f2f" if pct < 0 else "#475569")
    return f"{sign}%{abs(pct):.2f}".replace(".", ","), color


def render_financial_card(payload: dict[str, Any]) -> str:
    """Render a 6-column QoQ/YoY financial comparison SVG card wrapping styled HTML."""
    company = html.escape(str(payload.get("company", "COMPANY")))
    accent = html.escape(str(payload.get("accent_color", "#0f172a")))
    highlight_bg = html.escape(str(payload.get("highlight_bg", "#fff1f2")))
    highlight_border = html.escape(str(payload.get("highlight_border", "#fecdd3")))
    periods = payload.get("periods", {})
    p_yoy = html.escape(str(periods.get("yoy_prior", "Prior YoY")))
    p_qoq = html.escape(str(periods.get("qoq_prior", "Prior QoQ")))
    p_cur = html.escape(str(periods.get("current", "Current")))
    source = html.escape(str(payload.get("source", "Official Financial Statements")))
    footnote = html.escape(str(payload.get("footnote", "")))
    rows = payload.get("rows", [])

    height = max(250, 148 + len(rows) * 40)
    body_rows = []
    for idx, row in enumerate(rows):
        label = html.escape(str(row.get("label", "")))
        yoy_val = row.get("yoy_prior")
        qoq_val = row.get("qoq_prior")
        cur_val = row.get("current")
        decimals = int(row.get("decimals", 2))
        is_summary = bool(row.get("highlight_row", False))

        qoq_str, qoq_color = _fmt_pct(cur_val, qoq_val)
        yoy_str, yoy_color = _fmt_pct(cur_val, yoy_val)
        bg = "#ffffff" if idx % 2 == 0 else "#fafafa"
        row_style = (
            f"border-bottom: 1px solid #f1f5f9; background-color: {bg};"
            + (" font-weight: 800; border-top: 1px solid #cbd5e1;" if is_summary else "")
        )

        body_rows.append(
            f'<tr style="{row_style}">'
            f'<td style="padding: 10px 18px; font-weight: 700; color: #0f172a;">{label}</td>'
            f'<td style="padding: 10px 14px; text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; color: #475569;">{_fmt_num(yoy_val, decimals)}</td>'
            f'<td style="padding: 10px 14px; text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; color: #475569;">{_fmt_num(qoq_val, decimals)}</td>'
            f'<td style="padding: 10px 14px; text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; font-weight: 800; color: {accent}; background-color: {highlight_bg}; border-left: 1px solid {highlight_border}; border-right: 1px solid {highlight_border};">{_fmt_num(cur_val, decimals)}</td>'
            f'<td style="padding: 10px 14px; text-align: right; white-space: nowrap; color: {qoq_color}; font-weight: 800; font-variant-numeric: tabular-nums;">{qoq_str}</td>'
            f'<td style="padding: 10px 18px; text-align: right; white-space: nowrap; color: {yoy_color}; font-weight: 800; font-variant-numeric: tabular-nums;">{yoy_str}</td>'
            f"</tr>"
        )

    return (
        f'<svg width="1020" height="{height}" viewBox="0 0 1020 {height}" xmlns="http://www.w3.org/2000/svg">'
        f'<foreignObject width="100%" height="100%">'
        f'<div xmlns="http://www.w3.org/1999/xhtml">'
        f'<div style="width: 1020px; font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif; border: 1px solid #e2e8f0; border-radius: 8px; overflow: hidden; background: #ffffff; box-sizing: border-box;">'
        f'<div style="background-color: {accent}; color: #ffffff; padding: 15px 24px;">'
        f'<span style="font-weight: 800; font-size: 17px; letter-spacing: 0.5px; text-transform: uppercase;">{company}</span>'
        f"</div>"
        f"<div>"
        f'<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 13.5px; color: #1e293b; table-layout: fixed;">'
        f"<thead>"
        f'<tr style="background-color: #ffffff; border-bottom: 2px solid #edf2f7; font-size: 11px; font-weight: 700; color: #64748b; letter-spacing: 0.5px;">'
        f'<th style="width: 28%; padding: 12px 18px;">FINANCIAL ITEM</th>'
        f'<th style="width: 12%; padding: 12px 14px; text-align: right; white-space: nowrap;">{p_yoy}</th>'
        f'<th style="width: 13%; padding: 12px 14px; text-align: right; white-space: nowrap;">{p_qoq}</th>'
        f'<th style="width: 16%; padding: 12px 14px; text-align: right; white-space: nowrap; background-color: {highlight_bg}; color: {accent}; font-weight: 800; border-left: 1px solid {highlight_border}; border-right: 1px solid {highlight_border};">{p_cur} (CURRENT)</th>'
        f'<th style="width: 16%; padding: 12px 14px; text-align: right; white-space: nowrap;">QoQ CHANGE (%)</th>'
        f'<th style="width: 15%; padding: 12px 18px; text-align: right; white-space: nowrap;">YoY CHANGE (%)</th>'
        f"</tr>"
        f"</thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        f"</table>"
        f"</div>"
        f'<div style="background-color: #ffffff; padding: 10px 24px; border-top: 1px solid #f1f5f9; font-size: 10.5px; color: #94a3b8; display: flex; justify-content: space-between;">'
        f"<span>Source: {source}</span><span>{footnote}</span>"
        f"</div>"
        f"</div></div></foreignObject></svg>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 6-column QoQ/YoY financial card SVG from JSON.")
    parser.add_argument("input_json", type=Path, help="Path to input JSON file")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output SVG path")
    args = parser.parse_args()

    payload = json.loads(args.input_json.read_text(encoding="utf-8"))
    svg = render_financial_card(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg, encoding="utf-8")
    print(f"Wrote {args.output} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
