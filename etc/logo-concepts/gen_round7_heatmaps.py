"""Add Round 7 (heatmaps without letters) to logo-concepts.html.

Inserts four icon symbols, four "shield | mark" header symbols, and four page sections.
Run once from the project root: python -I etc/logo-concepts/gen_round7_heatmaps.py
Fails if the insertion points are missing or Round 7 is already present.
"""
import random
from pathlib import Path

PATH = Path(__file__).with_name('logo-concepts.html')
NL = '\r\n'  # the page uses Windows line endings

with open(PATH, encoding='utf-8', newline='') as fh:
    html = fh.read()

defs_marker = '  </defs>' + NL + '</svg>'
r6_marker = '  <h2 class="round">Round 6 – fasinfo instead of fasifx</h2>'
intro_old = 'newest round first. Round 6 redoes'
for m in (defs_marker, r6_marker, intro_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')
if 'id="hm-clustered"' in html:
    raise SystemExit('Round 7 is already in the page')


def rect(x, y, w, h, cls, op):
    return f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="1.2" fill-opacity="{op:.2f}"/>'


def rows_of(cells, per):
    return NL.join('        ' + ''.join(cells[i:i + per]) for i in range(0, len(cells), per))


# ---------- 3d: clustered heatmap with a right-facing dendrogram (6 rows x 5 cols) ----------
DENDRO = ('M4 43.75 H10 M10 25 V62.5 M10 25 H24 M24 18.75 V31.25 M24 18.75 H33 M24 31.25 H33 '
          'M10 62.5 H17 M17 50 V75 M17 50 H27 M17 75 H27 M27 43.75 V56.25 M27 43.75 H33 M27 56.25 H33 '
          'M27 68.75 V81.25 M27 68.75 H33 M27 81.25 H33')
M1 = [[.95, .85, .55, .15, .10],
      [.85, .95, .45, .20, .12],
      [.15, .40, .95, .80, .30],
      [.10, .30, .85, .95, .40],
      [.12, .10, .35, .85, .95],
      [.20, .15, .25, .95, .85]]
M2 = [[.95, .80, .30, -.50, -.80],
      [.85, .95, .20, -.40, -.70],
      [-.60, -.20, .90, .75, .10],
      [-.80, -.30, .80, .95, .25],
      [-.70, -.85, -.10, .80, .95],
      [-.50, -.75, .05, .95, .85]]


def cluster_cells(M, diverging):
    out = []
    for r, row in enumerate(M):
        for c, v in enumerate(row):
            x, y = 34 + 12.5 * c, 13 + 12.5 * r
            if not diverging:
                out.append(rect(x, y, 11.5, 11.5, 'cr-solid', v))
            elif abs(v) < 0.15:
                out.append(rect(x, y, 11.5, 11.5, 'ink', 0.08))
            elif v > 0:
                out.append(rect(x, y, 11.5, 11.5, 'cr-solid', v))
            else:
                out.append(rect(x, y, 11.5, 11.5, 'ink', abs(v) * 0.85))
    return out


# ---------- 3e: Lineage heatmap: 1b tree, each bar becomes a 2-row band of cells ----------
LINEAGE_TREE = 'M8 43 H18 M18 22 V64 M18 22 H40 M18 64 H29 M29 50 V78 M29 50 H40 M29 78 H40'
BANDS = {22: [[.95, .90, .92, .85, .90, .80], [.90, .95, .85, .90, .82, .75]],   # long bar (6 cells)
         50: [[.92, .88, .85, .30, .12, .08], [.85, .95, .80, .22, .10, .06]],   # short bar (3)
         78: [[.90, .85, .95, .88, .80, .18], [.95, .90, .85, .82, .90, .12]]}   # medium bar (5)
lin_cells = []
for cy, (top, bot) in BANDS.items():
    for sub_y, vals in ((cy - 8.5, top), (cy + 0.5, bot)):
        for c, v in enumerate(vals):
            lin_cells.append(rect(40 + 9 * c, sub_y, 8, 8, 'cr-solid', v))

# ---------- 3f: Three blocks: 9x9 correlation matrix with clusters of 4, 2 and 3 ----------
rnd = random.Random(9)
block = [0] * 4 + [1] * 2 + [2] * 3
n = len(block)
V = [[0.0] * n for _ in range(n)]
for i in range(n):
    for j in range(i, n):
        if i == j:
            v = 1.0
        elif block[i] == block[j]:
            v = rnd.uniform(0.78, 0.95)
        elif {block[i], block[j]} == {1, 2}:
            v = rnd.uniform(0.30, 0.42)  # the two smaller clusters are related, like the (B, C) clade in 1b
        else:
            v = rnd.uniform(0.05, 0.20)
        V[i][j] = V[j][i] = v
blk_cells = [rect(1 + 11 * c, 1 + 11 * r, 10, 10, 'cr-solid', V[r][c]) for r in range(n) for c in range(n)]

symbols = [
    '    <!-- Round 7, 3d: clustered heatmap with a right-facing dendrogram -->',
    '    <symbol id="hm-clustered" viewBox="0 0 100 100">',
    f'      <path class="tree" style="stroke: currentColor; stroke-width: 3.5" d="{DENDRO}"/>',
    rows_of(cluster_cells(M1, False), 5),
    '    </symbol>',
    '',
    '    <!-- Round 7, 3d two colors: same heatmap, high values crimson, low values ink -->',
    '    <symbol id="hm-diverging" viewBox="0 0 100 100">',
    f'      <path class="tree" style="stroke: currentColor; stroke-width: 3.5" d="{DENDRO}"/>',
    rows_of(cluster_cells(M2, True), 5),
    '    </symbol>',
    '',
    '    <!-- Round 7, 3e: Lineage heatmap: the 1b bars as bands of heatmap cells -->',
    '    <symbol id="hm-lineage" viewBox="0 0 100 100">',
    f'      <path class="tree" style="stroke: currentColor; stroke-width: 5" d="{LINEAGE_TREE}"/>',
    rows_of(lin_cells, 6),
    '    </symbol>',
    '',
    '    <!-- Round 7, 3f: Three blocks: correlation matrix with clusters of 4, 2 and 3 -->',
    '    <symbol id="hm-blocks" viewBox="0 0 100 100">',
    rows_of(blk_cells, 9),
    '    </symbol>',
    '',
]

# Harvard shield | rule | mark, for the header mockups. icon id: (x, y, size, viewBox width)
SHIELD = {
    'hm-clustered': (117.4, -8, 116, 231),
    'hm-diverging': (117.4, -8, 116, 231),
    'hm-lineage': (113.6, -8, 116, 224),
    'hm-blocks': (119.1, 5, 90, 211),
}
for icon, (x, y, s, w) in SHIELD.items():
    symbols += [
        f'    <symbol id="shield-{icon}" viewBox="0 0 {w} 100">',
        '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
        '      <rect class="ink" x="100" y="8" width="4" height="84" fill-opacity="0.55"/>',
        f'      <use href="#{icon}" x="{x}" y="{y}" width="{s}" height="{s}"/>',
        '    </symbol>',
        '',
    ]

TABS = ('<div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span>'
        '<span>FAQ</span><span>Contact Us</span></div>')


def header(icon, height, caption):
    w = SHIELD[icon][3]
    return [
        '          <figure>',
        f'            <figcaption>{caption}</figcaption>',
        '            <div class="hdr-wrap">',
        '              <div class="hdr">',
        f'                <svg viewBox="0 0 {w} 100" width="{round(w * height / 100)}" height="{height}" role="img" '
        f'aria-label="Harvard shield and FAS Informatics mark"><use href="#shield-{icon}"/></svg>',
        '                <span class="hdr-title">Harvard FAS Informatics Group</span>',
        '                <span class="hdr-search">Search</span>',
        '              </div>',
        f'              {TABS}',
        '            </div>',
        '          </figure>',
    ]


def lockup(icon, dark):
    cls = ' class="dark"' if dark else ''
    return [
        f'          <div{cls}><svg class="lockup" viewBox="0 0 480 100" overflow="visible" role="img" aria-label="Harvard Informatics">',
        f'            <use href="#{icon}" x="0" y="0" width="100" height="100"/>',
        '            <rect class="ink" x="122" y="6" width="3" height="88"/>',
        '            <text class="wordmark" x="146" y="43">HARVARD</text>',
        '            <text class="wordmark" x="146" y="90">INFORMATICS</text>',
        '          </svg></div>',
    ]


def section(num, title, sub, desc_lines, icon):
    lines = [
        f'  <!-- ===================== Round 7, {num}. {title} ===================== -->',
        '  <section class="concept">',
        f'    <h2>{num}. {title} <span>{sub}</span></h2>',
        '    <p>',
        *[f'      {d}' for d in desc_lines],
        '    </p>',
        '    <div class="tiles">',
        '      <div class="tile"><span class="label">Light</span>',
        f'        <svg viewBox="0 0 100 100" width="140" height="140"><use href="#{icon}"/></svg></div>',
        '      <div class="tile dark"><span class="label">Dark</span>',
        f'        <svg viewBox="0 0 100 100" width="140" height="140"><use href="#{icon}"/></svg></div>',
        '      <div class="tile"><span class="label">Small sizes</span>',
        '        <div class="sizes">',
    ]
    for size in (64, 32, 16):
        lines.append(f'          <figure><svg viewBox="0 0 100 100" width="{size}" height="{size}"><use href="#{icon}"/></svg>{size}</figure>')
    lines += [
        '        </div></div>',
        '      <div class="tile wide"><span class="label">Lockup</span>',
        '        <div class="lockups">',
        *lockup(icon, False),
        *lockup(icon, True),
        '        </div></div>',
        '      <div class="tile wide"><span class="label">Header mockups</span>',
        '        <div class="hdr-list">',
        *header(icon, 24, f'Shield + {num} at the current logo height (24px)'),
        *header(icon, 32, f'Shield + {num} enlarged to 32px'),
        '        </div></div>',
        '    </div>',
        '  </section>',
        '',
    ]
    return lines


sections = ['  <h2 class="round">Round 7 – Heatmaps without letters</h2>', '']
sections += section('3d', 'Clustered heatmap', 'a heatmap with its dendrogram', [
    'A clustered heatmap, the kind found in nearly every RNA-seq paper: six rows grouped by a tree on',
    'the left, with the clusters showing as a dark band along the diagonal. The tree faces right as in',
    '1b, and there are no letters, so it works with whatever name you settle on.',
], 'hm-clustered')
sections += section('3d', 'Clustered heatmap, two colors', 'high values crimson, low values black', [
    'The same heatmap with a two-color scale: high values in crimson, low values in black, and',
    'near-zero values faint. It is the red-and-blue scale of expression heatmaps, in your colors.',
    'Richer, but busier at small sizes.',
], 'hm-diverging')
sections += section('3e', 'Lineage heatmap', 'the 1b bars made of heatmap cells', [
    '1b with each bar replaced by a band of heatmap cells. The strong cells run as far as the bar would',
    'and fade after it, so from a distance it reads as 1b and up close as a heatmap. The tree is black',
    'so the crimson cells stand out.',
], 'hm-lineage')
sections += section('3f', 'Three blocks', 'a correlation matrix with three clusters', [
    'A correlation matrix with three clusters along the diagonal, sized 4, 2 and 3 like the long, short',
    'and medium bars in 1b. The two smaller clusters are a little correlated with each other, the same',
    'grouping as the tree in 1b. It also nods to the three blocks of the original logo. With no tree,',
    'it is the simplest of these.',
], 'hm-blocks')
sections.append('')

html = html.replace(defs_marker, NL.join(symbols) + NL + defs_marker)
html = html.replace(r6_marker, NL.join(sections) + r6_marker)
html = html.replace(intro_old, 'newest round first. Round 7 has heatmaps with no letters. Round 6 redoes')
with open(PATH, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print('Added Round 7: 4 icons, 4 header lockups, 4 sections')
