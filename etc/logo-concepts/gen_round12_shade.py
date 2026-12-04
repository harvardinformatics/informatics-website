"""Add a shade switch for option A2 (flush dark backdrop) to Round 12 of logo-concepts.html.

The question was what happens if the flush backdrop is slightly lighter. With a flush backdrop the shade
only shows in the gaps between cells, so the switch lightens those gaps from the header color #1E1E1E up
to #4A4A4A, the gray the low cells fade to, at the same 85% opacity. It applies to A2's banner previews
and to a new A2 header mockup, where a lighter shade shows as a faint grid against the header.

Run once from the project root, after gen_round12_flush.py:
    python -I etc/logo-concepts/gen_round12_shade.py
Fails if anything it changes is not found exactly as expected, or the switch is already in the page.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / 'logo-concepts.html'
NL = '\r\n'  # the page uses Windows line endings
ON_SITE = '#333333'
SHADES = [('#1E1E1E', 'the header color'), ('#2A2A2A', ''), ('#333333', 'on the site'), ('#3D3D3D', ''),
          ('#4A4A4A', 'the gray the low cells fade to')]

spec = importlib.util.spec_from_file_location('make_site_logo', HERE / 'make_site_logo.py')
msl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(msl)

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()
if 'name="r12-shade"' in html:
    raise SystemExit('the shade switch is already in the page')


def replace_once(html, old, new):
    if html.count(old) != 1:
        raise SystemExit(f'expected one of {old[:90]!r}, found {html.count(old)}')
    return html.replace(old, new)


# A2's backdrop takes its color from --r12-shade, set on the section (CSS reaches into <use> copies)
html = replace_once(html, '<rect id="r12-a2-backdrop" x=', '<rect id="r12-a2-backdrop" class="r12-shade" x=')
html = replace_once(html, '</style>', NL.join([
    '  /* Round 12: A2 backdrop shade, switchable */',
    '  .r12-shade { fill: var(--r12-shade, #1E1E1E); }',
    '  .r12-swatch { display: inline-block; width: 14px; height: 14px; border-radius: 3px; border: 1px solid var(--line); }',
    '', '']) + '</style>')
html = replace_once(html, '  <section class="concept" id="backdrop-styles">',
                    f'  <section class="concept" id="backdrop-styles" style="--r12-shade: {ON_SITE}">')

# Note for A2
html = replace_once(
    html, 'Nothing extends past the grid, so the mark is its full size again.</li>',
    'Nothing extends past the grid, so the mark is its full size again. The shade switch below lightens the '
    f'backdrop; the site now uses {ON_SITE}.</li>')

# The switch, under the shadow checkbox
controls = ['    <div class="bt-controls" role="radiogroup" aria-label="A2 backdrop shade">',
            '      <span>A2 backdrop shade (85% opacity):</span>']
for value, note in SHADES:
    controls.append(f'      <label><input type="radio" name="r12-shade" value="{value}"'
                    f'{" checked" if value == ON_SITE else ""}><span class="r12-swatch" style="background: {value}">'
                    f'</span> {value}{f" ({note})" if note else ""}</label>')
controls.append('    </div>')
shadow_box = ('      <label><input type="checkbox" name="r12-shadow"> Drop shadow on the mark (the site had one until now)</label>'
              + NL + '    </div>' + NL)
html = replace_once(html, shadow_box, shadow_box + NL.join(controls) + NL)

# Header mockup for A2, placed the way make_site_logo.header_svg() places the mark
lines, extent, _ = msl.build_mark('hm-clustered-sq', 'flush', 0.85)
x0, y0, w, h = msl.crop_box(extent)
s = msl.MARK_HEIGHT / h
header_w = round(msl.MARK_LEFT + w * s + 3)
symbol = [
    f'    <symbol id="r12-shield-a2" viewBox="0 0 {header_w} 100">',
    '      <image href="../../docs/img/fasifx/fas-shield-logo.png" x="0" y="0" width="84" height="100"/>',
    '      <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
    f'      <use href="#r12-a2" x="{msl.MARK_LEFT}" y="{50 - msl.MARK_HEIGHT / 2:g}" width="{w * s:.2f}" '
    f'height="{msl.MARK_HEIGHT}"/>',
    '    </symbol>', '']
html = replace_once(html, '  </defs>' + NL + '</svg>', NL.join(symbol) + NL + '  </defs>' + NL + '</svg>')

old_caption = ('            <figcaption>A2, B and C: dark backdrops do not show on the dark header, so the header looks '
               'like this, the mark alone; for A2 this is also its size in the header</figcaption>')
tabs = ('              <div class="hdr-tabs"><span class="on">About</span><span>Events &amp; Workshops</span>'
        '<span>Research &amp; Publications</span><span>Software</span><span>Resources</span><span>FAQ</span>'
        '<span>Contact Us</span></div>')
a2_header = [
    '            <figcaption>A2 with the shade chosen above: at #1E1E1E it matches the header and disappears; '
    'lighter shades show as a faint grid between the cells</figcaption>',
    '            <div class="hdr-wrap">',
    '              <div class="hdr">',
    f'                <svg viewBox="0 0 {header_w} 100" width="{round(header_w * 0.24)}" height="24" role="img" '
    f'aria-label="Harvard shield and FAS Informatics mark"><use href="#r12-shield-a2" x="0" y="0" '
    f'width="{header_w}" height="100"/></svg>',
    '                <span class="hdr-title">Harvard FAS Informatics Group</span>',
    '                <span class="hdr-search">Search</span>',
    '              </div>',
    tabs,
    '            </div>',
    '          </figure>',
    '          <figure>',
    '            <figcaption>B and C: dark backdrops do not show on the dark header, so the header looks like this, '
    'the mark alone</figcaption>',
]
html = replace_once(html, old_caption, NL.join(a2_header))

# Switch behavior
listener = ("        section.querySelector('input[name=\"r12-shadow\"]').addEventListener('change', function (e) {" + NL
            + "          section.classList.toggle('r12-shadow', e.target.checked);" + NL
            + '        });' + NL)
html = replace_once(html, listener, listener + NL.join([
    "        section.querySelectorAll('input[name=\"r12-shade\"]').forEach(function (radio) {",
    "          radio.addEventListener('change', function () {",
    "            section.style.setProperty('--r12-shade', radio.value);",
    '          });',
    '        });', '']))

with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print(f'Added the A2 shade switch ({len(SHADES)} shades, {ON_SITE} selected) and an A2 header mockup '
      f'({header_w} x 100)')
