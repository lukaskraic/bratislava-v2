"""Spustí webovú verziu v Chrome (dočasný profil), prejde miesta klávesmi a uloží zábery:  skuska.py <url> <priečinok> [klávesy oddelené čiarkou]"""
import sys, time, os
from playwright.sync_api import sync_playwright
url, out = sys.argv[1:3]; keys = (sys.argv[3] if len(sys.argv) > 3 else '1,2,4,7').split(','); os.makedirs(out, exist_ok=True); T = time.time(); L = []
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False, args=['--window-position=40,40', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding']); g = b.new_page(viewport=dict(width=1280, height=720))
    g.on('console', lambda m: L.append(f'{time.time() - T:5.1f} {m.type}: {m.text[:220]}')); g.on('pageerror', lambda e: L.append('PAGEERROR ' + str(e)[:300])); g.on('crash', lambda: L.append('CRASH'))
    g.goto(url); g.wait_for_timeout(500); g.screenshot(path=out + '/00_uvod.jpg', type='jpeg'); g.click('#start'); ok = False
    for i in range(150):
        time.sleep(1)
        try:
            if g.evaluate("!document.getElementById('uvod') || document.getElementById('uvod').className=='hotovo'"): ok = True; break
            if i % 10 == 0: print(round(time.time() - T), 's', g.evaluate("document.getElementById('text').textContent"), flush=True)
        except Exception as e: L.append('EVAL ' + str(e)[:200]); break
    print('PRIPRAVENÉ' if ok else 'NENABEHLO', round(time.time() - T, 1), 's', flush=True)
    if ok:
        g.wait_for_timeout(2500)
        for k in keys:
            g.keyboard.press(k); g.wait_for_timeout(2500); f = g.evaluate("new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t>2500?r(n*1000/(performance.now()-t)):requestAnimationFrame(f)};f()})"); g.screenshot(path=f'{out}/{k.replace("+", "_")}.jpg', type='jpeg'); print(k, 'fps', round(f, 1), flush=True)
        g.bring_to_front(); g.keyboard.press('1'); g.wait_for_timeout(1500); g.mouse.click(640, 360); g.wait_for_timeout(700); print('zachytená myš', g.evaluate('!!document.pointerLockElement')); g.screenshot(path=out + '/chodza_a.jpg', type='jpeg'); g.keyboard.down('w'); g.wait_for_timeout(4000); g.keyboard.up('w'); g.mouse.move(900, 360, steps=8); g.wait_for_timeout(500); g.screenshot(path=out + '/chodza_b.jpg', type='jpeg')
        try: print('pamäť wasm', g.evaluate("Math.round((performance.memory||{}).usedJSHeapSize/1e6)"), 'MB')
        except Exception: pass
    b.close()
print(*L[:40], sep='\n')
