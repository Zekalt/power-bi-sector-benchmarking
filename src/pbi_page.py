"""Small HTML/SVG kit that lays out a report page in the style of my Power BI theme.

The pages are rebuilt from the synthetic data so the repository can show what the
real report looks like without publishing any employer data. Rendering to PNG uses
Playwright (headless Chromium); the HTML on its own also opens in any browser.
"""

from html import escape

TEAL, AMBER, RED, GREY = "#0F7B6C", "#F28C28", "#D7262B", "#A7AFB8"
INK, MUTED, LINE = "#1F2937", "#6B7280", "#E5E7EB"

CSS = """
* { box-sizing: border-box; margin: 0; }
body { font-family: "Segoe UI", Arial, sans-serif; color: %(ink)s; background: #F1F2F3; }
.page { width: 1467px; min-height: 0; padding: 14px 10px 8px; }
.side { display:none; }
.logo { font-weight: 700; letter-spacing: .5px; line-height: 1.2; margin-bottom: 30px; }
.logo small { display: block; font-weight: 400; opacity: .7; letter-spacing: 0; }
.slicer { margin: 0; padding: 5px 10px; border-radius: 6px; border:1px solid #c9cdd1; background: transparent; }
.slicer b { display: block; font-size: 11px; color:#68717c; margin-bottom: 3px; }
.slicer div { padding: 0; line-height: 1.25; font-size:14px; color:#28323d; }
.slicer .indicator { display:none; }
.slicer .indicator.selected { background: #fff; }
.side .note { position: absolute; bottom: 24px; width: 180px; font-size: 11px; opacity: .75; }
.main { padding: 0; }
.head { display: flex; justify-content: space-between; align-items: center; min-height: 54px; }
h1 { font-size: 29px; color: #202933; }
.sub { font-size: 12px; color: %(muted)s; margin-top: 2px; }
.asof { font-size: 13px; color: %(muted)s; }
.tabs { display: none; }
.tabs span { font-size: 12px; padding: 4px 14px; border-radius: 12px; background: #E3E7EC; color: %(muted)s; }
.tabs span.on { background: %(brand)s; color: #fff; }
.kpis { display: grid; grid-template-columns: repeat(%(nkpi)s, 1fr); gap: 16px; margin: 12px 0 5px; }
.kpi { background: #fff; border-radius: 10px; padding: 16px 18px; border-left: 4px solid %(brand)s;
  box-shadow: 0 1px 2px rgba(0,0,0,.06); }
.kpi .v { font-size: 30px; font-weight: 600; }
.kpi .l { font-size: 11px; color: %(muted)s; text-transform: uppercase; letter-spacing: .3px; }
.kpi .n { font-size: 12px; color: %(muted)s; margin-top: 3px; }
.grid { display: grid; gap: 16px; }
.card { background: #fff; border: 1px solid #e0e2e4; border-radius: 10px; padding: 18px 20px; box-shadow: none; }
.card h2 { font-size: 13px; text-transform: uppercase; letter-spacing: .3px; margin-bottom: 8px; }
.card .hint { font-size: 12px; color: %(muted)s; margin: -4px 0 12px; }
table { border-collapse: collapse; width: 100%%; font-size: 12px; }
th { background: %(brand)s; color: #fff; font-weight: 600; text-align: left; padding: 5px 6px; }
td { padding: 4px 6px; border-bottom: 1px solid %(line)s; }
td.num, th.num { text-align: right; }
tr.total td { font-weight: 700; border-top: 2px solid %(ink)s; }
.legend { font-size: 11px; color: %(muted)s; margin-top: 4px; }
.legend i { display: inline-block; width: 9px; height: 9px; border-radius: 50%%; margin: 0 4px 0 10px; }
.foot { font-size: 11px; color: %(muted)s; margin-top: 10px; }
"""


def _slicer_option(value):
    selected = value.startswith("✓")
    label = value[1:].strip() if value.startswith(("✓", "○")) else value
    klass = ' class="indicator selected"' if selected else ' class="indicator"'
    return f"<div><i{klass}></i>{escape(label)}</div>"


def page(title, subtitle, tabs, active, slicers, side_note, kpis, body, brand, foot="", logo="SECTOR BENCHMARKING"):
    css = CSS % {"ink": INK, "muted": MUTED, "line": LINE, "brand": brand, "nkpi": len(kpis)}
    tab_html = "".join(f'<span class="{"on" if t == active else ""}">{escape(t)}</span>' for t in tabs)
    slicer_html = "".join(
        f'<div class="slicer"><b>{escape(name)}</b><div>{escape(next((v[1:].strip() for v in values if v.startswith("?")), values[0] if values else ""))}</div></div>'
        for name, values in slicers)
    kpi_html = "".join(
        f'<div class="kpi" style="border-left-color:{c}"><div class="l">{escape(l)}</div>'
        f'<div class="v">{escape(v)}</div><div class="n">{escape(n)}</div></div>'
        for l, v, n, c in kpis)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="page"><aside class="side" style="position:relative">
<div class="logo">{"<br>".join(escape(w) for w in logo.split())}<small>Synthetic demo data</small></div>{slicer_html}
<div class="note">{escape(side_note)}</div></aside>
<main class="main"><div class="head"><div><h1>{escape(title)}</h1><div class="sub">{escape(subtitle)}</div></div>
<div style="display:flex;align-items:center;gap:18px">{slicer_html}<div class="asof" style="border:1px solid #d9dee5;background:#fff;padding:8px 18px;border-radius:9px">{("\u2190 Overview" if active == "Metric rankings" else "Metric rankings \u2192" if active == "Overview" else "")}</div></div></div><div class="tabs">{tab_html}</div>
<div class="kpis">{kpi_html}</div>{body}<div class="foot">{escape(foot)}</div></main></div></body></html>"""


def card(title, inner, hint="", style="", klass=""):
    h = f'<div class="hint">{escape(hint)}</div>' if hint else ""
    return f'<div class="card {escape(klass)}" style="{style}"><h2>{escape(title)}</h2>{h}{inner}</div>'


def legend(items):
    return '<div class="legend">' + "".join(f'<i style="background:{c}"></i>{escape(t)}' for t, c in items) + "</div>"


def _text(x, y, s, size=11, anchor="start", fill=INK, weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}">{escape(str(s))}</text>')


def hbars(rows, width=1000, bar_h=24, gap=8, label_w=180, fmt="{:.1f}", vmax=None, refs=(), label_inside=False):
    """rows = [(label, value or None, colour)]; refs = [(value, colour, label)]."""
    valid = [v for _, v, _ in rows if v is not None]
    vmax = vmax or max(valid, default=1) or 1
    plot = width - label_w - 90
    top_pad = 18 if refs else 0
    h = top_pad + len(rows) * (bar_h + gap) + 4
    out = [f'<svg width="{width}" height="{h}" xmlns="http://www.w3.org/2000/svg">']
    for ref in refs:
        v, c = ref[:2]
        label = ref[2] if len(ref) > 2 else fmt.format(v)
        x = label_w + plot * v / vmax
        out.append(f'<line x1="{x:.1f}" y1="{top_pad}" x2="{x:.1f}" y2="{h}" stroke="{c}" stroke-dasharray="5 4"/>')
        out.append(_text(min(x + 5, width - 5), 12, label, 10, fill=c, weight=600))
    for i, (label, v, c) in enumerate(rows):
        y = top_pad + i * (bar_h + gap)
        out.append(_text(label_w - 8, y + bar_h - 6, label, anchor="end"))
        if v is None:
            out.append(_text(label_w, y + bar_h - 6, "no data", fill=MUTED))
            continue
        w = plot * v / vmax
        out.append(f'<rect x="{label_w}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{c}" rx="3"/>')
        if label_inside and w >= 30:
            out.append(_text(label_w + w - 5, y + bar_h - 4, fmt.format(v), 10, "end", "#fff", 600))
        else:
            out.append(_text(min(label_w + w + 8, width - 4), y + bar_h - 6, fmt.format(v), fill=MUTED))
    out.append("</svg>")
    return "".join(out)


def vbars(rows, width=460, height=200, fmt="{:.0f}"):
    """rows = [(label, value, colour)]"""
    vmax = max(v for _, v, _ in rows) or 1
    slot = width / len(rows)
    bw = min(46, slot * 0.6)
    plot_h = height - 36
    out = [f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">',
           f'<line x1="0" y1="{plot_h + 14}" x2="{width}" y2="{plot_h + 14}" stroke="{LINE}"/>']
    for i, (label, v, c) in enumerate(rows):
        x = i * slot + (slot - bw) / 2
        h = plot_h * v / vmax
        y = plot_h + 14 - h
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{c}" rx="2"/>')
        out.append(_text(x + bw / 2, y - 4, fmt.format(v), anchor="middle", fill=MUTED))
        out.append(_text(x + bw / 2, height - 6, label, anchor="middle"))
    out.append("</svg>")
    return "".join(out)


def stacked_100(rows, series, width=620, bar_h=34, gap=14, label_w=150):
    """rows = [(label, {series_name: count})]; series = [(name, colour)]. Horizontal 100% bars."""
    plot = width - label_w - 10
    h = len(rows) * (bar_h + gap)
    out = [f'<svg width="{width}" height="{h}" xmlns="http://www.w3.org/2000/svg">']
    for i, (label, counts) in enumerate(rows):
        y = i * (bar_h + gap)
        total = sum(counts.values()) or 1
        x = label_w
        out.append(_text(label_w - 6, y + bar_h - 6, label, anchor="end"))
        for name, c in series:
            w = plot * counts.get(name, 0) / total
            if w <= 0:
                continue
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{c}"/>')
            if w > 0:
                pct = counts[name] / total
                fg = INK if name in ("Pass", "Distinction") else "#fff"
                if pct >= 0.05:
                    out.append(_text(x + w / 2, y + bar_h / 2 + 4, f"{pct:.0%}", 10, "middle", fg, 600))
            x += w
    out.append("</svg>")
    return "".join(out)


def donut(parts, size=190, centre="", centre_label=""):
    """parts = [(label, value, colour)]"""
    import math
    total = sum(v for _, v, _ in parts) or 1
    r, cx, cy, sw = size * 0.34, size / 2, size / 2, size * 0.16
    out = [f'<svg width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">']
    a0 = -math.pi / 2
    for _, v, c in parts:
        a1 = a0 + 2 * math.pi * v / total
        large = 1 if a1 - a0 > math.pi else 0
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1 - 1e-6), cy + r * math.sin(a1 - 1e-6)
        out.append(f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 1 {x1:.2f},{y1:.2f}" fill="none" '
                   f'stroke="{c}" stroke-width="{sw:.1f}"/>')
        a0 = a1
    out.append(_text(cx, cy + 6, centre, 22, "middle", weight=600))
    out.append(_text(cx, cy + 22, centre_label, 10, "middle", MUTED))
    out.append("</svg>")
    return "".join(out)


def funnel(rows, width=460, bar_h=34, gap=8, colour=TEAL):
    """rows = [(label, value)]; centred bars, share of the first stage shown inside."""
    top = rows[0][1] or 1
    label_w = 150
    plot = width - label_w
    out = [f'<svg width="{width}" height="{len(rows) * (bar_h + gap)}" xmlns="http://www.w3.org/2000/svg">']
    for i, (label, v) in enumerate(rows):
        y = i * (bar_h + gap)
        w = plot * v / top
        x = label_w + (plot - w) / 2
        out.append(_text(0, y + bar_h / 2 + 4, label))
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{colour}" '
                   f'fill-opacity="{1 - i * 0.15:.2f}" rx="2"/>')
        out.append(_text(label_w + plot / 2, y + bar_h / 2 + 4, f"{v:,} ({v / top:.1%})", 12, "middle", "#fff", 600))
    out.append("</svg>")
    return "".join(out)


def table(headers, rows, numeric=(), colour_cols=None, total=None):
    """colour_cols = {col_index: fn(value) -> background colour or ''}"""
    colour_cols = colour_cols or {}
    th = "".join(f'<th class="{"num" if i in numeric else ""}">{escape(h)}</th>' for i, h in enumerate(headers))
    body = []
    for r in rows + ([total] if total else []):
        tds = []
        for i, v in enumerate(r):
            bg = colour_cols[i](v) if i in colour_cols and r is not total else ""
            bg, fg = bg if isinstance(bg, tuple) else (bg, "#fff")
            style = f' style="background:{bg};color:{fg}"' if bg else ""
            shown = f"{v:.1%}" if isinstance(v, float) else f"{v:,}" if isinstance(v, int) else v
            tds.append(f'<td class="{"num" if i in numeric else ""}"{style}>{escape(str(shown))}</td>')
        body.append(f'<tr class="{"total" if r is total else ""}">{"".join(tds)}</tr>')
    return f"<table><tr>{th}</tr>{''.join(body)}</table>"


def heat(v, lo=0.0, hi=1.0):
    """Light-to-dark teal fill for matrix cells; returns (background, text colour)."""
    if v is None or v == "":
        return ""
    x = max(0.0, min(1.0, (v - lo) / (hi - lo)))
    a, b = (230, 244, 241), (15, 123, 108)
    rgb = tuple(round(a[k] + (b[k] - a[k]) * x) for k in range(3))
    return f"rgb{rgb}", "#fff" if x > 0.55 else INK


def lines(series, labels, width=700, height=240, fmt="{:.0%}", vmin=0.0, vmax=1.0, end_labels=True):
    """series = [(name, [values or None], colour)]; labels = x-axis labels."""
    left, bottom, top = 40, 26, 12
    plot_w, plot_h = width - left - (90 if end_labels else 10), height - bottom - top
    step = plot_w / max(1, len(labels) - 1)

    def y(v):
        return top + plot_h * (1 - (v - vmin) / (vmax - vmin))
    out = [f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">']
    for k in range(5):
        v = vmin + (vmax - vmin) * k / 4
        out.append(f'<line x1="{left}" y1="{y(v):.1f}" x2="{left + plot_w}" y2="{y(v):.1f}" stroke="{LINE}"/>')
        out.append(_text(left - 6, y(v) + 4, fmt.format(v), 10, "end", MUTED))
    for i, lab in enumerate(labels):
        out.append(_text(left + i * step, height - 8, lab, 10, "middle", MUTED))
    for name, vals, c in series:
        pts = [(left + i * step, y(v)) for i, v in enumerate(vals) if v is not None]
        if not pts:
            continue
        out.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="'
                   + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '"/>')
        out += [f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="{c}"/>' for a, b in pts]
        if end_labels:
            out.append(_text(pts[-1][0] + 6, pts[-1][1] + 4, name, 10, fill=c))
    out.append("</svg>")
    return "".join(out)


def rules(rows):
    """Two-column definition table: [(name, rule)]."""
    body = "".join(f"<tr><td style='font-weight:600;width:32%;vertical-align:top'>{escape(a)}</td>"
                   f"<td>{escape(b)}</td></tr>" for a, b in rows)
    return f"<table>{body}</table>"


def save_png(html, html_path, png_path):
    """Write the HTML and, if Playwright is installed, a PNG screenshot next to it."""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(f"Playwright not installed: wrote {html_path} only")
        return
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page(viewport={"width": 1467, "height": 1000}, device_scale_factor=1)
        pg.goto(html_path.resolve().as_uri())
        pg.screenshot(path=str(png_path), full_page=True)
        browser.close()
    print(f"Wrote {png_path}")
