"""Vozidlá: karoséria ako rezy pozdĺž osi (auto smeruje do +x), materiál je číslo vo vrchole. -> godot/cars.bin/json
0 lak, 1 sklo, 2 čierny plast/guma, 3 disk/chróm, 4 predné svetlo, 5 zadné svetlo, 6 biela, 7 tmavý podvozok, 8 smerovka, 9 svetelný panel"""
import math, os, json, struct, numpy as np, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class M:
    def __init__(s): s.f = []
    def face(s, p, m, w=None): s.f.append((np.array(p, float), m, w))
    def box(s, c, d, m, w=None):
        x, y, z = [v / 2 for v in d]; P = [np.array(c) + np.array(q) for q in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]
        for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.face([P[i] for i in q], m, w)
    def wheel(s, x, y, r, w, det):
        n = 20 if det else 9; sg = 1 if y > 0 else -1; A = [2 * math.pi * k / n for k in range(n + 1)]; c = (x, r); P = lambda a, q, d: (x + q * math.cos(a), y + sg * d, r + q * math.sin(a))
        def ring(q0, d0, q1, d1, m): [s.face([P(a, q0, d0), P(b, q0, d0), P(b, q1, d1), P(a, q1, d1)][::-sg], m, c) for a, b in zip(A, A[1:])]
        ring(r, -w / 2, r, w / 2 - .02, 2); ring(r, w / 2 - .02, r * .93, w / 2, 2); ring(r * .93, w / 2, r * .7, w / 2, 2); ring(r * .7, w / 2, r * .62, w / 2 - .035, 3)
        s.face([P(a, r * .66, w / 2 - .06) for a in A[:-1]][::sg], 7, c)
        if det:
            for k in range(5):
                a = 2 * math.pi * k / 5
                for da in (-.13, .13): s.face([P(a + da - .07, r * .1, w / 2 - .02), P(a + da + .07, r * .1, w / 2 - .02), P(a + da * 1.6 + .05, r * .65, w / 2 - .03), P(a + da * 1.6 - .05, r * .65, w / 2 - .03)][::sg], 3, c)
        s.face([P(a, r * .17, w / 2 - .015) for a in A[:-1]][::sg], 3, c)
def itp(k, x): return float(np.interp(x, [q[0] for q in k], [q[1] for q in k]))
def smooth(k, x, w=.07): return sum(itp(k, x + d * w) * g for d, g in ((-1, .25), (0, .5), (1, .25)))
def car(L, W, top, belt, wheels, r, glass, pil, front=.72, rear=.72, roofw=.74, kind='car', det=True, sill=.24, steep=None):
    """top: silueta [(x od predku, výška)], belt: línia okien, glass: (začiatok čelného skla, koniec zadného), pil: stĺpiky"""
    m = M(); X = set(np.linspace(0, L, 46 if det else 13)) | {p for p, _ in top} | {glass[0], glass[1]} | {q for p in pil for q in p}
    if det:
        for wx in wheels: X |= {wx + (r + .055) * math.cos(a) for a in np.linspace(0, math.pi, 11)}
    X = sorted(x for x in X if 0 <= x <= L); X = [x for i, x in enumerate(X) if i == 0 or x - X[i - 1] > .012]; S = []; HW = W / 2
    def plan(x):      # zaoblenie nárazníkov v pôdoryse
        e = min(x / .55, (L - x) / .5, 1); return HW * ((front if x < L / 2 else rear) + (1 - (front if x < L / 2 else rear)) * math.sqrt(max(0, 1 - (1 - e) ** 2)))
    for x in X:
        w = plan(x); zt = smooth(top, x); zb = min(itp(belt, x), zt - .03); z0 = sill
        for wx in wheels:
            d = abs(x - wx); 
            if d < r + .056 and det: z0 = max(z0, r + math.sqrt(max(0, (r + .055) ** 2 - d * d)))
        z0 = max(z0, sill + .12 * max(0, 1 - min(x, L - x) / .35)); g = max(0, min(1, (zt - zb) / .42)); wr = w * (1 - (1 - roofw) * g); z0 = min(z0, zb - .1); mid = z0 + (zb - z0) * .55
        P = [(w * .97, z0), (w, z0 + (mid - z0) * .4), (w * 1.0, mid), (w * .985, zb - .07), (w * .95, zb), (w * .95 + (wr - w * .95) * .5, zb + (zt - zb) * .5), (wr + .01, zt - .075 * g - .015), (wr * .9, zt - .02 * g - .004), (wr * .55, zt), (0, zt + .012)]; S.append(P)
    gx = lambda a, b: glass[0] <= a and b <= glass[1]
    for i in range(len(X) - 1):
        a, b, A, B = X[i], X[i + 1], S[i], S[i + 1]; sl = abs(B[8][1] - A[8][1]) / max(b - a, 1e-3); hi = min(A[8][1] - A[4][1], B[8][1] - B[4][1]); c = (a + b) / 2
        for j in range(9):
            mt = 0
            if j in (4, 5) and gx(a, b) and max(A[8][1] - A[4][1], B[8][1] - B[4][1]) > .1 and not any(p <= c <= q for p, q in pil): mt = 1
            if j in (4, 5) and gx(a, b) and any(p <= c <= q for p, q in pil): mt = 2 if kind != 'van' else 0
            if j in (7, 8) and gx(a, b) and sl > .3 and hi > -.1 and (c < L * .5 or c > L * .7) and max(A[8][1], B[8][1]) - itp(belt, c) > .06: mt = 1
            if j == 0 and det and kind != 'lux': mt = 2
            for s in (1, -1): q = [(L / 2 - a, s * A[j][0], A[j][1]), (L / 2 - b, s * B[j][0], B[j][1]), (L / 2 - b, s * B[j + 1][0], B[j + 1][1]), (L / 2 - a, s * A[j + 1][0], A[j + 1][1])]; m.face(q[::-1] if s < 0 else q, mt)
    for k, d in ((0, 1), (-1, -1)):      # predné a zadné čelo
        P = S[k]; x = d * L / 2
        for j in range(9): q = [(x, -P[j][0], P[j][1]), (x, P[j][0], P[j][1]), (x, P[j + 1][0], P[j + 1][1]), (x, -P[j + 1][0], P[j + 1][1])]; m.face(q[::d], 0 if j else 2)
    m.box((0, 0, sill + .02), (L * .94, W * .8, .16), 7)
    for wx in wheels:
        for s in (1, -1): m.wheel(L / 2 - wx, s * (HW - .125), r, .22, det); m.box((L / 2 - wx, s * (HW - .3), r + .1), (r * 2 + .1, .5, r * 1.1), 7) if det else 0
    # svetlá, maska, značka, zrkadlá
    zh = itp(top, .12) - .1; zr = itp(belt, L - .1) - .1; fw = HW * front; rw = HW * rear
    for s in (1, -1):
        m.box((L / 2 - .09, s * fw * .8, zh - .02), (.24, fw * .42, .13), 4); m.box((-L / 2 + .07, s * rw * .84, zr - .04), (.18, rw * .4, .17 if kind != 'van' else .5), 5)
        if det: m.box((L / 2 - glass[0] - .42, s * (HW + .06), itp(belt, glass[0] + .4) + .07), (.12, .2, .13), 0); m.box((L / 2 - .05, s * fw * .75, sill + .14), (.12, .22, .07), 4); m.box((L / 2 - .32, s * (plan(.32) - .005), zh), (.12, .02, .05), 8)
    m.box((L / 2 + .0, 0, zh - .04), (.05, fw * 1.05, .16), 2); m.box((L / 2 + .015, 0, sill + .16), (.05, fw * 1.3, .13), 2); m.box((L / 2 + .035, 0, sill + .19), (.02, .52, .11), 6); m.box((-L / 2 - .015, 0, zr - .12 if kind != 'van' else .55), (.03, .52, .11), 6); m.box((-L / 2 - .0, 0, sill + .1), (.05, rw * 1.4, .13), 2)
    if det:
        m.box((L / 2 + .026, 0, zh + .015), (.02, fw * 1.0, .015), 3)
        for px in [(p + q) / 2 for p, q in pil[1:-1]] + [glass[0] + .32]:
            x = L / 2 - px
            for s in (1, -1): m.box((x, s * (HW * .994), sill + .42), (.012, .012, .56), 7)
        for px in [p for p, q in pil[1:-1]]:
            for s in (1, -1): m.box((L / 2 - px + .12, s * (HW + .004), itp(belt, px) - .13), (.17, .03, .028), 0)
    return m
def bus(L, W=2.55, H=3.05, wheels=(2.7, 8.6), front=True, rear=True, det=True, tram=False, doors=(1.0, 5.4, 9.0), r=.48, z0=.32):
    m = M(); n = 5 if det else 1; HW = W / 2; lo, hi = (1.05, 2.45) if not tram else (1.1, 2.75)
    def prof(x, z):      # mierne zošikmené čelo
        k = 0
        if front and x > L / 2 - .6: k = max(0, z - 1.0) * (.09 if not tram else .3)
        return x - k if front and x == L / 2 else x
    Xs = sorted({-L / 2, L / 2, *[v for w in wheels for v in (L / 2 - w - r - .08, L / 2 - w + r + .08)], *np.linspace(-L / 2, L / 2, max(2, int(L / 1.45)) if det else 2)}); Zs = [z0, .55, lo, hi, H - .16, H]
    wy = lambda z: HW if z < H - .1 else HW - .16
    for a, b in zip(Xs, Xs[1:]):
        c = (a + b) / 2; arch = any(abs(c - (L / 2 - w)) < r + .07 for w in wheels)
        for z1, z2 in zip(Zs, Zs[1:]):
            for s in (1, -1):
                dr = s < 0 and any(abs((L / 2 - c) - d - .6) < .72 for d in doors); mt = 1 if lo <= z1 < hi or dr and z1 < hi else 0; mt = 7 if arch and z2 <= .55 + .5 and z1 < lo - .4 else mt; mt = 0 if z1 >= hi else mt
                q = [(prof(a, z1), s * wy(z1), z1), (prof(b, z1), s * wy(z1), z1), (prof(b, z2), s * wy(z2), z2), (prof(a, z2), s * wy(z2), z2)]; m.face(q[::-1] if s > 0 else q, mt)
                if det and mt == 1: m.box((b, s * (HW + .002), (z1 + z2) / 2), (.07 if not dr else .05, .012, z2 - z1), 2)
        m.face([(prof(a, H), -HW + .16, H), (prof(b, H), -HW + .16, H), (prof(b, H), HW - .16, H), (prof(a, H), HW - .16, H)], 0)
    for d, on in ((1, front), (-1, rear)):
        x = d * L / 2
        for z1, z2 in zip(Zs, Zs[1:]):
            mt = 1 if lo <= z1 < hi and on or (on and d > 0 and z1 == .55 and tram is False and 0) else 0; mt = 2 if not on else mt; q = [(prof(x, z1), -wy(z1), z1), (prof(x, z1), wy(z1), z1), (prof(x, z2), wy(z2), z2), (prof(x, z2), -wy(z2), z2)]; m.face(q[::d], mt)
        if on:
            for s in (1, -1): m.box((x - d * .02, s * (HW - .3), .78), (.08, .36, .17), 4 if d > 0 else 5)
            m.box((x + d * .01, 0, .42), (.06, W * .96, .22), 2); m.box((prof(x, H - .28) if d > 0 else x, 0, H - .3), (.08, 1.5, .24), 9)
            if d > 0 and det: [m.box((x + .12, s * (HW + .1), 2.2), (.12, .1, .42), 2) for s in (1, -1)]
    for w in wheels:
        for s in (1, -1): m.wheel(L / 2 - w, s * (HW - .17), r, .28, det) if not tram else m.box((L / 2 - w, s * .55, .33), (1.7, .12, .5), 7)
    m.box((0, 0, z0 + .05), (L - .2, W - .3, .14), 7)
    if det: m.box((-L * .1, 0, H + .1), (min(3.0, L * .4), 1.6, .24), 6 if not tram else 7)
    return m
def merge(a, b, dx):
    for p, m, w in b.f: a.f.append((p + np.array([dx, 0, 0]), m, (w[0] + dx, w[1]) if w else None))
    return a
def loco(det=True):
    m = M(); m.box((.0, 0, .62), (3.9, 1.35, .3), 2); m.box((-.95, 0, 1.0), (1.7, 1.45, .75), 0); m.box((-.95, 0, 2.22), (2.0, 1.65, .09), 0)
    for x in (-1.75, -.15):
        for s in (1, -1): m.box((x, s * .68, 1.75), (.07, .07, .9), 0)
    m.box((-.14, 0, 1.68), (.03, 1.3, .6), 1); n = 14 if det else 7
    for a, b in zip(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, 2 * math.pi, n + 1)[1:]):
        c = lambda t, x, q=.46, z=1.22: (x, q * math.cos(t), z + q * math.sin(t)); m.face([c(a, -.1), c(a, 1.7), c(b, 1.7), c(b, -.1)][::-1], 0); m.face([(1.7, 0, 1.22), c(a, 1.7), c(b, 1.7)], 2); m.face([(1.3 + .13 * math.cos(a), .13 * math.sin(a), 1.6), (1.3 + .13 * math.cos(b), .13 * math.sin(b), 1.6), (1.3 + .17 * math.cos(b), .17 * math.sin(b), 2.25), (1.3 + .17 * math.cos(a), .17 * math.sin(a), 2.25)], 2)
    [m.wheel(x, s * .62, .33, .2, det) for x in (1.2, -1.2) for s in (1, -1)]; [m.box((1.78, s * .45, 1.0), (.1, .2, .2), 4) for s in (1, -1)]; return m
def wagon(det=True):
    m = M(); L = 5.2; m.box((0, 0, .55), (L, 1.5, .18), 2); m.box((0, 0, 2.3), (L + .1, 1.7, .1), 0)
    for s in (1, -1): m.box((0, s * .76, .86), (L, .06, .5), 0); [m.box((x, s * .76, 1.65), (.07, .07, 1.25), 0) for x in np.linspace(-L / 2 + .05, L / 2 - .05, 6)]
    for x in (-L / 2, L / 2): m.box((x, 0, 1.0), (.06, 1.55, .8), 0)
    [m.box((x, 0, .85), (.4, 1.4, .1), 6) for x in np.linspace(-2, 2, 5)]; [m.wheel(x, s * .62, .3, .2, det) for x in (1.6, -1.6) for s in (1, -1)]; return m
OCT = dict(L=4.69, W=1.83, top=[(0, .62), (.12, .74), (.5, .86), (1.25, .985), (2.05, 1.4), (2.6, 1.465), (3.6, 1.455), (4.15, 1.41), (4.52, 1.05), (4.69, .92)], belt=[(0, .7), (1.2, .92), (4.69, 1.0)], wheels=(.92, 3.6), r=.325, glass=(1.22, 4.55), pil=((1.2, 1.5), (2.55, 2.63), (3.5, 3.58), (4.42, 4.6)))
T = dict(
 combi=lambda d: car(**OCT, det=d),
 lift=lambda d: car(4.67, 1.82, [(0, .6), (.12, .72), (.5, .85), (1.25, .97), (2.05, 1.38), (2.6, 1.45), (3.2, 1.43), (4.2, 1.1), (4.55, 1.04), (4.67, .92)], [(0, .7), (1.2, .92), (4.67, .99)], (.92, 3.6), .325, (1.22, 4.25), ((1.2, 1.5), (2.55, 2.63), (3.5, 3.6), (3.85, 4.3)), det=d),
 hatch=lambda d: car(4.05, 1.76, [(0, .6), (.12, .74), (.45, .87), (1.05, 1.0), (1.8, 1.42), (2.3, 1.47), (3.3, 1.44), (3.72, 1.32), (3.97, 1.0), (4.05, .85)], [(0, .7), (1.05, .93), (4.05, 1.02)], (.8, 3.32), .31, (1.02, 3.98), ((1.0, 1.28), (2.3, 2.38), (3.2, 3.28), (3.62, 4.0)), det=d),
 suv=lambda d: car(4.4, 1.85, [(0, .72), (.12, .88), (.5, 1.0), (1.15, 1.1), (1.85, 1.55), (2.4, 1.63), (3.6, 1.6), (4.05, 1.46), (4.32, 1.12), (4.4, .98)], [(0, .82), (1.15, 1.05), (4.4, 1.14)], (.88, 3.52), .36, (1.12, 4.33), ((1.1, 1.4), (2.42, 2.5), (3.35, 3.43), (4.0, 4.34)), det=d, sill=.3),
 van=lambda d: car(4.95, 1.92, [(0, .8), (.1, .95), (.45, 1.08), (.8, 1.2), (1.55, 1.86), (2.0, 1.96), (4.7, 1.95), (4.9, 1.85), (4.95, 1.7)], [(0, .85), (.8, 1.14), (4.95, 1.16)], (.95, 3.95), .34, (.78, 4.8), ((.75, 1.0), (2.05, 2.2), (4.6, 4.8)), front=.8, rear=.94, roofw=.84, det=d, kind='van'),
 cargo=lambda d: car(5.7, 2.02, [(0, .9), (.1, 1.05), (.45, 1.2), (.75, 1.35), (1.5, 2.2), (1.95, 2.45), (5.5, 2.46), (5.66, 2.35), (5.7, 2.2)], [(0, .95), (.75, 1.25), (5.7, 1.25)], (.95, 4.5), .35, (.72, 2.1), ((.7, .95), (2.0, 2.1)), front=.82, rear=.95, roofw=.88, det=d, kind='van'),
 bus=lambda d: bus(12.0, wheels=(2.7, 8.9), doors=(.5, 5.0, 9.8), det=d), busA=lambda d: bus(10.3, wheels=(2.7, 8.4), doors=(.5, 5.0), rear=False, det=d), busB=lambda d: bus(7.2, wheels=(4.1,), doors=(1.2, 5.2), front=False, det=d),
 tramA=lambda d: bus(10.6, 2.5, 3.35, (2.6, 8.6), rear=False, det=d, tram=True, doors=(1.6, 5.6)), tramM=lambda d: bus(10.6, 2.5, 3.35, (2.6, 8.0), False, False, det=d, tram=True, doors=(2.5, 7)), tramB=lambda d: rot(bus(10.6, 2.5, 3.35, (2.6, 8.6), rear=False, det=d, tram=True, doors=(1.6, 5.6))), loco=loco, wagon=wagon)
def rot(m): m.f = [(p * np.array([-1, -1, 1]), t if t != 4 else 5, (-w[0], w[1]) if w else None) for p, t, w in m.f]; return m
def arrays(m):
    P, N, C, W, I = [], [], [], [], []; fn = []; at = collections.defaultdict(list)
    for i, (p, t, w) in enumerate(m.f):
        n = np.zeros(3)
        for a, b in zip(p, np.roll(p, -1, 0)): n += np.cross(a, b)
        l = np.linalg.norm(n); fn.append(n / l if l > 1e-10 else None)
        if fn[-1] is not None: [at[tuple(np.round(q, 3))].append(i) for q in p]
    for i, (p, t, w) in enumerate(m.f):
        if fn[i] is None: continue
        b = len(P)
        for q in p:
            n = sum(fn[j] * 1.0 for j in at[tuple(np.round(q, 3))] if fn[j] @ fn[i] > .75); n = n / np.linalg.norm(n); P.append((q[0], q[2], -q[1])); N.append((n[0], n[2], -n[1])); C.append(t); W.append((w[0], w[1]) if w else (0, -9))
        for k in range(1, len(p) - 1): I += [b, b + k + 1, b + k]      # Godot: predná strana v smere hodín
    return np.array(P, np.float32), np.array(N, np.float32), np.array(C, np.float32), np.array(W, np.float32), np.array(I, np.int32)
LEN = {}
with open(R + '/godot/cars.bin', 'wb') as F:
    J = {}
    for k, f in T.items():
        J[k] = []
        for d in (True, False):
            P, N, C, W, I = arrays(f(d)); J[k].append([F.tell(), len(P), len(I)]); [F.write(a.tobytes()) for a in (P, N, C, W, I)]
        J[k].append(round(float(P[:, 0].max() - P[:, 0].min()), 2))
json.dump(J, open(R + '/godot/cars.json', 'w')); print({k: (v[0][2] // 3, v[1][2] // 3, v[2]) for k, v in J.items()})
