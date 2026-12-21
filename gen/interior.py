"""Interiér: miestnosti dookola nádvoria (suterén, prízemie, 1.-3. poschodie), čestné schodisko, výzdoba, exponáty, svietidlá.
Pôdorys priečok je odhad (verejný plán nie je); okná, dvere a hrúbky múrov sedia s fasádami."""
import math, random, os, json, glob
from lib import *
import palace
from palace import Q, C, CROWN, F, T_OUT, T_IN
R_ = random.Random(4); ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICS = sorted(os.path.basename(p)[:-4] for p in glob.glob(ROOT + '/assets/paintings/*.jpg')); ROOMS = []; DOORS = []; PROPS = []; LAMPS = []; WINL = []; COL = MB(); PALOPS = []; pic_i = [0]

class Ln:
    def __init__(s, a, b, off=0.0):
        d = V((b[0] - a[0], b[1] - a[1])).normalized(); n = V((d.y, -d.x)); s.p = V(a[:2]) + n * off; s.d = d; s.n = n
    def sh(s, o): return Ln(s.p + s.n * o, s.p + s.n * o + s.d)
def X(a, b):
    k = a.d.x * b.d.y - a.d.y * b.d.x; w = b.p - a.p; t = (w.x * b.d.y - w.y * b.d.x) / k; p = a.p + a.d * t; return (p.x, p.y)
OUT = [Ln(Q[k], Q[(k + 1) % 4], -T_OUT) for k in range(4)]; INN = [Ln(C[k], C[(k + 1) % 4], T_IN) for k in range(4)]
def cut(k, u):
    a = V(Q[k]); d = OUT[k].d; p = a + d * u; return Ln(p, p + V((-d.y, d.x)))      # smer dnu, vpravo je +u
def strip(k, a, b): return [X(OUT[k], a), X(OUT[k], b), X(INN[k], b), X(INN[k], a)]

class Room:
    def __init__(s, key, name, poly, zf, h, style, **k):
        s.key, s.name, s.poly, s.zf, s.h, s.style, s.k = key, name, [tuple(p) for p in poly], zf, h, style, k; s.A, s.D = MB(), MB(); s.zt = zf + h; s.E = []
        for i in range(4): s.E.append(dict(W=Wall(s.poly[(i + 1) % 4], s.poly[i]), ops=[]))
        s.c = V((sum(p[0] for p in s.poly) / 4, sum(p[1] for p in s.poly) / 4)); ROOMS.append(s)
        for PW, ops, T in PALOPS:
            for o in ops:
                if o.get('s') == 'modern' or (o.get('door') and o['s'] == 'door' and T == T_OUT): continue
                c = PW.P(o['u'], 0, -T)
                for e in s.E:
                    W = e['W']; r = c - W.p0; u = r.dot(W.d)
                    if abs(r.dot(W.n)) < .25 and abs(W.d.dot(PW.d)) > .99 and o['w'] / 2 + .05 < u < W.L - o['w'] / 2 - .05:
                        z0 = max(o['z'], zf); z1 = o['z'] + o['h']
                        if o['z'] > s.zt - .6 or z1 < zf + .8: continue
                        n = dict(o, u=u, z=z0, h=min(z1, s.zt - .05) - z0, win=not o.get('door')); n['row'] = o['row']; e['ops'].append(n)
                        if n['win']: WINL.append((PW.P(o['u'], o['z'] + o['h'] / 2, -.45), -PW.n, o['w'], o['h'], T == T_OUT))
                        else: s.A.quad(W.P(u + o['w'] / 2, z0, 0), W.P(u + o['w'] / 2, z0, -T), W.P(u - o['w'] / 2, z0, -T), W.P(u - o['w'] / 2, z0, 0), 'marble')
    def M(s, a, b):
        p = s.poly; x = lambda i: (1 - b) * ((1 - a) * p[0][i] + a * p[1][i]) + b * ((1 - a) * p[3][i] + a * p[2][i]); return V((x(0), x(1), 0))
    def size(s): return math.dist(s.poly[0], s.poly[1]), math.dist(s.poly[1], s.poly[2])
    def free(s, i, z0, z1, m=.3):
        e = s.E[i]; b = sorted((o['u'] - o['w'] / 2 - m - (o['w'] * .5 if o.get('leaf') else 0), o['u'] + o['w'] / 2 + m + (o['w'] * .5 if o.get('leaf') else 0)) for o in e['ops'] if o['z'] < z1 and o['z'] + o['h'] > z0); r = []; u = .15
        for p, q in b:
            if p > u: r.append((u, p))
            u = max(u, q)
        if u < e['W'].L - .15: r.append((u, e['W'].L - .15))
        return r

def door(a, b, f, w=1.5, h=2.6, z=None, leaf=None):
    z = a.zf if z is None else z; best = None
    for i, ea in enumerate(a.E):
        for j, eb in enumerate(b.E):
            A, B = ea['W'], eb['W']
            if A.n.dot(B.n) > -.97: continue
            g = -(B.p0 - A.p0).dot(A.n)
            if not 0 < g < 3: continue
            t = sorted(((B.p0 - A.p0).dot(A.d), (B.P(B.L, 0) - A.p0).dot(A.d))); lo, hi = max(0, t[0]), min(A.L, t[1])
            if best is None or hi - lo > best[0]: best = (hi - lo, ea, eb, g, lo, hi)
    L, ea, eb, g, lo, hi = best; A, B = ea['W'], eb['W']; m = w / 2 + .25; lo += m; hi -= m
    if (A.P(lo, 0) - V((5, 0, 0))).length < (A.P(hi, 0) - V((5, 0, 0))).length: lo, hi = hi, lo
    u = lo + (hi - lo) * f; c = A.P(u, 0); ub = (c - B.p0).dot(B.d); row = round((z - 8.6) / 6.1); arch = 'round' if a.style in ('vault', 'brick') else 'flat'
    for e, uu, l in ((ea, u, leaf == 'a'), (eb, ub, leaf == 'b')): e['ops'].append(dict(u=uu, z=z, w=w, h=h, a=arch, row=row, door=1, leaf=l, win=False))
    o = ea['ops'][-1]; g2 = -(B.P(ub, 0) - A.p0).dot(A.n); mt = 'white_wood' if a.style == 'salon' else 'brick' if a.style == 'brick' else 'plaster_in'
    reveal(a.A, A, o, 0, -g2, mt); a.A.quad(A.P(u + w / 2, z), A.P(u + w / 2, z, -g2), A.P(u - w / 2, z, -g2), A.P(u - w / 2, z), 'marble'); DOORS.append((a.key, b.key, tuple(A.P(u, z, 1.0)), tuple(A.P(u, z, -g2 - 1.0))))

def walls(r, mt, z0=None, z1=None):
    for e in r.E: plate(r.A, e['W'], r.zf if z0 is None else z0, r.zt if z1 is None else z1, e['ops'], mt)
def flat(r, z, mt, up=True): p = [(q[0], q[1], z) for q in r.poly]; r.A.poly(p if up else p[::-1], mt)
def vault(r, zs, rise, nu, nv, mt, barrel=False, n=10):
    def H(a, b):
        f = lambda t: math.sqrt(max(0, 1 - (2 * t - 1) ** 2)); return zs + rise * (f(b) if barrel else max(f(a), f(b)))
    Lu, Lv = r.size(); T = lambda i: (1 - math.cos(math.pi * i / n)) / 2
    for i in range(nu):
        for j in range(nv):
            for a in range(n):
                for b in range(n):
                    P = []; UV = []
                    for x, y in ((a, b), (a, b + 1), (a + 1, b + 1), (a + 1, b)):
                        s, t = T(x), T(y); p = r.M((i + s) / nu, (j + t) / nv); p.z = H(s, t); P.append(p); UV.append(((i + s) / nu * Lu, (j + t) / nv * Lv + p.z))
                    r.A.face(P, mt, UV, True)
    if nu * nv > 1:
        for i in range(nu + 1):
            for j in range(nv + 1):
                inn = 0 < i < nu and 0 < j < nv; p = r.M(min(max(i / nu, .012), .988), min(max(j / nv, .015), .985)); ang = math.atan2(*(V(r.poly[1]) - V(r.poly[0]))[::-1])
                if inn:
                    w = .62; r.A.box((p.x, p.y, r.zf), (w, w, zs - r.zf), 'brick' if mt == 'brick' else 'stucco', ang); r.D.box((p.x, p.y, r.zf), (w + .2, w + .2, .28), 'ashlar', ang); r.D.box((p.x, p.y, zs - .3), (w + .14, w + .14, .16), 'trim', ang); r.D.box((p.x, p.y, zs - .14), (w + .26, w + .26, .14), 'trim', ang); col(p, w, w, ang, r.zf, 2.5)
def col(p, sx, sy, a, z, h): COL.box((p[0], p[1], z), (sx, sy, h), 'black', a)
def cove(r, z0, d, mt, gold=True):
    """fabión: štvrťkruh zo steny do stropu"""
    pr = None
    for k in range(7):
        t = k / 6 * math.pi / 2; q = ring_poly(r.poly, -d * (1 - math.cos(t))); z = z0 + d * math.sin(t); cur = [(x, y, z) for x, y in q]
        if pr:
            for i in range(4): j = (i + 1) % 4; r.A.face([pr[j], pr[i], cur[i], cur[j]], mt, None, True)
        pr = cur
    r.A.poly(pr[::-1], mt)
    if gold:
        for dd, zz, s in ((.02, z0, .05), (d + .02, z0 + d - .02, .035), (d + .35, z0 + d - .015, .022)): loop(r.D, [(x, y, zz) for x, y in ring_poly(r.poly, -dd)], s, 'gold')
        Lu, Lv = r.size(); m = max(1, round(Lu / 9)); c0 = r.c
        for i in range(m):
            c = r.M((i + .5) / m, .5); a = min(Lu / m, Lv) * .27; b = a * .72; ax = V(r.poly[1]) - V(r.poly[0]); ax.normalize()
            for g, s in ((1, .035), (.9, .018)): loop(r.D, [(c.x + ax.x * math.cos(t) * a * g - ax.y * math.sin(t) * b * g, c.y + ax.y * math.cos(t) * a * g + ax.x * math.sin(t) * b * g, z0 + d - .015) for t in [k * math.pi / 18 for k in range(36)]], s, 'gold')
def loop(mb, pts, s, mt): mb.tube(pts + [pts[0]], s, mt, 6)
def frame(mb, W, u0, u1, z0, z1, w, d, mt, off=0.0):
    for a in ((u0, u1, z0, z0 + w), (u0, u1, z1 - w, z1), (u0, u0 + w, z0 + w, z1 - w), (u1 - w, u1, z0 + w, z1 - w)): wbox(mb, W, a[0], a[1], a[2], a[3], off, off + d, mt)
def painting(r, W, u, z, w, h, name=None):
    n = name or PICS[pic_i[0] % len(PICS)]; pic_i[0] += name is None; ar = PIC_AR[n]
    if w / h > ar: w = h * ar
    else: h = w / ar
    u0, u1, z0, z1 = u - w / 2, u + w / 2, z - h / 2, z + h / 2; [r.D.quad(*[W.P(u0 + a * w, z0 + b * h, .055) for a, b in q], 'pic_' + n, q) for i in range(3) for j in range(3) for q in [[(i / 3, j / 3), ((i + 1) / 3, j / 3), ((i + 1) / 3, (j + 1) / 3), (i / 3, (j + 1) / 3)]]]
    for g, t, d in ((.0, .05, .07), (.05, .06, .11), (.11, .03, .07)): frame(r.D, W, u0 - g - t, u1 + g + t, z0 - g - t, z1 + g + t, t + .01, d, 'gold')
def prop(r, model, p, yaw=0.0, s=1.0, z=None, hang=False, solid=False): PROPS.append((r.key, model, (p[0], p[1], r.zf if z is None else z), yaw, s, hang, solid))
def lamp(r, p, power, kind='p', rad=.18): LAMPS.append((r.key, tuple(p), power, kind, rad))
def ydir(n): return math.atan2(n.y, n.x) + math.pi / 2

def dado(r, mt='white_wood', gold=True):
    zt = r.k.get('zc', r.zt)
    for i, e in enumerate(r.E):
        W = e['W']
        for a, b in r.free(i, r.zf, r.zf + .3, .0): wbox(r.D, W, a - .15, b + .15, r.zf, r.zf + .16, 0, .035, mt)
        for o in e['ops']:
            ring(r.D, W, o, 0, .17, 0, .055, mt)
            if gold: ring(r.D, W, o, .17, .2, 0, .07, 'gold')
            if o.get('door') and o.get('leaf'):
                w = o['w'] / 2
                for sg in (-1, 1):
                    u0 = o['u'] + sg * (o['w'] / 2 + .2); u1 = u0 + sg * w; a, b = min(u0, u1), max(u0, u1); wbox(r.D, W, a, b, o['z'] + .02, o['z'] + o['h'], .08, .13, mt)
                    for z0, z1 in ((.2, .85), (1.0, o['h'] - .25)): frame(r.D, W, a + .12, b - .12, o['z'] + z0, o['z'] + z1, .03, .02, 'gold', .13)
        if not gold: continue
        for a, b in r.free(i, r.zf + .2, zt, .32):
            n = max(1, round((b - a) / 2.6)); s = (b - a) / n
            for k in range(n):
                u0, u1 = a + k * s + .06, a + (k + 1) * s - .06
                if u1 - u0 < .35: continue
                frame(r.D, W, u0, u1, r.zf + .28, r.zf + .86, .028, .022, 'gold'); frame(r.D, W, u0, u1, r.zf + 1.05, zt - .3, .04, .032, 'gold'); frame(r.D, W, u0 + .09, u1 - .09, r.zf + 1.14, zt - .39, .014, .016, 'gold')
            for q in [(a, b)]: wbox(r.D, W, q[0], q[1], r.zf + .92, r.zf + .98, 0, .04, mt)

def salon(r, music=False):
    zc = r.k['zc'] = r.zt - .95; flat(r, r.zf, 'tiles' if music else r.k.get('floor', 'parquet')); walls(r, 'stucco' if not r.k.get('red') else 'damask', z1=zc); cove(r, zc, .93, 'stucco'); dado(r); Lu, Lv = r.size(); m = max(1, round(Lu / 8.5)); mv = max(1, round(Lv / 11))
    for i in range(m):
        for j in range(mv): c = r.M((i + .5) / m, (j + .5) / mv); prop(r, 'Chandelier_03', c, i * 1.3, 1.75, r.zt - .05, True); lamp(r, (c.x, c.y, r.zt - 1.75), 260, 'p', .35)
    if music: return
    kinds = ['ClassicConsole_01', 'Sofa_01', 'GothicCommode_01', 'vintage_cabinet_01', 'ArmChair_01', 'vintage_grandfather_clock_01']; q = R_.randrange(6)
    for i, e in enumerate(r.E):
        W = e['W']
        for a, b in r.free(i, r.zf + .2, zc, .32):
            n = max(1, round((b - a) / 2.6)); s = (b - a) / n
            for k in range(n):
                if s < 1.1: continue
                u = a + (k + .5) * s; md = kinds[q % 6]; q += 1
                if s < 1.9: md = ['ArmChair_01', 'vintage_grandfather_clock_01'][q % 2]
                p = W.P(u, 0, .45); prop(r, md, p, ydir(W.n), 1.0, solid=True)
                if md in ('ClassicConsole_01',): prop(r, 'ornate_mirror_01', W.P(u, 0, .05), ydir(W.n), 2.3, r.zf + 1.35); prop(r, 'mantel_clock_01', W.P(u, 0, .42), ydir(W.n), 1.2, r.zf + .95)
                elif md in ('Sofa_01', 'ArmChair_01', 'GothicCommode_01') and s > 1.3: painting(r, W, u, r.zf + 2.55, s * .6, 1.7)
    if Lu * Lv > 90:
        c = r.c; prop(r, 'round_wooden_table_01', c, 0, 1.15, solid=True); prop(r, 'brass_candleholders', c, .6, .8, r.zf + 1.16)
        for t in range(4): a = t * math.pi / 2 + .5; prop(r, 'ArmChair_01', (c.x + math.cos(a) * 1.7, c.y + math.sin(a) * 1.7), a - math.pi / 2, 1.0, solid=True)

def vaulted(r, floor='tiles', brick=False):
    Lu, Lv = r.size(); nu, nv = r.k.get('bays', (max(1, round(Lu / 6)), max(1, round(Lv / 6)))); rise = r.k.get('rise', 1.7); zs = r.zt - rise; mt = 'brick' if brick else 'stucco'
    flat(r, r.zf, floor); walls(r, mt); vault(r, zs, rise, nu, nv, mt, r.k.get('barrel', False)); 
    for i, e in enumerate(r.E):
        for o in e['ops']:
            if o.get('door'): ring(r.D, e['W'], o, 0, .2, 0, .06, 'sandstone')
        if not brick:
            for a, b in r.free(i, r.zf, r.zf + .3, .0): wbox(r.D, e['W'], a - .15, b + .15, r.zf, r.zf + .2, 0, .04, 'ashlar')
    for i in range(nu):
        for j in range(nv):
            c = r.M((i + .5) / nu, (j + .5) / nv)
            if r.k.get('barrel') and nv == 1: 
                for t in range(max(1, round(Lu / 5.5))): c = r.M((t + .5) / max(1, round(Lu / 5.5)), .5); prop(r, 'lantern_chandelier_01', c, 0, .8, r.zt - .02, True); lamp(r, (c.x, c.y, r.zt - .85), 95, 'p', .12)
            else: prop(r, 'lantern_chandelier_01', c, 0, .9, r.zt - .02, True); lamp(r, (c.x, c.y, r.zt - .95), 190 if brick else 150, 'p', .14)

def museum(r):
    flat(r, r.zf, r.k.get('floor', 'wood_oak')); walls(r, 'plaster_in'); flat(r, r.zt, 'plaster_in', False); Lu, Lv = r.size(); dado(r, 'white_wood', False)
    if r.k.get('beams'):
        n = round(Lu / 1.5)
        for i in range(1, n): a, b = r.M(i / n, .002), r.M(i / n, .998); W = Wall(a, b); wbox(r.D, W, 0, W.L, r.zt - .3, r.zt, -.12, .12, 'wood_dark')
        for t in (.34, .67): a, b = r.M(.002, t), r.M(.998, t); W = Wall(a, b); wbox(r.D, W, 0, W.L, r.zt - .6, r.zt - .28, -.16, .16, 'wood_dark')
    nu, nv = max(1, round(Lu / 4.5)), max(1, round(Lv / 5))
    for j in range(nv):
        a, b = r.M(.03, (j + .5) / nv), r.M(.97, (j + .5) / nv); W = Wall(a, b); zt = r.zt - (.75 if r.k.get('beams') else .25); wbox(r.D, W, 0, W.L, zt, zt + .04, -.02, .02, 'metal_dark')
        for i in range(nu):
            c = r.M((i + .5) / nu, (j + .5) / nv); r.D.lathe((c.x, c.y, zt - .22), [(.055, 0), (.055, .2), (0, .2)], 'metal_dark', 10); r.D.lathe((c.x, c.y, zt - .215), [(0, 0), (.05, 0)], 'emit', 10); lamp(r, (c.x, c.y, zt - .26), 110, 's', .06)
    for i, e in enumerate(r.E):
        W = e['W']
        for a, b in r.free(i, r.zf + .2, r.zt, .5):
            n = int((b - a) / 2.3)
            for k in range(n):
                u = a + (b - a) * (k + .5) / n; painting(r, W, u, r.zf + 1.85, (b - a) / n * .62, 1.55); wbox(r.D, W, u + (b - a) / n * .36, u + (b - a) / n * .36 + .16, r.zf + 1.35, r.zf + 1.47, 0, .012, 'white_wood')
    exhibits(r, r.k.get('ex', ['pot', 'coin', 'goblet', 'mace']))

def case(r, p, a, item):
    z = r.zf; r.D.box((p.x, p.y, z), (.8, .8, .92), 'grey_panel', a); r.D.box((p.x, p.y, z + .92), (.84, .84, .03), 'metal_dark', a); r.G.box((p.x, p.y, z + .95), (.78, .78, .75), 'glass_case', a, ('b',)); col(p, .85, .85, a, z, 1.7); q = (p.x, p.y, z + .95)
    if item == 'pot': r.D.lathe(q, [(.0, .0), (.09, 0), (.17, .12), (.2, .24), (.15, .36), (.1, .42), (.13, .48), (.11, .48), (.09, .42)], 'brick_cap', 24)
    elif item == 'coin':
        for k in range(12): t = k * .52; r.D.lathe((p.x + math.cos(t) * .24, p.y + math.sin(t) * .24, z + .955), [(.035, 0), (.035, .006), (.02, .01), (0, .012)], 'gold' if k % 3 else 'silver', 14)
    elif item == 'crown':
        r.D.lathe((p.x, p.y, z + .95), [(.0, .16), (.17, .15), (.15, 0)], 'damask', 20); r.D.lathe((p.x, p.y, z + 1.11), [(.115, 0), (.125, 0), (.13, .07), (.12, .07), (.115, 0)], 'gold', 32)
        for k in range(8): t = k * math.pi / 4; r.D.box((p.x + math.cos(t) * .125, p.y + math.sin(t) * .125, z + 1.17), (.045, .012, .06), 'gold', t + math.pi / 2)
        for t in (0, math.pi / 2): r.D.tube([(p.x + math.cos(t) * .12 * math.cos(s), p.y + math.sin(t) * .12 * math.cos(s), z + 1.18 + .1 * math.sin(s)) for s in [k * math.pi / 10 for k in range(11)]], .009, 'gold', 6)
        r.D.box((p.x, p.y, z + 1.28), (.012, .012, .07), 'gold'); r.D.box((p.x, p.y, z + 1.31), (.05, .012, .012), 'gold')
    elif item == 'goblet': prop(r, 'brass_goblets', p, .4, 1.3, z + .95)
    elif item == 'mace': prop(r, 'ornate_medieval_mace', p, .4, 1.0, z + .95)
    elif item == 'chest': prop(r, 'treasure_chest', p, .4, .7, z + .95)
    elif item == 'clock': prop(r, 'mantel_clock_01', p, a, 1.6, z + .95)
def exhibits(r, items):
    Lu, Lv = r.size(); a = math.atan2(*(V(r.poly[1]) - V(r.poly[0]))[::-1]); nu = max(1, int(Lu / 4.6)); k = 0
    for i in range(nu):
        for t in ((.35, .65) if Lv > 9 else (.5,)):
            if (i + (t > .5)) % 2 and nu > 2: continue
            case(r, r.M((i + .5) / nu, t), a, items[k % len(items)]); k += 1

def chairs(r, x, y, a):
    for w, d, h, z, ox, oy, m in ((.46, .46, .07, .42, 0, 0, 'carpet_red'), (.46, .05, .5, .5, 0, .22, 'carpet_red')): r.D.box((x + math.cos(a) * ox - math.sin(a) * oy, y + math.sin(a) * ox + math.cos(a) * oy, r.zf + z), (w, d, h), m, a)
    for ox in (-.2, .2):
        for oy in (-.2, .2): r.D.box((x + math.cos(a) * ox - math.sin(a) * oy, y + math.sin(a) * ox + math.cos(a) * oy, r.zf), (.035, .035, .42 if oy < 0 else .98), 'gold', a)
def organ(r, i):
    W = r.E[i]['W']; m = W.L / 2; z = r.zf; wbox(r.D, W, m - 3.2, m + 3.2, z, z + 1.25, 0, 1.3, 'wood_oak'); col(W.P(m, 0, .7), 6.4, 1.5, math.atan2(W.d.y, W.d.x), z, 3)
    for k, (u, w, h) in enumerate(((-2.4, 1.5, 3.6), (0, 2.5, 3.1), (2.4, 1.5, 3.6))):
        wbox(r.D, W, m + u - w / 2, m + u + w / 2, z + 1.25, z + 1.5, 0, 1.15, 'wood_dark'); wbox(r.D, W, m + u - w / 2, m + u + w / 2, z + 1.5 + h - .25, z + 1.5 + h, 0, 1.15, 'wood_dark'); wbox(r.D, W, m + u - w / 2, m + u + w / 2, z + 1.5, z + 1.25 + h, 0, .3, 'wood_oak')
        for s in (-1, 1): wbox(r.D, W, m + u + s * (w / 2 - .06) - .06, m + u + s * (w / 2 - .06) + .06, z + 1.5, z + 1.25 + h, .3, 1.05, 'gold')
        n = int(w / .135)
        for j in range(n):
            x = m + u - w / 2 + .15 + (w - .3) * (j + .5) / n; c = abs((j + .5) / n * 2 - 1); hh = (h - .35) * (.95 - .35 * c if k != 1 else .6 + .35 * c); p = W.P(x, z + 1.5, .78); r.D.lathe(tuple(p), [(.02, 0), (.05, .25), (.05, hh), (.045, hh)], 'silver' if (j + k) % 5 else 'gold', 10)
    wbox(r.D, W, m - .8, m + .8, z + .72, z + .8, 1.3, 1.75, 'white_wood'); wbox(r.D, W, m - .5, m + .5, z, z + .48, 2.0, 2.3, 'wood_dark')
def hudobna(r):
    salon(r, True); i = 1; W = r.E[i]['W']; organ(r, i); c = r.M(.76, .5); r.D.lathe((c.x, c.y, r.zf), [(3.3, 0), (3.3, .14), (0, .15)], 'granite', 48, smooth=False); painting(r, r.E[3]['W'], r.E[3]['W'].L * .62, r.zf + 2.9, 3.6, 3.6); a = math.atan2(W.n.y, W.n.x) - math.pi / 2
    for y in range(9):
        for x in range(12):
            if x in (5, 6): continue
            p = r.M(.12 + .4 * y / 8, .14 + .72 * x / 11); chairs(r, p.x, p.y, a)

def ovals(mb, a, b, mt='balustrade', h=.95):
    """mramorové zábradlie s prepletenými oválmi; a, b majú výšku podlahy"""
    a, b = V(a), V(b); L = (b.xy - a.xy).length; d = (b - a) / L; n = V((-d.y, d.x, 0)).normalized()
    for z0, z1, w in ((0, .1, .13), (h - .1, h, .15)):
        P = [a + n * s * w + V((0, 0, z)) for z in (z0, z1) for s in (-1, 1)]; Q_ = [p + (b - a) for p in P]
        for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)): mb.quad(P[j], P[i], Q_[i], Q_[j], mt)
        mb.quad(P[0], P[1], P[3], P[2], mt); mb.quad(Q_[2], Q_[3], Q_[1], Q_[0], mt)
    k = max(1, round(L / .4))
    for i in range(k): c = a + d * (L * (i + .5) / k) + V((0, 0, h / 2)); mb.tube([c + d * math.cos(t) * .3 + V((0, 0, math.sin(t) * .36)) for t in [j * math.pi / 7 for j in range(15)]], .038, mt, 5)
    COL.quad(a, b, b + V((0, 0, 1.05)), a + V((0, 0, 1.05)), 'black')
def stairhall(r):
    Lu, Lv = r.size(); w = 3.3; A, D = r.A, r.D; P = lambda s, t, z: (lambda p: V((p.x, p.y, z)))(r.M(s / Lu, t / Lv)); zc = r.zt - 1.0
    def slab(s0, s1, t0, t1, z, th=.36, mt='marble'): q = [P(s0, t0, 0), P(s1, t0, 0), P(s1, t1, 0), P(s0, t1, 0)]; A.prism([(p.x, p.y) for p in q], z - th, z, 'stucco', mt, True)
    flat(r, r.zf, 'marble'); walls(r, 'stucco', z1=zc); cove(r, zc, 1.0, 'stucco'); S = 3.3
    for k in range(3):
        z0, z1 = F[k], F[k + 1]; n = round((z1 - z0) / 2 / .148); rs = (z1 - z0) / 2 / n; tr = .36; zm = z0 + (z1 - z0) / 2; t1 = Lv - w; t0 = t1 - n * tr; s0 = Lu - w; s1 = s0 - n * tr
        if k: slab(Lu - w, Lu, w, t0, z0)
        slab(Lu - w, Lu, t1, Lv, zm); slab(w, s1, t1, Lv, z1); slab(0, w, 0, Lv, z1); slab(w, Lu, 0, w, z1)
        for i in range(n):
            zz = z0 + rs * (i + 1)
            for (a, b, c, d, z) in ((Lu - w, Lu, t0 + i * tr, t0 + (i + 1) * tr, zz), (s0 - (i + 1) * tr, s0 - i * tr, t1, Lv, zz + zm - z0)):
                q = [P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)]; D.prism([(p.x, p.y) for p in q], z - rs - .2, z, 'marble'); e = .55; q = [P(a + e, c, 0), P(b - e, c, 0), P(b - e, d, 0), P(a + e, d, 0)] if b - a > 1 else [P(a, c + e, 0), P(b, c + e, 0), P(b, d - e, 0), P(a, d - e, 0)]; D.prism([(p.x, p.y) for p in q], z - rs, z + .012, 'carpet')
        for q in ([P(Lu - w, t0, z0), P(Lu, t0, z0), P(Lu, t1, zm), P(Lu - w, t1, zm)], [P(s0, t1, zm), P(s0, Lv, zm), P(s1, Lv, z1), P(s1, t1, z1)]):
            COL.quad(*q, 'black'); A.quad(*[p - V((0, 0, .5)) for p in q[::-1]], 'stucco')
        ovals(D, P(Lu - w, t0, z0), P(Lu - w, t1, zm)); ovals(D, P(s0, t1, zm), P(s1, t1, z1)); ovals(D, P(s1, t1, z1), P(w + .4, t1, z1)); ovals(D, P(w, t1 - .4, z1), P(w, w + .4, z1)); ovals(D, P(w + .4, w, z1), P(Lu - w - .4, w, z1))
        if k: ovals(D, P(Lu - w, w + .4, z0), P(Lu - w, t0, z0))
        # oblúky pod galériami
        for a, b in ((P(w, w, 0), P(w, t1, 0)), (P(w, w, 0), P(Lu - w, w, 0))):
            W = Wall(a, b); zt = z1 - .36; m = 14; half = W.L / 2 - .35
            for i in range(m):
                x0, x1 = -half + 2 * half * i / m, -half + 2 * half * (i + 1) / m; f = lambda x: zt - 1.25 + 1.05 * math.sqrt(max(0, 1 - (x / half) ** 2)); u0, u1 = W.L / 2 + x0, W.L / 2 + x1
                A.quad(W.P(u0, f(x0), .22), W.P(u1, f(x1), .22), W.P(u1, zt, .22), W.P(u0, zt, .22), 'stucco'); A.quad(W.P(u1, f(x1), -.22), W.P(u0, f(x0), -.22), W.P(u0, zt, -.22), W.P(u1, zt, -.22), 'stucco'); A.quad(W.P(u0, f(x0), -.22), W.P(u1, f(x1), -.22), W.P(u1, f(x1), .22), W.P(u0, f(x0), .22), 'stucco')
        for c in ((w / 2, Lv * .3), (w / 2, Lv * .68), (Lu * .5, w / 2)): p = P(*c, z1 - .37); loop(D, [(p.x + math.cos(t) * 1.15, p.y + math.sin(t) * .85, p.z) for t in [j * math.pi / 14 for j in range(28)]], .03, 'gold'); prop(r, 'lantern_chandelier_01', p, 0, .75, p.z, True); lamp(r, (p.x, p.y, p.z - .9), 130, 'p', .14)
        W = r.E[3]['W']
    ovals(D, P(Lu - w, w, F[3]), P(Lu, w, F[3])); ang = math.atan2(*(V(r.poly[1]) - V(r.poly[0]))[::-1])
    for s in (w, Lu - w):
        for t in (w, Lv - w):
            p = P(s, t, 0); A.box((p.x, p.y, r.zf), (.72, .72, zc + .9 - r.zf), 'stucco', ang); col(p, .75, .75, ang, r.zf, 24)
            for z in F: D.box((p.x, p.y, z), (.86, .86, .22), 'balustrade', ang); D.box((p.x, p.y, z + 4.0), (.88, .88, .12), 'gold', ang)
    c = P(Lu / 2, Lv / 2, 0); prop(r, 'Chandelier_03', c, 0, 3.2, r.zt, True); lamp(r, (c.x, c.y, r.zt - 3.2), 700, 'p', .5); prop(r, 'Chandelier_03', (c.x, c.y), .5, 2.4, 20.6, True); lamp(r, (c.x, c.y, 18.0), 450, 'p', .4); D.tube([(c.x, c.y, 20.4), (c.x, c.y, r.zt - 3)], .015, 'gold', 5)
    for e in r.E:
        for o in e['ops']: ring(D, e['W'], o, 0, .16, 0, .05, 'white_wood'); ring(D, e['W'], o, .16, .19, 0, .06, 'gold')
    for z in F[1:]:
        W = r.E[0]['W']; prop(r, 'ornate_mirror_01', W.P(W.L * .47, 0, .05), ydir(W.n), 3.4, z + 1.1); prop(r, 'marble_bust_01', W.P(W.L * .47 + 1.9, 0, .4), ydir(W.n), 1.4, z + 1.1); D.box((*W.P(W.L * .47 + 1.9, 0, .4).xy, z), (.45, .45, 1.1), 'marble_pink', ang)

def passage(r):
    Lu, Lv = r.size(); t1 = .74; P = lambda a, b, z: (lambda p: V((p.x, p.y, z)))(r.M(a, b)); z0, z1 = 6.35, 8.6; q = [P(0, 0, z0), P(1, 0, z0), P(1, t1, z1), P(0, t1, z1)]; r.A.quad(*q, 'setts'); r.A.quad(P(0, t1, z1), P(1, t1, z1), P(1, 1, z1), P(0, 1, z1), 'setts')
    walls(r, 'stucco', z0=6.3); vault(r, r.zt - 1.9, 1.9, 1, 3, 'stucco'); W = r.E[0]['W']
    for i in range(3): c = r.M(.5, (i + .5) / 3); prop(r, 'lantern_chandelier_01', c, 0, 1.2, r.zt, True); lamp(r, (c.x, c.y, r.zt - 1.3), 260, 'p', .15)
    for i in (1, 3):
        for o in r.E[i]['ops']: ring(r.D, r.E[i]['W'], o, 0, .35, 0, .12, 'sandstone')
def shaft(r):
    Lu, Lv = r.size(); walls(r, 'stucco'); flat(r, r.zt, 'stucco', False); P = lambda t, s, z: (lambda p: V((p.x, p.y, z)))(r.M(t, s)); zt, zb = 8.6, r.zf; L = Lv; a = 1 - 2.7 / L; n = 30; b = a - n * .3 / L; r.A.quad(P(0, 0, zb), P(1, 0, zb), P(1, b, zb), P(0, b, zb), 'brick'); r.A.quad(P(0, a, zt), P(1, a, zt), P(1, 1, zt), P(0, 1, zt), 'marble'); r.A.quad(P(0, a, zb), P(1, a, zb), P(1, a, zt), P(0, a, zt), 'stucco')
    for i in range(n):
        s0, s1 = a - i * .3 / L, a - (i + 1) * .3 / L; z = zt - (zt - zb) * (i + 1) / n; q = [P(0, s1, 0), P(1, s1, 0), P(1, s0, 0), P(0, s0, 0)]; r.D.prism([(p.x, p.y) for p in q], zb, z, 'ashlar')
    COL.quad(P(0, b, zb), P(1, b, zb), P(1, a, zt), P(0, a, zt), 'black')
    for t, z in ((.85, 12.6), (.5, 11), (.15, 8.6)): p = P(.5, t, z); prop(r, 'lantern_chandelier_01', p, 0, .7, z, True); lamp(r, (p.x, p.y, z - .8), 140, 'p', .12)
    for y in (0, 1): r.D.tube([P(.04 + .92 * y, a, zt + .95), P(.04 + .92 * y, b, zb + .95)], .025, 'metal_dark', 8)

def build(palops):
    global PIC_AR
    import bpy
    PIC_AR = {}
    for n in PICS: im = bpy.data.images.load(ROOT + f'/assets/paintings/{n}.jpg'); PIC_AR[n] = im.size[0] / im.size[1]; bpy.data.images.remove(im)
    PALOPS.extend(palops); Us = lambda x: (x - Q[0][0]) / (Q[1][0] - Q[0][0]) * math.dist(Q[0], Q[1]); g = .35; cS = lambda x, s: cut(0, Us(x) + s * g); LN = math.dist(Q[2], Q[3]); cN = lambda f, s: cut(2, LN * f + s * g)
    S1, N1, W1, E1 = INN[0], INN[2], INN[3], INN[1]; S1n = S1.sh(-.7); N1s = N1.sh(-.7); crn = Ln(CROWN[2], CROWN[3]).sh(.35); xw = cS(-37.2, 1)
    P_S = lambda a, b: strip(0, cS(a, 1) if a > -37.3 + .2 else xw, OUT[1] if b is None else cS(b, -1)); P_E = [X(OUT[1], S1n), X(OUT[1], N1s), X(E1, N1s), X(E1, S1n)]; P_N = lambda a, b: strip(2, OUT[1] if a is None else cN(a, 1), OUT[3] if b is None else cN(b, -1)); P_W = lambda top: [X(OUT[3], top), X(OUT[3], S1n), X(W1, S1n), X(W1, top)]
    k0 = cS(-37.2, -1); pocket = [X(OUT[3], crn), X(crn, k0), X(k0, S1), X(S1, OUT[3])]; tower = ring_poly(CROWN, -.95); r = {}
    def add(key, *a, **k): r[key] = Room(key, *a, **k); r[key].G = MB(); return r[key]
    z, H = F[0], 5.2
    add('schodisko', 'Čestné schodisko', P_S(-2.2, 14.0), z, 23.2, 'stair'); add('prejazd', 'Prejazd do nádvoria', P_S(-9.6, -2.2), 6.35, 7.35, 'vault'); add('dejiny', 'Dejiny hradu', P_S(-37.2, -9.6), z, H, 'vault', bays=(4, 3)); add('predsien', 'Predsieň klenotnice', pocket, z, H, 'vault', bays=(1, 2)); add('klenotnica', 'Klenotnica', tower, z, H, 'vault', bays=(1, 1), rise=2.4)
    add('rytpred', 'Zbrojnica', P_S(14.0, None), z, H, 'vault', bays=(3, 3)); add('rytierska', 'Rytierska sieň', P_E, z, H, 'vault', bays=(4, 2)); ln = N1s.sh(-3.5); ln2 = ln.sh(-.7)
    add('sever0a', 'Lapidárium', P_N(None, .44), z, H, 'vault', bays=(4, 3)); add('sever0b', 'Kráľovské korunovácie', P_N(.44, .655), z, H, 'vault', bays=(4, 3)); add('sever0c', 'Kaviareň', P_N(.655, None), z, H, 'vault', bays=(4, 3)); add('kelti', 'Kelti na hradnom vrchu', P_W(ln2), z, H, 'vault', bays=(4, 2)); add('sachta', 'Schody do pivníc', P_W(N1s)[:1] + [X(OUT[3], ln), X(W1, ln), X(W1, N1s)], 3.6, 10.2, 'vault')
    add('pivnicaA', 'Hradné pivnice', [r['kelti'].poly[i] for i in range(4)], 3.6, 4.5, 'brick', bays=(1, 3), barrel=True, rise=1.9); I = [Ln(C[k], C[(k + 1) % 4], -1.0) for k in range(4)]; w12 = I[3].sh(-13); add('pivnicaB', 'Pivnica pod nádvorím', [X(I[3], I[2]), X(I[3], I[0]), X(w12, I[0]), X(w12, I[2])], 3.6, 4.5, 'brick', bays=(1, 2), barrel=True, rise=1.9)
    # poschodia
    sal = {1: 'salon', 2: 'museum', 3: 'museum'}; nm = {1: ['Biely salónik', 'Reprezentačná sála', 'Audienčný salón', 'Zlatý salón', 'Obrazáreň', 'Severný salónik', 'Hudobná sieň', 'Zelený salónik', 'Západná galéria', 'Vežový kabinet'], 2: ['Stredovek', 'Uhorské kráľovstvo', 'Predsieň výstav', 'Remeslá', 'Mince a medaily', 'Baroková výstava', 'Výstavná sála', 'Hodiny a nábytok', 'Zbrane', 'Kabinet'], 3: ['Dejiny Slovenska I', 'Dejiny Slovenska II', 'Dejiny Slovenska III', 'Dejiny Slovenska IV', 'Umelecké remeslo', 'Archeológia', 'Strieborná sála', 'Maľba', 'Cechy', 'Kabinet máp']}
    for f in (1, 2, 3):
        z = F[f]; h = (5.9, 5.7, 4.85)[f - 1]; s = sal[f]; K = dict(beams=f == 3) if f > 1 else {}; n = nm[f]; c1, c2 = (-28.2, -10.0) if f == 1 else (-28.2, -10.0); ex = [['pot', 'coin'], ['mace', 'goblet', 'crown'], ['chest', 'pot'], ['goblet', 'coin'], ['coin'], ['clock', 'goblet'], ['pot', 'goblet', 'clock'], ['clock'], ['mace', 'chest'], ['coin']]; E = lambda i: dict(ex=ex[(i + 3 * f) % 10]) if f > 1 else {}
        fl = lambda a: dict(floor=a) if f == 1 else {}
        add(f's{f}a', n[0], P_S(-37.2, c1), z, h, s, **K, **E(0)); add(f's{f}b', n[1], P_S(c1, c2), z, h, s, **K, **E(1), **fl('parquet2')); add(f's{f}c', n[2], P_S(c2, -2.2), z, h, s, **K, **E(2)); add(f's{f}d', n[3], P_S(14.0, None), z, h, s, **K, **E(3), **fl('parquet2')); add(f'v{f}', n[4], P_E, z, h, s, **K, **E(4)); add(f'n{f}a', n[5], P_N(None, .345), z, h, s, **K, **E(5)); add(f'n{f}b', n[6], P_N(.345, .655), z, h, 'music' if f == 1 else s, **K, **E(6)); add(f'n{f}c', n[7], P_N(.655, None), z, h, s, **K, **E(7)); add(f'z{f}', n[8], P_W(N1s), z, h, s, **K, **E(8), **fl('parquet2')); add(f'k{f}', n[9], pocket, z, h, s, **K, **E(9))
        L = dict(w=1.6, h=2.9) if f == 1 else dict(w=1.7, h=2.6); lf = dict(leaf='a') if f == 1 else {}
        for a, b, t in ((f'k{f}', f's{f}a', .5), (f's{f}a', f's{f}b', .5), (f's{f}b', f's{f}c', .5), (f's{f}c', 'schodisko', .5)): door(r[a], r[b], t, z=z, **L, **(lf if b != 'schodisko' else {}))
        door(r[f's{f}d'], r['schodisko'], .02, z=z, **L); door(r[f's{f}d'], r[f'v{f}'], .6, z=z, **L, **lf); door(r[f'v{f}'], r[f'n{f}a'], .5, z=z, **L, **lf); door(r[f'n{f}a'], r[f'n{f}b'], .5 if f > 1 else .97, z=z, **L); door(r[f'n{f}b'], r[f'n{f}c'], .5 if f > 1 else .08, z=z, **L); door(r[f'n{f}c'], r[f'z{f}'], .5, z=z, **L); door(r[f'z{f}'], r[f'k{f}'], .5, z=z, **L)
    z = F[0]; D = lambda a, b, t, **k: door(r[a], r[b], t, z=k.pop('z', z), w=k.pop('w', 1.8), h=k.pop('h', 2.9)); D('dejiny', 'prejazd', .985, w=2.0, h=3.0); D('schodisko', 'prejazd', .985, w=2.0, h=3.0); D('predsien', 'dejiny', .5); D('klenotnica', 'predsien', .5, w=1.3, h=2.4); D('kelti', 'predsien', .5); D('kelti', 'sachta', .97, w=1.5, h=2.6); D('sever0c', 'sachta', .97, w=1.5, h=2.6); D('sever0b', 'sever0c', .5); D('sever0a', 'sever0b', .5); D('rytierska', 'sever0a', .5); D('rytierska', 'rytpred', .6); D('rytpred', 'schodisko', .1); D('pivnicaA', 'sachta', .06, z=3.6, w=1.5, h=2.4); D('pivnicaA', 'pivnicaB', .5, z=3.6, w=2.0, h=2.5)
    r['klenotnica'].A  # dvere cez múr Korunnej veže rieši palace.TOWER_DOOR
    for q in r.values():
        if q.style == 'salon': salon(q)
        elif q.style == 'music': hudobna(q)
        elif q.style == 'museum': museum(q)
        elif q.style == 'brick': vaulted(q, 'brick', True)
        elif q.key not in ('schodisko', 'prejazd', 'sachta'): vaulted(q)
    stairhall(r['schodisko']); passage(r['prejazd']); shaft(r['sachta']); furnish(r)
    return r

def furnish(r):
    q = r['klenotnica']; a = .1; case(q, q.M(.5, .5), a, 'crown')
    for s, t, i in ((.2, .25, 'goblet'), (.8, .25, 'mace'), (.2, .7, 'coin'), (.8, .7, 'chest')): case(q, q.M(s, t), a, i)
    for k, items in (('dejiny', ['pot', 'coin', 'mace']), ('kelti', ['coin', 'pot', 'coin']), ('sever0b', ['crown', 'goblet', 'mace', 'coin'])):
        q = r[k]; nu, nv = q.k['bays']; n = 0
        for i in range(nu):
            for j in range(nv):
                if (i + j) % 2 == 0 and nv > 2 and j == 1 or nv == 2 and i % 2 == j: case(q, q.M((i + .5) / nu, (j + .5) / nv), a, items[n % len(items)]); n += 1
        for i, e in enumerate(q.E):
            for u0, u1 in q.free(i, q.zf + .5, q.zf + 3.2, .5):
                m = int((u1 - u0) / 3)
                for t in range(m): painting(q, e['W'], u0 + (u1 - u0) * (t + .5) / m, q.zf + 1.95, 1.6, 1.5)
    q = r['rytierska']; c0, c1 = q.M(.2, .27), q.M(.8, .27); W = Wall(c0, c1); ang = math.atan2(W.d.y, W.d.x); m = (c0 + c1) / 2; q.D.box((m.x, m.y, q.zf + .78), (W.L, 1.25, .1), 'wood_dark', ang); col(m, W.L, 1.25, ang, q.zf, .9)
    for t in range(6): p = W.P(W.L * (t + .5) / 6, 0); q.D.box((p.x, p.y, q.zf), (.18, 1.0, .78), 'wood_dark', ang); prop(q, 'brass_candleholders' if t % 2 else 'brass_goblets', p, t, .8 if t % 2 else 1.2, q.zf + .88)
    for t in range(9):
        for s in (-1, 1): prop(q, 'WoodenChair_01', W.P(W.L * (t + .5) / 9, 0, s * 1.15), ang + (math.pi if s < 0 else 0) + 0, .62)
    for k in ('rytierska', 'rytpred'):
        q = r[k]
        for i, e in enumerate(q.E):
            for u0, u1 in q.free(i, q.zf + .5, q.zf + 3.4, .5):
                m = int((u1 - u0) / 2.6)
                for t in range(m):
                    u = u0 + (u1 - u0) * (t + .5) / m; n = e['W'].n
                    if t % 2: prop(q, 'kite_shield', e['W'].P(u, 0, .16), ydir(n), .55, q.zf + 1.9)
                    else: painting(q, e['W'], u, q.zf + 2.3, 1.7, 1.9)
    q = r['rytpred']; prop(q, 'cannon_01', q.M(.5, .5), .4, 1.0, solid=True); case(q, q.M(.2, .3), a, 'mace'); case(q, q.M(.8, .3), a, 'mace'); prop(q, 'GothicCabinet_01', q.M(.5, .955), ang * 0 + math.pi, 1.0, solid=True)
    q = r['sever0a']
    for i, (s, t) in enumerate(((.12, .5), (.38, .5), (.62, .5), (.88, .5), (.38, .12), (.88, .12))): p = q.M(s, t); q.D.box((p.x, p.y, q.zf), (1.0, 1.0, .8), 'ashlar'); prop(q, 'gothic_statue' if i % 2 else 'marble_bust_01', p, i, .8 if i % 2 else 2.2, q.zf + .8); col(p, 1, 1, 0, q.zf, 2)
    q = r['sever0c']
    for i in range(4):
        for t in (.17, .5, .83):
            if i == 3 and t == .5: continue
            p = q.M((i + .5) / 4, t); prop(q, 'round_wooden_table_01', p, 0, .75, solid=True)
            for k in range(3): b = k * 2.09 + i; prop(q, 'ArmChair_01', (p.x + math.cos(b) * 1.15, p.y + math.sin(b) * 1.15), b - math.pi / 2, .9)
    for k in ('pivnicaA', 'pivnicaB'):
        q = r[k]
        for t in range(9): prop(q, 'wine_barrel_01', q.M(.07 if k == 'pivnicaB' else .06, .14 + .72 * t / 8) if k == 'pivnicaA' else q.M(.93, .1 + .8 * t / 8), t * 1.7, 1.15, solid=True)
        case(q, q.M(.5, .3), a, 'coin'); case(q, q.M(.5, .7), a, 'pot')
