#!/usr/bin/env python3
"""Hrad z rovnakých kamier ako referenčné pohľady. ./porovnaj_hrad.py <výstup.jpg> meno[,meno…]"""
import json, os, sys, math, subprocess, cv2, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); B = '/Volumes/datadisk/bratislava/bratislava_hrad/data/ref/earth/'; out = sys.argv[1]; V = json.load(open(B + 'views.json')); N = sys.argv[2].split(','); d = os.path.splitext(out)[0] + '_hra'; S = []; I = {}
for n in N:
    im = cv2.imread(B + n + '.jpg'); h, w = im.shape[:2]; I[n] = im = im[int(h * .06):int(h * .97)]; c, t = V[n]['cam'], V[n]['tgt']; a = [t[i] - c[i] for i in range(3)]; hf = math.degrees(2 * math.atan(math.tan(math.radians(22.5)) * w / h)); S.append(f"{n}:{c[0]},{c[1]},{c[2] - 1.66},{math.degrees(math.atan2(a[0], a[1])) % 360:.1f},{math.degrees(math.atan2(a[2], math.hypot(a[0], a[1]))):.1f},0,{hf:.1f}")
subprocess.run([sys.executable, R + '/run.py', '--max', '90', 'shots', d, ';'.join(S)], stdout=subprocess.DEVNULL)
T = [np.hstack([cv2.resize(i, (800, 450), interpolation=cv2.INTER_AREA) for i in (I[n], cv2.imread(f'{d}/{n}.jpg'))]) for n in N]
for t, n in zip(T, N): cv2.putText(t, n, (8, 24), 0, .7, (0, 0, 255), 2)
cv2.imwrite(out, np.vstack(T))
