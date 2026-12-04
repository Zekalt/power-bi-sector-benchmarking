from pathlib import Path
import sys
from html import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import warehouse, metrics
from pbi_page import page, card, hbars, stacked_100, table, legend, save_png

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'rendered_pages'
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
    ('StaffToStudentRatio', 'Staff-student ratio (EFTSL per FTE)', 'low'),
    ('UGFailPct', 'UG fail rate', 'low'),
    ('PGFailPct', 'PG fail rate', 'low'),
    ('UGHDPlusDistinctionPct', 'UG HD + Distinction share', 'high'),
    ('PermanentSharePct', 'Permanent share of academic FTE', 'context'),
]
GRADE_SERIES = [('Fail', '#A12F2F'), ('Pass', '#E3A857'), ('Credit', '#9FB3C8'), ('Distinction', '#3F6C9E'), ('HD', '#1D3557')]
OVERVIEW_ORDER = ['UG attrition', 'PG attrition', 'UG progression', 'PG progression',
                  'Staff-student ratio (EFTSL per FTE)', 'UG fail rate', 'PG fail rate',
                  'UG HD + Distinction share', 'Permanent share of academic FTE']


def rows(c, year, metric):
    result = c.execute('select Institution, Value from vw_metric where Year=? and MetricCode=?', (year, metric)).fetchall()
    return {inst: val for inst, val in result}


def metric_data(c, year, code):
    if code == 'PermanentSharePct':
        perm, academic = rows(c, year, 'PermanentFTE'), rows(c, year, 'AcademicStaffFTE')
        return {k: (round(perm[k] / academic[k] * 100, 1) if perm.get(k) is not None and academic.get(k) else None) for k in set(perm) | set(academic)}
    if code in ('UGHDPlusDistinctionPct', 'PGHDPlusDistinctionPct'):
        level = code[:2]
        hd, distinction = rows(c, year, level + 'HDPct'), rows(c, year, level + 'DistinctionPct')
        return {k: (None if hd.get(k) is None or distinction.get(k) is None else hd[k] + distinction[k])
                for k in set(hd) | set(distinction)}
    return rows(c, year, code)


def avg_for(values):
    return metrics.group_average({k: v for k, v in values.items() if k != HOME})


def ranking(values, direction):
    return {k: None for k in values} if direction == 'context' else metrics.rank(values, direction)


def get_slicers(selected='UG progression'):
    return [('Indicator', [f'?  {selected} rate']), ('Year', ['?  2025'])]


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
    if value is not None and avg is not None and abs(value - avg) < 0.05:
        return MUTED, 'at group average'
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
    computed.sort(key=lambda x: OVERVIEW_ORDER.index(x['label']))
    tr = []
    for r in computed:
        color = ''
        if r['gap'] is not None:
            good = r['gap'] < 0 if r['direction'] == 'low' else (r['gap'] > 0 if r['direction'] == 'high' else False)
            color = (MUTED if r['direction'] == 'context' else (GREEN if good or abs(r['gap']) < 0.05 else RED))
        contextual = r['direction'] == 'context' or r['label'] in ('Staff-student ratio (EFTSL per FTE)', 'UG HD + Distinction share')
        if contextual:
            position, position_color = 'Contextual', MUTED
        elif r['gap'] is None:
            position, position_color = 'no data', MUTED
        elif abs(r['gap']) < 0.05:
            position, position_color = 'Contextual', MUTED
        else:
            better = r['gap'] < 0 if r['direction'] == 'low' else r['gap'] > 0
            position, position_color = ('Better than average', GREEN) if better else ('Worse than average', RED)
        tr.append('<tr><td>' + escape(r['label']) + '</td><td class="num">' + (f"{r['home']:.1f}" if r['home'] is not None else '') +
                  '</td><td class="num">' + (f"{r['avg']:.1f}" if r['avg'] is not None else '') +
                  f'</td><td class="num" style="color:{color};font-weight:700">' + (f"{r['gap']:+.1f}" if r['gap'] is not None else 'no data') +
                  f'</td><td style="color:{position_color};font-weight:600">{position}</td></tr>')
    return '<table><thead><tr><th>Indicator</th><th class="num">Our institute</th><th class="num">Group average</th><th class="num">Gap</th><th>Position</th></tr></thead><tbody>' + ''.join(tr) + '</tbody></table>'


def display_name(code):
    return DISPLAY.get(code, 'Provider')


def main():
    c = warehouse.build()
    year = 2025
    ratio_values = metric_data(c, year, 'UGProgressionPct')
    ratio_avg = avg_for(ratio_values)
    home_value = ratio_values.get(HOME)
    ratio_ranks = ranking(ratio_values, 'high')
    valid_n = sum(v is not None for k, v in ratio_values.items() if k != HOME)
    gap_color, gap_note = badge_gap(home_value, ratio_avg, 'high')
    ratio_gap = round(home_value-ratio_avg, 1)
    if abs(ratio_gap) < 0.05: ratio_gap = 0.0
    ratio_order = sorted(ratio_values.items(), key=lambda item: (item[1] is None, -(item[1] or 0)))
    chart_rows = [(display_name(k), v, NAVY if k == HOME else BLUE) for k, v in ratio_order]
    ratio_chart = hbars(chart_rows, width=640, bar_h=26, gap=8, label_w=190, fmt='{:.1f}',
                        vmax=max(v for v in ratio_values.values() if v is not None) * 1.08,
                        refs=[(ratio_avg, '#C2414B', f'Group avg {ratio_avg:.1f}')])
    kpis = [
        ('Our institute', f'{home_value:.1f}', 'UG progression rate (%)', NAVY),
        ('Group average', f'{ratio_avg:.1f}', f'simple average, n = {valid_n}', '#8995A3'),
        ('Gap to average', f'{ratio_gap:+.1f}', gap_note, gap_color),
        ('Our institute position', f'{ratio_ranks[HOME]} of {valid_n}', 'UG progression rate', '#0F7B6C'),
    ]
    grade_home = [('UG', {g:(c.execute('select Value from vw_metric where Year=? and Institution=? and MetricCode=?',(year,HOME,'UG'+g+'Pct')).fetchone() or [0])[0] or 0 for g,_ in GRADE_SERIES}), ('PG', {g:(c.execute('select Value from vw_metric where Year=? and Institution=? and MetricCode=?',(year,HOME,'PG'+g+'Pct')).fetchone() or [0])[0] or 0 for g,_ in GRADE_SERIES})]
    grade_avg = [(lev, {g:avg_for(rows(c,year,lev+g+"Pct")) or 0 for g,_ in GRADE_SERIES}) for lev in ("UG","PG")]
    grade_content = '<h3 style="font-size:15px;margin:2px 0 8px">Our institute grade distribution</h3>' + stacked_100(grade_home, GRADE_SERIES, width=690, label_w=42)
    grade_content += '<div style="display:flex;align-items:center;justify-content:space-between;margin:10px 0 8px"><h3 style="font-size:15px">Group average grade distribution</h3>' + legend(GRADE_SERIES).replace('margin-top:4px','margin-top:0;white-space:nowrap') + '</div>'
    grade_content += stacked_100(grade_avg, GRADE_SERIES, width=690, label_w=42)
    body = '<style>.overview-panels .grade-card>h2{display:none}</style><div class="grid overview-panels" style="grid-template-columns: .82fr 1fr;gap:5px;align-items:stretch">' + card('UG progression rate (%)', ratio_chart, f'Dashed line = group average ({ratio_avg:.1f})', 'height:100%') + card('Grade distribution', grade_content, '', 'height:100%', 'grade-card') + '</div>'
    body += card('Indicator comparison', scorecard(c, year), '')
    save_png(page('Benchmarking Report \u00b7 2025', '', TABS, 'Overview',
                  get_slicers(), 'Synthetic demo data. Institution codes remain in the source data.', kpis, body, NAVY,
                  foot='Staff-student ratio excludes the provider without academic staff data. Positions use available provider data.'), OUT/'01_overview.html', OUT/'01_overview.png')

    matrix_names = ['UG attrition rate', 'PG attrition rate', 'UG progression rate', 'PG progression rate', 'UG fail rate', 'PG fail rate']
    matrix_data = [(code, direction, ranking(metric_data(c, year, code), direction))
                   for code, _, direction in METRICS if code in ('UGAttritionPct','PGAttritionPct','UGProgressionPct','PGProgressionPct','UGFailPct','PGFailPct')]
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
            cells.append(f'<td class="num"{style}>{pos if pos is not None else ""}</td>')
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
        unit_label = '' if code == 'StaffToStudentRatio' else ' (%)'
        ranking_cards.append(card(label + unit_label, mini, 'Higher is better' if direction == 'high' else ('Contextual measure' if direction == 'context' else 'Lower is better')))
    matrix = '<style>.league{table-layout:fixed;font-size:11px}.league th,.league td{padding:6px 5px}.league th:first-child,.league td:first-child{width:150px}.league th:not(:first-child),.league td:not(:first-child){text-align:center}.league .home td{font-weight:700;border-top:2px solid #8BA9C7;border-bottom:2px solid #8BA9C7;background-color:#E8F1FA}.league .home td.avg-rank{background:#E8F1FA}.league .avg-rank{font-weight:700}</style>' + matrix
    rank_body = card('League table \u00b7 2025', matrix, 'Rank 1 = most favourable. Average rank across the six outcome metrics. Blank = no data.')
    rank_body += '<div class="grid" style="grid-template-columns:repeat(3,1fr)">' + ''.join(ranking_cards) + '</div>'
    save_png(page('Benchmarking Report \u00b7 2025', '', TABS, 'Metric rankings',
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
    save_png(page('Benchmarking Report \u00b7 Data collection', 'Annual submission workflow, 2025 review in progress', TABS, 'Data collection',
                  [('Year', ['✓  2025']), ('Metric selector', [f"{'✓' if label == 'UG progression' else '○'}  {label}" for _, label, _ in METRICS]), ('Status', ['○  Draft', '○  Submitted', '✓  Approved', '○  Returned'])],
                  'Synthetic provider submissions. Identity mapping is private.', intake_kpis, body, NAVY,
                  foot='Validation runs before approval. Returned and draft rows are excluded from the report.'), OUT/'03_data_collection.html', OUT/'03_data_collection.png')


if __name__ == '__main__':
    main()
