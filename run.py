#!/usr/bin/env python3
"""./run.py shots <priečinok> "meno:x,y,z|g,smer,sklon[,tod];..."  |  ./run.py walk <trasy.json>
Spustí hru a skončí hneď pri prvej chybe skriptu alebo shadera (inak limit 60 s, --max N)."""
import sys, os, subprocess, threading, re
R = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:]; mx = 60
if '--max' in a: i = a.index('--max'); mx = int(a[i + 1]); del a[i:i + 2]
if a[0] == 'test':      # všetky trasy naraz v samostatných procesoch
    ps = [subprocess.Popen([sys.executable, __file__, 'walk', f'{R}/tests/{n}.json'], stdout=subprocess.PIPE, text=True) for n in (a[1:] or ('dvere1', 'dvere2', 'schody', 'okolie', 'cesty0', 'cesty1', 'cesty2', 'cesty3', 'cesty4', 'mesto0', 'mesto1', 'mesto2', 'mesto3', 'mesto4'))]
    out = [p.communicate()[0] for p in ps]; [print(l) for o in out for l in o.splitlines() if re.search('ZLE|WALK|ERROR|CHYBA|LIMIT', l) and 'resources still' not in l]; sys.exit(any(p.returncode for p in ps))
if a[0] == 'shots': d = os.path.abspath(a[1]); os.makedirs(d, exist_ok=True); g = ['--resolution', '1280x720', '--', '--shots', a[2], d]
elif a[0] == 'life': g = ['--headless', '--', '--life', a[1] if len(a) > 1 else '240']
else: g = ['--headless', '--', '--walk', os.path.abspath(a[1])]
p = subprocess.Popen(['godot', '--path', R + '/godot', *g], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
why = []; t = threading.Timer(mx, lambda: (why.append(f'LIMIT {mx} s'), p.kill())); t.start(); n = 0
for l in p.stdout:
    if re.search(r'PagedAlloc|never freed|leaked|Leaked|^   at: ', l): continue
    if l.strip() and not re.match(r'(Godot|Metal|OpenGL)', l) and n < 60: print(l.rstrip()); n += 1
    if re.search(r'SCRIPT ERROR|SHADER ERROR|Parse Error', l) and not why: why.append('CHYBA'); threading.Timer(1.0, p.kill).start()
p.wait(); t.cancel(); print(*why); sys.exit(1 if why or p.returncode else 0)
