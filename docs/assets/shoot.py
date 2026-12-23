"""Frames the real Time Machine screenshot and draws the social preview. Needs Playwright."""
import base64
from playwright.sync_api import sync_playwright
from kit import *
SRC = 'data:image/png;base64,' + base64.b64encode((OUT / '../images/time-machine-working.png').read_bytes()).decode()
with sync_playwright() as p:
    b = p.chromium.launch()
    def shot(name, w, h, html, k=2, transparent=True):
        g = b.new_page(viewport=dict(width=w, height=h), device_scale_factor=k); g.set_content('<style>*{margin:0;box-sizing:border-box}</style>' + html); g.wait_for_timeout(400)
        g.screenshot(path=OUT / name, omit_background=transparent); g.close()
    for m, c in T.items():
        sh = f'0 24px 60px rgba(0,0,0,{.28 if m == "light" else .6}),0 0 0 1px {c["line"]}'
        shot(f'mac-{m}.png', 960, 440, f'<div style="width:960px;height:440px;border-radius:28px;background:{c["card"]};display:grid;place-items:center"><img src="{SRC}" style="width:776px;border-radius:14px;box-shadow:{sh}"></div>', 1.5)
        # phone: the same screenshot, cropped to the share
        shot(f'mac-phone-{m}.png', 390, 126, f'<div style="width:390px;height:126px;border-radius:22px;background:{c["card"]};display:grid;place-items:center"><div style="width:350px;height:77px;border-radius:12px;overflow:hidden;box-shadow:{sh}"><img src="{SRC}" style="width:{970 * .535:.0f}px;margin:-{212 * .535:.0f}px 0 0 -{17 * .535:.0f}px;display:block"></div></div>')
    svg = (OUT / 'hero-light.svg').read_text()
    g = b.new_page(viewport=dict(width=1280, height=640), reduced_motion='reduce'); g.set_content(f'<body style="margin:0;background:#F5F5F7">{svg}<style>svg{{width:1280px;height:640px}}</style>'); g.wait_for_timeout(400); g.screenshot(path=OUT / 'social-preview.png')
    b.close()
