from pathlib import Path
import sys
from html import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import warehouse, metrics
from pbi_page import page, card, hbars, stacked_100, table, legend, save_png

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'screenshots'
NAVY = '#183153'
BLUE = '#9FB3C8'
GREEN = '#16845B'
RED = '#C2414B'
MUTED = '#6B7280'
HOME = 'I11'
DISPLAY = {f'I{i:02}': f'Provider {chr(64+i)}' for i in range(1, 11)}
DISPLAY[HOME] = 'Our institute'
TABS = ['Overview', 'Metric rankings', 'Data collection']
METRICS = [
    ('UGAttritionPct', 'UG attrition', 'low'),
    ('PGAttritionPct', 'PG attrition', 'low'),
    ('UGProgressionPct', 'UG progression', 'high'),
    ('PGProgressionPct', 'PG progression', 'high'),
    ('StaffToStudentRatio', 'Staff to student ratio', 'low'),
    ('UGFailPct', 'UG fail rate', 'low'),
    ('PGFailPct', 'PG fail rate', 'low'),
    ('UGHDPlusDistinctionPct', 'UG HD + Distinction share', 'high'),
    ('PGHDPlusDistinctionPct', 'PG HD + Distinction share', 'high'),
]
GRADE_SERIES = [('Fail', '#C2414B'), ('Pass', '#9FB3C8'), ('Credit', '#457B9D'), ('Distinction', '#2A9D8F'), ('HD', NAVY)]


def rows(c, year, metric):
    result = c.execute('select Institution, Value from vw_metric where Year=? and MetricCode=?', (year, metric)).fetchall()
    return {inst: val for inst, val in result}


def metric_data(c, year, code):
    if code in ('UGHDPlusDistinctionPct', 'PGHDPlusDistinctionPct'):
        level = code[:2]
        hd, distinction = rows(c, year, level + 'HDPct'), rows(c, year, level + 'DistinctionPct')
        return {k: (None if hd.get(k) is None or distinction.get(k) is None else hd[k] + distinction[k])
                for k in set(hd) | set(distinction)}
    return rows(c, year, code)


def avg_for(values):
    return metrics.group_average(values)


def ranking(values, direction):
    return metrics.rank(values, direction)


def get_slicers(selected='Staff to student ratio'):
    metric_choices = []
    for _, label, _ in METRICS:
        mark = '✓' if label == selected else '○'
        metric_choices.append(f'{mark}  {label}')
    return [('Year', ['✓  2025']), ('Metric selector', metric_choices)]


def grade_profile(c, year, level):
    profiles = []
    for inst, label in ((HOME, 'Our institute'), (None, 'Group average')):
        parts = {}
        for grade, _ in GRADE_SERIES:
            code = level + grade + 'Pct'
            if inst is None:
                parts[grade] = avg_for(rows(c, year, code)) or 0
            else:
                val = c.execute('select Value from vw_metric where Year=? and Institution=? and MetricCode=?',
                                (year, inst, code)).fetchone()[0]
                parts[grade] = val or 0
        profiles.append((label, parts))
    return stacked_100(profiles, GRADE_SERIES, width=610, bar_h=40, gap=18, label_w=150)


def badge_gap(value, avg, direction):
    better = value < avg if direction == 'low' else value > avg
    return GREEN if better else RED, 'better than average' if better else 'below average'


def scorecard(c, year):
    computed = []
    for code, label, direction in METRICS:
        values = metric_data(c, year, code)
        home = values.get(HOME)
        group_avg = avg_for(values)
        ranks = ranking(values, direction)
        eligible = sum(v is not None for v in values.values())
        gap = round(home-group_avg, 1) if home is not None and group_avg is not None else None
        if gap is not None and abs(gap) < 0.05:
            gap = 0.0
        computed.append({'label': label, 'home': home, 'avg': group_avg, 'gap': gap,
                         'rank': ranks.get(HOME), 'n': eligible, 'direction': direction})
    computed.sort(key=lambda x: (x['rank'] is None, x['rank'] or 999, x['label']))
    tr = []
    for r in computed:
        color = ''
        if r['gap'] is not None:
            good = r['gap'] < 0 if r['direction'] == 'low' else r['gap'] > 0
            color = GREEN if good or abs(r['gap']) < 0.05 else RED
        tr.append('<tr><td>' + escape(r['label']) + '</td><td class="num">' + (f"{r['home']:.1f}" if r['home'] is not None else 'no data') +
                  '</td><td class="num">' + (f"{r['avg']:.1f}" if r['avg'] is not None else 'no data') +
                  f'</td><td class="num" style="color:{color};font-weight:700">' + (f"{r['gap']:+.1f}" if r['gap'] is not None else 'no data') +
                  '</td><td class="num">' + (f"{r['rank']} of {r['n']}" if r['rank'] is not None else 'no rank') + '</td></tr>')
    return '<table><thead><tr><th>Measure</th><th class="num">Our institute</th><th class="num">Group avg</th><th class="num">Gap</th><th class="num">Position</th></tr></thead><tbody>' + ''.join(tr) + '</tbody></table>'


def display_name(code):
    return DISPLAY.get(code, 'Provider')


def main():
    c = warehouse.build()
    year = 2025
    ratio_values = rows(c, year, 'StaffToStudentRatio')
    ratio_avg = avg_for(ratio_values)
    home_value = ratio_values.get(HOME)
    ratio_ranks = ranking(ratio_values, 'low')
    valid_n = sum(v is not None for v in ratio_values.values())
    gap_color, gap_note = badge_gap(home_value, ratio_avg, 'low')
    ratio_order = sorted(ratio_values.items(), key=lambda item: (item[1] is None, item[1] if item[1] is not None else 0))
    chart_rows = [(display_name(k), v, NAVY if k == HOME else BLUE) for k, v in ratio_order]
    ratio_chart = hbars(chart_rows, width=1260, bar_h=26, gap=8, label_w=190, fmt='{:.1f}',
                        vmax=max(v for v in ratio_values.values() if v is not None) * 1.08,
                        refs=[(ratio_avg, '#C2414B', f'Group avg {ratio_avg:.1f}')])
    kpis = [
        ('Our institute', f'{home_value:.1f}', 'students per academic FTE', NAVY),
        ('Group average', f'{ratio_avg:.1f}', f'simple average, n = {valid_n}', BLUE),
        ('Gap to average', f'{home_value-ratio_avg:+.1f}', gap_note, gap_color),
        ('Position', f'{ratio_ranks[HOME]} of {valid_n}', 'staff to student ratio', NAVY),
    ]
    grade_content = '<div class="grid" style="grid-template-columns:1fr 1fr">' + \
        '<div><h3 style="font-size:14px;margin:0 0 10px">Undergraduate</h3>' + grade_profile(c, year, 'UG') + '</div>' + \
        '<div><h3 style="font-size:14px;margin:0 0 10px">Postgraduate</h3>' + grade_profile(c, year, 'PG') + '</div></div>' + \
        legend(GRADE_SERIES)
    body = card('Staff to student ratio by provider', ratio_chart,
                'Lower is better. Bars are sorted best to worst. Missing staff data is excluded from the average and rank.')
    body += card('Grade profile', grade_content, 'Share of graded results; labels shown for segments of 5% or more.')
    body += card('Nine metric scorecard', scorecard(c, year), 'Gap is Our institute minus Group avg. Green indicates a favourable difference for the metric direction.')
    save_png(page('Sector benchmarking overview', 'Annual comparison across 11 institutions', TABS, 'Overview',
                  get_slicers(), 'Synthetic demo data. Institution codes remain in the source data.', kpis, body, NAVY,
                  foot='Ratio excludes the provider without academic staff data.'), OUT/'01_overview.html', OUT/'01_overview.png')

    matrix_names = ['UG attrition', 'PG attrition', 'UG progression', 'PG progression', 'Staff ratio',
                    'UG fail', 'PG fail', 'UG HD+D', 'PG HD+D']
    matrix_data = [(code, direction, ranking(metric_data(c, year, code), direction))
                   for code, _, direction in METRICS]
    institutions = [f'I{i:02}' for i in range(1, 12)]
    averages = {inst: (sum(r[inst] for _, _, r in matrix_data if r.get(inst) is not None) /
                       sum(r.get(inst) is not None for _, _, r in matrix_data)
                       if any(r.get(inst) is not None for _, _, r in matrix_data) else None) for inst in institutions}
    institutions.sort(key=lambda inst: (averages[inst] is None, averages[inst] or 0, inst))
    rank_colours = lambda rank: ('#DCEFE5', '#174B32') if rank <= 3 else (('#F8DEDF', '#762B31') if rank >= 9 else ('#F1F3F5', '#263238'))
    matrix_rows = []
    for inst in institutions:
        home = inst == HOME
        cells = [f'<td>{escape(display_name(inst))}</td>']
        for _, _, ranks in matrix_data:
            pos = ranks.get(inst)
            bg, fg = rank_colours(pos) if pos is not None else ('', '')
            style = f' style="background:{bg};color:{fg}"' if bg else ''
            cells.append(f'<td class="num"{style}>{pos if pos is not None else "-"}</td>')
        cells.append(f'<td class="num avg-rank">{averages[inst]:.2f}</td>' if averages[inst] is not None else '<td class="num avg-rank">-</td>')
        matrix_rows.append('<tr' + (' class="home"' if home else '') + '>' + ''.join(cells) + '</tr>')
    matrix = '<table class="league"><thead><tr><th>Institution</th>' + ''.join(
        f'<th class="num">{escape(name)}</th>' for name in matrix_names) + \
        '<th class="num">Average rank</th></tr></thead><tbody>' + ''.join(matrix_rows) + '</tbody></table>'
    ranking_cards = []
    for code, label, direction in METRICS:
        vals = metric_data(c, year, code)
        ordered = sorted(vals.items(), key=lambda item: (item[1] is None, -item[1] if direction == 'high' and item[1] is not None else item[1] if item[1] is not None else 0))
        avg = avg_for(vals)
        mini = hbars([(display_name(k), v, NAVY if k == HOME else BLUE) for k, v in ordered],
                     width=440, bar_h=15, gap=4, label_w=120, fmt='{:.1f}',
                     vmax=max((v for v in vals.values() if v is not None), default=1)*1.12,
                     refs=[(avg, '#C2414B', f'Average {avg:.1f}')] if avg is not None else [],
                     label_inside=True)
        ranking_cards.append(card(label, mini, 'Higher is better' if direction == 'high' else 'Lower is better'))
    matrix = '<style>.league{table-layout:fixed;font-size:11px}.league th,.league td{padding:6px 5px}.league th:first-child,.league td:first-child{width:150px}.league th:not(:first-child),.league td:not(:first-child){text-align:center}.league .home td{font-weight:700;border-top:2px solid #8BA9C7;border-bottom:2px solid #8BA9C7;background-color:#E8F1FA}.league .home td.avg-rank{background:#E8F1FA}.league .avg-rank{font-weight:700}</style>' + matrix
    rank_body = card('League matrix', matrix, 'Positions exclude missing values; rank 1 is best. Average rank uses available league measures only. Provider names are display labels.')
    rank_body += '<div class="grid" style="grid-template-columns:repeat(3,1fr)">' + ''.join(ranking_cards) + '</div>'
    save_png(page('Metric rankings', 'League measures, 2025', TABS, 'Metric rankings',
                  get_slicers('UG attrition'), 'Rank is calculated using each metric direction.', [], rank_body, NAVY,
                  foot='Synthetic benchmark values. Blank values are not ranked.'), OUT/'02_metric_rankings.html', OUT/'02_metric_rankings.png')

    import csv
    from datetime import date
    source_rows = list(csv.DictReader((ROOT/'sample-data'/'submissions_2025.csv').open(encoding='utf-8-sig')))
    checked = [(r, metrics.validate(r)) for r in source_rows]
    received = [r for r in source_rows if r['Status'] != 'Draft']
    approved = sum(r['Status'] == 'Approved' and not errs for r, errs in checked)
    returned = sum(r['Status'] == 'Returned' or bool(errs) for r, errs in checked)
    issue_count = sum(bool(errs) for _, errs in checked)
    intake_kpis = [
        ('Submissions received', f'{len(received)} of 11', 'one row per provider, 2025', NAVY),
        ('Approved', str(approved), 'ready for the report', GREEN),
        ('Returned for fixes', str(returned), 'requires a corrected submission', RED),
        ('Validation issues found', str(issue_count), 'grade shares outside tolerance', '#B7791F'),
    ]
    steps = [
        ('01', 'Provider submits', 'Template or form, once a year', '↗'),
        ('02', 'Row is captured', 'SharePoint list: Submissions', '▤'),
        ('03', 'Validation checks', 'Grade shares sum to 100 ±0.5; % 0 to 100; blank means no data', '✓'),
        ('04', 'Admin reviews', 'Approve or return for fixes', '⇄'),
        ('05', 'Power BI refresh', 'Approved rows only', '▥'),
    ]
    flow = '<div class="grid" style="grid-template-columns:repeat(5,minmax(0,1fr));gap:10px">' + ''.join(
        f'<div style="position:relative;background:#F2F6FA;border:1px solid #DCE4EC;border-radius:9px;padding:13px 12px;min-height:118px">'
        f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:9px"><span style="display:inline-grid;place-items:center;width:27px;height:27px;border-radius:50%;background:{NAVY};color:#fff;font-size:12px">{icon}</span>'
        f'<strong style="font-size:13px;color:{NAVY}">{title}</strong></div><div style="font-size:12px;line-height:1.4;color:#596579">{desc}</div>'
        f'{("<span style=\'position:absolute;right:-13px;top:44px;z-index:2;color:#748399;font-size:20px\'>→</span>" if num != "05" else "")}</div>'
        for num, title, desc, icon in steps) + '</div>'
    status_style = {'Draft': ('#EEF0F2', '#596579'), 'Submitted': ('#FFF1D6', '#8A5A00'),
                    'Approved': ('#DDF2E7', '#17633F'), 'Returned': ('#FBE2E3', '#9F3038')}
    preview_rows = []
    for row, errs in checked:
        status = 'Returned' if errs else row['Status']
        if errs:
            ug_total = sum(float(row[k]) for k in ('UGFailPct', 'UGPassPct', 'UGCreditPct', 'UGDistinctionPct', 'UGHDPct'))
            check = f'UG grades sum to {ug_total:.1f}' if any(e.startswith('UG ') for e in errs) else '; '.join(errs)
        else:
            check = '✓ Passed'
        bg, fg = status_style[status]
        updated = '22 Oct 2026' if status == 'Approved' else ('21 Oct 2026' if status == 'Returned' else '20 Oct 2026')
        preview_rows.append(f'<tr><td>{escape(display_name(row["InstitutionCode"]))}</td><td>2025</td>'
                            f'<td><span style="display:inline-block;padding:3px 9px;border-radius:11px;background:{bg};color:{fg};font-size:11px;font-weight:600">{status}</span></td>'
                            f'<td style="color:{RED if errs else GREEN};font-size:11px">{escape(check)}</td><td>{updated}</td></tr>')
    submission_table = '<table><thead><tr><th>Provider</th><th>Year</th><th>Status</th><th>Checks</th><th>Last updated</th></tr></thead><tbody>' + ''.join(preview_rows) + '</tbody></table>'
    rules_html = '<div style="display:grid;gap:12px">' + ''.join(
        f'<div style="padding:12px;background:#F7F8FA;border-left:3px solid {NAVY};border-radius:4px"><strong style="font-size:12px;color:{NAVY}">{title}</strong><div style="font-size:12px;line-height:1.45;color:#596579;margin-top:4px">{body_text}</div></div>'
        for title, body_text in [
            ('Anonymity', 'The report uses display labels. The code-to-name map stays in a private list.'),
            ('Missing data', 'A blank means no data. It is never changed to 0.'),
            ('Report access', 'Only Approved rows reach the Power BI report.'),
        ]) + '</div>'
    body = card('Collection flow', flow, 'One annual submission moves through five connected steps.')
    body += '<div class="grid" style="grid-template-columns:minmax(0,2.25fr) minmax(260px,.9fr);align-items:start">'
    body += card('Submissions list preview', submission_table, 'Snapshot taken mid-review on 21 Oct 2026. The report pages show the data after every row was approved.')
    body += card('Rules', rules_html) + '</div>'
    body += '<style>main .card{margin-bottom:14px}main table{font-size:11px}main th{padding:8px 7px}main td{padding:8px 7px;vertical-align:middle}main td:nth-child(4){min-width:145px}</style>'
    save_png(page('Data collection', 'Annual submission workflow, 2025 review in progress', TABS, 'Data collection',
                  [('Year', ['✓  2025']), ('Metric selector', [f"{'✓' if label == 'Staff to student ratio' else '○'}  {label}" for _, label, _ in METRICS]), ('Status', ['○  Draft', '○  Submitted', '✓  Approved', '○  Returned'])],
                  'Synthetic provider submissions. Identity mapping is private.', intake_kpis, body, NAVY,
                  foot='Validation runs before approval. Returned and draft rows are excluded from the report.'), OUT/'03_data_collection.html', OUT/'03_data_collection.png')


if __name__ == '__main__':
    main()
