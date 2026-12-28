#!/usr/bin/env python3
"""Скриншоты сайта для проверки: python3 shot.py [out_dir]"""
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright

out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
os.makedirs(out, exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8765'], cwd='/home/claude/site', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
errors = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        def shot(path, name, w=1280, h=900, full=True, a11y=False, scale=1, actions=None):
            pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=scale)
            pg.on('console', lambda m: errors.append((path, m.text)) if m.type == 'error' else None)
            pg.goto(f'http://localhost:8765{path}')
            pg.wait_for_timeout(400)
            if a11y:
                pg.click('.a11y-btn'); pg.wait_for_timeout(200)
            if actions:
                actions(pg)
            pg.screenshot(path=os.path.join(out, name), full_page=full)
            pg.close()
        shot('/', 'home.png')
        shot('/', 'home_mobile.png', w=390, h=844)
        shot('/', 'home_mobile_menu.png', w=390, h=844, full=False, actions=lambda pg: (pg.click('.nav-toggle'), pg.click('.has-sub > button'), pg.wait_for_timeout(200)))
        shot('/', 'home_a11y.png', a11y=True)
        shot('/document/', 'document.png')
        shot('/paid_edu/', 'paid.png', w=390, h=844)
        shot('/', 'home_menu.png', full=False, actions=lambda pg: (pg.click('.has-sub > button'), pg.wait_for_timeout(200)))
        b.close()
finally:
    srv.terminate()
print('console errors:', errors)
