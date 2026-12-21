"""Pripraví z GIS dát terén, mapu povrchov, stromy, múry a živé ploty (beží mimo Blenderu)."""
import json, math, os, sys
import numpy as np, cv2
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/out/'
D = os.environ.get('HRAD_DATA', '/Volumes/datadisk/bratislava/bratislava_hrad/data/')
LAT0, LON0, Z0 = 48.142319, 17.1001165, 204.6
KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
X0, X1, Y0, Y1 = -300.0, 300.0, -300.0, 290.0

def grid(n):
    g = json.load(open(D + n + '.json')); return g['bbox'], np.array(g['z'], np.float32) - Z0
def remap(bb, z, step, interp=cv2.INTER_LINEAR):
    xs = np.arange(X0, X1 + 1e-6, step); ys = np.arange(Y0, Y1 + 1e-6, step)
    h, w = z.shape
    u = ((LON0 + xs / KX) - bb[0]) / (bb[2] - bb[0]) * (w - 1); v = (bb[3] - (LAT0 + ys / KY)) / (bb[3] - bb[1]) * (h - 1)
    U, V = np.meshgrid(u.astype(np.float32), v.astype(np.float32)); return cv2.remap(z, U, V, interp, borderMode=cv2.BORDER_REPLICATE)
STEP = 0.5
dmr = remap(*grid('dmr6_hi'), STEP); dsm = remap(*grid('dsm_hi'), STEP)     # riadok = y zdola nahor
NY, NX = dmr.shape
def rast(polys, step=STEP, holes=(), shape=None):
    m = np.zeros(shape or (NY, NX), np.uint8)
    for p in polys:
        q = np.array([[(x - X0) / step, (y - Y0) / step] for x, y in p]); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 1, shift=4)
    for p in holes:
        q = np.array([[(x - X0) / step, (y - Y0) / step] for x, y in p]); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 0, shift=4)
    return m.astype(bool)
C = json.load(open(D + 'castle_local.json')); F = {}
for f in C['features']:
    F.setdefault(f['id'], f)
def pts(i): return F[i]['pts']
PALACE = [(-49.6, -36.9), (-39.24, -37.6), (-39.1, -35.6), (33.9, -39.7), (48.83, 18.39), (-35.71, 39.64), (-47.9, -26.0)]
# --- terén -----------------------------------------------------------
z = dmr.copy()
op = cv2.morphologyEx(cv2.medianBlur(dsm, 5), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
def level(poly, val=None, lo=None, hi=None):
    m = rast([poly])
    z[m] = val if val is not None else np.clip(op[m], lo, hi)
w1, w2 = pts(115596643), pts(115596629)
TERR_W = [(-49.5, -36.5)] + sorted([tuple(p) for p in w1], key=lambda p: p[0]) + [(-20, -36.5)]
TERR_E = [(8, -37.5)] + sorted([tuple(p) for p in w2], key=lambda p: p[0]) + [(34.2, -39.5)]
level([(-50, -34), *[tuple(q) for q in (w1 if w1[0][0] < w1[-1][0] else w1[::-1])], (-20, -34)], 6.35); level([(8, -34), *[tuple(q) for q in (w2 if w2[0][0] < w2[-1][0] else w2[::-1])], (34.5, -38)], 6.35)
level([(-22, -36), (-21, -44), (9, -46), (10, -36)], 6.35)
GREEN = pts(1128325892); level(GREEN, 4.4)
level([(-45, -92), (-46.5, -126), (-16, -122.5), (14, -120), (33, -133), (37, -112), (28, -90), (2, -88), (-20, -88)], None, -10.2, -2.2)
level([(-26, -91), (-26, -119), (12, -117), (26, -108), (27, -90)], -9.8)
z = cv2.GaussianBlur(z, (0, 0), 0.6)
np.save(OUT + 'terrain.npy', z)
def zat(x, y, g=None):
    g = z if g is None else g; i = min(max((y - Y0) / STEP, 0), NY - 1.001); j = min(max((x - X0) / STEP, 0), NX - 1.001)
    a, b = int(i), int(j); s, t = i - a, j - b
    return float((g[a, b] * (1 - t) + g[a, b + 1] * t) * (1 - s) + (g[a + 1, b] * (1 - t) + g[a + 1, b + 1] * t) * s)
# --- budovy ----------------------------------------------------------
bl = [f for f in C['features'] if f['kind'] in ('building', 'part') and len(f['pts']) > 3 and f['tags'].get('building') not in ('ruins', 'parking') and f['tags'].get('height') != '5']
bmask = rast([f['pts'] for f in bl] + [PALACE])
# --- mapa povrchov ---------------------------------------------------
S = 0.146484375; SN = 4096; SM = (SN, SN)            # 600 m / 4096
def R(polys, holes=()): return rast(polys, S, holes, SM)
def line(p, w):
    m = np.zeros(SM, np.uint8); q = np.array([[(x - X0) / S, (y - Y0) / S] for x, y in p]); cv2.polylines(m, [np.round(q * 16).astype(np.int32)], False, 1, max(1, round(w / S)), shift=4); return m.astype(bool)
GRASS, FOREST, SETT, SLAB, GRAVEL, ASPH, RED, FAN = range(8)
cls = np.full(SM, GRASS, np.uint8)
chm = cv2.GaussianBlur(np.where(bmask, 0, dsm - z), (0, 0), 2.0)
up = lambda a, i=cv2.INTER_LINEAR: cv2.warpAffine(a.astype(np.float32), np.array([[STEP / S, 0, 0], [0, STEP / S, 0]], np.float32), (SN, SN), flags=i, borderMode=cv2.BORDER_REPLICATE)
chmU = up(chm); outer = R([pts(1128350263)])
cls[(chmU > 4.0)] = FOREST
im = cv2.imread(D + 'ortho_v9/ortho_castle_v9.jpg')
meta = json.load(open(D + 'ortho_v9/ortho_castle_v9.json')); bb = meta['bbox']
xs = X0 + (np.arange(SN) + .5) * S; ys = Y0 + (np.arange(SN) + .5) * S
U = ((LON0 + xs / KX) - bb[0]) / (bb[2] - bb[0]) * im.shape[1] - .5; Vv = (bb[3] - (LAT0 + ys / KY)) / (bb[3] - bb[1]) * im.shape[0] - .5
UU, VV = np.meshgrid(U.astype(np.float32), Vv.astype(np.float32)); orto = cv2.remap(im, UU, VV, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
hsv = cv2.cvtColor(orto, cv2.COLOR_BGR2HSV); Hh, Ss, Vl = [hsv[..., i].astype(int) for i in range(3)]
# vnútri areálu: dlažba všade, kde nie je trávnik
green = cv2.medianBlur((((Hh > 28) & (Hh < 95) & (Ss > 38)).astype(np.uint8)), 15).astype(bool)
inside = outer & ~(chmU > 3.0)
pav = cv2.morphologyEx((inside & ~green).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); n_, lab, st_, _c = cv2.connectedComponentsWithStats(pav)
cls[(st_[:, 4] * S * S > 90)[lab] & (lab > 0)] = SETT
wide = {'secondary': 9, 'secondary_link': 7, 'tertiary': 8, 'residential': 6, 'service': 5, 'living_street': 5, 'pedestrian': 5, 'footway': 2.6, 'path': 1.8, 'steps': 2.6, 'cycleway': 2.5, 'unclassified': 6}
steps = []
gpoly = Polygon(pts(369605107)).buffer(0)
for f in C['features']:
    t = f['tags']
    if f['kind'] == 'area' and t.get('landuse') == 'grass':
        m = R([f['pts']]); cls[m & (cls != FOREST)] = GRASS
for f in sorted([f for f in C['features'] if f['kind'] == 'road'], key=lambda f: wide.get(f['tags'].get('highway'), 3)):
    t = f['tags']; h = t.get('highway'); w = wide.get(h, 3)
    try: w = float(t.get('width', w))
    except ValueError: pass
    if t.get('tunnel') == 'yes' or t.get('indoor') == 'yes' or f.get('closed') and t.get('area') == 'yes': continue
    L = LineString(f['pts'])
    if L.intersection(gpoly).length > 0.5 * L.length: continue
    ins = outer[min(SN - 1, max(0, int((L.interpolate(.5, True).y - Y0) / S))), min(SN - 1, max(0, int((L.interpolate(.5, True).x - X0) / S)))]
    sf = t.get('surface', '')
    c = (FAN if w >= 4 else SETT) if ins or 'sett' in sf or 'cobble' in sf or 'paving' in sf else ASPH
    if ins and h == 'service': w = 5.0
    cls[line(f['pts'], w)] = c
    if h == 'steps': steps.append(dict(pts=f['pts'], w=w, id=f['id']))
veg_ = cv2.medianBlur(((Hh > 28) & (Hh < 95) & (Ss > 34) | (Hh <= 28) & (Hh > 12) & (Ss > 45)).astype(np.uint8), 15).astype(bool); pv = cv2.morphologyEx((~veg_ & (chmU < 2.0) & (cls == GRASS) & (Vl > 95) & ~outer).astype(np.uint8), cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)); n_, lab, st_, _c = cv2.connectedComponentsWithStats(pv); sel = (st_[:, 4] * S * S > 25)[lab] & (lab > 0); cls[sel & (cv2.GaussianBlur(Vl.astype(np.float32), (0, 0), 6) > 150)] = SLAB; cls[sel & (cls == GRASS)] = ASPH      # spevnené plochy mimo hradieb podľa ortofoto
bright = cv2.medianBlur(((Vl > 205) & (Ss < 40)).astype(np.uint8), 21).astype(bool)
cls[bright & inside & (cls != GRASS)] = SLAB
E_prom = bright & inside; cls[E_prom] = SLAB
# --- záhrada ---------------------------------------------------------
G = R([pts(369605107)]); gz = cv2.erode(G.astype(np.uint8), np.ones((5, 5))).astype(bool)
sm = cv2.bilateralFilter(orto, 7, 40, 5); hs = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV); gh, gs, gv = [hs[..., i].astype(int) for i in range(3)]
red = ((gh < 23) | (gh > 168)) & (gs > 38) & (gv > 60) & (gv < 215)
veg = (gh >= 22) & (gh < 100) & (gs > 45)
dark = veg & (gv < 118)
crown = up(np.where(bmask, 0, dsm - z)) > 1.15
crown = cv2.dilate(crown.astype(np.uint8), np.ones((3, 3))).astype(bool)
cls[G] = GRAVEL
cln = lambda m, k: cv2.morphologyEx(cv2.medianBlur(m.astype(np.uint8), k), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)
lawn = cln(veg & ~dark & ~crown, 7) & G; redm = cln(red & ~crown, 5) & G; hedge = cln(dark & ~crown, 5) & gz
# stromčeky nie sú plot: vyhoď malé škvrny pod korunami; hrubé plochy sú trávnik lemovaný plotom
crown_ = np.zeros(SM, np.uint8)
for i, j in zip(*np.where((cv2.dilate(np.where(rast([pts(369605107)]), cv2.GaussianBlur(dsm - dmr, (0, 0), .8), 0), np.ones((7, 7))) <= cv2.GaussianBlur(dsm - dmr, (0, 0), .8) + 1e-6) & (dsm - dmr > 1.3))):
    cv2.circle(crown_, (int(j * STEP / S), int(i * STEP / S)), int(1.5 / S), 1, -1)
n_, lab, st_, _c = cv2.connectedComponentsWithStats(hedge.astype(np.uint8))
for k in range(1, n_):
    if st_[k, 4] * S * S >= 9: continue
    x_, y_, w_, h_ = st_[k, :4]; sl = np.s_[y_:y_ + h_, x_:x_ + w_]; me_ = lab[sl] == k
    if (crown_[sl][me_] > 0).mean() > .5: hedge[sl][me_] = False
core = cv2.erode(hedge.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool); lawn |= core; hedge &= ~core
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import beds
hand = np.zeros((SN, SN), bool); hand[int((beds.YMIN - Y0) / S):] = True; hand &= G
for m in (lawn, redm, hedge): m[hand] = False
for k_, p_ in beds.BEDS:
    q_ = np.array([((x - X0) / S * 16, (y - Y0) / S * 16) for x, y in p_], np.int32); f_ = np.zeros((SN, SN), np.uint8); cv2.fillPoly(f_, [q_], 1, cv2.LINE_8, 4); in_ = cv2.erode(f_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)), iterations=1) if k_ != 'H' else f_ * 0
    hedge |= (f_ > 0) & (in_ == 0); lawn |= (in_ > 0) & (k_ == 'G'); redm |= (in_ > 0) & (k_ == 'R')
for f in C['features']:
    if f['kind'] == 'road' and not f.get('closed'): hedge &= ~line(f['pts'], 1.5)
cls[lawn] = GRASS; cls[redm] = RED
# námestie pred Viedenskou bránou odčítané z ortofoto
import zapad
for typ, p in zapad.PLOCHY: cls[R([p])] = dict(SLAB=SLAB, GRASS=GRASS, ASPH=ASPH, SETT=SETT)[typ]
for typ, p, w_ in zapad.CESTY: cls[line(p, w_)] = dict(ASPH=ASPH, SETT=SETT)[typ]
cq = np.zeros((SN, SN), np.uint8); cv2.fillPoly(cq, [np.array([((x - X0) / S, (y - Y0) / S) for x, y in beds.COURT], np.int32)], 1); cls[(cq > 0) & (cls != FAN)] = SLAB
np.save(OUT + 'cls.npy', cls)
# trávnaté kruhy z OSM (stredy záhonov) + fontána nechaj
w = np.zeros((SN, SN, 8), np.float32)
for k in range(8): w[..., k] = cv2.GaussianBlur((cls == k).astype(np.float32), (0, 0), 1.1)
w /= w.sum(2, keepdims=True)
flip = lambda a: a[::-1]                                # riadok 0 = sever, v = 1 hore
cv2.imwrite(OUT + 'splat0.png', flip((w[..., [2, 1, 0, 3]] * 255).round().astype(np.uint8)))   # RGBA = 0,1,2,3
cv2.imwrite(OUT + 'splat1.png', flip((w[..., [6, 5, 4, 7]] * 255).round().astype(np.uint8)))   # RGBA = 4,5,6,7
pal = np.array([[70, 160, 90], [40, 90, 60], [150, 150, 150], [220, 225, 225], [240, 240, 250], [80, 80, 80], [80, 110, 200], [110, 120, 130]], np.uint8)
prev = pal[cls]; prev[hedge] = (0, 60, 0); prev[up(bmask) > .5] = (60, 90, 230); cv2.imwrite(OUT + 'cls_preview.png', flip(prev)[700:3500, 900:3300]); cv2.imwrite(OUT + 'orto_preview.png', flip(orto)[700:3500, 900:3300])
# živé ploty -> obrysy
hedge = cv2.morphologyEx(hedge.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
big = cv2.resize(cv2.GaussianBlur(hedge.astype(np.float32), (0, 0), 1.4), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); bm = (big > .45).astype(np.uint8)
cs, hi = cv2.findContours(bm, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); hed = []
W2 = lambda c: [[round(X0 + (p[0][0] + .5) * S / 2, 2), round(Y0 + (p[0][1] + .5) * S / 2, 2)] for p in c]
for i, c in enumerate(cs):
    if hi[0][i][3] >= 0 or cv2.contourArea(c) * (S / 2) ** 2 < 0.35: continue
    o = cv2.approxPolyDP(c, 1.3, True)
    if len(o) < 3: continue
    hs_ = []; j = hi[0][i][2]
    while j >= 0:
        if cv2.contourArea(cs[j]) * (S / 2) ** 2 > 0.12:
            q = cv2.approxPolyDP(cs[j], 1.3, True)
            if len(q) > 2: hs_.append(W2(q))
        j = hi[0][j][0]
    hed.append(dict(o=W2(o), h=hs_))
# --- stromy z rozdielu DSM - DMR --------------------------------------
ch = np.where(cv2.dilate(bmask.astype(np.uint8), np.ones((5, 5))) > 0, 0, dsm - dmr); ch = np.where(np.abs(z - dmr) > 1.0, 0, ch)
wl = np.zeros((NY, NX), np.uint8)
for f in C['features']:
    if f['kind'] == 'wall':
        q = np.array([[(x - X0) / STEP, (y - Y0) / STEP] for x, y in f['pts']]); cv2.polylines(wl, [np.round(q * 16).astype(np.int32)], False, 1, 4, shift=4)
ch[wl > 0] = 0; cs1 = cv2.GaussianBlur(ch, (0, 0), 0.8); trees = []
gm = rast([Polygon(pts(369605107)).buffer(1.5).exterior.coords]); orch = rast([pts(1128325900)])
def peaks(a, r, lo):
    k = int(r / STEP) * 2 + 1; mx = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))); return np.argwhere((a >= mx - 1e-6) & (a > lo))
small = gm | orch
for i, j in peaks(np.where(small, cs1, 0), 1.6, 1.3):
    trees.append([round(X0 + j * STEP, 2), round(Y0 + i * STEP, 2), round(float(ch[i, j]) + .3, 2), 'ball'])
cs2 = cv2.GaussianBlur(np.where(small, 0, ch), (0, 0), 1.4)
for i, j in peaks(cs2, 3.2, 3.0):
    h = float(cs2[i, j]); x, y = X0 + j * STEP, Y0 + i * STEP
    if any(math.hypot(x - t[0], y - t[1]) < 1.5 + h * .16 for t in trees[-40:]): continue
    c = cls[min(SN - 1, int((y - Y0) / S)), min(SN - 1, int((x - X0) / S))]
    if c in (ASPH,) : continue
    trees.append([round(x, 2), round(y, 2), round(h + .8, 2), 'big' if h > 7 else 'mid'])
tx = np.ones((NY, NX), np.uint8)
for t_ in trees: cv2.circle(tx, (int((t_[0] - X0) / STEP), int((t_[1] - Y0) / STEP)), 1, 0, -1)
n0 = len(trees); cn = np.where(small, 0, cs2); fr = cv2.distanceTransform(tx, cv2.DIST_L2, 5) * STEP; rg_ = np.random.default_rng(5)
for i, j in rg_.permutation(np.argwhere((cn > 3.5) & (fr > 3.4))):       # súvislé koruny bez vlastného vrcholu
    if tx[max(0, i - 6):i + 7, max(0, j - 6):j + 7].min() == 0: continue
    c = cls[min(SN - 1, int(i * STEP / S)), min(SN - 1, int(j * STEP / S))]
    if c in (ASPH,): continue
    tx[i, j] = 0; h = float(cn[i, j]); trees.append([round(X0 + j * STEP, 2), round(Y0 + i * STEP, 2), round(h + .5, 2), 'big' if h > 7 else 'mid'])
print('doplnené koruny', len(trees) - n0)
# --- schody -----------------------------------------------------------
sm_ = np.zeros((NY, NX), np.uint8); ST = []
bpolys = [(f['id'], Polygon(f['pts']).buffer(0)) for f in bl]
for st in steps:
    L = LineString(st['pts'])
    if L.length < 1.0 or abs(L.centroid.x) > 215 or abs(L.centroid.y) > 235: continue
    n = max(2, int(L.length / .33)); pr = []
    for k in range(n + 1):
        p = L.interpolate(L.length * k / n); pr.append([round(p.x, 3), round(p.y, 3), float(np.median([zat(p.x + a, p.y + b) for a in (-.3, 0, .3) for b in (-.3, 0, .3)]))])
    zz = np.array([p[2] for p in pr]); up_ = zz[-1] >= zz[0]; q = zz if up_ else zz[::-1]
    q = (np.maximum.accumulate(q) + np.minimum.accumulate(q[::-1])[::-1]) / 2
    q = q if up_ else q[::-1]
    if abs(q[-1] - q[0]) < .4: continue
    for p, v in zip(pr, q): p[2] = round(float(v), 3)
    st['w'] = {True: 5.0}.get(gpoly.intersects(L) and 30 < L.centroid.x < 50 and L.length > 5, st['w'])
    ST.append(dict(pts=pr, w=st['w'], id=st['id']))
    qq = np.array([[(x - X0) / STEP, (y - Y0) / STEP] for x, y in st['pts']]); cv2.polylines(sm_, [np.round(qq * 16).astype(np.int32)], False, 1, max(1, int(st['w'] / STEP) - 1), shift=4)
zstep = z.copy(); zstep[sm_ > 0] -= .3; np.save(OUT + 'terrain.npy', zstep); steps = ST
# --- múry -------------------------------------------------------------
walls = []
EXTRA = [dict(kind='wall', id=9001, tags={'wall': 'castle_wall'}, pts=[[-46, -93], [-47.6, -127.3], [-26, -124]]), dict(kind='wall', id=9002, tags={'wall': 'castle_wall'}, pts=[[-25, -88], [-31.8, -103], [-27, -108], [-27, -120.5], [-17.5, -121.5]])]     # bašta: hrany z výškopisu, v OSM je len obrys
for f in C['features'] + EXTRA:
    if f['kind'] != 'wall': continue
    t = f['tags']; L = LineString(f['pts'])
    if L.length < 1: continue
    kind = 'garden' if f['id'] == 427836944 else 'castle' if t.get('wall') == 'castle_wall' else t.get('barrier')
    n = max(2, int(L.length / 1.0) + 1); ds = sorted(set([L.project(Point(p)) for p in f['pts']] + [L.length * k / (n - 1) for k in range(n)])); row = []
    ds = [d for k, d in enumerate(ds) if k == 0 or d - ds[k - 1] > .25]
    for d in ds:
        p = L.interpolate(d); a = L.interpolate(max(0, d - .5)); b = L.interpolate(min(L.length, d + .5)); dx, dy = b.x - a.x, b.y - a.y; q = math.hypot(dx, dy) or 1; nx, ny = dy / q, -dx / q
        side = [[zat(p.x + nx * s * o, p.y + ny * s * o) for o in (.8, 1.4, 2.0)] for s in (1, -1)]
        hi_ = max(max(s) for s in side); lo_ = min(min(s) for s in side)
        surf = max(zat(p.x + nx * o, p.y + ny * o, dsm) for o in (-.5, 0, .5))
        nb = max(zat(p.x + nx * o, p.y + ny * o, dsm) for o in (-3.5, 3.5)); row.append([round(p.x, 2), round(p.y, 2), hi_, lo_, surf, nb])
    r = np.array(row); par = {'castle': 1.0, 'wall': 0.9, 'retaining_wall': 0.25, 'garden': 0.55}.get(kind, .6)
    cap = {'castle': 2.4, 'wall': 2.0, 'garden': 2.6}.get(kind, .8)
    top = np.clip(r[:, 4], r[:, 2] + par, r[:, 2] + cap); k = min(9, len(top) // 2 * 2 - 1)
    ok = (r[:, 4] - r[:, 5] > 1.2) & (r[:, 4] - r[:, 2] > 1.0) & (r[:, 4] - r[:, 2] < 15)     # hrebeň v DSM = skutočná koruna múru, nie strom vedľa
    if kind == 'castle' and ok.mean() > .3:
        i_ = np.arange(len(top)); v_ = np.interp(i_, i_[ok], r[ok, 4]); top = np.maximum(v_, r[:, 2] + par); print('múr z DSM', f['id'], round(float(ok.mean()), 2), 'výška nad terénom', np.round(np.percentile(top - r[:, 2], [10, 50, 90]), 1))
    if k >= 3: top = np.convolve(np.pad(np.array([np.median(top[max(0, i - 4):i + 5]) for i in range(len(top))]), k // 2, mode='edge'), np.ones(k) / k, 'valid')
    gaps = []
    for r_ in C['features']:
        if r_['kind'] != 'road' or r_['tags'].get('tunnel') == 'yes': continue
        I = LineString(r_['pts']).intersection(L)
        for g_ in ([] if I.is_empty else [I] if I.geom_type == 'Point' else list(getattr(I, 'geoms', []))):
            if g_.geom_type != 'Point': continue
            d = L.project(g_); a = L.interpolate(max(0, d - .5)); b = L.interpolate(min(L.length, d + .5)); dx, dy = b.x - a.x, b.y - a.y; q = math.hypot(dx, dy) or 1; nx, ny = dy / q, -dx / q
            za, zb = zat(g_.x + nx * 1.6, g_.y + ny * 1.6), zat(g_.x - nx * 1.6, g_.y - ny * 1.6)
            if abs(za - zb) < 1.6: gaps.append([round(d, 2), round(min(wide.get(r_['tags'].get('highway'), 3) + .4, 5.0), 2), round(max(za, zb), 2)])
    if f['id'] in (115596635, 115596631):      # otvory pod Víťaznými bránami
        q_ = Point(26.6, -81.0) if f['id'] == 115596635 else Point(-44.4, -75.6); d_ = L.project(q_); a_ = L.interpolate(d_); gaps = [g_ for g_ in gaps if abs(g_[0] - d_) > 5] + [[round(d_, 2), 3.6, round(zat(a_.x - 1.5, a_.y), 2)]]
    walls.append(dict(id=f['id'], gaps=gaps, kind=kind, closed=bool(f.get('closed')), pts=[[a[0], a[1], round(float(t_), 2), round(float(a[3]), 2), round(float(a[2]), 2)] for a, t_ in zip(row, top)]))
# zvislé steny: laserový výškopis má namiesto steny svah, terén sa preto zarovná na úroveň mimo múru
import shapely
ROADS = shapely.unary_union([shapely.LineString(f['pts']) for f in C['features'] if f['kind'] == 'road' and f['tags'].get('tunnel') != 'yes' and f['tags'].get('area') != 'yes' and not f.get('closed') and len(f['pts']) > 1])
zs = np.load(OUT + 'terrain.npy'); zo = zs.copy(); best = np.full(zs.shape, 9., np.float32)
for w_ in walls:
    q_ = np.array([p_[:2] for p_ in w_['pts']]); stepm = np.median([p_[4] - p_[3] for p_ in w_['pts']])
    if stepm < 1.2 or len(q_) < 4 or w_['kind'] == 'garden': continue
    RD = min(4.6, 2.5 + .16 * stepm); l_ = shapely.LineString(q_); b_ = l_.bounds; jj, ii = np.meshgrid(np.arange(max(0, int((b_[0] - X0 - 5) / STEP)), min(NX, int((b_[2] - X0 + 5) / STEP) + 1)), np.arange(max(0, int((b_[1] - Y0 - 5) / STEP)), min(NY, int((b_[3] - Y0 + 5) / STEP) + 1))); jj, ii = jj.ravel(), ii.ravel(); q = shapely.points(X0 + jj * STEP, Y0 + ii * STEP); d_ = shapely.distance(q, l_); u_ = shapely.line_locate_point(l_, q); h_ = (d_ < RD - .2) & (d_ < best[ii, jj]) & (u_ > .05) & (u_ < l_.length - .05)
    jj, ii, d_, u_ = jj[h_], ii[h_], d_[h_], u_[h_]; f_ = shapely.get_coordinates(shapely.line_interpolate_point(l_, u_)); e_ = np.stack([X0 + jj * STEP, Y0 + ii * STEP], 1) - f_; n_ = e_ / np.maximum(np.hypot(*e_.T), .05)[:, None]
    smp = lambda s_, d: zo[np.clip(np.round((f_[:, 1] + s_ * n_[:, 1] * d - Y0) / STEP).astype(int), 0, NY - 1), np.clip(np.round((f_[:, 0] + s_ * n_[:, 0] * d - X0) / STEP).astype(int), 0, NX - 1)]
    a_, c_ = smp(1, RD), smp(-1, RD); big = np.abs(a_ - c_) > 1.2; v_ = np.where(d_ < .75, np.minimum(a_, c_), a_); gp = np.zeros(len(u_), bool)
    for g_ in w_['gaps']: gp |= np.abs(u_ - g_[0]) < g_[1] / 2 + 1.5
    use = big & ~gp & (sm_[ii, jj] == 0) & ((shapely.distance(q[h_], ROADS) > 1.7) | (d_ < .3)); zs[ii[use], jj[use]] = v_[use]; best[ii[use], jj[use]] = d_[use]
# terén pod schodmi nikdy nad ich profilom (aj meter pred nástupom)
sb = np.full(zs.shape, 99., np.float32); sv = np.zeros(zs.shape, np.float32); sw = np.zeros(zs.shape, bool)
for st in ST:
    pp = np.array(st['pts']); l_ = shapely.LineString(pp[:, :2]); b_ = l_.bounds; R_ = st['w'] / 2 + .5; jj, ii = np.meshgrid(np.arange(max(0, int((b_[0] - X0 - R_ - 1) / STEP)), min(NX, int((b_[2] - X0 + R_ + 1) / STEP) + 2)), np.arange(max(0, int((b_[1] - Y0 - R_ - 1) / STEP)), min(NY, int((b_[3] - Y0 + R_ + 1) / STEP) + 2))); jj, ii = jj.ravel(), ii.ravel(); q = shapely.points(X0 + jj * STEP, Y0 + ii * STEP); d_ = shapely.distance(q, l_); u_ = shapely.line_locate_point(l_, q); acc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pp[:, :2], axis=0).T))]); h_ = (d_ < R_) & (d_ < sb[ii, jj]); jj, ii = jj[h_], ii[h_]; sb[ii, jj] = d_[h_]; sv[ii, jj] = np.interp(u_[h_], acc, pp[:, 2]); sw[ii, jj] = True
yd = rast([[(-26.3, -109), (-31, -103.4), (-25.5, -89.6), (14, -90.6), (22, -88.8), (22, -104), (12, -118), (-16, -120.4), (-26.2, -119.6)]]); zs = np.where((yd > 0) & (sm_ == 0), np.minimum(zs, -9.55), zs)      # dvor pod terasou je rovný, zvyšky svahu pri stenách
zs = np.where(sw, np.minimum(zs, sv - .12), zs)
print('zvislé steny: bunky', int((zs != zo).sum())); np.save(OUT + 'terrain.npy', zs)
# --- nádvorie z DSM a výšky striech ----------------------------------
pm = rast([Polygon(PALACE).buffer(-6).exterior.coords]) & (np.abs(dsm - 8.6) < .9)
c = max(cv2.findContours(pm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); court = [[X0 + p[0][0] * STEP, Y0 + p[0][1] * STEP] for p in cv2.approxPolyDP(c, 5, True)]
blds = []
for f in bl:
    P = Polygon(f['pts']).buffer(0)
    if P.is_empty or P.area < 6 or P.centroid.x < -215 or P.centroid.x > 215 or abs(P.centroid.y) > 240: continue
    P = max(P.geoms, key=lambda g: g.area) if P.geom_type != 'Polygon' else P
    m = rast([P.buffer(-.8).exterior.coords]) if P.buffer(-.8).geom_type == 'Polygon' and not P.buffer(-.8).is_empty else rast([P.exterior.coords])
    if m.sum() < 8: continue
    v = dsm[m]; base = min(zat(x, y) for x, y in P.exterior.coords)
    blds.append(dict(id=f['id'], kind=f['kind'], tags=f['tags'], pts=[list(map(lambda q: round(q, 2), p)) for p in P.exterior.coords][:-1], hi=round(float(np.percentile(v, 97)), 2), med=round(float(np.median(v)), 2), lo=round(float(np.percentile(v, 8)), 2), base=round(base, 2)))
def rings(P, over=.55, step=.7):
    out = []; d = -over
    while True:
        q = P.buffer(-d, join_style='mitre', mitre_limit=4) if d else P
        gs = [g for g in (getattr(q, 'geoms', [q])) if not g.is_empty and g.area > .02]
        if not gs: break
        for g in gs:
            for r in [g.exterior, *g.interiors]:
                c = list(r.simplify(.02).coords)[:-1]
                if len(c) > 2: out.append([round(d, 3), [[round(a, 3), round(b, 3)] for a, b in c]])
        d = 0 if d < 0 else d + step
        if d > 30: break
    lo, hi_ = 0, 40
    for _ in range(24):
        m = (lo + hi_) / 2
        if P.buffer(-m).is_empty: hi_ = m
        else: lo = m
    return out, round(lo, 3)
for b in blds:
    P = Polygon(b['pts']).buffer(0)
    for h_ in [f for f in C['features'] if f['kind'] == 'hole']:
        H_ = Polygon(h_['pts']).buffer(0)
        if P.buffer(.5).contains(H_): P = P.difference(H_); b['holes'] = b.get('holes', []) + [h_['pts'][:-1]]
    P = P.simplify(.05); P = max(P.geoms, key=lambda g: g.area) if P.geom_type != 'Polygon' else P
    b['pts'] = [[round(x, 2), round(y, 2)] for x, y in (P.exterior.coords[:-1] if P.exterior.is_ccw else P.exterior.coords[::-1][:-1])]
    b['rings'], b['maxd'] = rings(P); b['pass'] = []
    for r_ in C['features']:
        if r_['kind'] != 'road' or r_['tags'].get('highway') in ('steps',): continue
        I = LineString(r_['pts']).intersection(P)
        if not I.is_empty and I.length > 2.5:
            for g_ in getattr(I, 'geoms', [I]):
                if g_.geom_type == 'LineString' and g_.length > 2.5: b['pass'].append(dict(pts=[list(c) for c in g_.coords], hw=r_['tags'].get('highway'), z=[round(zat(*g_.coords[0]), 2), round(zat(*g_.coords[-1]), 2)]))
from shapely.geometry import Point as Pt_
cpoly = Polygon(beds.COURT); hp_ = [Polygon(p_).buffer(.2) for _, p_ in beds.BEDS]; trees = [t for t in trees if not cpoly.contains(Pt_(t[0], t[1])) and not (t[2] < 5.5 and -50 < t[0] < 38 and -92 < t[1] < -36) and not (t[1] > beds.YMIN and any(h.contains(Pt_(t[0], t[1])) for h in hp_))]
roadsU = unary_union([LineString(f['pts']) for f in C['features'] if f['kind'] == 'road' and not f.get('closed') and f['tags'].get('tunnel') != 'yes']).buffer(.75); trees = [t for t in trees if not roadsU.contains(Pt_(t[0], t[1]))]
json.dump(dict(court=court, hedges=hed, trees=trees, walls=walls, steps=steps, blds=blds, points=C['points']), open(OUT + 'prep.json', 'w'))
print('gaps', [(w_['id'], w_['kind'], w_['gaps']) for w_ in walls if w_['gaps']]); print('court', court); print('hedges', len(hed), 'trees', len(trees), {k: sum(t[3] == k for t in trees) for k in ('ball', 'mid', 'big')}, 'walls', len(walls), 'steps', len(steps), 'blds', len(blds))
for b in blds:
    if -130 < b['pts'][0][0] < 215 and -145 < b['pts'][0][1] < 230: print(b['id'], b['kind'], b['tags'].get('name', ''), b['tags'].get('roof:shape'), len(b['pts']), 'base', b['base'], 'lo', b['lo'], 'med', b['med'], 'hi', b['hi'], 'maxd', b['maxd'], 'pass', [(p['hw'], p['z'], [[round(c) for c in q] for q in (p['pts'][0], p['pts'][-1])]) for p in b['pass']])
