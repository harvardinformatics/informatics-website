"""Add option A2 to Round 12 of logo-concepts.html: the dark backdrop flush with the heatmap.

A2 is A without the 2-unit margin around the grid: the backdrop sits exactly behind the cells, with their
corner radius, so the dark shows only in the gaps between cells and there is no outline. A2 becomes the
selected option (it is the one on the site). Built by make_site_logo.build_mark(), like the rest of Round 12.

Run once from the project root, after gen_round12_backdrops.py:
    python -I etc/logo-concepts/gen_round12_flush.py
Fails if anything it changes is not found exactly as expected, or A2 is already in the page.
"""
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / 'logo-concepts.html'
NL = '\r\n'  # the page uses Windows line endings
SYMBOL = 'hm-clustered-sq'
OPACITY = 0.85
PX_PER_UNIT = 60 / 78  # Round 12's preview scale

spec = importlib.util.spec_from_file_location('make_site_logo', HERE / 'make_site_logo.py')
msl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(msl)

with open(PAGE, encoding='utf-8', newline='') as fh:
    html = fh.read()
if 'id="r12-a2"' in html:
    raise SystemExit('A2 is already in the page')

lines, extent, _ = msl.build_mark(SYMBOL, 'flush', OPACITY, id_prefix='r12-a2-')
box = msl.crop_box(extent)
vb = ' '.join(f'{v:g}' for v in box)
x0, y0, w, h = box
svg = {'viewBox': vb, 'width': round(w * PX_PER_UNIT), 'height': round(h * PX_PER_UNIT)}
use = {'href': '#r12-a2', 'x': f'{x0:g}', 'y': f'{y0:g}', 'width': f'{w:g}', 'height': f'{h:g}'}


def replace_once(html, old, new, count=1):
    if html.count(old) != count:
        raise SystemExit(f'expected {count} of {old[:90]!r}, found {html.count(old)}')
    return html.replace(old, new)


# Symbol, before the end of <defs>
symbol = [f'    <symbol id="r12-a2" viewBox="{vb}">', *['      ' + ln for ln in lines], '    </symbol>', '']
html = replace_once(html, '  </defs>' + NL + '</svg>', NL.join(symbol) + NL + '  </defs>' + NL + '</svg>')

# Notes: A is no longer the one on the site; A2 goes right after it
a_note = re.search(r'      <li><strong>A\. Tight dark backdrop \(now on the site, without the drop shadow\)\.</strong>[^\r\n]*\r\n', html)
if not a_note:
    raise SystemExit("A's note not found")
a2_note = ('      <li><strong>A2. Flush dark backdrop (now on the site, without the drop shadow).</strong> A without the '
           'margin: the backdrop sits exactly behind the cells, with their rounded corners, so there is no outline. '
           'The dark shows only in the gaps between cells, which keeps the photo from showing through and washing '
           'out the grid. Nothing extends past the grid, so the mark is its full size again.</li>' + NL)
new_a_note = a_note.group(0).replace(' (now on the site, without the drop shadow)', '')
html = html.replace(a_note.group(0), new_a_note + a2_note)

# Radio: A2 after A, and selected
html = replace_once(
    html,
    '      <label><input type="radio" name="r12-style" value="a" checked> A. Tight dark backdrop</label>' + NL,
    '      <label><input type="radio" name="r12-style" value="a"> A. Tight dark backdrop</label>' + NL
    + '      <label><input type="radio" name="r12-style" value="a2" checked> A2. Flush dark backdrop</label>' + NL)

# Switch data, and the previews start on A2
html = replace_once(html, ', "b": {"svg"', ', "a2": ' + json.dumps({'svg': svg, 'use': use}) + ', "b": {"svg"')
old_preview = ('<svg class="r12-mark" viewBox="2 11 110 78" width="85" height="60" role="img" aria-label="FAS Informatics '
               'mark"><use href="#r12-a" x="2" y="11" width="110" height="78"/></svg>')
new_preview = (f'<svg class="r12-mark" ' + ' '.join(f'{k}="{v}"' for k, v in svg.items())
               + ' role="img" aria-label="FAS Informatics mark"><use '
               + ' '.join(f'{k}="{v}"' for k, v in use.items()) + '/></svg>')
html = replace_once(html, old_preview, new_preview, count=13)

# Header caption: A2's header looks like the mark alone, because the backdrop matches the header color
html = replace_once(
    html,
    '<figcaption>B and C: dark backdrops do not show on the dark header, so the header would use the mark alone</figcaption>',
    '<figcaption>A2, B and C: dark backdrops do not show on the dark header, so the header looks like this, the mark '
    'alone; for A2 this is also its size in the header</figcaption>')

with open(PAGE, 'w', encoding='utf-8', newline='') as fh:
    fh.write(html)
print(f'Added A2 to Round 12: crop {vb}, preview {svg["width"]} x {svg["height"]}px, {len(lines)} elements')
