"""Small SVG helpers for the README pictures: one palette, one type stack, one set of radii."""
import math, pathlib
OUT = pathlib.Path(__file__).parent
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"
EASE = "cubic-bezier(.22,1,.36,1)"
T = {
    'light': dict(mode='light', card='#F5F5F7', panel='#FFFFFF', line='#D2D2D7', arrow='#86868B', ink='#1D1D1F', sub='#56565C', shadow='#1D1D1F', sh=.12),
    'dark': dict(mode='dark', card='#161618', panel='#242427', line='#3F3F44', arrow='#8E8E93', ink='#F5F5F7', sub='#A8A8AE', shadow='#000000', sh=.5),
}
def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def text(x, y, s, size, fill, w=400, a='start', ls=None, mono=False):
    if ls is None: ls = round(-.022 * size, 2) if size >= 28 else 0
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" font-weight="{w}"' + (f' text-anchor="{a}"' if a != 'start' else '')
            + (f' letter-spacing="{ls}"' if ls else '') + (f' font-family="{MONO}"' if mono else '') + f'>{esc(s)}</text>')
def lines(x, y, rows, size, fill, lead=1.35, **k): return ''.join(text(x, y + i * size * lead, r, size, fill, **k) for i, r in enumerate(rows))
def rect(x, y, w, h, r, fill, stroke=None, sw=1, extra=''):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else '') + f' {extra}/>'
def panel(x, y, w, h, c, r=18): return rect(x, y, w, h, r, c['panel'], c['line'], 1, 'filter="url(#lift)"')
def arrow(pts, c, col=None, sw=2, head=True, extra=''):
    """Elbow line through pts with rounded corners and a drawn head (no markers, so every renderer agrees)."""
    col = col or c['arrow']; d = f'M{pts[0][0]:g} {pts[0][1]:g}'; R = 10
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1:i + 2]
        l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1); r = min(R, l1 / 2, l2 / 2)
        d += f'L{x1 - (x1 - x0) / l1 * r:g} {y1 - (y1 - y0) / l1 * r:g}Q{x1:g} {y1:g} {x1 + (x2 - x1) / l2 * r:g} {y1 + (y2 - y1) / l2 * r:g}'
    (x0, y0), (x1, y1) = pts[-2:]; d += f'L{x1:g} {y1:g}'
    s = f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
    if head:
        a = math.atan2(y1 - y0, x1 - x0); p = [(x1 - 8 * math.cos(a + t), y1 - 8 * math.sin(a + t)) for t in (.55, -.55)]
        s += f'<path d="M{p[0][0]:.1f} {p[0][1]:.1f}L{x1:g} {y1:g}L{p[1][0]:.1f} {p[1][1]:.1f}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    return s
def svg(name, w, h, c, body, title, desc, defs='', style='', card=True):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d" font-family="{FONT}">\n'
         f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>\n'
         f'<defs><filter id="lift" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="{c["shadow"]}" flood-opacity="{c["sh"] * .7:g}"/></filter>{defs}</defs>\n'
         + (f'<style>{style}</style>\n' if style else '') + (rect(0, 0, w, h, 28 if w > 500 else 22, c['card']) if card else '') + body + '\n</svg>\n')
    (OUT / f'{name}-{c["mode"]}.svg').write_text(s)
def lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def contrast(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def mix(a, b, t): return '#' + ''.join(f'{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02X}' for i in (1, 3, 5))
