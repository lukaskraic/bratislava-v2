"""Obzor do 12,8 km: skutočný výškopis, satelitná mozaika a vysoké budovy z OSM → out/obzor.npz, godot/tex/obzor.jpg"""
import cv2, numpy as np, json, math, glob, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LA, LO = 48.142319, 17.1001165; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(LA)); S = 12800
def mosaic(n, z, ext):
    F = {tuple(int(v) for v in re.findall(r'_(\d+)_(\d+)', f)[0]): f for f in glob.glob(f'{R}/assets/obzor/{n}_*.{ext}')}; x0, y0 = min(k[0] for k in F), min(k[1] for k in F); N = max(k[0] for k in F) - x0 + 1; M = np.zeros((N * 256, N * 256, 3), np.uint8)
    for (x, y), f in F.items(): M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = cv2.imread(f)
    def px(X, Y): la = np.radians(LA + Y / KY); lo = LO + X / KX; n_ = 2 ** z * 256; return ((lo + 180) / 360 * n_ - x0 * 256 - .5).astype(np.float32), ((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n_ - y0 * 256 - .5).astype(np.float32)
    return M, px
dem, pd = mosaic('dem', 12, 'png'); D = dem[..., 2].astype(np.float32) * 256 + dem[..., 1] + dem[..., 0] / 256. - 32768
s2, ps = mosaic('s2', 13, 'jpg'); g = np.linspace(-S, S, 4096); X, Y = np.meshgrid(g, g[::-1]); T = cv2.remap(s2, *ps(X, Y), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
hsv = cv2.cvtColor(T, cv2.COLOR_BGR2HSV); dark = cv2.GaussianBlur(T.max(2), (0, 0), 1.2)
far = json.load(open(R + '/out/town.json'))['water']; H = cv2.remap(D, *pd(X, Y), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - 204.6
f = T.astype(int); blue = f[..., 0] - f[..., 2]      # voda: viac modrej než červenej a tmavá; berie sa súvislá plocha rieky
w = ((blue > 8) & (T.max(2) > 74) & (cv2.GaussianBlur(H, (0, 0), 2) < far + 7)).astype(np.uint8); w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); w = cv2.morphologyEx(w, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, L, st, _ = cv2.connectedComponentsWithStats(w); keep = [i for i in range(1, n) if st[i, 4] > 1500]; W = np.isin(L, keep)
print('voda px', W.sum(), 'hladina', far, 'komponenty', [int(st[i, 4]) for i in keep][:8])
ax = np.concatenate([np.arange(-S, -4500, 260), np.arange(-4500, -1455, 70), np.linspace(-1455, 1455, 42), np.arange(1525, 4500, 70), np.arange(4500, S + 1, 260), [S]]); ax = np.unique(ax.round(2)); XX, YY = np.meshgrid(ax, ax)
sm = lambda a: cv2.remap(a, ((XX + S) / (2 * S) * 4095).astype(np.float32), ((S - YY) / (2 * S) * 4095).astype(np.float32), cv2.INTER_LINEAR)
Z = np.maximum(sm(cv2.GaussianBlur(H, (0, 0), 3)), far + 1.0); wm = sm(W.astype(np.float32)); Z = np.where(wm > .45, far - 6, Z)
B = []
for e in json.load(open(R + '/assets/osm/vysoke.json'))['elements']:
    p = [((q['lon'] - LO) * KX, (q['lat'] - LA) * KY) for q in e['geometry'][:-1]]; t = e['tags']; cx, cy = np.mean(p, axis=0)
    if len(p) < 3 or max(abs(cx), abs(cy)) < 1485 or max(abs(cx), abs(cy)) > 7000: continue
    h = re.match(r'[\d.]+', t.get('height', '')); h = float(h[0]) if h else 2.95 * float(re.match(r'\d+', t.get('building:levels', '7'))[0]) + 1.5; i = np.clip(int((S - cy) / (2 * S) * 4095), 0, 4095), np.clip(int((cx + S) / (2 * S) * 4095), 0, 4095)
    a = sum(p[k][0] * p[(k + 1) % len(p)][1] - p[(k + 1) % len(p)][0] * p[k][1] for k in range(len(p))) / 2; B.append(dict(p=[[round(v, 1) for v in q] for q in (p if a > 0 else p[::-1])], h=round(h, 1), z=round(max(float(H[i]), far + 1), 1), off=t.get('building') in ('office', 'commercial', 'hotel')))
json.dump(B, open(R + '/out/obzor_b.json', 'w')); np.savez(R + '/out/obzor.npz', ax=ax, z=Z); 
cv2.imwrite(R + '/godot/tex/obzor.jpg', T, [cv2.IMWRITE_JPEG_QUALITY, 88]); print('vysoké budovy', len(B), 'max', max(b['h'] for b in B), 'terén', Z.min(), Z.max(), len(ax))
v = cv2.resize(T, (1000, 1000)); v2 = v.copy(); v2[cv2.resize(W.astype(np.uint8), (1000, 1000)) > 0] = (0, 0, 255); h_ = cv2.resize(np.clip((H + 80) * .5, 0, 255).astype(np.uint8), (1000, 1000)); cv2.imwrite(os.environ['SP'] + '/m/obz.jpg', np.hstack([v, v2, cv2.cvtColor(h_, cv2.COLOR_GRAY2BGR)]))
