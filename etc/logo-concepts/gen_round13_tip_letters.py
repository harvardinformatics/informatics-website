"""Add "Round 13" to logo-concepts.html: the square 3d with one letter at each tree tip, like the row labels
of a clustered heatmap. Just for fun.

Four versions: FASIFX and FASBIO on the 3d tree, which pairs the rows (FA SI FX, FA SB IO); and both words on
a redrawn tree and heatmap that split them into their two parts (FAS | IFX, FAS | BIO), with two 3x3 blocks.
Each is shown on the page's light and dark tiles and, in the site's colors with the solid black flush
backdrop, on two banner photos and in the header.

The letters are live text on this page. An SVG shown through <img> on the site can't use the page's fonts,
so a site version would need the letters turned into outlines.

Run once from the project root:
    python -I etc/logo-concepts/gen_round13_tip_letters.py
Fails if an insertion point is missing or Round 13 is already in the page.
"""
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE = HERE / 'logo-concepts.html'
BANNER_JS = ROOT / 'docs/js/banner_img.js'
NL = '\r\n'  # the page uses Windows line endings
PX_PER_UNIT = 60 / 78  # the banner preview scale of Rounds 11 and 12

spec = importlib.util.spec_from_file_location('make_site_logo', HERE / 'make_site_logo.py')
msl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(msl)

# Layout: tree tips end at x=33; the letters sit in a column centered at x=40; the heatmap moves 12 units right
# of 3d's, to x=46. Rows are 12.5 apart, starting at y=13, so row r is centered at 18.75 + 12.5r.
CELLS_X, PITCH, CELL, CELL_RX = 46, 12.5, 11.5, 1.2
LETTER_X, LETTER_SIZE, LETTER_DROP = 40, 12, 4   # LETTER_DROP: baseline below the row center, to center the caps
VIEW_W = 122
CROP = (1, 13, 120, 74)   # site-look crop: tree from x=1.25, cells to x=120, rows 13 to 87
ROW_Y = [18.75 + PITCH * r for r in range(6)]

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()
if 'id="tl-fasifx"' in html:
    raise SystemExit('Round 13 is already in the page')
defs_marker = '  </defs>' + NL + '</svg>'
style_marker = '</style>'
r12_marker = '  <h2 class="round">Round 12 – A backdrop that disappears or looks deliberate</h2>'
intro_old = 'newest round first. Round 12 compares'
for m in (defs_marker, style_marker, r12_marker, intro_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')

# The 3d square's tree and cell values, read from its symbol
body = msl.read_symbol('hm-clustered-sq')
tree_3d = msl.TREE_RE.findall(body)
if len(tree_3d) != 1:
    raise SystemExit('expected one tree path in hm-clustered-sq')
TREE_3D = tree_3d[0][1]
values_3d = [float(v) for v in re.findall(r'fill-opacity="([\d.]+)"', body)]
if len(values_3d) != 36:
    raise SystemExit(f'expected 36 cells in hm-clustered-sq, found {len(values_3d)}')
VALUES_3D = [values_3d[r * 6:(r + 1) * 6] for r in range(6)]

# Split tree: the root divides rows 0-2 from rows 3-5; inside, ((0,1),2) and (3,(4,5)), mirror images
TREE_SPLIT = ('M3 50 H8 M8 34.375 V65.625 M8 34.375 H17 M17 25 V43.75 M17 25 H27 M27 18.75 V31.25 '
              'M27 18.75 H33 M27 31.25 H33 M17 43.75 H33 M8 65.625 H17 M17 56.25 V75 M17 56.25 H33 '
              'M17 75 H27 M27 68.75 V81.25 M27 68.75 H33 M27 81.25 H33')
# Two 3x3 blocks on the diagonal; the closer pairs in the tree (rows 0-1 and 4-5) are the strongest
VALUES_SPLIT = [
    [0.95, 0.88, 0.62, 0.15, 0.10, 0.08],
    [0.88, 0.95, 0.58, 0.12, 0.14, 0.10],
    [0.62, 0.58, 0.95, 0.25, 0.18, 0.12],
    [0.15, 0.12, 0.25, 0.95, 0.60, 0.55],
    [0.10, 0.14, 0.18, 0.60, 0.95, 0.88],
    [0.08, 0.10, 0.12, 0.55, 0.88, 0.95],
]

VARIANTS = [
    ('fasifx', 'FASIFX', TREE_3D, VALUES_3D, 'FASIFX on the 3d tree',
     'One letter per tip of the 3d square tree. The tree pairs the rows, so the word groups as FA · SI · FX.'),
    ('fasbio', 'FASBIO', TREE_3D, VALUES_3D, 'FASBIO on the 3d tree',
     'The same with FASBIO, which groups as FA · SB · IO.'),
    ('fas-ifx', 'FASIFX', TREE_SPLIT, VALUES_SPLIT, 'FAS | IFX, clustered',
     'The tree and heatmap redrawn so the clustering splits the word in two: FAS and IFX are the two branches '
     'of the tree and the two blocks of the heatmap.'),
    ('fas-bio', 'FASBIO', TREE_SPLIT, VALUES_SPLIT, 'FAS | BIO, clustered',
     'The same split with FASBIO: FAS and BIO.'),
]

# ---------- Banner photos for the previews ----------
photos = {}
for line in BANNER_JS.read_text(encoding='utf-8').splitlines():
    m = re.search(r"\{path: '([^']+)', position: '([^']+)'\}", line)
    if m and not line.strip().startswith('//') and Path(m.group(1)).name in ('IMG_3075.jpg', 'IMG_7404.jpg'):
        photos[Path(m.group(1)).name] = (m.group(1), m.group(2), line.split('//', 1)[1].strip())
if len(photos) != 2:
    raise SystemExit(f'expected the snowy yard and the birds photos in banner_img.js, found {sorted(photos)}')
for path, _, _ in photos.values():
    if not (ROOT / 'docs' / path).exists():
        raise SystemExit(f'banner photo missing: docs/{path}')


def cells(values, paint):
    rows = []
    for r, row in enumerate(values):
        rows.append(''.join(f'<rect x="{CELLS_X + PITCH * c:g}" y="{13 + PITCH * r:g}" width="{CELL}" height="{CELL}" '
                            f'rx="{CELL_RX}" {paint(v)}/>' for c, v in enumerate(row)))
    return rows


def letters(word, attrs):
    return [f'<text {attrs} x="{LETTER_X}" y="{y + LETTER_DROP:g}">{ch}</text>' for ch, y in zip(word, ROW_Y)]


symbols = ['    <!-- Round 13: letters at the tree tips. tl-*: page colors; tl-site-*: site colors with the solid black',
           '         flush backdrop; tl-shield-*: header logos -->']
crop_vb = ' '.join(f'{v:g}' for v in CROP)
s = msl.MARK_HEIGHT / CROP[3]
header_w = round(msl.MARK_LEFT + CROP[2] * s + 3)
for key, word, tree, values, _, _ in VARIANTS:
    symbols += [f'    <symbol id="tl-{key}" viewBox="0 0 {VIEW_W} 100">',
                f'      <path class="tree" style="stroke: currentColor; stroke-width: 3.5" d="{tree}"/>',
                *['      ' + ln for ln in letters(word, 'class="tip-letter"')],
                *['      ' + ln for ln in cells(values, lambda v: f'class="cr-solid" fill-opacity="{v:.2f}"')],
                '    </symbol>']
    x1 = CELLS_X + PITCH * 5 + CELL
    symbols += [f'    <symbol id="tl-site-{key}" viewBox="{crop_vb}">',
                f'      <rect x="{CELLS_X}" y="13" width="{x1 - CELLS_X:g}" height="{x1 - CELLS_X:g}" rx="{CELL_RX}" '
                f'fill="#000000"/>',
                f'      <path fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="square" d="{tree}"/>',
                *['      ' + ln for ln in letters(word, 'class="tip-letter" style="fill: #FFFFFF"')],
                *['      ' + ln for ln in cells(values, lambda v: f'fill="{msl.lerp(msl.FLOOR, msl.CRIMSON, v)}"')],
                '    </symbol>']
    symbols += [f'    <symbol id="tl-shield-{key}" viewBox="0 0 {header_w} 100">',
                '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
                '      <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
                f'      <use href="#tl-site-{key}" x="{msl.MARK_LEFT}" y="{50 - msl.MARK_HEIGHT / 2:g}" '
                f'width="{CROP[2] * s:.2f}" height="{msl.MARK_HEIGHT}"/>',
                '    </symbol>']
symbols.append('')

css = [
    '  /* Round 13: letters at the tree tips */',
    '  .tip-letter {',
    '    fill: currentColor;',
    '    font-family: "Cascadia Mono", "Cascadia Code", Consolas, "Roboto Mono", Menlo, monospace;',
    f'    font-weight: 700; font-size: {LETTER_SIZE}px; text-anchor: middle;',
    '  }',
    '',
]

tabs = ('<div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span><span>FAQ</span>'
        '<span>Contact Us</span></div>')
bw, bh = round(CROP[2] * PX_PER_UNIT), round(CROP[3] * PX_PER_UNIT)
section = [
    '  <h2 class="round">Round 13 – Letters at the tree tips (for fun)</h2>',
    '',
]
for key, word, tree, values, name, desc in VARIANTS:
    section += [
        f'  <!-- ===================== Round 13: {name} ===================== -->',
        '  <section class="concept">',
        f'    <h2>{name} <span>a letter at each tip, like a heatmap\'s row labels</span></h2>',
        f'    <p>{desc} On the banner and in the header it is shown in the site colors with the solid black',
        '      flush backdrop. In the header the letters are only about 2px tall, so there they read as texture.</p>',
        '    <div class="tiles">',
        '      <div class="tile"><span class="label">Light</span>',
        f'        <svg viewBox="0 0 {VIEW_W} 100" width="171" height="140"><use href="#tl-{key}" x="0" y="0" '
        f'width="{VIEW_W}" height="100"/></svg></div>',
        '      <div class="tile dark"><span class="label">Dark</span>',
        f'        <svg viewBox="0 0 {VIEW_W} 100" width="171" height="140"><use href="#tl-{key}" x="0" y="0" '
        f'width="{VIEW_W}" height="100"/></svg></div>',
        '      <div class="tile wide"><span class="label">Home banner, site colors</span>',
        '        <div class="bt-grid">',
    ]
    for photo in ('IMG_3075.jpg', 'IMG_7404.jpg'):
        path, position, note = photos[photo]
        section += [
            '          <figure>',
            f'            <div class="bt-bg" style="background-image: url(\'../../docs/{path}\'); background-position: {position}">',
            '              <div class="bt-inner"><div class="r12-lockup">',
            f'                <svg viewBox="{crop_vb}" width="{bw}" height="{bh}" role="img" aria-label="FAS Informatics mark">'
            f'<use href="#tl-site-{key}" x="{CROP[0]}" y="{CROP[1]}" width="{CROP[2]}" height="{CROP[3]}"/></svg>',
            '                <span class="bt-rule"></span>',
            '                <span class="bt-text">HARVARD<br>INFORMATICS</span>',
            '              </div></div>',
            '            </div>',
            f'            <figcaption>{photo} – {note}</figcaption>',
            '          </figure>',
        ]
    section += [
        '        </div></div>',
        '      <div class="tile wide"><span class="label">Header at the current logo height (24px)</span>',
        '        <div class="hdr-list"><figure><div class="hdr-wrap">',
        '          <div class="hdr">',
        f'            <svg viewBox="0 0 {header_w} 100" width="{round(header_w * 0.24)}" height="24" role="img" '
        f'aria-label="Harvard shield and FAS Informatics mark"><use href="#tl-shield-{key}" x="0" y="0" '
        f'width="{header_w}" height="100"/></svg>',
        '            <span class="hdr-title">Harvard FAS Informatics Group</span>',
        '            <span class="hdr-search">Search</span>',
        '          </div>',
        '          ' + tabs,
        '        </div></figure></div></div>',
        '    </div>',
        '  </section>',
        '',
    ]
section.append('')

html = html.replace(style_marker, NL.join(css) + NL + style_marker)
html = html.replace(defs_marker, NL.join(symbols) + NL + defs_marker)
html = html.replace(r12_marker, NL.join(section) + r12_marker)
html = html.replace(intro_old, 'newest round first. Round 13 puts a letter at each tree tip, for fun. Round 12 compares')
with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print(f'Added Round 13: {len(VARIANTS)} versions; site-look crop {crop_vb}, header logo {header_w} x 100, '
      f'banner preview {bw} x {bh}px')
