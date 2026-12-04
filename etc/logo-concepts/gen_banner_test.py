"""Add "Round 11" to logo-concepts.html: the home-banner lockup over every banner photo the site rotates through.

The mark is copied from a site icon made by make_site_logo.py with --backdrop, so the page shows exactly
what the site shows. The backdrop's opacity is switchable on the page (none, 50%, 85%, solid).
Banner photos and their positions are read from docs/js/banner_img.js (commented-out photos are skipped).

Run once from the project root:
    python -I etc/logo-concepts/gen_banner_test.py docs/img/fasifx/clustered-square-bd-dark.svg
Fails if the insertion points are missing or Round 11 is already present.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE = HERE / 'logo-concepts.html'
BANNER_JS = ROOT / 'docs/js/banner_img.js'
NL = '\r\n'  # the page uses Windows line endings

if len(sys.argv) != 2:
    raise SystemExit('usage: gen_banner_test.py PATH_TO_SITE_ICON_WITH_BACKDROP')
icon_path = ROOT / sys.argv[1]
icon = icon_path.read_text(encoding='utf-8')

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()
defs_marker = '  </defs>' + NL + '</svg>'
style_marker = '</style>'
r10_marker = '  <h2 class="round">Round 10 – 3d with a square heatmap</h2>'
intro_old = 'newest round first. Round 10 makes'
for m in (defs_marker, style_marker, r10_marker, intro_old):
    if html.count(m) != 1:
        raise SystemExit(f'insertion point not found exactly once: {m!r}')
if 'id="bt-mark"' in html:
    raise SystemExit('Round 11 is already in the page')

# ---------- The mark, with its backdrop opacity driven by a CSS variable ----------
vb = re.search(r'<svg [^>]*viewBox="([^"]+)"', icon)
backdrop = re.search(r'<rect id="backdrop" ([^>]*?) fill="#1E1E1E" fill-opacity="[\d.]+"/>', icon)
if not vb or not backdrop:
    raise SystemExit(f'{icon_path.name} has no viewBox or no backdrop; make it with make_site_logo.py --backdrop')
VIEWBOX = vb.group(1)
vb_w, vb_h = (float(v) for v in VIEWBOX.split()[2:])
mark = [ln.strip() for ln in icon.splitlines()
        if ln.strip().startswith(('<path', '<rect')) and 'id="backdrop"' not in ln]
mark.insert(0, f'<rect class="bt-bd" {backdrop.group(1)}/>')

# ---------- Banner photos in rotation ----------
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

css = [
    '  /* Round 11: banner test (mirrors the TEST styles in docs/assets/home.html) */',
    '  .bt-bd { fill: #1E1E1E; fill-opacity: var(--bt-op, 0.85); }',
    '  .bt-controls { display: flex; flex-wrap: wrap; gap: 8px 18px; margin: 4px 0 14px; font-size: 14px; }',
    '  .bt-controls label { display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }',
    '  .bt-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 440px), 1fr)); gap: 12px; width: 100%; }',
    '  .bt-grid figure { margin: 0; overflow-x: auto; }',
    '  .bt-grid figcaption { font-size: 12px; color: var(--muted); margin-top: 4px; }',
    '  .bt-bg { background-color: #333333; background-size: cover; background-repeat: no-repeat; border-radius: 6px; overflow: hidden; min-width: 420px; }',
    '  .bt-inner { background: rgba(0, 0, 0, 0.5); padding: 26px 22px; }',
    '  .bt-lockup {',
    '    display: flex; align-items: center; gap: 24px; color: #ffffff;',
    '    font-family: Roboto, "Segoe UI", system-ui, -apple-system, Helvetica, Arial, sans-serif;',
    '    filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.6));',
    '  }',
    '  .bt-lockup svg { display: block; flex: none; }',
    '  .bt-rule { align-self: stretch; width: 2px; background: rgba(255, 255, 255, 0.55); }',
    '  .bt-text { font-size: 32px; font-weight: 700; line-height: 1.1; letter-spacing: 0.04em; }',
    '',
]

symbol = [
    f'    <!-- Round 11: banner-test mark, copied from {icon_path.relative_to(ROOT).as_posix()}; backdrop opacity set by --bt-op -->',
    f'    <symbol id="bt-mark" viewBox="{VIEWBOX}">',
    *['      ' + ln for ln in mark],
    '    </symbol>',
    '',
]

icon_w = round(vb_w * 60 / vb_h)
options = [('0', 'No backdrop'), ('0.5', 'Faint (50%)'), ('0.85', 'Strong (85%, now on the site)'), ('1', 'Solid')]
section = [
    "  <h2 class=\"round\">Round 11 – The square 3d over every banner photo</h2>",
    '',
    '  <!-- ===================== Round 11: banner test ===================== -->',
    '  <section class="concept" id="banner-test" style="--bt-op: 0.85">',
    '    <h2>Banner test <span>3d square with a backdrop, on all ' + str(len(banners)) + ' photos in rotation</span></h2>',
    '    <p>',
    '      The home banner lockup as the site shows it, over every banner photo in docs/js/banner_img.js,',
    '      with the same 50% dark overlay. The dark backdrop behind the heatmap keeps the grid visible on light',
    '      photos like the snow scenes; switch it below to compare. On the dark header the backdrop matches',
    '      the header color, so it does not show there.',
    '    </p>',
    '    <div class="bt-controls" role="radiogroup" aria-label="Backdrop opacity">',
    *[f'      <label><input type="radio" name="bt-op" value="{v}"{" checked" if v == "0.85" else ""}> {label}</label>'
      for v, label in options],
    '    </div>',
    '    <div class="bt-grid">',
]
for path, position, note in banners:
    caption = f'{Path(path).name}' + (f' – {note}' if note else '')
    section += [
        '      <figure>',
        f'        <div class="bt-bg" style="background-image: url(\'../../docs/{path}\'); background-position: {position}">',
        '          <div class="bt-inner"><div class="bt-lockup">',
        f'            <svg viewBox="{VIEWBOX}" width="{icon_w}" height="60" role="img" aria-label="FAS Informatics mark"><use href="#bt-mark"/></svg>',
        '            <span class="bt-rule"></span>',
        '            <span class="bt-text">HARVARD<br>INFORMATICS</span>',
        '          </div></div>',
        '        </div>',
        f'        <figcaption>{caption}</figcaption>',
        '      </figure>',
    ]
section += [
    '    </div>',
    '    <script>',
    "      document.querySelectorAll('input[name=\"bt-op\"]').forEach(function (radio) {",
    "        radio.addEventListener('change', function () {",
    "          document.getElementById('banner-test').style.setProperty('--bt-op', radio.value);",
    '        });',
    '      });',
    '    </script>',
    '  </section>',
    '',
    '',
]

html = html.replace(style_marker, NL.join(css) + NL + style_marker)
html = html.replace(defs_marker, NL.join(symbol) + NL + defs_marker)
html = html.replace(r10_marker, NL.join(section) + r10_marker)
html = html.replace(intro_old, 'newest round first. Round 11 tests the square 3d over every banner photo. Round 10 makes')
with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print(f'Added Round 11: {len(banners)} banner photos, mark from {icon_path.name} ({len(mark)} elements)')
