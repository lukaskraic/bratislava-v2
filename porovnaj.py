#!/usr/bin/env python3
"""Porovnanie hry s uličnými fotkami z rovnakých stanovísk. ./porovnaj.py <výstup.jpg> [počet] [preskoč] [x0,y0,x1,y1]"""
import json, glob, os, sys, math, subprocess, cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); B = '/Volumes/datadisk/bratislava/'; out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 12; sk = int(sys.argv[3]) if len(sys.argv) > 3 else 0; z = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else [190, -200, 760, 400]
F = {os.path.basename(p)[:-4]: p for p in glob.glob(B + 'bratislava_hrad/data/ref/mly_*/*.jpg') + glob.glob(B + 'bh_ws/w10_mly/data/ref/**/*.jpg', recursive=True)}
E = [e for e in json.load(open(B + 'bh_ws/w10_mly/data/ref/mly_eval_v10f.json')) if e.get('usable') and e.get('pose') and e['id'] in F and not e['pose_ctx']['drift'] and not e['pose_ctx']['inside'] and e['pose_ctx']['d_footprint'] > 1.5 and z[0] < e['pose']['x'] < z[2] and z[1] < e['pose']['y'] < z[3]]
P = [E[0]]; k = lambda a, b: math.dist((a['pose']['x'], a['pose']['y']), (b['pose']['x'], b['pose']['y'])) + 15 * abs(math.sin(math.radians(a['pose']['heading'] - b['pose']['heading']) / 2))
while len(P) < min(n + sk, len(E)): P.append(max(E, key=lambda e: min(k(e, p) for p in P)))
P = P[sk:]; d = os.path.splitext(out)[0] + '_hra'
subprocess.run([sys.executable, R + '/run.py', '--max', '90', 'shots', d, ';'.join(f"{e['id']}:{e['pose']['x']},{e['pose']['y']},g,{e['pose']['heading']},2,0,{e['pose']['hfov']}" for e in P)], stdout=subprocess.DEVNULL)
T = []
for e in P:
    a = cv2.imread(F[e['id']]); b = cv2.imread(f"{d}/{e['id']}.jpg"); h = 330; f = lambda i, w: cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA)
    if a is None or b is None: continue
    t = np.hstack([f(a, min(500, int(a.shape[1] * h / a.shape[0]))), f(b, 500)]); t = cv2.copyMakeBorder(t, 0, 6, 0, max(0, 1006 - t.shape[1]), cv2.BORDER_CONSTANT); cv2.putText(t, f"{e['pose']['x']:.0f},{e['pose']['y']:.0f} h{e['pose']['heading']:.0f}", (5, 20), 0, .6, (0, 0, 255), 2); T.append(t)
if len(T) % 2: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)])); print(len(E), 'použiteľných fotiek,', len(P), 'porovnaných')
