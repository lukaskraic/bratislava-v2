#!/usr/bin/env python3
"""Tie isté zábery v počítačovej (vľavo) a webovej (vpravo) podobe:  dvojica.py <výstup.jpg> "<zábery ako v run.py shots>" """
import sys, os, subprocess, re, tempfile
import cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); out, spec = sys.argv[1:3]; T = tempfile.mkdtemp(); P = []
if os.path.exists(out): os.remove(out)
subprocess.run([sys.executable, R + '/web.py', '--len-projekt'], check=True)
c = subprocess.run(['godot', '--headless', '--path', R + '/build/webproj', '--import'], capture_output=True, text=True, timeout=100); e = re.findall(r'.*(?:Parse Error|SHADER ERROR).*', c.stdout + c.stderr)
if e: sys.exit('\n'.join(e[:8]))
for i, a in enumerate((['--'], ['--rendering-method', 'gl_compatibility', '--resolution', '1280x720', '--'])):
    d = f'{T}/{i}'; os.makedirs(d); r = subprocess.run(['godot', '--path', R + ('/build/webproj' if i else '/godot')] + (['--resolution', '1280x720'] if i == 0 else []) + a + ['--shots', spec, d] + ['--web'] * i, capture_output=True, text=True, errors='replace', timeout=70); e = re.findall(r'SCRIPT ERROR.*|SHADER ERROR.*', r.stdout + r.stderr)
    if e: print(*e[:6], sep='\n')
r = [np.hstack([cv2.resize(cv2.imread(f'{T}/{i}/{k.split(":")[0]}.jpg'), (800, 450)) for i in (0, 1)]) for k in spec.split(';')]; cv2.imwrite(out, np.vstack(r))
