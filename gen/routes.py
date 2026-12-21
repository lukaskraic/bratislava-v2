"""Trasy pre test chôdze: každé dvere, čestné schodisko, prejazd, pivnice a okolie."""
import json, os, math, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = json.load(open(R + '/godot/interior.json')); os.makedirs(R + '/tests', exist_ok=True)
D = {}
for a, b, p, q in I['doors']:
    m = lambda s, t: [round(s[0] + (s[0] - t[0]) * .0, 2), round(s[1] + (s[1] - t[1]) * .0, 2), round(s[2], 2)]
    D[f'{a} > {b}'] = [m(p, q), m(q, p)]; 
rm = {r['key']: r for r in I['rooms']}
def M(k, s, t, z=None):
    r = rm[k]; p = r['poly']; f = lambda i: (1 - t) * ((1 - s) * p[0][i] + s * p[1][i]) + t * ((1 - s) * p[3][i] + s * p[2][i]); return [round(f(0), 2), round(f(1), 2)] + ([z] if z else [])
st = [M('schodisko', .5, .5, 8.6)]; Lu = math.dist(*rm['schodisko']['poly'][:2]); Lv = math.dist(*rm['schodisko']['poly'][1:3]); a = 1.65 / Lu; b = 1.65 / Lv; F = [8.6, 14.4, 20.8, 27.0]
for k in range(3): zm = (F[k] + F[k + 1]) / 2; st += [M('schodisko', .5, .5)] * (k == 0) + [M('schodisko', 1 - a, .28, F[k]), M('schodisko', 1 - a, 1 - b, zm), M('schodisko', a, 1 - b, F[k + 1]), M('schodisko', a, b, F[k + 1]), M('schodisko', 1 - a, b, F[k + 1])]
S = {'cestne schodisko hore': st, 'cestne schodisko dole': [st[-1]] + [p for p in reversed(st[1:-1])], 'schody do pivnic': [M('sachta', .5, .96, 8.6), M('sachta', .5, .08, 3.6)], 'schody z pivnic': [M('sachta', .5, .08, 3.6), M('sachta', .5, .96, 8.6)],
 'brana a prejazd': [[-8.5, -84], [-14, -72], [-9, -56], [-5.9, -49], [-5.9, -30], [-6.1, -20], [-6.3, -12, 8.6], [2, -8, 8.6]], 'nadvorie > rytierska': [[22, -5.7, 8.6], [27.75, -7.2, 8.6], [30.5, -7.9, 8.6]], 'nadvorie > sever': [[14.5, 3, 8.6], [16.87, 8.16, 8.6], [17.6, 11, 8.6]], 'nadvorie > zapad': [[-18, 0, 8.6], [-22.1, 1.05, 8.6], [-25, 1.8, 8.6]]}
O = {'okolo sochy': [[-8.5, -82], [4, -72], [-7, -58], [-18, -72]], 'zapad': [[-72, -52], [-72, -30], [-70, 10]], 'vychodna luka': [[85, -35], [74, -10], [70, 20]], 'zahrada os': [[43.2, 137], [38.6, 128], [38.6, 120], [40.5, 100], [38, 88], [37, 72]], 'zahrada rampa': [[37, 95], [37, 82], [37, 66]], 'vyhliadka': [[-20, -83], [0, -85], [18, -83]]}
it = list(D.items()); n = (len(it) + 1) // 2
for nm, d in (('dvere1', dict(it[:n])), ('dvere2', dict(it[n:])), ('schody', S), ('okolie', O)): json.dump(d, open(f'{R}/tests/{nm}.json', 'w'), ensure_ascii=False)

# skutočné chodníky z OSM v areáli (mimo budov, tunelov a bodov v múre)
from shapely.geometry import LineString, Polygon, box, Point
C = json.load(open('/Volumes/datadisk/bratislava/bratislava_hrad/data/castle_local.json'))['features']; ar = Polygon([f['pts'] for f in C if f['id'] == 1128350263][0]).buffer(6); bl = [Polygon(b['pts']).buffer(.6) for b in json.load(open(R + '/out/prep.json'))['blds'] if len(b['pts']) > 3] + [Polygon([(-49, -36), (34.5, -40.5), (49.8, 19), (-36.5, 40.8)])]
W = {}
for f in C:
    t = f.get('tags', {})
    if f['kind'] != 'road' or t.get('tunnel') == 'yes' or t.get('indoor') == 'yes' or t.get('area') == 'yes' or f.get('closed') or f['pts'][0] == f['pts'][-1]: continue
    g = LineString(f['pts']).intersection(ar)
    for b in bl: g = g.difference(b)
    for i, q in enumerate(getattr(g, 'geoms', [g])):
        if q.length > 6: W[f"{f['id']}.{i} {t.get('highway')}"] = [[round(x, 2), round(y, 2)] for x, y in q.simplify(.4).coords]
it = list(W.items()); print('chodníky', len(it), round(sum(LineString(v).length for v in W.values())), 'm')
for k in range(5): json.dump(dict(it[k::5]), open(f'{R}/tests/cesty{k}.json', 'w'))

# mesto: najlacnejšie cesty v mriežke z town_prep.py
import numpy as np, heapq
C = np.load(R + '/out/tcost.npy'); C[[0, -1]] = np.inf; C[:, [0, -1]] = np.inf; X0, Y0 = -378, -700; T = {}
import cv2
_, LB = cv2.connectedComponents(np.isfinite(C).astype(np.uint8), connectivity=8); MAIN = np.bincount(LB[LB > 0]).argmax()
def snap(p, r=7):
    i, j = int(p[1] - Y0), int(p[0] - X0); s = np.where(LB[i - r:i + r + 1, j - r:j + r + 1] == MAIN, C[i - r:i + r + 1, j - r:j + r + 1], np.inf); a = np.unravel_index(np.argmin(s), s.shape)
    if not np.isfinite(s[a]): print('mimo siete', p)
    return (j - r + int(a[1]) + X0, i - r + int(a[0]) + Y0)
def path(a, b):
    a, b = [(int(q[1] - Y0), int(q[0] - X0)) for q in (a, b)]; d = {a: 0}; pr = {}; h = [(0, a)]
    while h:
        c, p = heapq.heappop(h)
        if p == b: break
        if c > d[p]: continue
        for i, j, w in ((0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
            q = (p[0] + i, p[1] + j); e = c + w * float(C[q])
            if e < d.get(q, 1e18): d[q] = e; pr[q] = p; heapq.heappush(h, (e, q))
    if b not in pr: return None
    o = [b]
    while o[-1] != a: o.append(pr[o[-1]])
    L = LineString([(q[1] + X0, q[0] + Y0) for q in o[::-1]]).simplify(.45); return [[round(x, 2), round(y, 2)] for x, y in L.coords]
P = dict(schody=(214, -103), beb=(253, -61), zid=(264, 11), zamocka=(262, 232), dom=(344, -13), kap=(372, 60), hln=(587, 126), mich=(477, 147), brana=(490, 255), most=(491, 330), hviez=(517, -107), nabr=(422, -295), panska=(560, 25), prim=(709, 206), snd=(735, -5), juh=(352, -75))
P = {k: snap(v) for k, v in P.items()}; print(P)
for a, b in (('schody', 'beb'), ('beb', 'zid'), ('zid', 'zamocka'), ('beb', 'juh'), ('juh', 'dom'), ('dom', 'kap'), ('kap', 'mich'), ('mich', 'hln'), ('mich', 'brana'), ('brana', 'most'), ('dom', 'panska'), ('panska', 'hln'), ('hln', 'prim'), ('panska', 'snd'), ('snd', 'hviez'), ('hviez', 'juh'), ('hviez', 'nabr')):
    r = path(P[a], P[b])
    if r is None: print('niet cesty', a, b); continue
    z = np.load(R + '/out/tterrain.npy'); r[0].append(round(float(z[int(r[0][1] - Y0), int(r[0][0] - X0)]), 2)); T[a + ' > ' + b] = r
import math as _m
A = _m.atan2(13.6, 42.4); f = lambda u, v: [round(332.75 + u * _m.cos(A) - v * _m.sin(A), 2), round(-46.9 + u * _m.sin(A) + v * _m.cos(A), 2)]
T['Dóm dnu a k oltáru'] = [f(18, 19) + [-58.6], f(18, 11), f(16.2, 6), f(15.8, 0), f(30, 0), f(45, 0), f(56, 0), f(57, 3)]
it = list(T.items()); print('mesto', len(it), 'trás', round(sum(LineString([q[:2] for q in p]).length for _, p in it)), 'm')
for k in range(5): json.dump(dict(it[k::5]), open(f'{R}/tests/mesto{k}.json', 'w'))
