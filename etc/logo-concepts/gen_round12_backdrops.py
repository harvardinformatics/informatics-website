"""Add "Round 12" to logo-concepts.html: five treatments for the backdrop behind the square 3d, compared over
every banner photo the site rotates through and in the header.

The tight dark backdrop from Round 11 (option A here) looked like a border or a shadow on some photos; the
ask was a backdrop that is either unnoticeable or clearly intentional, perhaps lighter. Every mark is built
by make_site_logo.build_mark(), the code that writes the site files, so the page shows what the site shows.

Also fixes the banner previews in Rounds 9 and 11. Their <use> elements had no position or size, so each
mark was drawn offset inside its box (in Round 11 most of the top row of cells was cut off). The site
files were not affected.

Run once from the project root:
    python -I etc/logo-concepts/gen_round12_backdrops.py
Fails if an insertion point is missing or Round 12 is already in the page.
"""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE = HERE / 'logo-concepts.html'
BANNER_JS = ROOT / 'docs/js/banner_img.js'
NL = '\r\n'  # the page uses Windows line endings
SYMBOL = 'hm-clustered-sq'
PX_PER_UNIT = 60 / 78  # Round 11's banner preview scale, kept so the heatmap is the same size in every option

spec = importlib.util.spec_from_file_location('make_site_logo', HERE / 'make_site_logo.py')
msl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(msl)

# key, make_site_logo style, opacity, crop (None: fit to the artwork), name, description, drop shadow on the mark
OPTIONS = [
    ('a', 'backdrop', 0.85, (2, 11, 110, 78), 'A. Tight dark backdrop',
     'What was on the site: 85% dark, only 2 units outside the grid (about 1px on screen), which is why it '
     'reads as a border, and the site\'s drop shadow on the mark adds a shadow below it.', True),
    ('b', 'soft', None, None, 'B. Soft glow',
     'The same darkness with a blurred edge, so there is no line to see. The least noticeable option, but on '
     'the snow photos it still shows as a dark haze.', False),
    ('c', 'dark-tile', None, None, 'C. Dark tile',
     'Solid, in the header color, with more room around the grid and rounder corners, so it reads as a '
     'shape on light photos. On dark photos it disappears.', False),
    ('d', 'light-tile', None, None, 'D. Light tile',
     'A white tile with the heatmap in its light-background colors. The tree stays white on the photo and '
     'runs into the tile, like a dendrogram beside its heatmap in a figure.', False),
    ('e', 'light-badge', None, None, 'E. Light badge',
     'The whole mark on a white tile, with the tree in dark ink.', False),
]
DEFAULT = 'd'
ON_SITE = 'd'

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()
if 'id="r12-a"' in html:
    raise SystemExit('Round 12 is already in the page')
defs_marker = '  </defs>' + NL + '</svg>'
style_marker = '</style>'
r11_marker = '  <h2 class="round">Round 11 – The square 3d over every banner photo</h2>'
intro_old = 'newest round first. Round 11 tests'
r11_label_old = 'Strong (85%, now on the site)'
for m in (defs_marker, style_marker, r11_marker, intro_old, r11_label_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')

# ---------- Banner photos in rotation (as in gen_banner_test.py) ----------
banners = []
for line in BANNER_JS.read_text(encoding='utf-8').splitlines():
    if line.strip().startswith('//'):
        continue
    m = re.search(r"\{path: '([^']+)', position: '([^']+)'\}", line)
    if m:
        note = line.split('//', 1)[1].strip() if '//' in line else ''
        banners.append((m.group(1), m.group(2), note))
if not banners:
    raise SystemExit('no banner photos found in banner_img.js')
for path, _, _ in banners:
    if not (ROOT / 'docs' / path).exists():
        raise SystemExit(f'banner photo listed in banner_img.js is missing: docs/{path}')


# ---------- Fix the Round 9 and 11 banner previews: give each <use> the symbol's own box ----------
def fix_use(html, symbol_id, expected):
    vb = re.search(rf'<symbol id="{symbol_id}" viewBox="([^"]+)">', html)
    if not vb:
        raise SystemExit(f'symbol not found: {symbol_id}')
    x, y, w, h = vb.group(1).split()
    old = f'<use href="#{symbol_id}"/></svg>'
    if html.count(old) != expected:
        raise SystemExit(f'expected {expected} previews of {symbol_id} to fix, found {html.count(old)}')
    return html.replace(old, f'<use href="#{symbol_id}" x="{x}" y="{y}" width="{w}" height="{h}"/></svg>')


html = fix_use(html, 'bt-mark', len(banners))
for k in ('now', 'a', 'b', 'c'):
    html = fix_use(html, f'dk3i-{k}', 1)


# ---------- Build every option ----------
def vb(box):
    return ' '.join(f'{v:g}' for v in box)


built = {}
for key, style, opacity, crop, *_ in OPTIONS:
    lines, extent, _ = msl.build_mark(SYMBOL, style, opacity, id_prefix=f'r12-{key}-')
    built[key] = (lines, msl.crop_box(extent, crop))
lines, extent, _ = msl.build_mark(SYMBOL, 'none', None, id_prefix='r12-plain-')
built['plain'] = (lines, msl.crop_box(extent))

symbols = ['    <!-- Round 12: backdrop options for the square 3d, built by make_site_logo.build_mark() -->']
for key, (lines, box) in built.items():
    symbols += [f'    <symbol id="r12-{key}" viewBox="{vb(box)}">', *['      ' + ln for ln in lines], '    </symbol>']

# Header logos, placed the way make_site_logo.header_svg() places them
HEADERS = [
    ('a', 'A, as on the site until now: the dark backdrop matches the header, so it does not show, but the '
          'mark is about 5% smaller to make room for it'),
    ('plain', 'B and C: dark backdrops do not show on the dark header, so the header would use the mark alone'),
    ('d', 'D. Light tile'),
    ('e', 'E. Light badge'),
]
header_w = {}
for key, _ in HEADERS:
    x0, y0, w, h = built[key][1]
    s = msl.MARK_HEIGHT / h
    header_w[key] = round(msl.MARK_LEFT + w * s + 3)
    symbols += [
        f'    <symbol id="r12-shield-{key}" viewBox="0 0 {header_w[key]} 100">',
        '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
        '      <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
        f'      <use href="#r12-{key}" x="{msl.MARK_LEFT}" y="{50 - msl.MARK_HEIGHT / 2:g}" '
        f'width="{w * s:.2f}" height="{msl.MARK_HEIGHT}"/>',
        '    </symbol>',
    ]
symbols.append('')

# What the banner previews need for each option: the svg box and the <use> placement
preview = {}
for key, style, opacity, crop, name, desc, shadow in OPTIONS:
    x0, y0, w, h = built[key][1]
    preview[key] = {
        'svg': {'viewBox': vb(built[key][1]), 'width': round(w * PX_PER_UNIT), 'height': round(h * PX_PER_UNIT)},
        'use': {'href': f'#r12-{key}', 'x': f'{x0:g}', 'y': f'{y0:g}', 'width': f'{w:g}', 'height': f'{h:g}'},
        'shadow': shadow,
    }

css = [
    '  /* Round 12: backdrop options. Layout from Round 11; the drop shadow is on the text and rule, and on',
    '     the mark only for option A, as the site had it */',
    '  .r12-lockup {',
    '    display: flex; align-items: center; gap: 24px; color: #ffffff;',
    '    font-family: Roboto, "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif;',
    '  }',
    '  .r12-lockup svg { display: block; flex: none; }',
    '  .r12-lockup .bt-rule, .r12-lockup .bt-text, .r12-shadow .r12-lockup svg { filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.6)); }',
    '  .r12-notes { margin: 0 0 14px; padding-left: 20px; max-width: 80ch; }',
    '  .r12-notes li { margin: 3px 0; }',
    '',
]

d = preview[DEFAULT]
svg_attrs = ' '.join(f'{k}="{v}"' for k, v in d['svg'].items())
use_attrs = ' '.join(f'{k}="{v}"' for k, v in d['use'].items())
section = [
    '  <h2 class="round">Round 12 – A backdrop that disappears or looks deliberate</h2>',
    '',
    '  <!-- ===================== Round 12: backdrop options ===================== -->',
    f'  <section class="concept{" r12-shadow" if d["shadow"] else ""}" id="backdrop-styles">',
    f'    <h2>Backdrop options <span>3d square on all {len(banners)} banner photos and in the header</span></h2>',
    '    <p>',
    '      Five ways to keep the heatmap visible on light photos. B tries to make the backdrop disappear;',
    '      C, D and E make it a deliberate shape, with more room around the grid and rounder corners. Pick one',
    '      to see it on every photo. The previews are sized so the heatmap is the same size in each option.',
    '      Round 11\'s previews were drawn shifted until this round (most of the top row was cut off); they now',
    '      match the site.',
    '    </p>',
    '    <ul class="r12-notes">',
    *[f'      <li><strong>{name}{" (now on the site)" if key == ON_SITE else ""}.</strong> {desc}</li>'
      for key, _, _, _, name, desc, _ in OPTIONS],
    '    </ul>',
    '    <div class="bt-controls" role="radiogroup" aria-label="Backdrop option">',
    *[f'      <label><input type="radio" name="r12-style" value="{key}"{" checked" if key == DEFAULT else ""}> {name}</label>'
      for key, _, _, _, name, _, _ in OPTIONS],
    '    </div>',
    '    <div class="bt-grid">',
]
for path, position, note in banners:
    caption = Path(path).name + (f' – {note}' if note else '')
    section += [
        '      <figure>',
        f'        <div class="bt-bg" style="background-image: url(\'../../docs/{path}\'); background-position: {position}">',
        '          <div class="bt-inner"><div class="r12-lockup">',
        f'            <svg class="r12-mark" {svg_attrs} role="img" aria-label="FAS Informatics mark"><use {use_attrs}/></svg>',
        '            <span class="bt-rule"></span>',
        '            <span class="bt-text">HARVARD<br>INFORMATICS</span>',
        '          </div></div>',
        '        </div>',
        f'        <figcaption>{caption}</figcaption>',
        '      </figure>',
    ]
section += [
    '    </div>',
    '    <div class="tiles" style="margin-top: 16px">',
    '      <div class="tile wide"><span class="label">Header at the current logo height (24px)</span>',
    '        <div class="hdr-list">',
]
for key, caption in HEADERS:
    section += [
        '          <figure>',
        f'            <figcaption>{caption}</figcaption>',
        '            <div class="hdr-wrap">',
        '              <div class="hdr">',
        f'                <svg viewBox="0 0 {header_w[key]} 100" width="{round(header_w[key] * 0.24)}" height="24" role="img" '
        f'aria-label="Harvard shield and FAS Informatics mark"><use href="#r12-shield-{key}" x="0" y="0" '
        f'width="{header_w[key]}" height="100"/></svg>',
        '                <span class="hdr-title">Harvard FAS Informatics Group</span>',
        '                <span class="hdr-search">Search</span>',
        '              </div>',
        '              <div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span><span>FAQ</span>'
        '<span>Contact Us</span></div>',
        '            </div>',
        '          </figure>',
    ]
section += [
    '        </div></div>',
    '    </div>',
    '    <script>',
    '      (function () {',
    f'        var options = {json.dumps(preview)};',
    "        var section = document.getElementById('backdrop-styles');",
    "        section.querySelectorAll('input[name=\"r12-style\"]').forEach(function (radio) {",
    "          radio.addEventListener('change', function () {",
    '            var o = options[radio.value];',
    "            section.classList.toggle('r12-shadow', o.shadow);",
    "            section.querySelectorAll('svg.r12-mark').forEach(function (svg) {",
    '              Object.keys(o.svg).forEach(function (k) { svg.setAttribute(k, o.svg[k]); });',
    "              var use = svg.querySelector('use');",
    '              Object.keys(o.use).forEach(function (k) { use.setAttribute(k, o.use[k]); });',
    '            });',
    '          });',
    '        });',
    '      })();',
    '    </script>',
    '  </section>',
    '',
    '',
]

html = html.replace(style_marker, NL.join(css) + NL + style_marker)
html = html.replace(defs_marker, NL.join(symbols) + NL + defs_marker)
html = html.replace(r11_marker, NL.join(section) + r11_marker)
html = html.replace(intro_old, 'newest round first. Round 12 compares backdrops that either disappear or look '
                               'deliberate. Round 11 tests')
html = html.replace(r11_label_old, 'Strong (85%, on the site before Round 12)')
with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print(f'Added Round 12: {len(OPTIONS)} options over {len(banners)} banner photos, {len(HEADERS)} header mockups; '
      f'fixed the Round 9 and 11 previews')
for key, (lines, box) in built.items():
    print(f'  r12-{key}: crop {vb(box)}' + (f', header logo {header_w[key]} x 100' if key in header_w else ''))
