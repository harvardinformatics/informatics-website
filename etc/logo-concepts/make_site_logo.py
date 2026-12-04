"""Turn a heatmap concept from logo-concepts.html into the two site test files.

Usage (from the project root):
    python -I etc/logo-concepts/make_site_logo.py SYMBOL_ID NAME [--crop X Y W H]
                                                  [--style STYLE [--opacity O] | --backdrop O] [--verify-existing]

    SYMBOL_ID  id of the concept's <symbol> on the concepts page, e.g. hm-clustered-sq (3d square)
    NAME       short name used in the output file names, e.g. clustered-square
    --crop     the image's box in the symbol's own units (x, y, width, height). Everything drawn must fit
               inside it. Default: the box around everything drawn, rounded out to whole units.
    --style    what goes behind the mark, one of the STYLES below (default: none)
    --opacity  for the backdrop and flush styles, which need one (0-1)
    --color    backdrop color for the backdrop and flush styles, #RRGGBB (default: the header color #1E1E1E)
    --backdrop O  same as --style backdrop --opacity O (kept for the earlier commands)
    --verify-existing   rebuild the two files and check that they match the ones already written,
               instead of writing anything

Writes, refusing to overwrite:
    docs/img/fasifx/harvard-shield-NAME-header.svg   header logo: Harvard shield | rule | mark
    docs/img/fasifx/NAME-dark.svg                    mark alone, cropped, for the home banner

Colors. Drawn straight on a dark background (scheme A from Round 9): tree white; crimson cells blend from
gray #4A4A4A (value 0) to crimson #CC243D (value 1); "ink" cells are white at their opacity. On a white tile
(light-tile, light-badge): the concept's own light-background colors, crimson #A51C30 blended into white,
ink cells #1E1E1E. Only heatmap concepts are supported (one tree path + cell rects); anything else stops
the script.

gen_round12_backdrops.py imports build_mark() from here, so the concepts page shows what these files contain.
"""
import argparse
import base64
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PAGE = HERE / 'logo-concepts.html'
SHIELD_PNG = ROOT / 'docs/img/fasifx/fas-shield-logo.png'
OUT_DIR = ROOT / 'docs/img/fasifx'

CRIMSON, FLOOR = '#CC243D', '#4A4A4A'   # scheme A, for marks drawn straight on the dark header and banner
CRIMSON_LIGHT = '#A51C30'               # the concept's light-background crimson, for marks on a white tile
WHITE, INK = '#FFFFFF', '#1E1E1E'       # INK is also the site header's color
MARK_HEIGHT = 88   # artwork height in the 100-unit-tall header logo, matching the earlier header logos
MARK_LEFT = 120    # where the artwork starts, after the shield (0-84) and the rule (100-104)

BACKDROP_PAD, BACKDROP_RADIUS = 2, 3                          # backdrop: tight around the cells
SOFT_PAD, SOFT_RADIUS, SOFT_BLUR, SOFT_OPACITY = 4, 6, 3, 0.85  # soft: blurred, so it has no edge
TILE_PAD, TILE_RADIUS = 5, 6                                  # dark-tile, light-tile, light-badge

STYLES = {
    'none': 'no backdrop',
    'backdrop': 'dark backdrop behind the heatmap at {opacity:g} opacity',
    'flush': ('dark backdrop exactly behind the heatmap cells at {opacity:g} opacity, so it shows only in the '
              'gaps between them'),
    'soft': 'soft dark glow behind the heatmap, with no hard edge',
    'dark-tile': 'solid dark tile behind the heatmap, in the header color',
    'light-tile': 'white tile behind the heatmap, which is moved right so the tree tips end at the tile edge',
    'light-badge': 'white tile behind the whole mark',
}
OPACITY_STYLES = ('backdrop', 'flush')

TREE_RE = re.compile(r'<path class="tree" style="stroke: currentColor; stroke-width: ([\d.]+)" d="([^"]+)"/>')
CELL_RE = re.compile(r'<rect class="(cr-solid|ink)" ([^>]*?) fill-opacity="([\d.]+)"/>')


def hex_rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def lerp(lo, hi, t):
    a, b = hex_rgb(lo), hex_rgb(hi)
    return '#' + ''.join(f'{round(a[i] + (b[i] - a[i]) * t):02X}' for i in range(3))


def attr(attrs, name):
    found = re.search(rf'(?<![\w-]){name}="([\d.]+)"', attrs)
    if not found:
        raise SystemExit(f'cell is missing {name}: {attrs}')
    return float(found.group(1))


def read_symbol(symbol_id):
    html = PAGE.read_text(encoding='utf-8')
    start = html.find(f'<symbol id="{symbol_id}"')
    if start < 0:
        raise SystemExit(f'symbol not found on the concepts page: {symbol_id}')
    return html[html.index('>', start) + 1:html.index('</symbol>', start)]


def path_extent(d):
    """Extent (x0, y0, x1, y1) of the points of a path made only of absolute M, H and V commands."""
    tokens = re.findall(r'[MHV]|-?[\d.]+', d)
    if ''.join(tokens) != re.sub(r'\s+', '', d):
        raise SystemExit(f'the tree path has commands this script does not handle: {d}')
    xs, ys, x, y, i = [], [], None, None, 0
    while i < len(tokens):
        cmd = tokens[i]
        if cmd == 'M':
            x, y = float(tokens[i + 1]), float(tokens[i + 2])
            i += 3
        elif cmd == 'H':
            x = float(tokens[i + 1])
            i += 2
        elif cmd == 'V':
            y = float(tokens[i + 1])
            i += 2
        else:
            raise SystemExit(f'the tree path has an unexpected token {cmd!r}: {d}')
        if x is None or y is None:
            raise SystemExit(f'the tree path must start with M: {d}')
        xs.append(x)
        ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def union(a, b):
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


def grow(box, by):
    return box[0] - by, box[1] - by, box[2] + by, box[3] + by


def rect_el(el_id, box, radius, paint):
    x0, y0, x1, y1 = box
    return (f'<rect id="{el_id}" x="{x0:g}" y="{y0:g}" width="{x1 - x0:g}" height="{y1 - y0:g}" '
            f'rx="{radius}" {paint}/>')


def build_mark(symbol_id, style='none', opacity=None, id_prefix='', color=None):
    """Recolor a heatmap concept for the site and put the chosen style behind it.

    Returns (lines, extent, note): the SVG element lines, the extent (x0, y0, x1, y1) of everything drawn
    in the symbol's units, and a one-line description for the file comments. id_prefix keeps element ids
    unique when several marks share one page. color (#RRGGBB) changes the backdrop color of the backdrop
    and flush styles from the header color INK.
    """
    if style not in STYLES:
        raise SystemExit(f'unknown style {style!r}; choose from: {", ".join(STYLES)}')
    if (style in OPACITY_STYLES) != (opacity is not None):
        raise SystemExit(f'the {" and ".join(OPACITY_STYLES)} styles need an opacity, and no other style takes one')
    if opacity is not None and not 0 < opacity <= 1:
        raise SystemExit('the backdrop opacity must be greater than 0 and at most 1')
    if color is not None:
        if style not in OPACITY_STYLES:
            raise SystemExit(f'a backdrop color goes with the {" and ".join(OPACITY_STYLES)} styles only')
        if not re.fullmatch(r'#[0-9A-F]{6}', color):
            raise SystemExit(f'the backdrop color must be #RRGGBB in capitals, e.g. #333333; got {color!r}')
    back_color = color or INK
    body = read_symbol(symbol_id)
    light = style in ('light-tile', 'light-badge')
    lo, hi = (WHITE, CRIMSON_LIGHT) if light else (FLOOR, CRIMSON)
    ink_cells = INK if light else WHITE
    tree_color = INK if style == 'light-badge' else WHITE

    trees = TREE_RE.findall(body)
    if len(trees) != 1:
        raise SystemExit(f'{symbol_id}: expected one tree path, found {len(trees)}')
    half = float(trees[0][0]) / 2   # square caps and the stroke reach half the width past the path's points
    px0, py0, px1, py1 = path_extent(trees[0][1])
    tree_box = (px0 - half, py0 - half, px1 + half, py1 + half)

    boxes = [tuple(attr(m.group(2), a) for a in ('x', 'y', 'width', 'height')) for m in CELL_RE.finditer(body)]
    if not boxes:
        raise SystemExit(f'{symbol_id} has no heatmap cells; this script only handles heatmap concepts')
    # light-tile: move the heatmap right so the tile's left edge falls where the tree tips end
    dx = px1 + TILE_PAD - min(b[0] for b in boxes) if style == 'light-tile' else 0
    cells_box = (min(b[0] for b in boxes) + dx, min(b[1] for b in boxes),
                 max(b[0] + b[2] for b in boxes) + dx, max(b[1] + b[3] for b in boxes))
    if style == 'flush':   # the backdrop's corners follow the corner cells' rounded corners
        radii = {attr(m.group(2), 'rx') for m in CELL_RE.finditer(body)}
        if len(radii) != 1:
            raise SystemExit(f'the flush style needs cells with one corner radius; found {sorted(radii)}')
        cell_radius = radii.pop()

    def convert_tree(m):
        return (f'<path fill="none" stroke="{tree_color}" stroke-width="{m.group(1)}" '
                f'stroke-linecap="square" d="{m.group(2)}"/>')

    def convert_cell(m):
        cls, attrs, v = m.group(1), m.group(2), float(m.group(3))
        if dx:
            attrs, n = re.subn(r'(?<![\w-])x="([\d.]+)"', lambda a: f'x="{float(a.group(1)) + dx:g}"', attrs)
            if n != 1:
                raise SystemExit(f'cell has {n} x attributes: {attrs}')
        if cls == 'cr-solid':
            return f'<rect {attrs} fill="{lerp(lo, hi, v)}"/>'
        return f'<rect {attrs} fill="{ink_cells}" fill-opacity="{v:.2f}"/>'

    body = TREE_RE.sub(convert_tree, body)
    body = CELL_RE.sub(convert_cell, body)
    if 'class=' in body or 'var(' in body:
        raise SystemExit(f'{symbol_id} has elements this script does not know how to recolor')
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]

    extent = union(tree_box, cells_box)
    back_id = f'{id_prefix}backdrop'
    if style == 'backdrop':
        box = grow(cells_box, BACKDROP_PAD)
        back = [rect_el(back_id, box, BACKDROP_RADIUS, f'fill="{back_color}" fill-opacity="{opacity:g}"')]
        extent = union(extent, box)
    elif style == 'flush':
        back = [rect_el(back_id, cells_box, f'{cell_radius:g}', f'fill="{back_color}" fill-opacity="{opacity:g}"')]
    elif style == 'soft':
        box = grow(cells_box, SOFT_PAD)
        blur_id = f'{id_prefix}soft'
        back = [f'<defs><filter id="{blur_id}" x="-25%" y="-25%" width="150%" height="150%">'
                f'<feGaussianBlur stdDeviation="{SOFT_BLUR}"/></filter></defs>',
                rect_el(back_id, box, SOFT_RADIUS,
                        f'fill="{INK}" fill-opacity="{SOFT_OPACITY:g}" filter="url(#{blur_id})"')]
        extent = union(extent, grow(box, 3 * SOFT_BLUR))   # the blur fades out over about 3 standard deviations
    elif style in ('dark-tile', 'light-tile', 'light-badge'):
        box = grow(union(tree_box, cells_box) if style == 'light-badge' else cells_box, TILE_PAD)
        back = [rect_el(back_id, box, TILE_RADIUS, f'fill="{INK if style == "dark-tile" else WHITE}"')]
        extent = union(extent, box)
    else:
        back = []

    if light:
        colors = (f'light-background colors (crimson {CRIMSON_LIGHT} blended into white'
                  + (f', tree {INK}' if style == 'light-badge' else ', tree white') + ')')
    else:
        colors = f'dark-background colors (crimson {CRIMSON}, low cells gray {FLOOR})'
    note = (f'concept "{symbol_id}" from etc/logo-concepts/logo-concepts.html, {colors}'
            + ('' if style == 'none' else ', ' + STYLES[style].format(opacity=opacity))
            + (f', in {color} instead of the header color' if color else '')
            + '. Otherwise transparent.')
    return back + lines, extent, note


def crop_box(extent, given=None):
    """The image's box (x, y, width, height): the given crop, checked to hold everything, or the extent rounded out."""
    x0, y0, x1, y1 = extent
    if given is None:
        return (math.floor(x0), math.floor(y0), math.ceil(x1) - math.floor(x0), math.ceil(y1) - math.floor(y0))
    gx, gy, gw, gh = given
    if x0 < gx or y0 < gy or x1 > gx + gw or y1 > gy + gh:
        raise SystemExit(f'the artwork ({x0:g} {y0:g} to {x1:g} {y1:g}) does not fit inside the crop; widen it')
    return tuple(given)


def header_svg(lines, crop, note):
    """Header logo: scale the artwork to MARK_HEIGHT, center it vertically, start it at MARK_LEFT."""
    x0, y0, w, h = crop
    s = MARK_HEIGHT / h
    tx, ty = MARK_LEFT - x0 * s, 50 - (y0 + h / 2) * s
    header_w = round(MARK_LEFT + w * s + 3)
    png = base64.b64encode(SHIELD_PNG.read_bytes()).decode()
    text = '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {header_w} 100" width="{header_w}" height="100">',
        '  <title>Harvard FAS Informatics</title>',
        f'  <!-- Header logo: Harvard shield | rule | {note} -->',
        f'  <image x="0" y="0" width="84" height="100" href="data:image/png;base64,{png}"/>',
        '  <rect x="100" y="8" width="4" height="84" fill="#FFFFFF" fill-opacity="0.55"/>',
        f'  <g transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})">',
        *['    ' + ln for ln in lines],
        '  </g>',
        '</svg>', ''])
    return text, header_w, s


def icon_svg(lines, crop, note):
    x0, y0, w, h = crop
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:g} {y0:g} {w:g} {h:g}" width="{w:g}" height="{h:g}">',
        '  <title>FAS Informatics</title>',
        f'  <!-- Mark alone, cropped tight to the artwork: {note} -->',
        *['  ' + ln for ln in lines],
        '</svg>', ''])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('symbol_id')
    ap.add_argument('name')
    ap.add_argument('--crop', nargs=4, type=float, metavar=('X', 'Y', 'W', 'H'))
    which = ap.add_mutually_exclusive_group()
    which.add_argument('--style', choices=list(STYLES))
    which.add_argument('--backdrop', type=float, metavar='OPACITY')
    ap.add_argument('--opacity', type=float)
    ap.add_argument('--color', metavar='#RRGGBB')
    ap.add_argument('--verify-existing', action='store_true')
    args = ap.parse_args()

    if args.backdrop is not None:
        if args.opacity is not None:
            raise SystemExit('give the opacity once: --backdrop O, or --style backdrop --opacity O')
        style, opacity = 'backdrop', args.backdrop
    else:
        style, opacity = args.style or 'none', args.opacity
    lines, extent, note = build_mark(args.symbol_id, style, opacity, color=args.color)
    crop = crop_box(extent, args.crop)
    header, header_w, s = header_svg(lines, crop, note)
    icon = icon_svg(lines, crop, note)
    outputs = [(OUT_DIR / f'harvard-shield-{args.name}-header.svg', header), (OUT_DIR / f'{args.name}-dark.svg', icon)]

    if args.verify_existing:
        for path, text in outputs:
            if path.read_text(encoding='utf-8') != text:
                raise SystemExit(f'{path.relative_to(ROOT).as_posix()} differs from a fresh build')
            print(f'{path.relative_to(ROOT).as_posix()} matches a fresh build')
        return

    for path, text in outputs:
        if path.exists():
            raise SystemExit(f'refusing to overwrite existing file: {path.relative_to(ROOT).as_posix()}')
    for path, text in outputs:
        path.write_text(text, encoding='utf-8', newline='\n')
        ET.parse(path)
        print(f'Wrote {path.relative_to(ROOT).as_posix()} ({len(text)} bytes, well-formed)')
    print(f'style {style}; crop {" ".join(f"{v:g}" for v in crop)}; '
          f'header logo is {header_w} x 100, mark scaled by {s:.3f}')


if __name__ == '__main__':
    main()
