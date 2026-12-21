"""Cestná sieť po pruhoch a trasy chodcov -> godot/traffic.json. Zdroj: OSM (smer, počet pruhov), výšky z terénu a mostov."""
import json, os, math, re, numpy as np, collections, random
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LAT0, LON0 = 48.142319, 17.1001165; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0)); rnd = random.Random(4)
Z = np.load(R + '/out/tterrain.npy'); X0, Y0 = -378, -700; ZH = np.load(R + '/out/terrain.npy'); T = json.load(open(R + '/out/town.json')); EL = json.load(open(R + '/assets/osm/centrum.json'))['elements']
def bil(G, x0, y0, st, x, y): i = min(max((y - y0) / st, 0), G.shape[0] - 1.01); j = min(max((x - x0) / st, 0), G.shape[1] - 1.01); a, b = int(i), int(j); s, t = i - a, j - b; return float((G[a, b] * (1 - t) + G[a, b + 1] * t) * (1 - s) + (G[a + 1, b] * (1 - t) + G[a + 1, b + 1] * t) * s)
PJ = json.load(open(R + '/out/prep.json')); HST = PJ.get('step', .5); HX, HY = PJ.get('x0', -230), PJ.get('y0', -240)
zat = lambda x, y: bil(Z, X0, Y0, 1, x, y)
# most SNP a malé mosty
B = np.array(T['bridge']); f0 = zat(*B[0][:2]); BP = np.array([[b[0], b[1], f0 + .05 + (-52 - f0) * (lambda s: s * s * (3 - 2 * s))(min(1, i / 17))] for i, b in enumerate(B)])
def onpoly(P, x, y):
    a = P[:-1, :2]; d = P[1:, :2] - a; t = np.clip(((x - a[:, 0]) * d[:, 0] + (y - a[:, 1]) * d[:, 1]) / np.maximum((d ** 2).sum(1), 1e-9), 0, 1); q = a + d * t[:, None]; r = np.hypot(q[:, 0] - x, q[:, 1] - y); i = int(r.argmin()); return float(r[i]), i, float(t[i])
SB = []
for b in T['bridges']:
    p = np.array(b['p']); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; z0, z1 = zat(*p[0]), zat(*p[-1]); SB.append((np.c_[p, z0 + (z1 - z0) * l / l[-1] + .04], b['w'] / 2 + .3))
def height(x, y, t):
    if t.get('bridge') not in (None, 'no') or t.get('layer') in ('1', '2'):
        r, i, u = onpoly(BP, x, y)
        if r < 11 and y < -58: return float(BP[i, 2] * (1 - u) + BP[i + 1, 2] * u)
        for P, w in SB:
            r, i, u = onpoly(P, x, y)
            if r < w + 1.5: return float(P[i, 2] * (1 - u) + P[i + 1, 2] * u)
    return zat(x, y) + .02
# ------------------------------------------------------------------ hrany po pruhoch
OK = {'secondary': 50, 'secondary_link': 40, 'tertiary': 40, 'residential': 30, 'unclassified': 30, 'living_street': 18, 'tram': 32}
W = []
for e in EL:
    t = e.get('tags', {}); k = t.get('highway') if t.get('highway') in OK else 'tram' if t.get('railway') == 'tram' else None
    if e['type'] != 'way' or not k or t.get('area') == 'yes' or t.get('access') in ('no', 'private'): continue
    p = [((g['lon'] - LON0) * KX, (g['lat'] - LAT0) * KY) for g in e['geometry']]
    if k == 'residential' and (t.get('motor_vehicle') in ('no', 'private') or t.get('surface') in ('paving_stones',)): continue
    W.append((k, t, p))
def resample(p, st=3.0):
    p = np.array(p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; ok = np.r_[True, np.diff(l) > 1e-6]; p, l = p[ok], l[ok]; n = max(2, int(l[-1] / st) + 1); u = np.linspace(0, l[-1], n); return np.c_[[np.interp(u, l, p[:, i]) for i in range(p.shape[1])]].T
key = lambda p: (round(p[0], 1), round(p[1], 1)); use = collections.Counter((k == 'tram', key(q)) for k, t, p in W for q in p); E = []
box = lambda q: X0 + 8 < q[0] < X0 + Z.shape[1] - 9 and Y0 + 8 < q[1] < 540
for k, t, p in W:
    c = [0]
    for i in range(1, len(p)):
        c.append(i)
        cut = i == len(p) - 1 or use[(k == 'tram', key(p[i]))] > 1
        if not cut: continue
        q = [p[j] for j in c]; c = [i]
        if not all(box(v) for v in q):      # orezať na okraj územia
            q = [tuple(v) for v in resample(q, 6.0)] if len(q) > 1 else q; ins = [box(v) for v in q]
            if not any(ins): continue
            i_ = ins.index(True); q = q[i_:]; ins = ins[i_:]; q = q[:ins.index(False)] if False in ins else q
        if len(q) < 2: continue
        one = t.get('oneway') in ('yes', '-1') or t.get('junction') == 'roundabout' or k == 'tram' and t.get('oneway') == 'yes'; q = q[::-1] if t.get('oneway') == '-1' else q
        ln = int(re.match(r'\d+', t.get('lanes', '0') or '0')[0]) if re.match(r'\d+', t.get('lanes', '')) else 0
        if k == 'tram': E.append((q, 1, 1, 0, k, t)); E += [] if one else [(q[::-1], 1, 1, 0, k, t)]
        elif one: E.append((q, max(1, ln or 1), 1, 0, k, t))
        else: n = max(1, ln // 2); [E.append((g, n, 0, 0, k, t)) for g in (q, q[::-1])]
def offset(p, o):
    d = np.gradient(p, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; return p + np.c_[d[:, 1], -d[:, 0]] * o
L = []; START = collections.defaultdict(list); END = collections.defaultdict(list)
for q, n, one, _, k, t in E:
    p = resample(q); lw = 3.2 if k != 'residential' else 2.8; a, b = (k == 'tram', key(q[0])), (k == 'tram', key(q[-1]))
    for j in range(n):
        o = (j - (n - 1) / 2) * lw if one else (j + .5) * lw * (.62 if k in ('residential', 'unclassified', 'living_street') else 1)      # kladné = vpravo
        g = offset(p, o); i = len(L); L.append(dict(p=np.c_[g, [height(x, y, t) for x, y in g]], k=k, v=OK[k], a=a, b=b, o=o, n=n, j=j, t=t)); START[a].append(i); END[b].append(i)
deg = {nd: len({(l['o'], l['a'], l['b']) for l in L if nd in (l['a'], l['b'])}) for nd in set(START) | set(END)}
def dirv(p, e): v = p[-1, :2] - p[-min(3, len(p)), :2] if e else p[min(2, len(p) - 1), :2] - p[0, :2]; return v / max(np.hypot(*v), 1e-6)
def ln(p): return float(np.hypot(*np.diff(p[:, :2], axis=0).T).sum())
def trim(p, a, b):
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; T_ = l[-1]; a, b = min(a, T_ * .4), min(b, T_ * .4); n = max(2, int((T_ - a - b) / 3) + 1); u = np.linspace(a, T_ - b, n); return np.c_[[np.interp(u, l, p[:, i]) for i in range(3)]].T
node = set(START) & set(END); turns = {}
for nd in node:
    for i in END[nd]:
        A = L[i]; da = dirv(A['p'], 1); c = []
        for j in START[nd]:
            C = L[j]
            if C['b'] == A['a'] and C['k'] == A['k'] and len(START[nd]) > 1: continue      # neotáčať sa
            an = math.degrees(math.atan2(da[0] * dirv(C['p'], 0)[1] - da[1] * dirv(C['p'], 0)[0], float(da @ dirv(C['p'], 0)))); c.append((an, j))
        g = collections.defaultdict(list); [g[L[j]['b'], len(L[j]['p'])].append((an, j)) for an, j in c]; out = []
        for grp in g.values():
            an = grp[0][0]
            if abs(an) > 140: continue
            if abs(an) < 32: out.append(min(grp, key=lambda q: float(np.hypot(*(L[q[1]]['p'][0, :2] - A['p'][-1, :2]))))[1])
            elif an < 0 and A['j'] == A['n'] - 1: out.append(max(grp, key=lambda q: L[q[1]]['j'])[1])
            elif an > 0 and A['j'] == 0: out.append(min(grp, key=lambda q: L[q[1]]['j'])[1])
        if not out and c: out = [min(c, key=lambda q: abs(q[0]))[1]] if abs(min(c, key=lambda q: abs(q[0]))[0]) < 140 else []
        turns[i] = out
cross = {nd: deg[nd] > 2 and len({L[i]['a'] for i in END[nd]} | {L[i]['b'] for i in START[nd]}) > 2 for nd in node}
TR = {}
for nd in node:      # odbočky pod ostrým uhlom: pruhy skončia tam, kde sú od seba aspoň na šírku auta
    for grp, e in ((END[nd], 1), (START[nd], 0)):
        base = {i: ((7.0 if L[i]['k'] != 'tram' else 1.0) if cross.get(nd) else 2.0 if L[i]['k'] != 'tram' else .5) for i in grp}; g = [i for i in grp if L[i]['k'] != 'tram']
        def tip(i, t): p = L[i]['p'][::-1] if e else L[i]['p']; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; return np.array([np.interp(t, l, p[:, k]) for k in (0, 1)])
        if cross.get(nd):
            for a_ in g:
                for b_ in g:
                    if a_ >= b_ or len({L[a_]['a'], L[a_]['b'], L[b_]['a'], L[b_]['b']}) < 3: continue
                    t = base[a_]
                    while t < 34 and float(np.hypot(*(tip(a_, t) - tip(b_, t)))) < 2.5: t += 1.5
                    base[a_] = max(base[a_], t); base[b_] = max(base[b_], t)
        for i, t in base.items(): TR[i, e] = t
for i, l in enumerate(L): l['p'] = trim(l['p'], TR.get((i, 0), 0), TR.get((i, 1), 0))
def deck(p):      # na moste ostať medzi zábradliami
    for q in p:
        r, i, u = onpoly(BP, q[0], q[1])
        if q[1] < -66 and 0 < r < 13 and q[2] > zat(q[0], q[1]) + .4 and r > 8.0: c = BP[i, :2] * (1 - u) + BP[i + 1, :2] * u; q[:2] = c + (q[:2] - c) * 8.0 / r
    return p
for l in L:
    if l['t'].get('bridge'): deck(l['p'])
OUT = [dict(k=l['k'], v=l['v'], p=l['p'], nx=[], x=0) for l in L]; CON = []
for i, js in turns.items():
    for j in js:
        a, b = L[i]['p'][-1], L[j]['p'][0]; d = float(np.hypot(*(b - a)[:2])); m = d * .42; da, db = dirv(L[i]['p'], 1), dirv(L[j]['p'], 0); n = max(2, int(d / 1.2) + 1); u = np.linspace(0, 1, n)[:, None]; p1 = a[:2] + da * m; p2 = b[:2] - db * m
        xy = (1 - u) ** 3 * a[:2] + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * b[:2]; z = a[2] + (b[2] - a[2]) * u[:, 0]
        turn = math.degrees(math.acos(float(np.clip(da @ db, -1, 1)))); tag = L[i]['t'] if L[i]['t'].get('bridge') else L[j]['t']; k = len(OUT); zz = np.array([height(x, y, tag) for x, y in xy]) if n > 3 else z; w_ = np.minimum(u[:, 0], 1 - u[:, 0]) * 2; z = z * (1 - w_) + zz * w_
        OUT.append(dict(k=L[i]['k'], v=min(L[i]['v'], 50 if turn < 20 else 26 if turn < 50 else 18), p=np.c_[xy, z], nx=[j], x=int(cross.get(L[i]['b'], False)), nd=L[i]['b'], src=i)); OUT[i]['nx'].append(k); CON.append(k)
for o in OUT:      # hladká výška
    z = o['p'][:, 2]; n = len(z)
    if n > 4: zz = np.convolve(np.r_[z[0], z[0], z, z[-1], z[-1]], [.1, .2, .4, .2, .1], 'valid'); zz[0], zz[-1] = z[0], z[-1]; o['p'][:, 2] = zz
# konflikty: spojky blízkych križovatiek, ktoré sa pretnú
ind = collections.Counter(OUT[k]['nx'][0] for k in CON)
for k in CON:
    if ind[OUT[k]['nx'][0]] > 1 and OUT[k]['k'] != 'tram': OUT[k]['x'] = 1
X = [k for k in CON if OUT[k]['x']]; tr = {k: cKDTree(OUT[k]['p'][:, :2]) for k in X}; ce = np.array([OUT[k]['p'][:, :2].mean(0) for k in X]); ct = cKDTree(ce)
for a, k in enumerate(X):
    OUT[k]['c'] = [X[b] for b in ct.query_ball_point(ce[a], 26) if X[b] != k and OUT[X[b]]['src'] != OUT[k]['src'] and tr[X[b]].query(OUT[k]['p'][:, :2])[0].min() < 1.9 and abs(OUT[X[b]]['p'][0, 2] - OUT[k]['p'][0, 2]) < 3 and (OUT[X[b]]['nx'] == OUT[k]['nx'] or not (float(dirv(OUT[k]['p'], 1) @ dirv(OUT[X[b]]['p'], 1)) > .97 and tr[X[b]].query(OUT[k]['p'][:, :2])[0].min() > 1.6))]
# krátke pruhy vnútri zložitých križovatiek (dva smery krížom cez seba)
SH = [i for i, l in enumerate(L) if l['k'] != 'tram' and ln(l['p']) < 32]; al = SH + [k for k in X if OUT[k]['k'] != 'tram']; tt = {k: cKDTree(resample(OUT[k]['p'], .7)[:, :2]) for k in al}; nxs = lambda k: set(OUT[k]['nx']); nk = 0
for i in SH:
    for k in al:
        if k == i or k in nxs(i) or i in nxs(k) or nxs(i) & nxs(k) or k < len(L) and (L[k]['a'] == L[i]['a'] or L[k]['b'] == L[i]['b']) or k >= len(L) and OUT[k].get('src') in [q for q in CON if i in nxs(q)]: continue
        d = tt[k].query(resample(OUT[i]['p'], .7)[:, :2])[0]
        if d.min() < 1.0 and abs(OUT[k]['p'][0, 2] - OUT[i]['p'][0, 2]) < 2.5: OUT[i]['x'] = OUT[k]['x'] = 1; OUT[i].setdefault('c', []).append(k); OUT[k].setdefault('c', []).append(i); nk += 1
for k, o in enumerate(OUT): o['c'] = sorted(set(q for q in o.get('c', []) if not (k >= len(L) and o['src'] in SH and q < len(L))))
print('križujúce sa krátke pruhy', nk)
# len hlavná súvislá časť
G = [dict(k=o['k'], v=o['v'], x=o['x'], nx=o['nx'], c=o.get('c', []), p=[round(float(v), 2) for q in o['p'] for v in q]) for o in OUT]; print('pruhy', len(L), 'spojky', len(CON), 'križovatkové', len(X), 'dĺžka %.1f km' % (sum(ln(o['p']) for o in OUT) / 1000), 'slepé', sum(not o['nx'] for o in OUT[:len(L)]))
# ------------------------------------------------------------------ chodci
C = np.load(R + '/out/tcost.npy').copy(); H, Wd = C.shape; C[[0, -1]] = np.inf; C[:, [0, -1]] = np.inf
import cv2
rd = np.zeros(C.shape, np.uint8)
for l in OUT:
    if l['k'] in ('secondary', 'secondary_link', 'tertiary', 'tram'): cv2.polylines(rd, [np.round((l['p'][:, :2] - [X0, Y0])).astype(np.int32)], False, 1, 4)
C = np.where(rd > 0, C * 25, C); i0, i1, j0, j1 = 340, 1130, 540, 1160; S = C[i0:i1, j0:j1]; h, w = S.shape; fin = np.isfinite(S); ID = np.arange(h * w).reshape(h, w); rr, cc, vv = [], [], []
for a, b, m in ((0, 1, 1), (1, 0, 1), (1, 1, 1.414), (1, -1, 1.414)):
    s1 = (slice(0, h - a), slice(max(0, -b), w - max(0, b))); s2 = (slice(a, h), slice(max(0, b), w + min(0, b))); ok = fin[s1] & fin[s2]; cst = (S[s1] + S[s2]) / 2 * m; rr.append(ID[s1][ok]); cc.append(ID[s2][ok]); vv.append(cst[ok])
g = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), (h * w, h * w)).tocsr(); _, LB = cv2.connectedComponents(fin.astype(np.uint8), connectivity=8); MAIN = np.bincount(LB[LB > 0]).argmax(); good = np.argwhere(LB == MAIN); gt = cKDTree(good)
snap = lambda x, y: tuple(good[gt.query([y - Y0 - i0, x - X0 - j0])[1]])
# uzly záujmu: námestia majú vyššiu váhu (Hlavné, Františkánske, Hviezdoslavovo, Michalská, Ventúrska, Panská, Rybárska brána, Laurinská, Dóm, Kapitulská, Primaciálne, SNP, nábrežie, Podhradie)
PI = dict(hln=(587, 126, 5), fra=(612, 172, 3), hv1=(517, -107, 4), hv2=(620, -80, 4), snd=(712, -10, 4), mich=(477, 147, 5), brana=(490, 255, 4), most=(491, 330, 2), ven=(478, 60, 4), pan=(560, 28, 4), ryb=(646, 58, 5), lau=(700, 92, 4), dom=(344, -13, 2), rud=(400, -45, 2), kap=(372, 60, 1.5), prim=(668, 122, 3), beb=(253, -61, 1.5), zid=(264, 11, 1.5), zam=(262, 232, 2), schody=(214, -103, 1.5), nab=(422, -266, 3), nab2=(560, -262, 3), klar=(395, 150, 1), sed=(560, 70, 3))
K = list(PI); N = [snap(*PI[k][:2]) for k in K]; D, PR = dijkstra(g, directed=False, indices=[ID[n] for n in N], return_predecessors=True); RT = []
def zp(p): return [[round(x, 2), round(y, 2), round(zat(x, y), 2)] for x, y in p]
for a in range(len(K)):
    for b in range(a + 1, len(K)):
        d = D[a][ID[N[b]]]
        if not np.isfinite(d) or math.dist(N[a], N[b]) > 330: continue
        q = [ID[N[b]]]
        while q[-1] != ID[N[a]]: q.append(PR[a][q[-1]])
        p = np.array([(v % w + j0 + X0, v // w + i0 + Y0) for v in q], float); p = resample(p, 2.0); k = np.ones(5) / 5
        if len(p) > 8: p[2:-2] = np.c_[np.convolve(p[:, 0], k, 'valid'), np.convolve(p[:, 1], k, 'valid')]
        cl = np.array([S[min(h - 1, max(0, round(y - Y0 - i0))), min(w - 1, max(0, round(x - X0 - j0)))] for x, y in p]); RT.append(dict(w=round(PI[K[a]][2] * PI[K[b]][2] * ln(np.c_[p, p[:, 0]]) / 100, 2), p=zp(p), f=[round(float(min(3.0, max(.0, (9 / max(v - 1, .02)) ** (1 / 1.5) - .7))), 1) if np.isfinite(v) else 0 for v in cl], n=K[a] + '-' + K[b]))
# areál hradu: chodníky, ktoré prešli testom chôdze
BAD = {'1022000908', '1022000912', '1128325898', '513653104', '513653106', '631327293', '1309473361'}; CR = []
for k in range(5):
    for n, p in json.load(open(f'{R}/tests/cesty{k}.json')).items():
        if n.split('.')[0] in BAD or len(p) < 2: continue
        q = resample(p, 2.0); l = ln(np.c_[q, q[:, 0]])
        if l > 22: CR.append(dict(w=round(l / 30, 2), p=[[round(x, 2), round(y, 2)] for x, y in q], n=n))
CR.append(dict(w=6, p=[[round(x, 2), round(y, 2)] for x, y in resample([(-8.5, -84), (-14, -72), (-9, -56), (-5.9, -49), (-5.9, -30), (-6.1, -20), (-6.3, -12), (2, -8)], 1.5)], n='brana'))
# výšky v areáli (prejazd bránou a nádvorie paláca majú podlahu 8,6 m)
for c in CR: c['p'] = [[x, y, round(bil(ZH, -300, -300, .5, x, y), 2)] for x, y in c['p']]
CR[-1]['p'] = [[x, y, round(z if y < -44 else 8.6, 2)] for x, y, z in CR[-1]['p']]
# skupinky na námestiach a parkujúce autá pri obytných uliciach
GR = []; TS = [resample([q[:2] for q in p], 1.0) for f_ in ('mesto0', 'mesto1', 'mesto2', 'mesto3', 'mesto4', 'spojka', 'okolie') for p in json.load(open(f'{R}/tests/{f_}.json')).values()]; walkpts = cKDTree(np.concatenate([np.array([q[:2] for r in RT for q in r['p']]), *TS])); rds = cKDTree(np.array([q[:2] for o in OUT for q in o['p']]))
for (kx, n) in zip(K, N):
    for _ in range(int(PI[kx][2] * 2.2)):
        for _ in range(30):
            i, j = n[0] + rnd.randint(-16, 16), n[1] + rnd.randint(-16, 16)
            if not (2 < i < h - 2 and 2 < j < w - 2) or not np.isfinite(S[i - 2:i + 3, j - 2:j + 3]).all() or S[i, j] > 2.2: continue
            x, y = j + j0 + X0, i + i0 + Y0
            if rds.query([x, y])[0] < 6 or any(math.dist(g[:2], (x, y)) < 3.5 for g in GR): continue
            GR.append([int(x), int(y), round(zat(x, y), 2), rnd.choice([1, 2, 2, 2, 3, 3, 4])]); break
for x, y, n in ((-2, -76, 3), (-16, -66, 2), (6, -64, 2), (-20, -86, 3), (-8, -87, 2), (20, -84, 2), (3, -86, 1), (-24, -80, 2), (44, 120, 2), (40, 100, 1), (46, 140, 3), (-70, -34, 2), (74, -20, 2), (28, 172, 2), (-140, -30, 3), (-150, -20, 2)): GR.append([x, y, round(bil(ZH, -300, -300, .5, x, y), 2), n])
PK = []; F_ = np.isfinite(np.load(R + '/out/tcost.npy'))
for l in L:
    if l['k'] not in ('residential', 'unclassified'): continue
    p = l['p']; q = offset(p[:, :2], 2.05)
    if ln(p) < 14: continue
    u = 7.0; a_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    while u < a_[-1] - 7:
        x, y = np.interp(u, a_, q[:, 0]), np.interp(u, a_, q[:, 1]); d = np.array([np.interp(u + 2, a_, q[:, i]) - np.interp(u - 2, a_, q[:, i]) for i in (0, 1)]); d /= max(np.hypot(*d), 1e-6); u += rnd.uniform(5.6, 6.6)
        ok = all(F_[int(round(y + d[1] * s_ + d[0] * -t_ - Y0)), int(round(x + d[0] * s_ + d[1] * t_ - X0))] for s_ in (-2, 0, 2) for t_ in (-.6, .9)) if 5 < x - X0 < 1470 and 5 < y - Y0 < 1375 else False
        if not ok or rnd.random() < .3 or rds.query([x, y])[0] < 1.75 or walkpts.query([x, y])[0] < 2.6: continue
        PK.append([round(float(v), 2) for v in (x, y, zat(x - d[0] * 1.8, y - d[1] * 1.8), zat(x + d[0] * 1.8, y + d[1] * 1.8), d[0], d[1])])
for i in range(8):      # parkovisko pri fontáne pred Viedenskou bránou (ortofoto)
    for x0, y0, dx, dy in ((-143, -80.5, .99, -.1), (-139, -86.5, .99, -.1)):
        x, y = x0 + i * 2.9, y0 - i * .35
        if x < -120 and rnd.random() < .8: d = (dy, -dx) ; d = (-.1, -.995); z0_, z1_ = [bil(ZH, -300, -300, .5, x - d[0] * k_, y - d[1] * k_) for k_ in (1.8, -1.8)]; PK.append([round(v, 2) for v in (x, y, z0_, z1_, *d)])
LP = []
for l in L:      # vysoké uličné svietidlá popri hlavných cestách
    if l['k'] not in ('secondary', 'secondary_link', 'tertiary') or l['j'] != l['n'] - 1 or l['t'].get('tunnel') == 'yes': continue
    br = bool(l['t'].get('bridge')); p = l['p']; q = offset(p[:, :2], 2.4); a_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = 6.0
    while u < a_[-1]:
        x, y, z = [float(np.interp(u, a_, c)) for c in (q[:, 0], q[:, 1], p[:, 2])]; d = [float(np.interp(u + 1, a_, q[:, i]) - np.interp(u - 1, a_, q[:, i])) for i in (0, 1)]; u += 4
        i_, j_ = int(round(y - Y0)), int(round(x - X0))
        if any(math.dist((x, y), o[:2]) < 27 for o in LP) or rds.query([x, y])[0] < 2.1 or walkpts.query([x, y])[0] < 1.5: continue
        if br and y < -66: r_, k_, t_ = onpoly(BP, x, y); z += 0 if r_ < 10.2 else 0
        elif not (0 < i_ < F_.shape[0] and 0 < j_ < F_.shape[1] and F_[i_, j_]): continue
        else: z = zat(x, y)
        h_ = max(math.hypot(*d), 1e-6); LP.append([round(v, 2) for v in (x, y, z, -d[1] / h_, d[0] / h_)])      # smer ramena nad vozovku (vľavo)
print('uličné lampy', len(LP)); print('skupinky', len(GR), 'parkujúce', len(PK)); T_ = np.array([d[:2] for d in PK])
json.dump(dict(poles=LP, groups=GR, parked=PK, lanes=G, walk=RT, castle=CR), open(R + '/godot/traffic.json', 'w'), separators=(',', ':')); print('trasy mesto', len(RT), 'hrad', len(CR), 'nedostupné', [k for k, n in zip(K, N) if math.dist((PI[k][1] - Y0 - i0, PI[k][0] - X0 - j0), n) > 6])
V = np.full((1385, 1481, 3), 30, np.uint8); V[np.isfinite(C)] = 70
for o in OUT: cv2.polylines(V, [np.round((o['p'][:, :2] - [X0, Y0]) * 8).astype(np.int32)], False, (80, 80, 255) if o['x'] else (255, 200, 80) if o['k'] != 'tram' else (80, 255, 80), 1, cv2.LINE_AA, 3)
for o in RT + CR: cv2.polylines(V, [np.round((np.array(o['p'])[:, :2] - [X0, Y0]) * 8).astype(np.int32)], False, (0, 255, 255), 1, cv2.LINE_AA, 3)
cv2.imwrite(os.environ.get('SP', R + '/out') + '/m/traf.png', cv2.resize(V[::-1], None, fx=1.3, fy=1.3))
