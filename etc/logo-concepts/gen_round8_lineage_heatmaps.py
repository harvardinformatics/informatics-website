"""Add Round 8 (the Lineage tree on a larger 9x9 heatmap) to logo-concepts.html.

Inserts three icon symbols, three "shield | mark" header symbols, and three page sections.
Run once from the project root: python -I etc/logo-concepts/gen_round8_lineage_heatmaps.py
Fails if the insertion points are missing or Round 8 is already present.
"""
import random
from pathlib import Path

PATH = Path(__file__).with_name('logo-concepts.html')
NL = '\r\n'  # the page uses Windows line endings

with open(PATH, encoding='utf-8', newline='') as fh:
    html = fh.read()

defs_marker = '  </defs>' + NL + '</svg>'
r7_marker = '  <h2 class="round">Round 7 – Heatmaps without letters</h2>'
intro_old = 'newest round first. Round 7 has heatmaps'
for m in (defs_marker, r7_marker, intro_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')
if 'id="hm9-lineage"' in html:
    raise SystemExit('Round 8 is already in the page')

# Icon geometry: 130 x 100. 9x9 grid of 10-unit cells on an 11-unit pitch, starting at x=30, y=1.
VB_W, VB_H = 130, 100
GX, GY, PITCH, CELL = 30, 1, 11, 10
N = 9


def rect(x, y, op):
    return f'<rect class="cr-solid" x="{x:g}" y="{y:g}" width="{CELL}" height="{CELL}" rx="1.2" fill-opacity="{op:.2f}"/>'


def grid_cells(M):
    return [rect(GX + PITCH * c, GY + PITCH * r, M[r][c]) for r in range(N) for c in range(N)]


def rows_of(cells, per):
    return NL.join('        ' + ''.join(cells[i:i + per]) for i in range(0, len(cells), per))


# ---------- 3g: 3e on a 9x9 grid. Bands of 3 rows; strong cells run 9, 4 and 7 cells (1b's bars) ----------
rnd = random.Random(31)
lengths = [9] * 3 + [4] * 3 + [7] * 3
M_lin = [[(rnd.uniform(0.80, 1.00) if c < L else rnd.uniform(0.30, 0.40) if c == L else rnd.uniform(0.05, 0.20))
          for c in range(N)] for L in lengths]
TREE_LIN = ('M4 41.75 H10 M10 17 V66.5 M10 17 H27 M10 66.5 H19 M19 50 V83 M19 50 H27 M19 83 H27 '
            'M27 4 V30 M27 37 V63 M27 70 V96')  # last three segments are brackets spanning each band

# ---------- 3f's matrix: clusters of 4, 2 and 3 (same seed as Round 7, so it matches 3f exactly) ----------
rnd = random.Random(9)
block = [0] * 4 + [1] * 2 + [2] * 3
M_blk = [[0.0] * N for _ in range(N)]
for i in range(N):
    for j in range(i, N):
        if i == j:
            v = 1.0
        elif block[i] == block[j]:
            v = rnd.uniform(0.78, 0.95)
        elif {block[i], block[j]} == {1, 2}:
            v = rnd.uniform(0.30, 0.42)
        else:
            v = rnd.uniform(0.05, 0.20)
        M_blk[i][j] = M_blk[j][i] = v

# ---------- 3h: 1b's three-tip tree, each tip bracketing one cluster ----------
TREE_BLK = ('M4 45.875 H10 M10 22.5 V69.25 M10 22.5 H27 M10 69.25 H19 M19 55.5 V83 M19 55.5 H27 M19 83 H27 '
            'M27 4 V41 M27 48 V63 M27 70 V96')

# ---------- 3i: full dendrogram, one tip per row; main clades ((0,1),(2,3)), (4,5), (6,(7,8)) ----------
DENDRO9 = ('M3 45.19 H8 M8 22.5 V67.88 '
           'M8 22.5 H17 M17 11.5 V33.5 '
           'M17 11.5 H23 M23 6 V17 M23 6 H28 M23 17 H28 '
           'M17 33.5 H23 M23 28 V39 M23 28 H28 M23 39 H28 '
           'M8 67.88 H13 M13 55.5 V80.25 '
           'M13 55.5 H22 M22 50 V61 M22 50 H28 M22 61 H28 '
           'M13 80.25 H19 M19 72 V88.5 M19 72 H28 '
           'M19 88.5 H24 M24 83 V94 M24 83 H28 M24 94 H28')

ICONS = [
    ('hm9-lineage', TREE_LIN, 4, M_lin, '3g: Lineage heatmap on a 9x9 grid'),
    ('hm9-blocks-tree', TREE_BLK, 4, M_blk, '3h: 1b tree + three-block matrix'),
    ('hm9-blocks-dendro', DENDRO9, 2.5, M_blk, '3i: full dendrogram + three-block matrix'),
]

symbols = []
for sid, tree, width, M, note in ICONS:
    symbols += [
        f'    <!-- Round 8, {note} -->',
        f'    <symbol id="{sid}" viewBox="0 0 {VB_W} {VB_H}">',
        f'      <path class="tree" style="stroke: currentColor; stroke-width: {width}" d="{tree}"/>',
        rows_of(grid_cells(M), N),
        '    </symbol>',
        '',
    ]

# Harvard shield | rule | mark. Icon scaled to 0.9 so the grid is 90 units tall.
SH_X, SH_Y, SH_S, SH_W = 119.1, 5, 0.9, 237
for sid, *_ in ICONS:
    symbols += [
        f'    <symbol id="shield-{sid}" viewBox="0 0 {SH_W} 100">',
        '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
        '      <rect class="ink" x="100" y="8" width="4" height="84" fill-opacity="0.55"/>',
        f'      <use href="#{sid}" x="{SH_X}" y="{SH_Y}" width="{VB_W * SH_S:g}" height="{VB_H * SH_S:g}"/>',
        '    </symbol>',
        '',
    ]

TABS = ('<div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span>'
        '<span>FAQ</span><span>Contact Us</span></div>')


def header(sid, height, caption):
    return [
        '          <figure>',
        f'            <figcaption>{caption}</figcaption>',
        '            <div class="hdr-wrap">',
        '              <div class="hdr">',
        f'                <svg viewBox="0 0 {SH_W} 100" width="{round(SH_W * height / 100)}" height="{height}" role="img" '
        f'aria-label="Harvard shield and FAS Informatics mark"><use href="#shield-{sid}"/></svg>',
        '                <span class="hdr-title">Harvard FAS Informatics Group</span>',
        '                <span class="hdr-search">Search</span>',
        '              </div>',
        f'              {TABS}',
        '            </div>',
        '          </figure>',
    ]


def lockup(sid, dark):
    cls = ' class="dark"' if dark else ''
    return [
        f'          <div{cls}><svg class="lockup" viewBox="0 0 510 100" overflow="visible" role="img" aria-label="Harvard Informatics">',
        f'            <use href="#{sid}" x="0" y="0" width="{VB_W}" height="{VB_H}"/>',
        '            <rect class="ink" x="152" y="6" width="3" height="88"/>',
        '            <text class="wordmark" x="176" y="43">HARVARD</text>',
        '            <text class="wordmark" x="176" y="90">INFORMATICS</text>',
        '          </svg></div>',
    ]


def icon_svg(sid, height):
    return f'<svg viewBox="0 0 {VB_W} {VB_H}" width="{round(VB_W * height / VB_H)}" height="{height}"><use href="#{sid}"/></svg>'


def section(num, title, sub, desc_lines, sid):
    lines = [
        f'  <!-- ===================== Round 8, {num}. {title} ===================== -->',
        '  <section class="concept">',
        f'    <h2>{num}. {title} <span>{sub}</span></h2>',
        '    <p>',
        *[f'      {d}' for d in desc_lines],
        '    </p>',
        '    <div class="tiles">',
        '      <div class="tile"><span class="label">Light</span>',
        f'        {icon_svg(sid, 130)}</div>',
        '      <div class="tile dark"><span class="label">Dark</span>',
        f'        {icon_svg(sid, 130)}</div>',
        '      <div class="tile"><span class="label">Small sizes</span>',
        '        <div class="sizes">',
        *[f'          <figure>{icon_svg(sid, s)}{s}</figure>' for s in (64, 32, 16)],
        '        </div></div>',
        '      <div class="tile wide"><span class="label">Lockup</span>',
        '        <div class="lockups">',
        *lockup(sid, False),
        *lockup(sid, True),
        '        </div></div>',
        '      <div class="tile wide"><span class="label">Header mockups</span>',
        '        <div class="hdr-list">',
        *header(sid, 24, f'Shield + {num} at the current logo height (24px)'),
        *header(sid, 32, f'Shield + {num} enlarged to 32px'),
        '        </div></div>',
        '    </div>',
        '  </section>',
        '',
    ]
    return lines


sections = ['  <h2 class="round">Round 8 – Lineage tree on a larger heatmap</h2>', '']
sections += section('3g', 'Lineage heatmap, 9×9', '3e on the grid from 3f', [
    '3e on the 9×9 grid from 3f. Each tip of the 1b tree brackets a band of three rows, and the strong',
    'cells run 9, 4 and 7 cells across, the long, short and medium bars of 1b, then fade. From a',
    'distance it still reads as 1b.',
], 'hm9-lineage')
sections += section('3h', 'Tree + three blocks', 'the 1b tree on the 3f matrix', [
    'The 1b tree attached to the 3f correlation matrix. Each tip brackets one of the three clusters,',
    'so the tree and the matrix tell the same story: one big cluster, plus two smaller ones that are',
    'related to each other.',
], 'hm9-blocks-tree')
sections += section('3i', 'Dendrogram + three blocks', 'one branch per row', [
    'The same matrix with a full dendrogram, one tip per row, the way clustering software draws it.',
    'Its three main branches match the three blocks. The most realistic of the three, and the busiest',
    'at small sizes.',
], 'hm9-blocks-dendro')
sections.append('')

html = html.replace(defs_marker, NL.join(symbols) + NL + defs_marker)
html = html.replace(r7_marker, NL.join(sections) + r7_marker)
html = html.replace(intro_old, 'newest round first. Round 8 puts the Lineage tree on a larger heatmap. Round 7 has heatmaps')
with open(PATH, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print('Added Round 8: 3 icons, 3 header lockups, 3 sections')
