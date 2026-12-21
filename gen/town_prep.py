"""Mesto z meraní: terén, povrchy, pôdorysy, hrebene striech, trasy. Zdroj: ZBGIS (DMR/DSM/ortofoto/budovy) a OSM; žiadna geometria zo staršieho modelu."""
import json, math, os, re, sys, heapq, time
from multiprocessing import Pool
import numpy as np, cv2, shapely
from shapely.geometry import Polygon, MultiLineString, LineString, Point, box
from shapely.strtree import STRtree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/out/'
D = os.environ.get('HRAD_DATA', '/Volumes/datadisk/bratislava/bratislava_hrad/data/')
LAT0, LON0, Z0 = 48.142319, 17.1001165, 204.6; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LAT0))
X0, Y0, X1, Y1 = -378., -700., 1102., 684.; BB = (-214., 180., -222., 225.); WALK = (180., -335., 775., 425.)
def loadgrid(n):
    c = OUT + n + '.npz'
    if not os.path.exists(c): g = json.load(open(D + n + '.json')); np.savez(c, z=np.array(g['z'], np.float32) - Z0, b=g['bbox'])
    q = np.load(c); return q['z'], q['b']
def remap(z, bb, xs, ys, it=cv2.INTER_LINEAR):
    h, w = z.shape[:2]; u = ((LON0 + xs / KX) - bb[0]) / (bb[2] - bb[0]) * (w - 1); v = (bb[3] - (LAT0 + ys / KY)) / (bb[3] - bb[1]) * (h - 1)
    U, V = np.meshgrid(u.astype(np.float32), v.astype(np.float32)); return cv2.remap(z, U, V, it, borderMode=cv2.BORDER_REPLICATE)
xs = np.arange(X0, X1 + .1, 1.); ys = np.arange(Y0, Y1 + .1, 1.)
def at(g, x, y):
    j = np.clip((np.asarray(x) - X0), 0, g.shape[1] - 1.001); i = np.clip((np.asarray(y) - Y0), 0, g.shape[0] - 1.001); a = i.astype(int); b = j.astype(int); s = i - a; t = j - b
    return (g[a, b] * (1 - t) + g[a, b + 1] * t) * (1 - s) + (g[a + 1, b] * (1 - t) + g[a + 1, b + 1] * t) * s
def rast(ps, v=1, m=None):
    m = np.zeros((len(ys), len(xs)), np.uint8) if m is None else m
    for p in ps: cv2.fillPoly(m, [np.round((np.array(p) - [X0, Y0]) * 16).astype(np.int32)], v, shift=4)
    return m
G = {}
def facades():
    """zlúčené pozorovania fasád z uličných fotiek (Mapillary, len fakty): úsek -> farba, podlažia, osi okien, parter"""
    E = {}
    for l in open(D + 'facade_facts_raw.jsonl'):
        if not l.strip(): continue
        q = json.loads(l); a = q.get('answer')
        if not a or q.get('error') or a.get('occluded') or not re.match(r'#[0-9A-Fa-f]{6}$', str(a.get('wall_colour_hex'))): continue
        w = float(a.get('confidence') or .3) * (.35 if q['geom'].get('drift') else 1) * math.cos(math.radians(min(q['facade']['incidence_deg'], 80))) / (1 + q['facade']['dist'] / 25)
        E.setdefault((q['building'], q['facade']['edge']), dict(p=q['facade']['p'], a=[]))['a'].append((w, a))
    out = []
    for e in E.values():
        A = e['a']; W = np.array([w for w, _ in A]) + 1e-6; lab = np.float32([[[int(a['wall_colour_hex'][i:i + 2], 16) / 255 for i in (1, 3, 5)]] for _, a in A]); lab = cv2.cvtColor(lab, cv2.COLOR_RGB2LAB)[:, 0]
        med = [float(lab[o, c][np.searchsorted(np.cumsum(W[o]), W.sum() / 2)]) for c in range(3) for o in [np.argsort(lab[:, c])]]; rgb = cv2.cvtColor(np.float32([[med]]), cv2.COLOR_LAB2RGB)[0, 0]
        def mode(k):
            c = {}
            for w, a in A:
                if a.get(k) is not None: c[a[k]] = c.get(a[k], 0) + w
            return max(c, key=c.get) if c else None
        out.append(dict(p=e['p'], w=float(W.sum()), hex='%02x%02x%02x' % tuple(int(round(min(max(v, 0), 1) * 255 / 6)) * 6 for v in rgb), st=mode('storeys_above_ground'), col=mode('window_columns'), gf=mode('ground_floor'), orn=mode('ornament'), sh=mode('window_shape')))
    return out
def osm():
    """OSM centrum v miestnych súradniciach: [(typ, tagy, body)]"""
    o = []
    for e in json.load(open(ROOT + '/assets/osm/centrum.json'))['elements']:
        g = e.get('geometry') or ([e] if 'lat' in e else []); o.append((e['type'], e.get('tags', {}), [((q['lon'] - LON0) * KX, (q['lat'] - LAT0) * KY) for q in g if q]))
    return o
SURF = dict(asphalt=5, concrete=5, sett=7, cobblestone=7, unhewn_cobblestone=7, paving_stones=3, paved=3, gravel=4, fine_gravel=4, clay=4, compacted=4, ground=4, dirt=4, grass=0, tiles=3)
WID = dict(primary=9, secondary=7.5, tertiary=7, secondary_link=5, residential=6, unclassified=6, living_street=5.5, service=4, pedestrian=6, footway=2.6, cycleway=2.4, path=1.6, steps=3, track=3)
def under(t): return t.get('tunnel') in ('yes', 'building_passage') or t.get('covered') == 'yes' or str(t.get('layer', '0')).startswith('-') or t.get('bridge') not in (None, 'no') or t.get('indoor') == 'yes'
def match(w, F):
    a = np.array(w[:2]); d = np.array(w[2:4]) - a; L = float(np.hypot(*d))
    if L < 2.5: return []
    d = d / L; o = []
    for f in F:
        p, q = np.array(f['p'][0]) - a, np.array(f['p'][1]) - a; e = q - p; m = np.hypot(*e)
        if m < 2 or abs(e @ d) / m < .97 or max(abs(p[0] * d[1] - p[1] * d[0]), abs(q[0] * d[1] - q[1] * d[0])) > 2.6: continue
        u0, u1 = sorted((float(p @ d), float(q @ d))); u0, u1 = max(u0, 0), min(u1, L)
        if u1 - u0 > 2.5: o.append([round(u0, 2), round(u1, 2), f['hex'], f['st'], f['col'], f['gf'], f['orn'], f['sh'], round(f['w'], 3)])
    o.sort(key=lambda t: -t[8]); r = []
    for t in o:
        for s in r:
            if t[0] < s[1] and t[1] > s[0]: t[0], t[1] = (s[1], t[1]) if t[1] - s[1] > s[0] - t[0] else (t[0], s[0])
        if t[1] - t[0] > 2.5: r.append(t)
    return sorted(r)
def roofcalc(k):
    P, nb, dsmz, base, walk, flat = G['B'][k]
    rings = [list(P.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in P.interiors]; E = []; W = []
    U = shapely.union_all(nb).buffer(.4) if nb else None
    for ri, r in enumerate(rings):
        for a, b in zip(r, r[1:] + r[:1]):
            L = math.dist(a, b)
            if L < .15: continue
            n = max(2, int(L / .5)); t = (np.arange(n) + .5) / n; px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            s = shapely.contains_xy(U, px, py) if U is not None else np.zeros(n, bool); i = 0
            while i < n:
                j = i
                while j < n and s[j] == s[i]: j += 1
                q0, q1 = i / n, j / n; c = [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q) for q in (q0, q1)]
                W.append([*c[0], *c[1], int(s[i]), ri])
                if not s[i]: E.append(c)
                i = j
    ml = MultiLineString(E) if E else LineString(P.exterior.coords)
    pts = shapely.points(np.array([(x, y) for x in np.arange(P.bounds[0], P.bounds[2], .7) for y in np.arange(P.bounds[1], P.bounds[3], .7)] or [(P.centroid.x, P.centroid.y)])); pts = pts[shapely.contains(P, pts)]
    m = float(shapely.distance(pts, ml).max()) if len(pts) else 1.0; m = max(m, .6)
    e, r = dsmz
    if E and m > 2.2:      # odkvap: výška strechy 1,5 m za hranou, extrapolovaná po sklone k hrane
        sm = []
        for a, b in E:
            L = math.dist(a, b); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            for u in np.arange(.5, L, 1.):
                x, y = a[0] + (b[0] - a[0]) * u / L + nx * 1.5, a[1] + (b[1] - a[1]) * u / L + ny * 1.5
                if P.contains(Point(x, y)): sm.append(float(at(G['dsm'], x, y)))
        if len(sm) > 3: h = float(np.percentile(sm, 55)); h = min(h, r); e = max(h - (r - h) / max(m - 1.5, .8) * 1.5, base + 2.6, r - m * 1.6); flat = r - e < 1.7 or (P.area > 2500 and r - e < 3)
    rise = min(r - e, m * 1.6)
    if flat or rise < 1.3: rise = 0
    slope = rise / m; T = []; lv = [0, .34 * m, .67 * m, .96 * m] if rise else [0]
    for i, l in enumerate(lv):
        q = P if l == 0 else P.difference(ml.buffer(l, join_style='mitre', mitre_limit=2.5, quad_segs=2))
        if i + 1 < len(lv): q = q.intersection(ml.buffer(lv[i + 1], join_style='mitre', mitre_limit=2.5, quad_segs=2))
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type != 'Polygon' or g.area < .02: continue
            for t in shapely.constrained_delaunay_triangles(g).geoms:
                c = np.array(t.exterior.coords)[:3]; d = shapely.distance(shapely.points(c), ml); T.append([[round(float(p[0]), 2), round(float(p[1]), 2), round(float(e + min(h, m) * slope), 2)] for p, h in zip(c, d)])
    for w in W:
        if w[4]:
            n = max(1, int(math.dist(w[:2], w[2:4]) / 2)); q = np.linspace(0, 1, n + 1); c = np.stack([w[0] + (w[2] - w[0]) * q, w[1] + (w[3] - w[1]) * q], 1); w.append([round(float(e + min(h, m) * slope), 2) for h in shapely.distance(shapely.points(c), ml)])
    return dict(i=k, e=round(float(e), 2), r=round(float(e + rise), 2), m=round(m, 2), walls=[[round(v, 3) if isinstance(v, float) else v for v in w] for w in W], roof=T, base=round(float(base), 2), walk=walk, flat=bool(flat))
if __name__ == '__main__':
    t0 = time.time(); z, bb = loadgrid('dmr6_centre_hi'); dmr = remap(z, bb, xs, ys); z, bb = loadgrid('dsm_centre_hi'); dsm = remap(z, bb, xs, ys)
    o = json.load(open(D + 'ortho_v9/ortho_centre_v9.json')); im = cv2.imread(D + 'ortho_v9/ortho_centre_v9.jpg'); ob = o['bbox']; ortho = remap(im, ob, xs, ys, cv2.INTER_AREA if False else cv2.INTER_LINEAR)
    F = [f for f in json.load(open(D + 'zbgis_buildings.json'))['features'].values()]; polys = []
    CF_ = json.load(open(D + 'castle_local.json'))['features']; AREAL = Polygon([f['pts'] for f in CF_ if f['id'] == 1128350263][0]).buffer(5).union(shapely.geometry.box(-130, -145, 165, 225)); inside = lambda c: BB[0] < c.x < BB[1] and BB[2] < c.y < BB[3] and AREAL.contains(c); inBB = lambda c: BB[0] < c.x < BB[1] and BB[2] < c.y < BB[3]
    for f in F:
        P = Polygon(f['xy'], [h for h in f.get('xy_holes') or [] if len(h) > 3])
        if not P.is_valid: P = P.buffer(0)
        if P.geom_type == 'MultiPolygon': P = max(P.geoms, key=lambda g: g.area)
        P = shapely.geometry.polygon.orient(P.simplify(.12))
        if f['id'].startswith('9809E077'): continue      # podzemné parkovisko pod trávnikom
        if P.is_empty or P.area < 14 or inside(P.centroid) or not (X0 < P.centroid.x < X1 and Y0 < P.centroid.y < Y1): continue
        polys.append((P, f))
    P_ = [p for p, _ in polys]; tr = STRtree(P_); keep = []
    for i, p in enumerate(P_):      # duplicitné pôdorysy (väčší vyhráva)
        dup = any(j != i and (P_[j].area, j) > (p.area, i) and P_[j].intersection(p).area > .6 * p.area for j in tr.query(p)); keep.append(not dup)
    polys = [q for q, k in zip(polys, keep) if k]; P_ = [p for p, _ in polys]; tr = STRtree(P_)
    print('budov', len(polys)); B = []; info = []
    hsv = cv2.cvtColor(ortho, cv2.COLOR_BGR2HSV)
    for i, (P, f) in enumerate(polys):
        c = P.centroid; q = P.buffer(-1.2); q = q if not q.is_empty else P; bx = [int(q.bounds[0] - X0), int(q.bounds[1] - Y0), int(q.bounds[2] - X0) + 2, int(q.bounds[3] - Y0) + 2]
        gx, gy = np.meshgrid(np.arange(max(bx[0], 0), min(bx[2], len(xs) - 1)), np.arange(max(bx[1], 0), min(bx[3], len(ys) - 1))); s = shapely.contains_xy(q, gx + X0, gy + Y0)
        if s.sum() < 3: s = np.ones_like(s, bool)
        h = dsm[gy[s], gx[s]]; co = np.array(P.exterior.coords); g = at(dmr, co[:, 0], co[:, 1]); base = float(np.median(g)); r = float(np.percentile(h, 94)); e = float(np.percentile(h, 22)); mh = f['height']
        if r - base < 2.2: r = base + (mh or 5); e = r - 2
        e = max(e, base + 2.6); r = max(r, e); H = np.median(hsv[gy[s], gx[s]].astype(float), 0); flat = r - e < 1.5 or P.area > 2500 and r - e < 3
        rc = 'copper' if 70 < H[0] < 92 and H[1] > 55 and H[2] > 115 else 'zinc' if 92 <= H[0] < 112 and H[1] > 40 or 45 < H[0] < 112 and H[1] < 40 else 'tile' if (H[0] < 16 or H[0] > 168) and H[1] > 95 else 'tile2' if (H[0] < 22 or H[0] > 165) and H[1] > 42 else 'dark'
        if rc == 'dark' and (H[0] < 26 or H[0] > 150) and H[1] > 24 and c.x > 300: rc = 'tile2'
        if 28 < H[0] < 100 and H[1] > 75 and H[2] < 92 and P.area < 260: rc = 'flat'; flat = True; e = r = base + 3.1      # laser zameral korunu stromu nad garážou
        w = WALK[0] < c.x < WALK[2] and WALK[1] < c.y < WALK[3] or inBB(c); nb = [P_[j] for j in tr.query(P.buffer(.5)) if j != i and P_[j].distance(P) < .4]
        B.append((P, nb, (e, r), base, w, flat)); info.append(dict(rc0=rc, name=f['name'], rc='flat' if flat else rc, c=[round(c.x, 1), round(c.y, 1)], area=round(P.area), id=f['id'][:8]))
    G['B'] = B; G['dsm'] = dsm
    import multiprocessing as mp
    with mp.get_context('fork').Pool(6) as p: R = p.map(roofcalc, range(len(B)), chunksize=20)
    for r, n in zip(R, info): r.update(n); r['rc'] = 'flat' if r['flat'] else n['rc0']
    FC = facades(); nob = 0; used = 0
    for r in R:
        r['obs'] = {}
        if r['walk']:
            for i_, w_ in enumerate(r['walls']):
                if not w_[4] and w_[5] == 0:
                    near = [f for f in FC if math.dist(f['p'][0], w_[:2]) < 90]; m_ = match(w_, near)
                    if m_: r['obs'][i_] = m_; used += len(m_)
            nob += bool(r['obs'])
    pool = [[round(sum(p[0] for p in f['p']) / 2), round(sum(p[1] for p in f['p']) / 2), f['hex']] for f in FC if f['w'] > .12]; print('fasády z fotiek', len(FC), 'priradené úseky', used, 'domov', nob)
    O_ = osm(); BRG = []; WALLS = []; TR = []; MARK = []; POI = []; LAMP = []; BOL = []; LV = [(Polygon(p), int(float(t['building:levels'])), t) for k, t, p in O_ if k == 'way' and 'building' in t and len(p) > 3 and re.match(r'\d+(\.\d+)?$', t.get('building:levels', ''))]; lt = STRtree([p for p, _, _ in LV])
    for r in R:
        c = Point(r['c']); r['lv'] = next((LV[j][1] for j in lt.query(c) if LV[j][0].contains(c)), None); r['pas'] = []
    for k, t, p in O_:
        inz = p and 262 < p[0][0] < 860 and -480 < p[0][1] < 560
        if k == 'node' and p:
            x, y = p[0]; z_ = None
            if t.get('highway') == 'street_lamp' and not inside(Point(x, y)): LAMP.append([round(x, 2), round(y, 2)])
            elif t.get('barrier') == 'bollard' and x > 180: BOL.append([round(x, 2), round(y, 2)])
            elif ('shop' in t or 'amenity' in t) and x > 180: POI.append([round(x, 2), round(y, 2), t.get('name', ''), t.get('amenity') or 'shop', t.get('outdoor_seating') == 'yes'])
        if k != 'way' or len(p) < 2: continue
        if t.get('tunnel') == 'building_passage' and t.get('highway'):
            l = LineString(p)
            for j in tr.query(l):
                if not R[j]['walk']: continue
                q = l.intersection(P_[j])
                for g in getattr(q, 'geoms', [q]):
                    if g.geom_type == 'LineString' and g.length > 2: a, b = g.coords[0], g.coords[-1]; R[j]['pas'].append([[round(v, 2) for v in (*a[:2], *b[:2])], min(float(t.get('width', 0)) or (3.4 if t['highway'] in ('pedestrian', 'service', 'residential') else 2.6), 4.5)])
        if t.get('barrier') in ('retaining_wall', 'city_wall', 'wall') and inz and LineString(p).length > 3: WALLS.append(dict(k=t['barrier'], h=float(re.sub('[^0-9.]', '', t.get('height', '')) or 0), p=[[round(x, 2), round(y, 2)] for x, y in p]))
        if t.get('bridge') not in (None, 'no') and (t.get('highway') or t.get('railway') == 'tram') and 262 < p[0][0] < 800 and p[0][1] > -40: BRG.append(dict(w=float(WID.get(t.get('highway'), 5)) if t.get('highway') not in ('secondary', 'tertiary') else 9., p=[[round(x, 2), round(y, 2)] for x, y in p])); print('most', t.get('highway'), t.get('name'), BRG[-1]['p'][0], BRG[-1]['p'][-1])
        if t.get('railway') == 'tram' and not under(t): TR.append([[round(x, 2), round(y, 2)] for x, y in p])
        if t.get('highway') in ('secondary', 'tertiary') and not under(t): MARK.append([[round(x, 2), round(y, 2)] for x, y in p])
    print('OSM: prejazdy', sum(len(r['pas']) for r in R), 'múry', len(WALLS), 'lampy', len(LAMP), 'prevádzky', len(POI), 'podlažia', sum(bool(r['lv']) for r in R))
    # --- terén a povrchy
    cls = np.fromfile(D + 'ground_class_v9.raw', np.uint8); cj = json.load(open(D + 'ground_class_v9.json')); cls = cls.reshape(cj['ny'], cj['nx']); C = remap(cls, cj['bbox'], xs, ys, cv2.INTER_NEAREST)
    bm = rast([p.exterior.coords for p in P_]); 
    for p in P_: rast([h.coords for h in p.interiors], 0, bm)
    C[bm > 0] = 0; C[C == 6] = 0; C = cv2.medianBlur(C, 5); known = C > 0; from_ = cv2.distanceTransformWithLabels((~known).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; lab = np.zeros(from_.max() + 1, np.uint8); lab[from_[known]] = C[known]; C = lab[from_]
    OLD = [(305, -62), (322, 60), (306, 110), (300, 205), (335, 262), (420, 305), (478, 352), (500, 372), (560, 350), (690, 350), (775, 330), (775, -20), (690, -40), (480, -130), (385, -190), (352, -150)]
    SLABS = [[(566, 130), (600, 205), (625, 175), (655, 100), (610, 92)], [(385, -188), (480, -132), (700, -28), (775, 0), (775, -45), (640, -90), (490, -160), (400, -215)], [(330, -35), (345, -22), (405, -5), (408, -30), (400, -70), (350, -62)], [(660, 210), (690, 235), (760, 200), (735, 175)]]
    PARK = [[(628, 268), (640, 312), (672, 306), (664, 262)]]
    old = rast([OLD]) > 0; S = np.zeros((len(ys), len(xs)), np.uint8); S[C == 1] = 3; S[C == 2] = 5; S[C == 3] = 0; S[C == 4] = 4; S[old] = 7; S[rast(SLABS) > 0] = 3; S[rast(PARK) > 0] = 0
    def poly_(p, v): cv2.fillPoly(S, [np.round((np.array(p) - [X0, Y0]) * 16).astype(np.int32)], v, shift=4)
    def line_(p, w, v): cv2.polylines(S, [np.round((np.array(p) - [X0, Y0]) * 16).astype(np.int32)], False, v, max(1, int(round(w))), shift=4)
    W_ = [(t, p) for k, t, p in O_ if k == 'way' and len(p) > 1]; closed = lambda p: len(p) > 3 and math.dist(p[0], p[-1]) < .1
    for t, p in W_:
        if closed(p) and (t.get('landuse') in ('grass', 'flowerbed') or t.get('leisure') in ('garden', 'park')): poly_(p, 0)
    for t, p in W_:
        if closed(p) and (t.get('area') == 'yes' or t.get('area:highway')) and (t.get('highway') or t.get('area:highway')) and not under(t): poly_(p, SURF.get(t.get('surface'), 5 if t.get('area:highway') in ('secondary', 'residential', 'tertiary') else 3))
    for cls_ in (('footway', 'path', 'cycleway', 'steps', 'track'), ('service',), ('pedestrian', 'living_street'), ('residential', 'unclassified'), ('tertiary', 'secondary_link', 'secondary', 'primary')):
        for t, p in W_:
            if t.get('highway') in cls_ and not t.get('area') == 'yes' and not under(t):
                h = t['highway']; w_ = float(t['width']) if re.match(r'[\d.]+$', t.get('width', '')) else max(WID.get(h, 3), 3.3 * int(t['lanes']) + .6 if t.get('lanes', '').isdigit() and h in ('primary', 'secondary', 'tertiary', 'secondary_link') else 0); line_(p, w_, SURF.get(t.get('surface'), 5 if h in ('service', 'residential', 'secondary', 'tertiary', 'secondary_link', 'unclassified') else 3))
    zamk = rast([[(335, -330), (480, -330), (480, -215), (400, -215), (352, -170), (340, -190)]]) > 0; S[zamk & (S == 3)] = 7      # drobná zámková dlažba pri Moste SNP
    # Rudnayovo námestie, okolie Dómu a Kapitulská: veľké kamenné kocky podľa fotiek z ulice
    kocky = rast([[(345, -20), (365, 215), (392, 215), (392, 0), (425, 0), (425, -85), (366, -88), (345, -66)]]) > 0; S[kocky & np.isin(S, (0, 3, 7))] = 2
    S[rast([[(375, -88), (425, -88), (425, -112), (372, -108)]]) * (S == 0) > 0] = 2
    S[rast([[(625, -95), (625, -30), (690, 5), (735, 20), (775, 10), (775, -45), (700, -80)]]) * (S == 3) > 0] = 7      # tmavosivé kocky pred divadlom
    # ulice pešej zóny: sivomodré kamenné platne kladené šikmo (Panská, Ventúrska, Michalská, Laurinská, Rybárska); námestia ostávajú pieskové
    ulice = rast([[(425, -5), (425, 60), (440, 330), (560, 345), (690, 260), (775, 205), (775, 20), (690, 5), (560, -20)]]) > 0; S[ulice & np.isin(S, (3, 7)) & (rast([SLABS[0], SLABS[3]]) == 0)] = 6
    road = np.zeros_like(S); cv2.polylines(road, [np.int32(np.round(np.array(p) - [X0, Y0])) for p in MARK], False, 1, 7)
    wat = cv2.morphologyEx((C == 5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((15, 15), np.uint8)) > 0; wl = float(np.percentile(dmr[wat], 40)); print('hladina Dunaja', wl, 'plocha', wat.sum())
    wat &= dmr < wl + 1.6      # tieň stromov a kaviarní na petržalskom brehu nie je voda
    zt = cv2.GaussianBlur(dmr, (0, 0), .7); zt[cv2.erode(wat.astype(np.uint8), np.ones((3, 3))) > 0] = wl - 4
    if os.path.exists(OUT + 'terrain.npy'):      # x 180–300: spoločný terén s areálom hradu (0,5 m mriežka od -300)
        h_ = np.load(OUT + 'terrain.npy'); jx = (xs > 176) & (xs <= 270); iy = (ys >= -222) & (ys <= 225); zt[np.ix_(iy, jx)] = h_[np.ix_(((ys[iy] + 300) * 2).astype(int), ((xs[jx] + 300) * 2).astype(int))]
    # zvislé oporné múry: svah z výškopisu sa zmení na schod v línii múru
    zs = zt.copy()
    for m in WALLS:
        l = LineString(m['p']); 
        if m['k'] == 'wall' and not m['h'] or l.length < 4: continue
        b_ = l.bounds; jj, ii = np.meshgrid(np.arange(int(b_[0] - X0) - 4, int(b_[2] - X0) + 5), np.arange(int(b_[1] - Y0) - 4, int(b_[3] - Y0) + 5)); q = shapely.points(jj + X0, ii + Y0); d_ = shapely.distance(q, l); hit = d_ < 3.2; jj, ii, q, d_ = jj[hit], ii[hit], q[hit], d_[hit]; f_ = shapely.get_coordinates(shapely.line_interpolate_point(l, shapely.line_locate_point(l, q))); e_ = np.stack([jj + X0, ii + Y0], 1) - f_; n_ = e_ / np.maximum(np.hypot(*e_.T), .05)[:, None]
        zs[ii, jj] = at(zt, f_[:, 0] + n_[:, 0] * 3.6, f_[:, 1] + n_[:, 1] * 3.6); nn_ = d_ < 1.25; zs[ii[nn_], jj[nn_]] = np.minimum(at(zt, f_[nn_, 0] + n_[nn_, 0] * 3.6, f_[nn_, 1] + n_[nn_, 1] * 3.6), at(zt, f_[nn_, 0] - n_[nn_, 0] * 3.6, f_[nn_, 1] - n_[nn_, 1] * 3.6))
    bw = np.clip((xs - 271) / 6, 0, 1)[None, :]; zt = (zt * (1 - bw) + zs * bw).astype(np.float32)
    for m in WALLS:
        o_ = []; TP = []
        for a, b in zip(m['p'], m['p'][1:]):
            L_ = math.dist(a, b); n = max(1, int(L_ / 4)); nx, ny = (b[1] - a[1]) / max(L_, .01), -(b[0] - a[0]) / max(L_, .01)
            for k_ in range(n): u = (k_ + .5) / n; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; h1, h2 = float(at(zt, x + nx * 2.4, y + ny * 2.4)), float(at(zt, x - nx * 2.4, y - ny * 2.4)); o_.append([round(v, 2) for v in (a[0] + (b[0] - a[0]) * k_ / n, a[1] + (b[1] - a[1]) * k_ / n, a[0] + (b[0] - a[0]) * (k_ + 1) / n, a[1] + (b[1] - a[1]) * (k_ + 1) / n, min(h1, h2), max(h1, h2), 1 if h1 > h2 else -1)]); TP.append(float(max(at(dsm, x + a_ * nx, y + a_ * ny) for a_ in (-1., -.5, 0, .5, 1.))))
        m['s'] = o_
        if m['k'] == 'city_wall' and o_:      # skutočná koruna hradieb z DSM; miesta zakryté domom alebo stromom sa preklenú
            lo_ = np.array([q[4] for q in o_]); tp = np.array(TP); ok = (tp - lo_ > 3) & (tp - lo_ < 12.3)
            if ok.any(): i_ = np.arange(len(tp)); tp = np.interp(i_, i_[ok], tp[ok]); tp = np.array([np.median(tp[max(0, i - 3):i + 4]) for i in i_])
            else: tp = lo_ + 7.5
            for q, t_ in zip(o_, tp): q.append(round(float(t_), 2))
    w = np.stack([cv2.GaussianBlur((S == k).astype(np.float32), (0, 0), .8) for k in range(8)], -1); w /= w.sum(-1, keepdims=True)
    cv2.imwrite(ROOT + '/godot/tex/tsplat0.png', np.flipud((w[..., [2, 1, 0, 3]] * 255).round().astype(np.uint8))); cv2.imwrite(ROOT + '/godot/tex/tsplat1.png', np.flipud((w[..., [6, 5, 4, 7]] * 255).round().astype(np.uint8)))
    np.save(OUT + 'tterrain.npy', zt)
    fz, fb = loadgrid('dmr_far'); fx = np.linspace((fb[0] - LON0) * KX, (fb[2] - LON0) * KX, fz.shape[1]); fy = np.linspace((fb[1] - LAT0) * KY, (fb[3] - LAT0) * KY, fz.shape[0]); np.savez(OUT + 'tfar.npz', x=fx, y=fy, z=np.flipud(fz)); cv2.imwrite(ROOT + '/godot/tex/ortho_far.jpg', cv2.convertScaleAbs(cv2.resize(cv2.imread(D + 'ortho_far.jpg'), (3000, 3000), interpolation=cv2.INTER_AREA)), [1, 88])
    br = [(319, -62), (322, -100), (325, -200), (323, -330), (331, -640), (335, -780)]; L_ = LineString(br); BR = []
    for d in np.arange(0, L_.length, 10):
        p = L_.interpolate(d); BR.append([round(p.x, 2), round(p.y, 2), round(float(np.median(dsm[int(p.y - Y0) - 1:int(p.y - Y0) + 2, int(p.x - X0) - 5:int(p.x - X0) + 6])), 2), round(float(at(zt, p.x, p.y)), 2)])
    far = cv2.cvtColor(cv2.resize(cv2.imread(D + 'ortho_far.jpg'), (1500, 1500), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV); gz_ = np.flipud(fz); rg = np.random.default_rng(2); FR = []
    for x in np.arange(-1440, 1450, 13.):
        for y in np.arange(-1460, 1460, 13.):
            a_, b_ = x + rg.uniform(-5, 5), y + rg.uniform(-5, 5)
            if X0 - 6 < a_ < X1 + 6 and Y0 - 6 < b_ < Y1 + 6: continue
            q = far[int((fy[-1] - b_) / (fy[-1] - fy[0]) * 1499), int((a_ - fx[0]) / (fx[-1] - fx[0]) * 1499)]; h_ = float(gz_[int(round((b_ - fy[0]) / (fy[-1] - fy[0]) * (gz_.shape[0] - 1))), int(round((a_ - fx[0]) / (fx[-1] - fx[0]) * (gz_.shape[1] - 1)))])
            if h_ > wl + 1.5 and 35 < q[0] < 92 and q[1] > 70 and q[2] < 95: FR.append([round(a_), round(b_), round(h_ - .5, 1), round(float(rg.uniform(9, 17)), 1)])
    print('les', len(FR))
    # --- mobiliár
    pf = [p for p in json.load(open(D + 'v9_furniture.json'))['points']]; T = []
    for p in pf:
        x, y = p['x'], p['y']
        if inside(Point(x, y)) or not (X0 + 3 < x < X1 - 3 and Y0 + 3 < y < Y1 - 3) or bm[int(y - Y0), int(x - X0)] or wat[int(y - Y0), int(x - X0)] or road[int(y - Y0), int(x - X0)] and p['kind'] == 'tree': continue
        T.append([p['kind'], round(x, 2), round(y, 2), round(float(at(zt, x, y)), 2), p.get('h') or 0])
    json.dump(dict(b=R, water=wl, bridges=BRG, walls=WALLS, tram=TR, mark=MARK, poi=POI, lamps=LAMP, bollards=BOL, pool=pool, forest=FR, bridge=BR, furn=T, old=OLD), open(OUT + 'town.json', 'w'))
    # --- trasy: najlacnejšia cesta v 1 m mriežke
    for r in R:
        for (ax, ay, bx, by), _w in r['pas']: cv2.line(bm, (int(round(ax - X0)), int(round(ay - Y0))), (int(round(bx - X0)), int(round(by - Y0))), 0, 1)
    for m in WALLS:
        for q in m['s']: cv2.line(bm, (int(round(q[0] - X0)), int(round(q[1] - Y0))), (int(round(q[2] - X0)), int(round(q[3] - Y0))), 1, 2)
    gz = np.hypot(*np.gradient(zt)); obst = np.zeros_like(bm)
    for k_, x, y, *_r in T:
        if k_ == 'tree': cv2.circle(obst, (int(round(x - X0)), int(round(y - Y0))), 1, 1, -1)
    for i_, (p_, q_) in enumerate(zip(BR, BR[1:])):      # nájazd mosta, pod ktorý sa ešte nedá vojsť
        s_ = min(1, i_ / 17); deck = BR[0][3] + (-52 - BR[0][3]) * s_ * s_ * (3 - 2 * s_)
        if deck - 2.4 - q_[3] < 2.3 and i_ < 8: cv2.line(obst, (int(p_[0] - X0), int(p_[1] - Y0)), (int(q_[0] - X0), int(q_[1] - Y0)), 1, 24)
    for x, y, r_ in ((709.5, -18, 5.4), (371.1, -184.4, 5.2), (616, 178, 3), (588.7, -75.4, 2.2), (410.2, -152.2, 1.2), (419.6, -29.1, 1.3), (364.9, -2.1, 1.2), (719.6, 122, 1.2), (391.4, 13.5, 1.2), (514.6, 356.9, 1.2), (510, 365, 1.2), (631.4, 131.1, .8), (611.9, 93.5, .8), (588.6, 130.1, .8), (649.5, 58.2, .9)): cv2.circle(bm, (int(round(x - X0)), int(round(y - Y0))), max(1, int(round(r_))), 1, -1)
    hard = (bm > 0) | (obst > 0) | (gz > .95) | wat; dist = cv2.distanceTransform((~hard).astype(np.uint8), cv2.DIST_L2, 5); cost = 1 + 9 / np.maximum(dist, .5) ** 1.5 + 14 * gz ** 1.5; cost[hard] = np.inf; gate = np.zeros_like(bm); cv2.line(gate, (int(494.8 - X0), int(306 - Y0)), (int(492.4 - X0), int(318 - Y0)), 1, 2); cost[gate > 0] = 2; np.save(OUT + 'tcost.npy', cost.astype(np.float32))
    print('hotovo', round(time.time() - t0, 1), 's; striech trojuholníkov', sum(len(r['roof']) for r in R), {k: sum(r['rc'] == k for r in info) for k in ('flat', 'tile', 'tile2', 'dark', 'copper')})
    for r, f in zip(R, [f for _, f in polys]):
        if f['name'] and any(s in f['name'] for s in ('Dóm', 'Michalská')) or f['height'] and f['height'] > 40 and r['walk']: print(r['i'], f['name'], f['height'], r['c'], r['area'], r['base'], r['e'], r['r'], [[round(v, 1) for v in p] for p in f['xy']])
