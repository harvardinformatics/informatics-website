"""Compare dark-background color schemes for concept 3i, and write the recommended one for the site.

1. Adds "Round 9" to logo-concepts.html: 3i in four color schemes, each in a header mockup (24px)
   and a home-banner mockup over a real banner photo.
2. Writes the recommended scheme (A) as two site files in docs/img/fasifx/:
   harvard-shield-dendro-header-v2.svg (header logo) and dendro-blocks-dark-v2.svg (banner icon).

Run once from the project root: python -I etc/logo-concepts/gen_3i_dark_colors.py
Fails if the insertion points are missing or Round 9 is already present.
"""
import base64
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE = HERE / 'logo-concepts.html'
SHIELD_PNG = ROOT / 'docs/img/fasifx/fas-shield-logo.png'
BANNER_IMG = ROOT / 'docs/img/banners/IMG_7404.jpg'  # the banner's default background in banner.css
NL = '\r\n'  # the page uses Windows line endings

for p in (PAGE, SHIELD_PNG, BANNER_IMG):
    if not p.exists():
        raise SystemExit(f'missing file: {p}')

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()

defs_marker = '  </defs>' + NL + '</svg>'
style_marker = '</style>'
r8_marker = '  <h2 class="round">Round 8 – Lineage tree on a larger heatmap</h2>'
intro_old = 'newest round first. Round 8 puts'
for m in (defs_marker, style_marker, r8_marker, intro_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')
if 'id="dk3i-a"' in html:
    raise SystemExit('Round 9 is already in the page')

# ---------- Take 3i's geometry and values from the page, so every scheme matches what was reviewed ----------
start = html.index('<symbol id="hm9-blocks-dendro"')
sym = html[start:html.index('</symbol>', start)]
tree_match = re.search(r'<path class="tree" style="[^"]*" d="([^"]+)"/>', sym)
if not tree_match:
    raise SystemExit('3i tree path not found')
TREE = tree_match.group(1)
CELLS = [(float(x), float(y), float(v)) for x, y, v in re.findall(
    r'<rect class="cr-solid" x="([\d.]+)" y="([\d.]+)" width="10" height="10" rx="1\.2" fill-opacity="([\d.]+)"/>', sym)]
if len(CELLS) != 81:
    raise SystemExit(f'expected 81 cells in 3i, found {len(CELLS)}')


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def lerp(lo, hi, t):
    a, b = hex_rgb(lo), hex_rgb(hi)
    return '#' + ''.join(f'{round(a[i] + (b[i] - a[i]) * t):02X}' for i in range(3))


SCHEMES = {
    'now': dict(label='Current: standard crimson (#A51C30), faint cells fade into the background',
                crimson='#A51C30', floor=None),
    'a': dict(label='A, recommended and now on the site: brighter crimson (#CC243D), low cells gray',
              crimson='#CC243D', floor='#4A4A4A'),
    'b': dict(label='B: standard crimson (#A51C30), low cells gray',
              crimson='#A51C30', floor='#4A4A4A'),
    'c': dict(label='C: brighter crimson (#CC243D), faint cells fade into the background',
              crimson='#CC243D', floor=None),
}
TREE_ATTRS = 'fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="square"'


def mark_lines(s):
    """3i drawn with fixed colors for dark backgrounds: one tree path, then 9 rows of 9 cells."""
    out = [f'<path {TREE_ATTRS} d="{TREE}"/>']
    row = []
    for x, y, v in CELLS:
        if s['floor'] is None:
            fill = f'fill="{s["crimson"]}" fill-opacity="{v:.2f}"'
        else:
            fill = f'fill="{lerp(s["floor"], s["crimson"], v)}"'
        row.append(f'<rect x="{x:g}" y="{y:g}" width="10" height="10" rx="1.2" {fill}/>')
        if len(row) == 9:
            out.append(''.join(row))
            row = []
    return out


# ---------- Page: symbols ----------
symbols = []
for key, s in SCHEMES.items():
    symbols += [f'    <!-- Round 9: 3i on dark backgrounds, scheme "{key}" -->',
                f'    <symbol id="dk3i-{key}" viewBox="0 0 130 100">',
                *['      ' + ln for ln in mark_lines(s)],
                '    </symbol>',
                f'    <symbol id="dk3i-shield-{key}" viewBox="0 0 237 100">',
                '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
                '      <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
                f'      <use href="#dk3i-{key}" x="119.1" y="5" width="117" height="90"/>',
                '    </symbol>',
                '']

# ---------- Page: styles for the banner mockup (mirrors the TEST styles in docs/assets/home.html) ----------
css = [
    '  /* Round 9: home banner mockup */',
    '  .bn-mock { background: #333333 url(../../docs/img/banners/IMG_7404.jpg) center / cover no-repeat; border-radius: 6px; overflow: hidden; min-width: 520px; }',
    '  .bn-mock-inner {',
    '    background: rgba(0, 0, 0, 0.5); padding: 28px 24px; display: flex; align-items: center; gap: 24px; color: #ffffff;',
    '    font-family: Roboto, "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif;',
    '    filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.6));',
    '  }',
    '  .bn-mock-inner svg { display: block; flex: none; }',
    '  .bn-mock-rule { align-self: stretch; width: 2px; background: rgba(255, 255, 255, 0.55); }',
    '  .bn-mock-text { font-size: 32px; font-weight: 700; line-height: 1.1; letter-spacing: 0.04em; }',
    '  .bn-wrap { overflow-x: auto; margin-top: 8px; }',
    '',
]

# ---------- Page: section ----------
TABS = ('<div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span>'
        '<span>FAQ</span><span>Contact Us</span></div>')
section = [
    '  <h2 class="round">Round 9 – 3i on the site\'s dark backgrounds</h2>',
    '',
    '  <!-- ===================== Round 9: 3i dark-mode colors ===================== -->',
    '  <section class="concept">',
    '    <h2>3i on dark backgrounds <span>four color options</span></h2>',
    '    <p>',
    '      The site\'s header and home banner are dark, where the standard crimson looks dull and the',
    '      faint cells disappear. Each option below is shown in the header at the current 24px and on the',
    '      home banner over one of the banner photos. The gray low cells in A and B keep the whole grid',
    '      visible, and the brighter crimson in A and C is the same hue as the standard one, just lighter,',
    '      without the pink of the earlier tint.',
    '    </p>',
    '    <div class="tiles">',
    '      <div class="tile wide"><span class="label">Header and banner mockups</span>',
    '        <div class="hdr-list">',
]
for key, s in SCHEMES.items():
    section += [
        '          <figure>',
        f'            <figcaption>{s["label"]}</figcaption>',
        '            <div class="hdr-wrap">',
        '              <div class="hdr">',
        f'                <svg viewBox="0 0 237 100" width="57" height="24" role="img" aria-label="Harvard shield and FAS Informatics mark"><use href="#dk3i-shield-{key}"/></svg>',
        '                <span class="hdr-title">Harvard FAS Informatics</span>',
        '                <span class="hdr-search">Search</span>',
        '              </div>',
        f'              {TABS}',
        '            </div>',
        '            <div class="bn-wrap"><div class="bn-mock"><div class="bn-mock-inner">',
        f'              <svg viewBox="1.5 1 126.5 98" width="77" height="60" role="img" aria-label="FAS Informatics mark"><use href="#dk3i-{key}"/></svg>',
        '              <span class="bn-mock-rule"></span>',
        '              <span class="bn-mock-text">HARVARD<br>INFORMATICS</span>',
        '            </div></div></div>',
        '          </figure>',
    ]
section += ['        </div></div>', '    </div>', '  </section>', '', '']

html = html.replace(style_marker, NL.join(css) + NL + style_marker)
html = html.replace(defs_marker, NL.join(symbols) + NL + defs_marker)
html = html.replace(r8_marker, NL.join(section) + r8_marker)
html = html.replace(intro_old, 'newest round first. Round 9 tests 3i\'s colors on the site\'s dark header and banner. Round 8 puts')
with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print('Added Round 9 to logo-concepts.html')

# ---------- Site files for scheme A ----------
LF = '\n'
mark = mark_lines(SCHEMES['a'])
png = base64.b64encode(SHIELD_PNG.read_bytes()).decode()
header = LF.join([
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 237 100" width="237" height="100">',
    '  <title>Harvard FAS Informatics</title>',
    '  <!-- Header logo for dark backgrounds: Harvard shield | rule | concept 3i, color scheme A '
    '(crimson #CC243D, low cells gray #4A4A4A). Transparent background. -->',
    f'  <image x="0" y="0" width="84" height="100" href="data:image/png;base64,{png}"/>',
    '  <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
    '  <g transform="translate(119.1 5) scale(0.9)">',
    *['    ' + ln for ln in mark],
    '  </g>',
    '</svg>', ''])
icon = LF.join([
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="1.5 1 126.5 98" width="126.5" height="98">',
    '  <title>FAS Informatics</title>',
    '  <!-- Concept 3i for dark backgrounds, color scheme A (crimson #CC243D, low cells gray #4A4A4A). '
    'Transparent background, cropped tight to the artwork. -->',
    *['  ' + ln for ln in mark],
    '</svg>', ''])
for rel, text in [('docs/img/fasifx/harvard-shield-dendro-header-v2.svg', header),
                  ('docs/img/fasifx/dendro-blocks-dark-v2.svg', icon)]:
    path = ROOT / rel
    if path.exists():
        raise SystemExit(f'refusing to overwrite existing file: {rel}')
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    ET.parse(path)
    print(f'Wrote {rel} ({len(text)} bytes, well-formed)')
