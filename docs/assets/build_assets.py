"""Draws every picture in the README. Run: python3 docs/assets/build_assets.py"""
import json, math, re
from kit import *

ACC = {'light': '#157A35', 'dark': '#30D158'}   # text-safe green on each card
STOP = {'light': '#B3261E', 'dark': '#FF8A80'}
OLD, MID, NEW = '#0E5A27', '#27AE4D', '#9BF0B2'

# ---- isometric slabs -------------------------------------------------------------
class Iso:
    def __init__(s, ox, oy, k): s.ox, s.oy, s.k = ox, oy, k
    def p(s, x, y, z): return s.ox + (x - y) * .866 * s.k, s.oy + (x + y) * .5 * s.k - z * s.k
    def ring(s, x, y, z, w, d, r):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + d - r, 0), (x + r, y + d - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)):
            for i in range(9): a = math.radians(a0 + i * 11.25); pts.append(s.p(cx + r * math.cos(a), cy + r * math.sin(a), z))
        return pts
    def slab(s, x, y, z, w, d, h, r, top, left, right, rim=None, op=1):
        t, b = s.ring(x, y, z + h, w, d, r), s.ring(x, y, z, w, d, r); H = hull(t + b)
        x0, x1 = min(p[0] for p in H), max(p[0] for p in H); f = (s.p(x + w, y + d, z)[0] - x0) / (x1 - x0)
        gid = 's' + format(abs(hash((round(x0), round(x1), left, right, round(f, 2)))) % 10 ** 8, 'd')
        GRADS[gid] = f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" x2="{x1:.1f}" y1="0" y2="0"><stop offset="0" stop-color="{left}"/><stop offset="{f - .06:.2f}" stop-color="{left}"/><stop offset="{f + .06:.2f}" stop-color="{right}"/><stop offset="1" stop-color="{right}"/></linearGradient>'
        return poly(H, f'url(#{gid})') + poly(t, top, rim)
GRADS = {}
def hull(P):
    P = sorted(set((round(a, 1), round(b, 1)) for a, b in P)); out = []
    for seq in (P, P[::-1]):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return out
def poly(P, fill, stroke=None): return '<path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in P) + f'Z" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="1"' if stroke else '') + '/>'

# How Time Machine thins backups: weekly slabs at the bottom, then daily, then hourly sheets on top.
def stack(I, x, y, z, side, counts, c, delay, name):
    layers = [('w', 11, 3)] * counts[0] + [('d', 5, 3)] * counts[1] + [('h', 1.8, 3.4)] * counts[2]; s = ''; marks = {}
    for i, (kind, h, gap) in enumerate(layers):
        t = i / (len(layers) - 1); col = mix(OLD, MID, t * 1.6) if t < .625 else mix(MID, NEW, (t - .625) / .375)
        top = mix(col, '#FFFFFF', .16 if c['mode'] == 'light' else .1)
        marks.setdefault(kind, [z, z])
        s += f'<g class="l" style="animation-delay:{delay + i * .055:.2f}s">' + I.slab(x, y, z, side, side, h, 13, top, mix(col, '#000000', .2), mix(col, '#000000', .38), mix(top, '#FFFFFF', .35)) + '</g>'
        z += h; marks[kind][1] = z; z += gap
    X, Y = I.p(x + side / 2, y + side / 2, z - gap); k = I.k                      # the share's user name, lying on the top sheet
    s = s[:-4] + f'<text transform="matrix({.866 * k:.3f} {.5 * k:.3f} {-.866 * k:.3f} {.5 * k:.3f} {X:.1f} {Y:.1f})" y="6" text-anchor="middle" font-size="18" font-weight="600" fill="#0A3D1B">{name}</text></g>'
    return s, marks
def drive(I, c, w=326, d=126, h=34):
    dk = c['mode'] == 'dark'; top, l, r, rim = ('#4A4A50', '#2E2E32', '#232326', '#6A6A70') if dk else ('#FBFBFD', '#D8D8DE', '#BDBDC5', '#FFFFFF')
    s = I.slab(0, 0, 0, w, d, h, 22, top, l, r, rim)
    a = I.p(w - 34, d, 15); b = I.p(w - 22, d, 15)            # activity light on the front face
    return s + f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{ACC["dark"]}" stroke-width="4" stroke-linecap="round"/>'
def pi(I, c, x, y):
    dk = c['mode'] == 'dark'; s = I.slab(x, y, 0, 84, 58, 5, 7, '#2C6E46' if not dk else '#1F5636', '#1F5133', '#183F28', '#4C9A6C')
    s += I.slab(x + 26, y + 18, 5, 22, 22, 4, 2, '#C9CCD1', '#9A9DA3', '#7E8187') + I.slab(x + 8, y + 36, 5, 13, 13, 3, 1, '#2A2A2D', '#19191B', '#101011')
    for j, dd in ((4, 14), (22, 14), (40, 15)): s += I.slab(x + 70, y + j, 5, 17, dd, 9, 1, '#D8DADF', '#A7AAB0', '#868990')
    return s
def cable(I, c, a, b):
    (x0, y0), (x1, y1) = I.p(*a), I.p(*b); col = '#77777D' if c['mode'] == 'dark' else '#8A8A90'
    return f'<path d="M{x0:.1f} {y0:.1f}C{x0 + 34:.1f} {y0 + 22:.1f} {x1 - 40:.1f} {y1 + 26:.1f} {x1:.1f} {y1:.1f}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
FALL = f'.l{{animation:f .9s {EASE} backwards}}@keyframes f{{from{{opacity:0;transform:translateY(-64px)}}}}@media (prefers-reduced-motion:reduce){{.l{{animation:none}}}}'
NAMES, COUNTS = ('personal', 'work', 'studio'), ((7, 6, 8), (4, 6, 8), (2, 5, 8))
def scene(I, c, px=-20):
    e = I.p(163, 63, 0); s = f'<ellipse cx="{e[0]:.1f}" cy="{e[1] + 34 * I.k:.1f}" rx="{225 * I.k:.1f}" ry="{92 * I.k:.1f}" fill="url(#floor)"/>'
    s += pi(I, c, px, 176) + cable(I, c, (px + 87, 200, 8), (px + 130, 126, 10)) + drive(I, c); M = []
    for i, n in enumerate(COUNTS):
        g, m = stack(I, 18 + i * 102, 20, 34, 86, n, c, .25 + i * .28, NAMES[i]); s += g; M.append(m)
    return s, M
def floor(c): return f'<radialGradient id="floor"><stop offset="0" stop-color="{c["shadow"]}" stop-opacity="{.2 if c["mode"] == "light" else .6}"/><stop offset="1" stop-color="{c["shadow"]}" stop-opacity="0"/></radialGradient>'
TITLE = 'Time Machine on a Raspberry Pi'
DESC = 'Three stacks of backups stand on one small USB drive, one stack per Mac. Weekly backups are thick slabs at the bottom, daily ones sit above them, and hourly ones are thin sheets on top. A Raspberry Pi is cabled to the drive.'
def bands(I, c, m, i):
    """Bracket the hourly, daily and weekly parts of stack i."""
    x = I.p(18 + i * 102 + 86, 20, 0)[0] + 24; s = ''
    for k, lab in (('h', 'Hourly, past day'), ('d', 'Daily, past month'), ('w', 'Weekly, until full')):
        z0, z1 = m[k]; y0, y1 = (I.p(18 + i * 102 + 86, 20, z)[1] for z in (z0, z1))
        s += f'<path d="M{x:.1f} {y1 + 2:.1f}V{y0 - 2:.1f}" stroke="{ACC[c["mode"]]}" stroke-width="2.5" stroke-linecap="round"/>' + text(x + 12, (y0 + y1) / 2 + 5.5, lab, 16, c['ink'], 500)
    return s
def hero(c):
    GRADS.clear(); I = Iso(506, 236, 1.0); art, M = scene(I, c)
    b = art + bands(I, c, M[2], 2) + lines(48, 122, ['Time Machine', 'on a Raspberry Pi'], 46, c['ink'], 1.1, w=700)
    b += lines(48, 218, ['Every Mac gets its own', 'private share on one', 'spare USB drive.'], 21, c['sub'], 1.4)
    svg('hero', 960, 480, c, b, TITLE, DESC, floor(c) + ''.join(GRADS.values()), FALL)
    GRADS.clear(); I = Iso(138, 342, .8); art, M = scene(I, c, 58)
    b = art + lines(24, 62, ['Time Machine', 'on a Raspberry Pi'], 36, c['ink'], 1.1, w=700) + lines(24, 138, ['Every Mac gets its own private', 'share on one spare USB drive.'], 18, c['sub'], 1.4)
    svg('hero-phone', 390, 560, c, b, TITLE, DESC, floor(c) + ''.join(GRADS.values()), FALL)

# ---- architecture ----------------------------------------------------------------
def module(x, y, w, h, c, name, rows, on=False):
    a = ACC[c['mode']]; s = rect(x, y, w, h, 14, c['card'], a if on else c['line'], 2 if on else 1)
    s += text(x + 18, y + 29, name, 17, c['ink'], 600)
    return s + ''.join(text(x + 18, y + 53 + i * 20, r, 15, c['sub'], mono=r.startswith(('/', '_', 'vfs', 'Req')) and w > 250) for i, r in enumerate(rows))
def label(x, y, s, c, col=None, a='middle', w=500):
    n = len(s) * 7.6 + 12; x0 = {'middle': x - n / 2, 'start': x, 'end': x - n}[a]
    return rect(x0, y - 15, n, 21, 6, c['card']) + text(x, y, s, 15, col or c['ink'], w, a)
def laptop(x, y, c, s=1):
    return f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke="{c["ink"]}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><rect x="6" y="0" width="40" height="27" rx="4"/><path d="M0 33H52"/></g>'
ARCH = ('How the parts connect', 'config.env feeds four setup scripts, which write the configuration of four services on the Raspberry Pi. avahi-daemon announces the shares to the Macs with multicast DNS on UDP port 5353. The Macs sign in to smbd over SMB on TCP port 445 and send backups. smbd writes to one private folder per Mac on an ext4 USB drive. systemd holds smbd back until the drive is mounted, and smartd reads the drive health.')
def architecture(c):
    a, m = ACC[c['mode']], c['mode']
    b = panel(28, 176, 186, 268, c) + text(48, 208, 'Your Macs', 19, c['ink'], 700)
    for i, n in enumerate(('personal', 'work')): b += laptop(48, 236 + i * 58, c) + text(114, 259 + i * 58, n, 16, c['ink'], 500)
    b += lines(48, 374, ['Time Machine,', 'macOS 11 or later'], 15, c['sub'])
    b += panel(352, 100, 356, 448, c) + text(372, 134, 'Raspberry Pi', 19, c['ink'], 700) + text(688, 134, 'Debian 13', 15, c['sub'], a='end')
    b += module(372, 152, 316, 92, c, 'avahi-daemon', ['_smb._tcp   _adisk._tcp', '_device-info._tcp'])
    b += module(372, 262, 316, 94, c, 'smbd (Samba)', ['One login, one share per Mac', 'vfs: catia fruit streams_xattr'], True)
    b += module(372, 412, 150, 116, c, 'systemd', ['Holds smbd until', 'the drive is', 'mounted']) + module(538, 412, 150, 116, c, 'smartd', ['Self-tests, daily', 'and on Sundays'])
    b += arrow([(447, 412), (447, 359)], c) + arrow([(613, 528), (613, 566), (846, 566), (846, 462)], c) + label(729, 571, 'SMART over USB', c)
    b += panel(796, 226, 136, 234, c) + text(812, 258, 'USB drive', 18, c['ink'], 700) + text(812, 281, 'ext4', 15, c['sub'])
    for i, n in enumerate(('personal', 'work')): b += rect(812, 300 + i * 68, 104, 56, 10, mix(c['panel'], ACC['dark'], .16), a) + text(824, 324 + i * 68, n, 15, c['ink'], 600) + text(824, 344 + i * 68, 'mode 700', 15, c['sub'])
    b += arrow([(372, 198), (283, 198), (283, 250), (217, 250)], c, extra='stroke-dasharray="1 7"') + text(283, 152, 'mDNS, UDP 5353', 15, c['ink'], 500, 'middle') + text(283, 174, 'share names', 15, c['sub'], a='middle')
    b += arrow([(214, 318), (369, 318)], c, a, 3) + label(286, 304, 'SMB, TCP 445', c, a, w=600) + text(286, 344, 'backups', 15, c['sub'], a='middle')
    b += arrow([(688, 318), (793, 318)], c, a, 3) + label(752, 304, 'USB 3.0', c, a, w=600) + text(752, 344, 'files', 15, c['sub'], a='middle')
    b += rect(352, 24, 356, 52, 14, c['panel'], c['line']) + text(372, 56, 'config.env', 16, c['ink'], 600) + text(688, 56, 'scripts 01 to 04 write it all', 15, c['sub'], a='end') + arrow([(530, 76), (530, 98)], c)
    svg('architecture', 960, 600, c, b, *ARCH)
    b = rect(20, 20, 350, 48, 12, c['panel'], c['line']) + text(36, 50, 'config.env', 15, c['ink'], 600) + text(354, 50, 'feeds scripts 01 to 04', 14, c['sub'], a='end') 
    b += panel(20, 92, 350, 78, c) + text(36, 122, 'Your Macs', 18, c['ink'], 700) + text(36, 148, 'personal, work', 15, c['sub']) + laptop(300, 114, c)
    b += arrow([(90, 268), (90, 173)], c, extra='stroke-dasharray="1 7"') + lines(104, 206, ['mDNS', 'UDP 5353'], 14, c['ink'], w=500) + arrow([(290, 170), (290, 372)], c, a, 3) + rect(196, 188, 84, 44, 6, c['card']) + lines(276, 206, ['SMB', 'TCP 445'], 14, a, w=600, a='end')
    b += panel(20, 236, 350, 414, c) + text(36, 260, 'Raspberry Pi', 16, c['ink'], 700)
    b = b.replace(arrow([(90, 268), (90, 173)], c, extra='stroke-dasharray="1 7"'), arrow([(90, 236), (90, 173)], c, extra='stroke-dasharray="1 7"')).replace(arrow([(290, 170), (290, 372)], c, a, 3), arrow([(290, 170), (290, 234)], c, a, 3))
    b += module(36, 274, 318, 92, c, 'avahi-daemon', ['_smb._tcp  _adisk._tcp', '_device-info._tcp']) + module(36, 382, 318, 92, c, 'smbd (Samba)', ['One login, one share per Mac', 'vfs: catia, fruit, streams_xattr'], True)
    b += module(36, 506, 151, 126, c, 'systemd', ['Holds smbd', 'until the drive', 'is mounted']) + module(203, 506, 151, 126, c, 'smartd', ['Self-tests,', 'daily and on', 'Sundays']) + arrow([(111, 506), (111, 477)], c)
    b += arrow([(278, 650), (278, 706)], c, a, 3) + text(262, 684, 'files, USB 3.0', 14, a, 600, 'end')
    b += panel(20, 708, 350, 120, c) + text(36, 738, 'USB drive, ext4', 17, c['ink'], 700)
    for i, n in enumerate(('personal', 'work')): b += rect(36 + i * 167, 754, 151, 56, 10, mix(c['panel'], ACC['dark'], .16), a) + text(50 + i * 167, 778, n, 15, c['ink'], 600) + text(50 + i * 167, 798, 'mode 700', 14, c['sub'])
    svg('architecture-phone', 390, 848, c, b, *ARCH)

# ---- setup flow ------------------------------------------------------------------
# kind, script, headline, detail, what stops it. Every stop is a die() or a set -e exit in the script named.
FLOW = [
    ('do', '01', 'Install Samba, Avahi and the disk tools', 'apt, from requirements-apt.txt', None),
    ('ask', '02', 'Is config.env there, with valid names?', 'DISK and USERS must be set', 'Says which value is wrong'),
    ('ask', '02', 'Is DISK a real block device?', 'test -b "$DISK"', '“is not a block device.”'),
    ('ask', '02', 'Is it a different disk from the boot disk?', 'findmnt and lsblk name the root and boot disks', '“Refusing.”'),
    ('ask', '02', 'Did you type the same device path back?', 'It prints the size and model first', '“Nothing was changed.”'),
    ('erase', '02', 'Erase, one ext4 partition, mount by UUID', 'wipefs, parted, mkfs.ext4, /etc/fstab', None),
    ('ask', '03', 'Is the drive mounted?', 'mountpoint -q /srv/timemachine', '“Run step 2 first.”'),
    ('do', '03', 'Create a user and a private folder per Mac', 'no shell, no home, mode 700', None),
    ('ask', '03', 'Does the new Samba config pass testparm?', 'Checked as a temporary file', 'Old smb.conf stays in place'),
    ('do', '03', 'Install it, announce the shares, set passwords', 'smbd and avahi-daemon restart', None),
    ('do', '04', 'Tie Samba to the drive, watch its health', 'systemd drop-in, smartd.conf', None),
    ('do', 'verify', 'Check everything, change nothing', 'Exit code: the number of failed checks', None),
]
FT = ('What setup-all.sh does, and where it stops', 'Twelve steps from installing packages to the final check. Four checks stand before the drive is erased: the settings are valid, the target is a block device, it is not the boot disk, and you typed its path back. Two more stand before Samba is changed: the drive is mounted, and the new configuration is valid. A failed check stops the setup.')
def flow(c, ph=False):
    a, red = ACC[c['mode']], STOP[c['mode']]; W = 390 if ph else 960; x, w = (20, 350) if ph else (40, 560); y = 26; b = ''; gate = []
    for i, (k, sc, h, d, stop) in enumerate(FLOW):
        hh = (108 if stop else 84) if ph else 72; er = k == 'erase'
        if ph: hd = {38: 0}.get(0) or wrap(h, 31); hh = 40 + len(hd) * 22 + (24 if stop else 0) + 14
        if i: b += arrow([(x + 44, y - 22), (x + 44, y - 3)], c)
        fill = mix(c['panel'], STOP['dark'] if c['mode'] == 'dark' else STOP['light'], .14 if c['mode'] == 'dark' else .07) if er else c['panel']
        b += rect(x, y, w, hh, 16, fill, red if er else c['line'], 2 if er else 1, 'filter="url(#lift)"' if not er else '')
        cy = y + (36 if not ph else 34); b += (f'<path d="M{x + 44} {cy - 17}l17 17l-17 17l-17 -17z" fill="none" stroke="{a}" stroke-width="2.5" stroke-linejoin="round"/>' if k == 'ask' else rect(x + 29, cy - 15, 30, 30, 9, red if er else a))
        if k == 'ask': b += f'<path d="M{x + 38} {cy}l4.500 4.500l8 -8.500" fill="none" stroke="{a}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        else: b += text(x + 44, cy + 5.5, {'01': '1', '02': '2', '03': '3', '04': '4', 'verify': '✓'}[sc], 16, '#FFFFFF' if c['mode'] == 'light' else '#0B0B0C', 700, 'middle')
        if ph:
            b += lines(x + 78, y + 28, hd, 16, c['ink'], 22 / 16, w=600) + text(x + 78, y + 28 + len(hd) * 22 - 1, d if len(d) < 36 else {'findmnt and lsblk name the root and boot disks': 'findmnt and lsblk find it', 'wipefs, parted, mkfs.ext4, /etc/fstab': 'wipefs, parted, mkfs.ext4, fstab', 'Exit code: the number of failed checks': 'Exit code: failed checks'}.get(d, d), 14, c['sub'])
            if stop: b += text(x + 78, y + 28 + len(hd) * 22 + 23, 'No: ' + stop, 14, red, 600)
        else:
            b += text(x + 84, y + 31, h, 18, c['ink'], 600) + text(x + 84, y + 54, d, 15, c['sub'])
            if stop: b += arrow([(x + w, y + 36), (x + w + 50, y + 36)], c, red) + text(x + w + 24, y + 27, 'no', 15, red, 600, 'middle') + rect(x + w + 54, y + 8, 266, 56, 14, c['card'], red, 1.5) + text(x + w + 72, y + 31, 'Stop', 15, red, 700) + text(x + w + 72, y + 52, stop, 15, c['ink'])
        if i in (1, 4): gate.append((y, y + hh))
        y += hh + 25
    if not ph:   # a rail for the part where nothing on the drive has been touched
        b += f'<path d="M{x - 16} {gate[0][0] + 6}V{gate[1][1] - 6}" stroke="{a}" stroke-width="4" stroke-linecap="round"/>' + f'<text transform="translate({x - 24} {(gate[0][0] + gate[1][1]) / 2}) rotate(-90)" font-size="0">.</text>'
        ey = gate[1][1] + 25; b += lines(x + w + 54, ey + 30, ['The only step that erases.', 'All four checks come first.'], 16, red, 1.45, w=600)
    svg('setup-flow' + ('-phone' if ph else ''), W, y + 1, c, b, *FT)
def wrap(s, n):
    out = ['']
    for w in s.split(): out[-1:] = [(out[-1] + ' ' + w).strip()] if len(out[-1]) + len(w) < n else [out[-1], w]
    return out

# ---- terminal frames, from the saved output in sample/ ------------------------------
ANSI = {'34': ('#0A5FBF', '#6CB6FF'), '33': ('#8A5A00', '#F2C14E'), '31': ('#B3261E', '#FF8A80'), '32': ('#157A35', '#30D158')}
def term(name, c, title, blocks, desc):
    dk = c['mode'] == 'dark'
    for ph in (False, True):
        W, fs, lh, n, x0 = (390, 12.5, 18, 45, 20) if ph else (960, 15, 23, 96, 28); y = 74 if not ph else 66; b = ''
        for kind, ln in blocks:
            m = re.match(r'(?:\x1b\[1;(\d\d)m(.*?)\x1b\[0m)?(.*)$', ln); col, tag, rest = m[1], m[2] or '', m[3]
            if kind == 'cmd': tag, rest, col = '#', ' ' + ln, '32'
            if kind == 'note': b += text(x0, y, rest, fs, c['sub'], 500); y += lh; continue
            if ph and kind == 'out' and '    ' in rest: rest = re.sub(' {3,}', '  ', rest)   # directory listing: narrower gaps
            full = tag + rest; rows = hang(full, n)
            for i, r in enumerate(rows):
                if i == 0 and tag: b += f'<text x="{x0}" y="{y:g}" font-size="{fs}" font-family="{MONO}" xml:space="preserve" fill="{c["ink"]}"' + (' font-weight="600"' if kind == 'cmd' else '') + f'><tspan fill="{ANSI[col][dk]}" font-weight="700">{esc(tag)}</tspan>{esc(r[len(tag):])}</text>'
                else: b += f'<text x="{x0}" y="{y:g}" font-size="{fs}" font-family="{MONO}" xml:space="preserve" fill="{c["ink"]}">{esc(r)}</text>'
                y += lh
        H = y + 10; bar = 44 if not ph else 38
        frame = rect(.5, .5, W - 1, H - 1, 18, c['panel'], c['line']) + f'<path d="M.5 {bar}H{W - .5}" stroke="{c["line"]}"/>' + ''.join(f'<circle cx="{24 + i * 18}" cy="{bar / 2}" r="5.500" fill="{c["line"]}"/>' for i in range(3)) + text(W / 2 + 20, bar / 2 + 5, title, 14 if not ph else 12.5, c['sub'], 500, 'middle')
        svg(name + ('-phone' if ph else ''), W, H, c, frame + b, title, desc, card=False)
def hang(s, n):
    if len(s) <= n: return [s]
    out, cur = [], ''
    for w in re.findall(r'\s*\S+', s):
        while len(w) > n - 4: k = n - len(cur); out.append(cur + w[:k]); w = w[k:]; cur = '    '
        if len(cur) + len(w) > n: out.append(cur); cur = '    ' + w.strip()
        else: cur += w
    return out + [cur]
def log(f): return [l for l in (OUT / 'sample' / f).read_text().rstrip().split('\n') if not l.startswith('exit ')]
def terminals(c):
    ac = [('cmd', l[2:]) if l.startswith('$ ') else ('out', l.replace('\t', '  ')) for l in log('access.log') if l.strip() and 'blocks' not in l]
    term('run-shares', c, 'Step 3 in a clean Debian 13 container', [('cmd', './scripts/03-configure-shares.sh')] + [('out', l) for l in log('03.log')] + ac, 'Real output. The share script creates TimeMachine-Personal and TimeMachine-Work. Then the user personal lists their own share, and is refused on the other one with NT_STATUS_ACCESS_DENIED.')
    g = []
    for l in log('guards.log'):
        m = re.match(r'--- DISK=(\S+), typed: (.*)$', l)
        if m: g += ([('out', '')] if g else []) + [('note', f'DISK={m[1]}' + (', answer typed: ' + m[2] if m[2] == 'yes' else '')), ('cmd', './scripts/02-prepare-drive.sh')]
        elif l.strip(): g.append(('out', l))
    term('run-guards', c, 'Step 2 refusing, with simulated disks', g, 'Real output with simulated disks. The script stops for a file that is not a block device, for the boot disk, and when the typed answer does not match the device path.')

for c in T.values():
    hero(c); architecture(c); flow(c); flow(c, True); terminals(c)
