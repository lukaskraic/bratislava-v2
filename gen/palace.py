"""Palác: fasády s otvormi, veže, strecha, vikiere, nádvorie. Výšky sú z DSM (z = m n. m. - 204,6)."""
import math
from lib import *

F = [8.6, 14.4, 20.8, 27.0]           # podlahy: prízemie (nádvorie), 1.-3. poschodie
EAVE, RIDGE = 32.2, 39.3
SW, SE, NE, NW = (-48.3, -34.95), (33.9, -39.6), (48.83, 18.39), (-35.71, 39.64)
Q = [SW, SE, NE, NW]                  # vonkajší obrys (CCW)
C = [(-25.0, -15.2), (24.6, -19.0), (30.9, 4.6), (-19.2, 17.3)]   # nádvorie (CCW)
CROWN = [(-49.7, -37.0), (-39.3, -37.7), (-38.1, -27.0), (-48.2, -26.0)]
T_OUT, T_IN = 1.6, 1.1                # hrúbky múrov

def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def O(u, z, w, h, a='flat', **k): return dict(u=u, z=z, w=w, h=h, a=a, **k)

# --- osi okien -------------------------------------------------------
def south():
    L = math.dist(SW, SE); x0 = SW[0]
    U = lambda x: (x - x0) / (SE[0] - SW[0]) * L
    ax = [-32.6, -23.8, -14.6, -5.9, 2.8, 10.6, 17.8, 26.2]
    ops = []
    for i, x in enumerate(ax):
        u = U(x)
        if i not in (2, 3, 4):
            ops.append(O(u, 8.55, 1.75, 3.5, 'seg', rise=.22, row=0, s='g'))
        ops += [O(u, 15.0, 1.75, 3.45, 'seg', rise=.22, row=1, s='h1'), O(u, 21.6, 1.75, 3.1, 'seg', rise=.22, row=2, s='h2'), O(u, 27.8, 1.75, 2.5, row=3, s='p')]
    ops.append(O(U(-37.4), 28.1, 1.2, 1.5, row=3, s='p', rows=2)); ops.append(O(U(-37.4), 9.3, 1.2, 1.4, row=0, s='p', rows=2))
    ops += [O(U(-14.6), 6.3, 2.5, 4.6, row=0, door=1, s='door'), O(U(2.8), 6.3, 2.5, 4.6, row=0, door=1, s='door'), O(U(-5.9), 6.3, 3.4, 5.3, 'round', row=0, door=1, s='gate')]
    return ops, U
def north():
    L = math.dist(NE, NW); ops = []
    for i in range(9):
        u = L * (.085 + .83 * i / 8)
        ops += [O(u, 21.7, 1.65, 2.9, row=2, s='h2'), O(u, 27.8, 1.65, 2.4, row=3, s='p')]
        if not 3.5 < i < 4.5: ops.append(O(u, 15.4, 1.65, 2.9, row=1, s='h1'))
        else: ops.append(O(u, 15.4, 1.65, 2.9, row=1, s='h1'))
    ops += [O(L * .028, 28.3, .9, 1.4, row=3, s='p', rows=2), O(L * .972, 28.3, .9, 1.4, row=3, s='p', rows=2)]
    return ops
def east():
    L = math.dist(SE, NE); ops = []
    for i, t in enumerate((.145, .29, .435, .575, .715, .855)):
        u = L * t
        ops += [O(u, 21.6, 1.75, 3.0, 'seg', rise=.22, row=2, s='h2'), O(u, 27.8, 1.75, 2.4, row=3, s='p')]
        ops.append(O(u, 13.4, 3.3, 6.0, row=1, s='modern') if i == 0 else O(u, 15.2, 1.75, 3.2, 'seg', rise=.22, row=1, s='h1'))
    ops += [O(L * .052, 28.4, .9, 1.3, row=3, s='p', rows=2), O(L * .945, 28.4, .9, 1.3, row=3, s='p', rows=2),
            O(L * .15, 9.2, 1.4, 1.9, row=0, s='p', rows=2), O(L * .225, 15.0, .55, 1.0, row=1, s='p', rows=1, cols=1), O(L * .87, 12.0, .7, .6, row=0, s='p', rows=1, cols=1)]
    return ops
def west():
    L = math.dist(NW, SW); ops = []
    for i in range(11):
        u = L * (.05 + .72 * i / 10)
        ops.append(O(u, 27.9, 1.3, 2.3, row=3, s='p'))
        if i % 2 == 0 or i in (5,): ops.append(O(u, 22.0, 1.4, 2.7, row=2, s='p'))
        if i in (1, 4, 6, 9): ops.append(O(u, 15.6, 1.4, 2.8, row=1, s='p'))
        if i in (2, 7): ops.append(O(u, 10.2, 1.0, 1.5, row=0, s='p', rows=2))
    return ops
def court_ops(k, L):
    """štyri podlažia; os 0..: dvere a prejazd pridáva volajúci"""
    n = {0: 10, 1: 5, 2: 10, 3: 7}[k]; ops = []
    for i in range(n):
        u = L * (i + .5) / n + (.5 if i % 3 == 0 else -.25 if i % 3 == 1 else 0)
        ops += [O(u, 9.9, 1.6, 2.5, row=0, s='c0', rows=3), O(u, 15.2, 1.7, 3.0, row=1, s='c1'), O(u, 21.7, 1.65, 2.7, row=2, s='c'), O(u, 27.9, 1.6, 2.4, row=3, s='c')]
    return ops

LIT = set()

def dress(mb, W, o, depth=.32, glass='glass'):
    """šambrána, parapet, nadokenná rímsa a výplň otvoru"""
    s = o.get('s', 'p'); w = o['w']; u, z0, z1 = o['u'], o['z'], o['z'] + o['h']
    if s in ('door', 'gate'):
        ring(mb, W, o, 0, .32, 0, .14, 'trim'); return
    if s == 'modern':
        ring(mb, W, o, -.12, 0.05, -.1, .1, 'metal_dark'); mb.poly([W.P(a, b, .02) for a, b in outline(o)], 'glass_blue')
        wbox(mb, W, u - .7, u + .7, z0 + .8, z0 + 3.9, .03, .06, 'metal_dark'); return
    ring(mb, W, o, 0, .2, 0, .06, 'trim')
    wbox(mb, W, u - w / 2 - .3, u + w / 2 + .3, z0 - .2, z0 - .02, 0, .17, 'trim')
    if s in ('h1', 'h2', 'c1'):
        a = W.P(u - w / 2 - .42, z1 + .32); b = W.P(u + w / 2 + .42, z1 + .32)
        mb.sweep([a, b], [(0, 0), (.08, 0), (.1, .08), (.2, .13), (.24, .2), (.24, .25), (0, .31)], 'trim')
    window(mb, W, o, -depth, glass, 'win_wood', o.get('cols', 2 if w > 1 else 1), o.get('rows', 4 if o['h'] > 2.8 else 3))

def quoins(mb, W, u0, sgn, z0, z1, mt='quoin', w0=2.2, w1=1.5, h=.62, off=.09):
    z, k = z0, 0
    while z < z1 - .2:
        w = w0 if k % 2 else w1
        a, b = (u0, u0 + sgn * w) if sgn > 0 else (u0 + sgn * w, u0)
        wbox(mb, W, a, b, z + .03, min(z + h, z1) - .03, -.02, off * (.75 + .5 * ((k * 7919) % 5) / 5), mt)
        z += h; k += 1

def facade(mb, k, ops, z0, base, win, mt='facade'):
    W = Wall(Q[k], Q[(k + 1) % 4]); 
    plate(mb, W, z0, EAVE, ops, mt, u0=8.8 if k == 0 else 0, u1=W.L - 8.7 if k == 3 else None)      # nárožie vypĺňa Korunná veža
    for o in ops:
        o.setdefault('dep', .32)
        reveal(mb, W, o, 0, -T_OUT, 'plaster_in' if o['s'] not in ('door', 'gate') else 'trim', None)
        dress(win, W, o, .34)
    # hlavná rímsa a kordónová rímsa
    return W

def tower_top(mb, sq, z0, zc, zd, zt, seg_mt='facade', scale=.96):
    """štvorcový nadstavec s frontónmi, osemboký tambur s okulmi, ihlan. sq CCW"""
    cx = sum(p[0] for p in sq) / 4; cy = sum(p[1] for p in sq) / 4
    for i in range(4):
        W = Wall(sq[i], sq[(i + 1) % 4])
        ops = [O(W.L / 2, zc - 3.2, .8, 1.3, row=1, s='p', rows=2, cols=1), O(W.L / 2, z0 + 1.6, .8, 1.3, row=0, s='p', rows=2, cols=1)] if zc - z0 > 6 else [O(W.L / 2, (z0 + zc) / 2 - .6, .8, 1.3, row=0, s='p', rows=2, cols=1)]
        if seg_mt == 'crown': ops = []
        plate(mb, W, z0, zc, ops, 'facade')
        for o in ops:
            reveal(mb, W, o, 0, -.5, 'trim'); dress(mb, W, o, .2, 'glass_dark')
        if seg_mt != 'crown':
            for a, b in ((.1, .75), (W.L - .75, W.L - .1)): wbox(mb, W, a, b, z0 + .3, zc - .1, 0, .1, 'trim')
        # frontón
        g = 1.5; m = W.L / 2
        mb.poly([W.P(0, zc, .02), W.P(W.L, zc, .02), W.P(m, zc + g, .02)], 'facade')
        for a, b in (((-.35, zc), (m, zc + g + .1)), ((m, zc + g + .1), (W.L + .35, zc))):
            A = [W.P(*a, .02), W.P(*b, .02), W.P(b[0], b[1] + .32, .02), W.P(a[0], a[1] + .32, .02)]; B = [W.P(*a, .42), W.P(*b, .42), W.P(b[0], b[1] + .32, .42), W.P(a[0], a[1] + .32, .42)]
            mb.face(B, 'trim'); mb.quad(A[0], A[1], B[1], B[0], 'trim'); mb.quad(B[3], B[2], A[2], A[3], 'roof_metal')
        for a, b in (((-.35, zc + .32), (m, zc + g + .42)), ((m, zc + g + .42), (W.L + .35, zc + .32))):
            p = lerp(sq[i], sq[(i + 1) % 4], .5); q = lambda u, z: V((cx + (W.P(u, z).x - cx) * .55, cy + (W.P(u, z).y - cy) * .55, z + .25))
            mb.quad(W.P(*a, .42), W.P(*b, .42), q(*b), q(*a), 'roof_metal')
    mb.sweep([(p[0], p[1], zc - .55) for p in sq], [(0, 0), (.1, .06), (.14, .2), (.34, .32), (.4, .55), (0, .6)], 'trim', closed=True)
    half = min(math.dist(sq[0], sq[1]), math.dist(sq[1], sq[2])) / 2 * scale
    a0 = math.atan2(sq[1][1] - sq[0][1], sq[1][0] - sq[0][0]); r = half / math.cos(math.pi / 8)
    oc = [(cx + r * math.cos(a0 + math.pi / 8 + k * math.pi / 4), cy + r * math.sin(a0 + math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    zb = zc + .3
    for i in range(8):
        W = Wall(oc[i], oc[(i + 1) % 8]); zc2 = (zc + 1.6 + zd) / 2 + .1; rr = .42 if half < 4 else .55
        circ = [(W.L / 2 + rr * math.cos(2 * math.pi * k / 16), zc2 + rr * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        rect = [(0, zb), (W.L, zb), (W.L, zd), (0, zd)]
        mb.poly([W.P(*p) for p in rect], 'facade', [[W.P(*p) for p in circ]], rect + circ)
        mb.poly([W.P(*p, -.25) for p in circ], 'glass_dark')
        for k in range(16):
            p, q = circ[k], circ[(k + 1) % 16]; mb.quad(W.P(*q), W.P(*p), W.P(*p, -.25), W.P(*q, -.25), 'trim')
            e = 1.25; P = lambda s, f, o: W.P(W.L / 2 + (s[0] - W.L / 2) * f, zc2 + (s[1] - zc2) * f, o)
            mb.quad(P(p, e, .06), P(q, e, .06), P(q, 1, .06), P(p, 1, .06), 'trim'); mb.quad(P(q, e, 0), P(p, e, 0), P(p, e, .06), P(q, e, .06), 'trim')
        for a, b in ((.04, .3), (W.L - .3, W.L - .04)): wbox(mb, W, a, b, zb, zd - .3, 0, .07, 'trim')
    mb.sweep([(p[0], p[1], zd - .5) for p in oc], [(0, 0), (.08, .05), (.12, .2), (.3, .3), (.36, .5), (0, .52)], 'trim', closed=True)
    ro = ring_poly(oc, .5)
    for i in range(8):
        a, b = ro[i], ro[(i + 1) % 8]; L = math.dist(a, b); H = math.hypot(zt - zd, half)
        A, B = (a[0], a[1], zd - .02), (b[0], b[1], zd - .02)
        A2, B2 = lerp(a, (cx, cy), .22), lerp(b, (cx, cy), .22); zk = zd + (zt - zd) * .16
        mb.face([A, B, (*B2, zk), (*A2, zk)], 'roof', [(0, 0), (L, 0), (L * .89, H * .22), (L * .11, H * .22)])
        mb.face([(*A2, zk), (*B2, zk), (cx, cy, zt)], 'roof', [(L * .11, H * .22), (L * .89, H * .22), (L / 2, H)])
        mb.tube([(*A[:2], zd), (*A2, zk + .03), (cx, cy, zt + .03)], .07, 'roof_ridge', 6)
        mb.face([(*oc[i], zd - .02), (*oc[(i + 1) % 8], zd - .02), B, A][::-1], 'trim')
    mb.lathe((cx, cy, zt - .1), [(.09, 0), (.09, .3), (.24, .45), (.24, .6), (.05, .8), (.03, 2.2), (0, 2.3)], 'gold', 10)
    return cx, cy

def dormer(mb, base, nd, slope, arched=True, w=1.5, h=1.55):
    """base = bod na streche v rovine čela, nd = smer von, slope = tan sklonu strechy"""
    sd = V((-nd.y, nd.x, 0)); b = V(base)
    W = Wall(b - sd * (w / 2 + .3), b + sd * (w / 2 + .3)); z0 = b.z - .15
    o = O(W.L / 2, b.z + .35, .95, 1.05, 'seg' if arched else 'flat', rise=.2, s='p')
    top = z0 + h + .25
    prof = [(0, z0), (W.L, z0), (W.L, top)] + ([(W.L * (1 - k / 10), top + .42 * math.sin(math.pi * k / 10)) for k in range(1, 10)] if arched else [(W.L / 2, top + .62)]) + [(0, top)]
    hole = outline(o); mb.poly([W.P(*p) for p in prof], 'trim', [[W.P(*p) for p in hole]], prof + hole)
    reveal(mb, W, o, 0, -.25, 'trim'); window(mb, W, o, -.12, 'glass_dark', 'win_wood', 2, 2, .05, both=False)
    back = lambda u, z: W.P(u, z, -max(.05, (z - z0) / slope))
    k = len(prof)
    mb.quad(W.P(0, z0), W.P(0, top), back(0, top), back(0, z0), 'trim'); mb.quad(W.P(W.L, top), W.P(W.L, z0), back(W.L, z0), back(W.L, top), 'trim')
    ro = prof[2:]
    for p, q in zip(ro, ro[1:]):
        e = lambda s: (W.L / 2 + (s[0] - W.L / 2) * 1.12, s[1] + .07)
        p2, q2 = e(p), e(q); mb.quad(W.P(*p2, .16), W.P(*q2, .16), W.P(*q2, -(q[1] - z0) / slope - .1) , W.P(*p2, -(p[1] - z0) / slope - .1), 'roof')
        mb.quad(W.P(*p, .16), W.P(*q, .16), W.P(*q2, .16), W.P(*p2, .16), 'trim')

def chimney(mb, c, z0, z1, rot):
    mb.box((c[0], c[1], z0), (1.25, .8, z1 - z0), 'facade', rot); mb.box((c[0], c[1], z1), (1.5, 1.05, .22), 'trim', rot)
    mb.box((c[0], c[1], z1 + .22), (1.0, .55, .35), 'facade', rot); mb.box((c[0], c[1], z1 + .57), (1.4, .95, .12), 'roof_ridge', rot)

def roof(mb):
    R = [lerp(q, c, .47) for q, c in zip(Q, C)]; Qo = ring_poly(Q, .75); Co = ring_poly(C, -.6)
    for i in range(4):
        j = (i + 1) % 4
        for a, b, flip in ((Qo[i], Qo[j], 0), (Co[j], Co[i], 0)):
            ra, rb = (R[i], R[j]) if a is Qo[i] or a == Qo[i] else (R[j], R[i])
            W = Wall(a, b); H = lambda p: -((p[0] - W.p0.x) * W.n.x + (p[1] - W.p0.y) * W.n.y)
            da, db = H(ra), H(rb); L = math.hypot((da + db) / 2, RIDGE - EAVE); ua = (V((*ra, 0)) - W.p0).dot(W.d); ub = (V((*rb, 0)) - W.p0).dot(W.d)
            mb.face([(*a, EAVE + .02), (*b, EAVE + .02), (*rb, RIDGE), (*ra, RIDGE)], 'roof', [(0, 0), (W.L, 0), (ub, L), (ua, L)])
            out = a == Qo[i]; sl = (RIDGE - EAVE) / ((da + db) / 2)
            n = {0: 8, 1: 6, 2: 8, 3: 8}[i] if out else {0: 9, 1: 5, 2: 9, 3: 7}[i]; back = 2.6
            for k in range(n):
                t = (k + .75) / (n + .5); u = W.L * (.09 + .82 * (k + .5) / n) if out else ua + (ub - ua) * t
                p = W.P(u, EAVE + back * sl, -back); dormer(mb, p, W.n, sl, out)
            if not out:
                for k in range(max(2, n // 2)):
                    u = ua + (ub - ua) * (k + .6) / max(2, n // 2); p = W.P(u, 0, -(da + db) / 2 * .62); chimney(mb, p, EAVE + 2, RIDGE + .7, math.atan2(W.d.y, W.d.x))
            # odkvapový žľab
            mb.sweep([(*a, EAVE - .02), (*b, EAVE - .02)], [(-.1, 0), (.06, -.08), (.16, 0), (.16, .06)], 'roof_metal')
        mb.tube([(*R[i], RIDGE + .06), (*R[j], RIDGE + .06)], .13, 'roof_ridge', 6)
        mb.tube([(*Qo[i], EAVE + .08), (*R[i], RIDGE + .06)], .12, 'roof_ridge', 6)
    # podhľad pod presahom
    for P, d in ((Q, .75), (C, -.6)):
        E = ring_poly(P, d)
        for i in range(4):
            j = (i + 1) % 4; f = [(*P[i], EAVE - .02), (*P[j], EAVE - .02), (*E[j], EAVE - .02), (*E[i], EAVE - .02)]
            mb.face(f[::-1] if d > 0 else f, 'trim')

CORNICE = [(0, 0), (.12, .05), (.16, .25), (.3, .32), (.34, .5), (.55, .62), (.62, .85), (.62, .9), (0, .92)]
STRING = [(0, 0), (.09, .04), (.12, .14), (.07, .2), (0, .24)]

def gothic(mb, W, u, z):
    """odkryté gotické okno s kružbou vľavo od predposlednej osi"""
    o = O(u, z, 1.55, 4.2, 'round'); mb.poly([W.P(a, b, .015) for a, b in outline(o, .45)], 'sandstone'); ring(mb, W, o, .1, .35, 0, .12, 'sandstone'); ring(mb, W, o, -.12, .1, 0, .07, 'sandstone')
    mb.poly([W.P(a, b, .02) for a, b in outline(o, -.12)], 'plaster_in'); wbox(mb, W, u - .07, u + .07, z, z + 2.9, .02, .1, 'sandstone')
    for s in (-.34, .34): ring(mb, W, O(u + s, z + .02, .55, 2.75, 'round'), -.06, .04, .02, .1, 'sandstone')
    c = [(u + .3 * math.cos(k * math.pi / 8), z + 3.35 + .3 * math.sin(k * math.pi / 8)) for k in range(17)]; mb.tube([W.P(a, b, .07) for a, b in c], .06, 'sandstone', 6)

def balusters(mb, a, b, h=.95, mt='trim', step=.34, solid=None):
    """balustráda medzi bodmi a, b (3D)"""
    a, b = V(a), V(b); d = b - a; L = math.hypot(d.x, d.y); n = max(1, int(L / step)); r = math.atan2(d.y, d.x)
    def rail(z0, z1, w):
        s = V((-d.y, d.x, 0)).normalized() * w / 2; up0, up1 = V((0, 0, z0)), V((0, 0, z1))
        p = [a - s + up0, a + s + up0, b + s + up0, b - s + up0, a - s + up1, a + s + up1, b + s + up1, b - s + up1]
        for q in ((0, 1, 2, 3), (7, 6, 5, 4), (3, 7, 4, 0), (1, 5, 6, 2), (0, 4, 5, 1), (2, 6, 7, 3)): mb.face([p[i] for i in q], mt)
    rail(0, .14, .3); rail(h - .14, h, .32)
    for k in range(n):
        p = a + d * ((k + .5) / n); mb.lathe((p.x, p.y, p.z + .14), [(.075, 0), (.075, .05), (.045, .09), (.085, .26), (.05, .5), (.045, h - .4), (.075, h - .33), (.075, h - .28)], mt, 8)

def trophy(mb, c, rot, s=1.0):
    """barokové trofeje: pancier, prilba, štíty, zástavy"""
    M = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4); t = MB()
    t.box((0, 0, 0), (2.2, .8, .22), 'statue')
    t.lathe((0, 0, .2), [(.3, 0), (.38, .25), (.33, .55), (.42, .85), (.3, 1.05), (.12, 1.12), (.11, 1.2)], 'statue', 14, sy=.75)
    t.lathe((0, 0, 1.4), [(.14, 0), (.2, .12), (.2, .3), (.1, .44), (0, .48)], 'statue', 12); t.lathe((0, 0, 1.8), [(.03, 0), (.14, .12), (.1, .3), (0, .38)], 'statue', 8, sy=1.6, sx=.6)
    for x in (-1, 1):
        t.lathe((x * .62, .12, .62), [(0, -.4), (.3, -.25), (.38, 0), (.3, .25), (0, .4)], 'statue', 12, sy=.3)
        for k, an in enumerate((22, 40, 58)):
            a = math.radians(an); L = 1.75 - k * .25; p = V((x * .25, -.1 - k * .06, .35)); q = p + V((x * math.sin(a) * L, 0, math.cos(a) * L)); t.tube([p, q], [.035, .025], 'statue', 6)
            t.lathe(tuple(q), [(.05, 0), (.07, .06), (0, .28)], 'statue', 6)
            if k < 2:
                e = V((x * math.cos(a), 0, -math.sin(a))); u, v = q - (q - p) * .08, q - (q - p) * .55
                for m in range(5): 
                    f = lambda i, w: (u + (v - u) * w) + e * (.12 * i) + V((0, .06 * math.sin(i * 1.7), -.05 * i))
                    t.quad(f(m, 0), f(m + 1, 0), f(m + 1, 1), f(m, 1), 'statue'); t.quad(f(m, 1), f(m + 1, 1), f(m + 1, 0), f(m, 0), 'statue')
        t.tube([(x * .2, .3, .3), (x * 1.15, .35, .28)], [.1, .13], 'statue', 10)
    mb.merge(t, M)

def build():
    """vracia (exteriér, okná). Interiérové povrchy robí interior.py"""
    mb, win = MB(), MB()
    S, U = south(); allops = [S, east(), north(), west()]
    Ws = []
    for k, ops in enumerate(allops):
        z0 = {0: 5.6, 1: -.5, 2: -3, 3: -3}[k]
        Ws.append(facade(mb, k, ops, z0, 0, win))
    for i, W in enumerate(Ws):
        a, b = Q[i], Q[(i + 1) % 4]
        mb.sweep([(*a, EAVE - .92), (*b, EAVE - .92)], CORNICE, 'trim')
        if i == 0: mb.sweep([(*lerp(a, b, .13), 13.35), (*b, 13.35)], STRING, 'trim'); [mb.sweep([(*W.P(u0, 0).xy, 5.6), (*W.P(u1, 0).xy, 5.6)], [(0, 0), (.12, 0), (.12, 1.5), (.05, 1.6), (0, 1.62)], 'trim') for u0, u1 in ((W.L * .13, U(-15.85)), (U(-13.35), U(-7.6)), (U(-4.2), U(1.55)), (U(4.05), W.L))]
    W = Ws[0]
    # rizalit: pilastre, balkón, portály
    for x in (-19.6, -10.4, -1.4, 7.4):
        u = U(x)
        wbox(mb, W, u - .75, u + .75, 13.6, 30.9, 0, .16, 'facade'); wbox(mb, W, u - .5, u + .5, 14.4, 30.2, .16, .24, 'trim'); wbox(mb, W, u - .85, u + .85, 13.35, 14.1, 0, .3, 'trim'); wbox(mb, W, u - .85, u + .85, 30.4, 31.1, 0, .32, 'trim')
        wbox(mb, W, u - .8, u + .8, 5.6, 13.3, 0, .28, 'facade')
        for z in range(9): wbox(mb, W, u - .82, u + .82, 7.0 + z * .68, 7.0 + z * .68 + .56, .28, .36, 'trim')
    ua, ub = U(-19.9), U(7.7)
    wbox(mb, W, ua, ub, 13.05, 13.4, 0, 1.75, 'trim'); wbox(mb, W, ua + .1, ub - .1, 12.8, 13.05, 0, 1.4, 'trim')
    for u in [ua + .7 + (ub - ua - 1.4) * k / 9 for k in range(10)]:
        mb.sweep([W.P(u - .22, 11.6), W.P(u + .22, 11.6)], [(0, 0), (.35, .15), (.55, .6), (1.2, .85), (1.3, 1.2), (0, 1.2)], 'trim')
    zz = 13.4; seg = 9
    for k in range(seg):
        p, q = ua + .2 + (ub - ua - .4) * k / seg, ua + .2 + (ub - ua - .4) * (k + 1) / seg
        balusters(mb, W.P(p + .2, zz, 1.55), W.P(q - .2, zz, 1.55)); wbox(mb, W, q - .2, q + .2, zz, zz + 1.02, 1.36, 1.74, 'trim')
    wbox(mb, W, ua, ua + .4, zz, zz + 1.02, 1.36, 1.74, 'trim')
    for u in (ua + .2, ub - .2): balusters(mb, W.P(u, zz, .05), W.P(u, zz, 1.4))
    for x in (-14.6, 2.8): # zatvorené dvere s krídlami
        u = U(x); wbox(mb, W, u - 1.25, u + 1.25, 6.4, 10.9, -.5, -.38, 'door_red')
        for s in (-1, 1):
            for z0, z1 in ((6.8, 8.2), (8.45, 10.55)): wbox(mb, W, u + s * .63 - .42, u + s * .63 + .42, z0, z1, -.38, -.33, 'door_red')
    gothic(mb, W, U(16.1), 21.2)
    # nárožia
    quoins(mb, Ws[0], Ws[0].L, -1, 6.4, 26); quoins(mb, Ws[1], 0, 1, .8, 27); quoins(mb, Ws[1], Ws[1].L, -1, .2, 26); quoins(mb, Ws[2], 0, 1, .2, 26.5); quoins(mb, Ws[2], Ws[2].L, -1, -2, 26); quoins(mb, Ws[3], 0, 1, -2, 26)
    # Korunná veža od zeme
    for i in range(4):
        w = Wall(CROWN[i], CROWN[(i + 1) % 4]); zb = -2.0; ops = []
        if i in (0, 3):
            ops = [O(w.L * .42, z, .8, 1.3, row=n, s='p', rows=2, cols=1) for n, z in enumerate((10.5, 16.2, 21.5, 27, 32.6, 37.5))]
        if i == 2: ops = [O(w.L * .5, 8.6, 9.0, 5.3, row=0, door=1, s='void')]     # vnútorný múr veže: dvere do klenotnice rieši interiér
        plate(mb, w, zb if i != 1 and i != 2 else 6, 41.6, ops, 'facade')
        if i == 2: ops = []
        for o in ops: reveal(mb, w, o, 0, -.6, 'trim'); dress(mb, w, o, .3, 'glass_dark')
        if i in (0, 3): quoins(mb, w, 0, 1, -1.5 if i else 6.4, 35, w0=1.7, w1=1.1); quoins(mb, w, w.L, -1, -1.5, 35, w0=1.7, w1=1.1)
        if i == 1: quoins(mb, w, 0, 1, 6.4, 35, w0=1.5, w1=1)
    tower_top(mb, CROWN, 41.6, 42.4, 47.2, 55.6, 'crown', .97)
    # malé veže nad nárožiami
    s = 7.0
    for k in (1, 2, 3):
        a = V((*Q[k], 0)); d1 = (V((*Q[(k + 1) % 4], 0)) - a).normalized(); d0 = (V((*Q[k - 1], 0)) - a).normalized()
        sq = [a, a + d1 * s, a + d1 * s + d0 * s, a + d0 * s]
        tower_top(mb, [(p.x, p.y) for p in sq], EAVE - .1, 41.0, 46.0, 51.3)
    roof(mb)
    # nádvorné fasády
    gates = []
    for k in range(4):
        a, b = C[(k + 1) % 4], C[k]          # von = do nádvoria
        W = Wall(a, b); ops = court_ops(k, W.L)
        if k == 0:                          # južné krídlo: prejazd oproti bráne
            g = W.L - (U(-5.9) - U(-25.0)) ; ops = [o for o in ops if not (o['row'] == 0 and abs(o['u'] - g) < 3.4)]; ops.append(O(g, 8.6, 3.4, 4.4, 'round', row=0, door=1, s='gate'))
        dr = {1: [W.L * .5], 2: [W.L * .3, W.L * .72], 3: [W.L * .5]}.get(k, [])
        for d in dr:
            ops = [o for o in ops if not (o['row'] == 0 and abs(o['u'] - d) < 1.9)]; ops.append(O(d, 8.6, 1.7, 2.9, row=0, door=1, s='door'))
        plate(mb, W, 8.0, EAVE, ops, 'facade')
        for o in ops:
            reveal(mb, W, o, 0, -T_IN, 'trim' if o.get('door') else 'plaster_in'); dress(win, W, o, .25)
        mb.sweep([(*a, EAVE - .6), (*b, EAVE - .6)], [(p[0] * .7, p[1] * .65) for p in CORNICE], 'trim')
        for z in (13.6, 20.0, 26.3): mb.sweep([(*a, z), (*b, z)], STRING, 'trim')
        mb.sweep([(*a, 8.6), (*b, 8.6)], [(0, 0), (.07, 0), (.07, .7), (0, .75)], 'trim') if False else None
        gates.append((W, ops))
    # dlažba nádvoria
    mb.poly([(p[0], p[1], 8.6) for p in C], 'setts')
    # studňa
    c = (19.3, -8.5); mb.lathe((*c, 8.6), [(1.25, 0), (1.25, .75), (1.32, .8), (1.32, .95), (.95, .95), (.95, 0)], 'sandstone', 28, smooth=False); mb.lathe((*c, 9.3), [(.95, 0), (0, .02)][::-1], 'black', 20)
    for a in range(8):
        t = a * math.pi / 8; mb.tube([(c[0] + math.cos(t) * .98, c[1] + math.sin(t) * .98, 9.5), (c[0] - math.cos(t) * .98, c[1] - math.sin(t) * .98, 9.5)], .015, 'metal_dark', 4)
    return mb, win, Ws, gates, allops, U
