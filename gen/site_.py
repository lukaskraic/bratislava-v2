"""Okolie hradu: terén, múry, budovy areálu, brány, schody, Čestné nádvorie, záhrada."""
import json, math, os, random
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from lib import *
import palace
from palace import O, balusters, trophy, quoins, lerp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = json.load(open(ROOT + '/out/prep.json')); Z = np.load(ROOT + '/out/terrain.npy')
X0, Y0, ST = -300., -300., .5; BB = (-214., 180., -222., 225.)      # rozsah nového areálu; ďalej je mesto (town.py)
D['blds'] = [b for b in D['blds'] if BB[0] < sum(p[0] for p in b['pts']) / len(b['pts']) < BB[1] and BB[2] < sum(p[1] for p in b['pts']) / len(b['pts']) < BB[3]]
for k_ in ('steps', 'walls'): D[k_] = [q for q in D[k_] if BB[0] < q['pts'][len(q['pts']) // 2][0] < 264 and BB[2] < q['pts'][len(q['pts']) // 2][1] < BB[3]]
D['trees'] = [t for t in D['trees'] if BB[0] < t[0] < BB[1] and BB[2] < t[1] < BB[3]]
GRAD = np.gradient(Z, .5)
def zat(x, y):
    i = min(max((y - Y0) / ST, 0), Z.shape[0] - 1.001); j = min(max((x - X0) / ST, 0), Z.shape[1] - 1.001); a, b = int(i), int(j); s, t = i - a, j - b
    return float((Z[a, b] * (1 - t) + Z[a, b + 1] * t) * (1 - s) + (Z[a + 1, b] * (1 - t) + Z[a + 1, b + 1] * t) * s)
def inpoly(x, y, P):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
        j = i
    return c

def terrain(coll):
    """jemné dlaždice 0,5 m v areáli, 2 m okolo; dlaždice majú lem nadol proti škáram"""
    hole = ring_poly(palace.Q, -.7); hx = np.array(hole); obs = []
    core = (-130, 180, -145, 225); T = 62 / 1
    def tile(x0, x1, y0, y1, st):
        i0, i1, j0, j1 = [int(round(v)) for v in ((y0 - Y0) / ST, (y1 - Y0) / ST, (x0 - X0) / ST, (x1 - X0) / ST)]; k = int(st / ST)
        z = Z[i0:i1 + 1:k, j0:j1 + 1:k]; ny, nx = z.shape; xs = X0 + (j0 + np.arange(nx) * k) * ST; ys = Y0 + (i0 + np.arange(ny) * k) * ST
        XX, YY = np.meshgrid(xs, ys); v = np.stack([XX, YY, z], -1).reshape(-1, 3)
        gy = np.gradient(Z[max(0, i0 - 2):i1 + 3, max(0, j0 - 2):j1 + 3], ST); 
        a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); q = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
        cx = (XX[:-1, :-1] + st / 2).ravel(); cy = (YY[:-1, :-1] + st / 2).ravel(); ins = np.zeros(len(a), bool); P = hole; j = 3
        for i in range(4):
            (ax, ay), (bx, by) = P[i], P[j]; ins ^= ((ay > cy) != (by > cy)) & (cx < (bx - ax) * (cy - ay) / ((by - ay) or 1e-9) + ax); j = i
        q = q[~ins]
        # lem
        e = [np.arange(nx), np.arange(nx) + (ny - 1) * nx, np.arange(ny) * nx, np.arange(ny) * nx + nx - 1]; vs = [v]; qs = [q]; b = len(v)
        for n, r in enumerate(e):
            w = v[r].copy(); w[:, 2] -= 1.2; vs.append(w); m = np.arange(len(r) - 1); f = np.stack([r[:-1], r[1:], b + m + 1, b + m], 1); qs.append(f[:, ::-1] if n in (0, 3) else f); b += len(r)
        v = np.concatenate(vs); q = np.concatenate(qs)
        if not len(q): return
        me = bpy.data.meshes.new('T'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
        me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.update(calc_edges=True); me.validate()
        gy_, gx_ = GRAD; ii = np.clip(np.round((v[:, 1] - Y0) / ST).astype(int), 0, Z.shape[0] - 1); jj = np.clip(np.round((v[:, 0] - X0) / ST).astype(int), 0, Z.shape[1] - 1)
        nn = np.stack([-gx_[ii, jj], -gy_[ii, jj], np.ones(len(ii))], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); me.normals_split_custom_set_from_vertices(nn.astype(np.float32))
        me.materials.append(mat('terrain')); ob = bpy.data.objects.new(f'Terrain_{int(x0)}_{int(y0)}', me); coll.objects.link(ob); obs.append(ob)
    xa = [-214, -130, -78, -26, 26, 78, 130, 180, 225, 270]; ya = [-222, -145, -93, -41, 11, 63, 115, 169, 225]
    for x0, x1 in zip(xa, xa[1:]):
        for y0, y1 in zip(ya, ya[1:]): tile(x0, x1, y0, y1, .5 if x0 >= core[0] and x1 <= core[1] and y0 >= core[2] and y1 <= core[3] else 1)
    return obs

def viedenska(mb, P):
    """Viedenská brána: trojosá fasáda s frontónom, atika s vázami a oktogonálna vežička s medenou kupolou"""
    a, b = V((*P[7], 0)), V((*P[0], 0)); d = (V((*P[1], 0)) - b).normalized(); L = 11.4; D_ = 4.0; g = -6.3; m = 'x_ead9ae'; st = 'x_f0ead9'; gr = 'x_a79f92'; q = [b, b + d * L]; n_ = V((-d.y, d.x, 0)); n_ = n_ if (b + n_ - a).length > (b - a).length else -n_; back = [q[1] - n_ * D_, q[0] - n_ * D_]
    for i, (p0, p1) in enumerate(((q[0], q[1]), (back[0], back[1]))):
        W = Wall(p0.xy, p1.xy); W = W if W.n.dot(n_ * (1 if i == 0 else -1)) > 0 else Wall(p1.xy, p0.xy); c = L / 2; ops = [O(c, 0 + g, 3.7, 4.5, 'round', row=0, s='g', door=1)] + [O(c + s * 3.75, g, 1.45, 3.1, 'flat', row=0, s='g', door=1) for s in (-1, 1)]
        plate(mb, W, g, g + 6.9, ops, m)
        for o in ops: reveal(mb, W, o, 0, -D_, m); ring(mb, W, o, 0, .28, 0, .09, gr if o['a'] == 'flat' else st)
        for u in (.45, c - 2.55, c + 2.55, L - .45): wbox(mb, W, u - .38, u + .38, g, g + 1.0, 0, .3, gr); wbox(mb, W, u - .32, u + .32, g + 1.0, g + 4.7, 0, .22, st); wbox(mb, W, u - .42, u + .42, g + 4.7, g + 5.0, 0, .32, st)
        for u0, u1 in ((-.1, c - 2.9), (c + 2.9, L + .1)): wbox(mb, W, u0, u1, g + 5.0, g + 5.35, 0, .38, st)
        for s in (-1, 1):
            A, B = (c + s * 2.9, g + 5.0), (c, g + 6.05); f = [W.P(A[0], A[1] + h, .4) for h in (0, .35)] + [W.P(B[0], B[1] + h, .4) for h in (.35, 0)]; mb.face(f if s < 0 else f[::-1], st)
            for h, k in ((0, -1), (.35, 1)): f = [W.P(A[0], A[1] + h, .4), W.P(B[0], B[1] + h, .4), W.P(B[0], B[1] + h, 0), W.P(A[0], A[1] + h, 0)]; mb.face(f if k * s < 0 else f[::-1], st)
        wbox(mb, W, -.15, L + .15, g + 6.75, g + 7.0, -.2, .35, st)
        for u in (.4, c - 2.6, c + 2.6, L - .4): mb.lathe(W.P(u, g + 7.0, -.1), [(.22, 0), (.22, .25), (.1, .32), (.13, .45), (.27, .65), (.25, .85), (.1, .95), (.13, 1.1), (0, 1.25)], st, 10)
        for u0, u1 in ((c - 1.85, c - 1.78), (c + 1.78, c + 1.85)):      # otvorené mrežové krídla
            if i == 0: W2 = Wall(W.P(u0 if u0 < c else u1, 0, -.4).xy, W.P(u0 if u0 < c else u1, 0, -2.2).xy); [wbox(mb, W2, u, u + .035, g + .1, g + 3.2, -.02, .02, 'metal_dark') for u in np.arange(0, 1.75, .14)]; [wbox(mb, W2, 0, 1.78, g + z, g + z + .05, -.03, .03, 'metal_dark') for z in (.12, 1.1, 3.1)]
    for p0, p1 in ((q[1], back[0]), (back[1], q[0])):
        W = Wall(p0.xy, p1.xy); W = W if W.n.dot((p0 + p1) / 2 - (q[0] + back[0]) / 2) > 0 else Wall(p1.xy, p0.xy); plate(mb, W, g, g + 6.9, [], m)
    mb.poly([V((v.x, v.y, g + 6.85)) for v in (q[0], q[1], back[0], back[1])][::1 if newell([q[0], q[1], back[0]]).z > 0 else -1], 'roof_flat'); c = (q[0] + back[0]) / 2; o8 = dict(a0=math.pi / 8, a1=math.pi * 2.125, smooth=False); T = lambda pr, mt, z: mb.lathe((c.x, c.y, g + z), pr, mt, 8, **o8)
    T([(1.55, 0), (1.5, .3), (1.35, .35), (1.35, 2.7), (1.6, 2.9), (1.7, 3.1)], m, 6.85); T([(1.75, 0), (1.55, .25), (1.35, .8), (.95, 1.3), (.3, 1.6), (.18, 1.65), (.14, 2.1), (.2, 2.25), (.05, 2.4), (.03, 3.3), (0, 3.3)], 'copper', 9.95)
def roof_rings(mb, b, hf, mt, z0):
    """strecha ako výšková funkcia vzdialenosti od okraja"""
    pts, ed, h = [], [], []
    for d, r in b['rings']:
        k = len(pts); pts += [V(p) for p in r]; h += [hf(max(d, 0)) if d >= 0 else hf(0) - .28] * len(r); ed += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
    v, _, f, ov, _, _ = delaunay_2d_cdt(pts, ed, [], 1, 1e-4); zz = [max(h[i] for i in o) if o else z0 for o in ov]
    for t in f:
        p = [V((v[i].x, v[i].y, z0 + zz[i])) for i in t]; n = newell(p)
        if n.z < 0: p.reverse(); n = -n
        s = V((-n.y, n.x, 0)); s = s.normalized() if s.length > 1e-4 else V((1, 0, 0)); u = n.cross(s); mb.face(p, mt, [(q.dot(s), q.dot(u)) for q in p])
def hip(m, rise): return lambda d: rise * min(1, d / m)
def mansard(m, rise): return lambda d: (d * 1.7 if d < 1.75 else 2.97 + (rise - 2.97) * min(1, (d - 1.75) / max(.5, m - 1.75)))

def building(mb, b, base, eave, hf, mt='facade', floors=2, dorm=0, wt='flat', win=(1.15, 1.75), gap=3.4, passage=(3.4, 4.0), roof='roof', step=True):
    P = b['pts']; n = len(P); gh = (eave - base) / floors
    cuts = [c for p in b['pass'] for c in ((p['pts'][0], p['z'][0]), (p['pts'][-1], p['z'][1]))] if passage else []; W_ = []
    for i in range(n):
        W = Wall(P[i], P[(i + 1) % n])
        if W.L < .05: continue
        g0 = min(zat(*W.P(u, 0, .7).xy) for u in (0, W.L * .25, W.L / 2, W.L * .75, W.L)); ops = []
        for c, z in cuts:
            d = V((*c, 0)) - W.p0; u = d.dot(W.d)
            if abs(d.dot(W.n)) < .3 and 0 < u < W.L: w = min(passage[0], W.L - .3); ops.append(O(min(max(u, w / 2 + .1), W.L - w / 2 - .1), z - .05, w, passage[1], 'round' if passage[1] > w / 2 + 1 else 'flat', row=0, s='gate', door=1)); W_.append((W, ops[-1]))
        k = int(W.L // gap)
        if k and W.L > 2.6:
            for f in range(floors):
                z = base + gh * f + gh * .3
                if z < g0 + .25: continue
                for m in range(k):
                    u = W.L * (m + .5) / k
                    if any(abs(u - o['u']) < (o['w'] + win[0]) / 2 + .3 and z < o['z'] + o['h'] + .4 for o in ops): continue
                    ops.append(O(u, z, win[0], min(win[1], gh * .62), wt, row=f + (1 if cuts else 0), s='b', rise=.15))
        lo = min(g0, min((o['z'] for o in ops), default=99)) - .8
        g = [o for o in ops if o['s'] == 'gate']
        for o in g: lo = o['z']
        plate(mb, W, lo, eave, ops, mt)
        if g: wbox(mb, W, 0, W.L, lo - 2.5, lo, -.3, 0, mt)
        for o in ops:
            if o['s'] == 'gate': reveal(mb, W, o, 0, -.4, 'trim'); ring(mb, W, o, 0, .3, 0, .1, 'trim'); continue
            reveal(mb, W, o, 0, -.2, 'trim'); ring(mb, W, o, 0, .14, 0, .04, 'trim'); window(mb, W, o, -.13, 'glass_dark', 'win_wood', 2, 3 if wt == 'flat' else 4, .06, both=False)
        if dorm and W.L > 8 and hf:
            m = int(W.L // dorm)
            for q in range(m):
                u = W.L * (q + .5) / m; p = W.P(u, eave + hf(.55) + .1, -.55); s = (hf(1.6) - hf(.2)) / 1.4; palace.dormer(mb, p, W.n, max(s, .6), False, 1.25, 1.1)
    if hf:
        roof_rings(mb, b, hf, roof, eave); mb.sweep([(*p, eave - .55) for p in P], [(0, 0), (.1, .06), (.14, .2), (.4, .34), (.46, .5), (.46, .56)], 'trim', closed=True, caps=False)
    # chodba prejazdu
    for p in (b['pass'] if passage else []):
        a, c = V((*p['pts'][0], 0)), V((*p['pts'][-1], 0))
        if (c - a).length < 2.5: continue
        w = passage[0] / 2 + .25; W = Wall(a, c); h = passage[1]; za, zc = p['z']; L = W.L
        P3 = lambda u, o, z: W.P(u, (za + (zc - za) * u / L) + z, o)
        for s in (-1, 1):
            q = [P3(0, s * w, -.4), P3(L, s * w, -.4), P3(L, s * w, h - passage[0] / 2 + .2), P3(0, s * w, h - passage[0] / 2 + .2)]; mb.face(q if s < 0 else q[::-1], 'rubble')
        ar = [(w * math.cos(math.pi * k / 10), h - passage[0] / 2 + .2 + w * math.sin(math.pi * k / 10)) for k in range(11)]
        for (o0, z0), (o1, z1) in zip(ar, ar[1:]): mb.quad(P3(0, o0, z0), P3(L, o0, z0), P3(L, o1, z1), P3(0, o1, z1), 'rubble')

def scena(mb):
    """letná scéna na južnej bašte: modré hľadisko s dvoma uličkami a pódium, poloha z ortofota"""
    a = math.radians(4.8); o = V((-3.6, -100.9, 0)); g = zat(-3.6, -100.9); P = lambda u, v, z: V((o.x + u * math.cos(a) - v * math.sin(a), o.y + u * math.sin(a) + v * math.cos(a), g + z)); n = 10; hl = 9.2
    for k in range(n):
        v = -hl / 2 + hl * (k + .5) / n; h = .12 + k * .2; mb.box(P(0, v, -.1), (22.6, hl / n, h + .1), 'metal_dark', a)
        for u0, u1 in ((-11.2, -6.9), (-5.3, 5.1), (6.7, 11.2)):
            c = int((u1 - u0) / .52)
            for j in range(c): u = u0 + (u1 - u0) * (j + .5) / c; mb.box(P(u, v, h + .28), (.44, .42, .1), 'seat_blue', a); mb.box(P(u, v + .2, h + .36), (.44, .06, .4), 'seat_blue', a)
    mb.box(P(-1, -14.6, -.1), (22, 5.2, 1.0), 'metal_dark', a); mb.box(P(-1, -14.6, .9), (22.1, 5.3, .06), 'wood_dark', a)
def wall_rib(mb, w):
    K = {'castle': (1.6, 'rubble', 'brick_cap'), 'wall': (.55, 'rubble', 'slab'), 'retaining_wall': (.7, 'rubble', 'slab'), 'garden': (.45, 'facade', 'trim')}
    t, m, cap = K.get(w['kind'], K['wall']); p = w['pts']; ds = [0]
    if w['id'] in (96701721, 115596632): t, cap = 2.0, 'slab'
    q_ = p[len(p) // 2]
    if w['kind'] == 'castle' and -46 < q_[0] < 34 and -93 < q_[1] < -78: cap = 'slab'      # múr Čestného nádvoria má kamennú korunu
    for a, b in zip(p, p[1:]): ds.append(ds[-1] + math.dist(a[:2], b[:2]))
    if inpoly(*p[len(p) // 2][:2], palace.Q): return
    n = mitres([q[:2] for q in p], w['closed']) ; h = t / 2
    def cutq(d):
        return any(abs(d - g[0]) < g[1] / 2 for g in w['gaps'])
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; dm = (ds[i] + ds[i + 1]) / 2
        if cutq(dm): continue
        A = [(a[0] + n[i][0] * s * h, a[1] + n[i][1] * s * h) for s in (1, -1)]; B = [(b[0] + n[i + 1][0] * s * h, b[1] + n[i + 1][1] * s * h) for s in (1, -1)]
        dz = 2.6 if w['kind'] == 'castle' else .8; za, zb, la, lb = a[2], b[2], a[3] - dz, b[3] - dz; U = (ds[i], ds[i + 1])
        mb.face([(*A[0], la), (*B[0], lb), (*B[0], zb), (*A[0], za)], m, [(U[0], la), (U[1], lb), (U[1], zb), (U[0], za)]); mb.face([(*B[1], lb), (*A[1], la), (*A[1], za), (*B[1], zb)], m, [(U[1], lb), (U[0], la), (U[0], za), (U[1], zb)])
        e = .12; c = lambda q, k, s, zz: (q[0] + n[k][0] * s * (h + e), q[1] + n[k][1] * s * (h + e), zz); r = .22 if w['kind'] == 'castle' else .05
        a0, a1, b0, b1 = c(a, i, 1, za), c(a, i, -1, za), c(b, i + 1, 1, zb), c(b, i + 1, -1, zb); u = lambda q, z: (q[0], q[1], q[2] + z); am, bm = (a[0], a[1], za + .14 + r), (b[0], b[1], zb + .14 + r)
        mb.quad(a0, b0, u(b0, .14), u(a0, .14), cap); mb.quad(b1, a1, u(a1, .14), u(b1, .14), cap); mb.quad(u(a0, .14), u(b0, .14), bm, am, cap); mb.quad(am, bm, u(b1, .14), u(a1, .14), cap); mb.quad(b0, a0, a1, b1, cap)
        for k, q, o, zz, ll in ((i, a, -1, za, la), (i + 1, b, 1, zb, lb)):
            dn = (ds[i - 1] + ds[i]) / 2 if o < 0 and i else (ds[i + 1] + ds[i + 2]) / 2 if o > 0 and i + 2 < len(p) else None
            if (dn is None and not w['closed']) or (dn is not None and cutq(dn)):
                E = [(q[0] + n[k][0] * s * h, q[1] + n[k][1] * s * h) for s in (1, -1)]; f = [(*E[1], ll), (*E[0], ll), (*E[0], zz + .14), (*E[1], zz + .14)]; mb.face(f if o < 0 else f[::-1], m)
        if w['kind'] == 'garden' and i % 4 == 0 : mb.box((a[0], a[1], a[3] - .5), (.6, .6, za - a[3] + .8), 'facade', math.atan2(b[1] - a[1], b[0] - a[0])); mb.box((a[0], a[1], za + .3), (.75, .75, .12), 'trim', math.atan2(b[1] - a[1], b[0] - a[0]))

def stairs(mb, ramp, s, mt='stair'):
    """stupne podľa meraného profilu, neviditeľná rampa na chôdzu, bočnice a zábradlie"""
    p = s['pts']; h = s['w'] / 2
    if p[0][2] > p[-1][2]: p = p[::-1]
    N = [V((*m, 0)) for m in mitres([q[:2] for q in p], False)]; P3 = [V(q) for q in p]; tot = p[-1][2] - p[0][2]; L = sum((b - a).to_2d().length for a, b in zip(P3, P3[1:]))
    if L < .8: return
    k = max(2, round(tot / .16)); r = tot / k; z = p[0][2]; i0 = 0; tr = []
    for i in range(1, len(p)):
        if p[i][2] - z >= r * .999 or i == len(p) - 1: tr.append((i0, i)); i0 = i; z += r * max(1, round((p[i][2] - z) / r))
    zc = p[0][2]
    for a, b in tr:
        zt = max(p[b][2], zc) + .02
        for j in range(a, b):
            l0, l1, r0, r1 = P3[j] - N[j] * h, P3[j + 1] - N[j + 1] * h, P3[j] + N[j] * h, P3[j + 1] + N[j + 1] * h; q = lambda v, zz: (v.x, v.y, zz)
            mb.quad(q(r0, zt), q(r1, zt), q(l1, zt), q(l0, zt), mt); mb.quad(q(r0, zt - 1.2), q(r1, zt - 1.2), q(r1, zt), q(r0, zt), mt); mb.quad(q(l1, zt - 1.2), q(l0, zt - 1.2), q(l0, zt), q(l1, zt), mt)
        l0, r0 = P3[a] - N[a] * h, P3[a] + N[a] * h; mb.quad((l0.x, l0.y, zc - .4), (r0.x, r0.y, zc - .4), (r0.x, r0.y, zt), (l0.x, l0.y, zt), mt); zc = zt
    for i in range(0, len(p) - 1):
        a, b = P3[i], P3[i + 1]; e = V((0, 0, .1)); ramp.quad(a + N[i] * h + e, b + N[i + 1] * h + e, b - N[i + 1] * h + e, a - N[i] * h + e, 'stair')
    for i, j in ((0, 1), (-1, -2)):      # plynulý nábeh rampy na okolitý terén
        a = P3[i]; d = (a - P3[j]); d.z = 0; d = d.normalized() * 1.1; c = a + d; c.z = min(zat(c.x, c.y), a.z + .1) - .06 if i == 0 else zat(c.x, c.y) - .06; e = V((0, 0, .1)); n = N[i] * h
        if abs(c.z - a.z) < .9: f = [a + n + e, a - n + e, c - n, c + n]; ramp.quad(*(f if newell(f).z > 0 else f[::-1]), 'stair')
    for sd in (-1, 1):
        o = [P3[i] + N[i] * sd * (h - .08) for i in range(len(p))]; fall = max(P3[i].z - zat(*(P3[i] + N[i] * sd * (h + 1)).xy) for i in range(len(p)))
        if tot > 1.2 or fall > .6:
            ii = list(range(0, len(o), 6)); ii = ii + [len(o) - 1] if ii[-1] != len(o) - 1 else ii
            for i in ii: mb.tube([o[i] + V((0, 0, 0)), o[i] + V((0, 0, .98))], .022, 'metal_dark', 5)
            mb.tube([o[i] + V((0, 0, .98)) for i in ii], .028, 'metal_dark', 6)

def putto(mb, c, z, rot, ph=1.35, s=1.0):
    """socha na barokovom podstavci"""
    t = MB(); t.box((0, 0, 0), (1.05, 1.05, .22), 'statue'); t.box((0, 0, .22), (.78, .78, ph - .4), 'statue'); t.box((0, 0, ph - .2), (.98, .98, .18), 'statue')
    for a in range(4):
        W = Wall(*[[(-.39, -.39), (.39, -.39)], [(.39, -.39), (.39, .39)], [(.39, .39), (-.39, .39)], [(-.39, .39), (-.39, -.39)]][a]); ring(t, W, O(.39, .4, .5, ph - .75), 0, .05, 0, .03, 'statue')
    b = ph - .02
    t.lathe((0, 0, b), [(.3, 0), (.32, .08), (.2, .14)], 'statue', 12)
    for x in (-.09, .1): t.tube([(x, 0, b + .1), (x * 1.3, .05 * (1 if x > 0 else -1), b + .35), (x, 0, b + .62)], [.075, .085, .11], 'statue', 8)
    t.lathe((0, 0, b + .52), [(.0, 0), (.17, .04), (.19, .16), (.15, .3), (.18, .44), (.13, .55), (.055, .6), (.05, .66)], 'statue', 12, sy=.75); t.lathe((.01, .02, b + 1.16), [(0, 0), (.1, .05), (.13, .14), (.11, .23), (0, .29)], 'statue', 12)
    t.tube([(.17, 0, b + 1.0), (.33, .1, b + .85), (.28, .3, b + 1.02)], [.055, .05, .035], 'statue', 6); t.tube([(-.17, 0, b + 1.0), (-.3, .1, b + 1.2), (-.2, .22, b + 1.42)], [.055, .05, .035], 'statue', 6)
    t.tube([(-.2, -.08, b + 1.0), (.05, -.2, b + .75), (.2, -.02, b + .5), (-.05, .2, b + .4)], [.05, .08, .08, .04], 'statue', 6)
    mb.merge(t, Matrix.Translation((c[0], c[1], z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4))
def urn(mb, c, z, s=1.0):
    mb.box((c[0], c[1], z), (.62 * s, .62 * s, .12 * s), 'statue'); mb.lathe((c[0], c[1], z + .12 * s), [(.2 * s, 0), (.09 * s, .12 * s), (.12 * s, .2 * s), (.32 * s, .42 * s), (.36 * s, .62 * s), (.24 * s, .72 * s), (.34 * s, .8 * s), (.12 * s, 1.0 * s), (.05 * s, 1.15 * s), (0, 1.2 * s)], 'statue', 14)

def honour(mb):
    """pavilóny, Víťazné brány, Svätopluk, zábradlie terasy"""
    for b in D['blds']:
        if b['id'] not in (115596648, 115596652): continue
        b['pass'] = []; building(mb, b, 5.9, 9.6, None, 'facade', 1, wt='flat', win=(1.25, 2.1), gap=2.7, passage=None); P = b['pts']
        mb.sweep([(*p, 9.35) for p in P], [(0, 0), (.1, .05), (.75, .15), (.78, .22), (.1, .75)], 'roof_metal', closed=True); mb.prism(ring_poly(P, .06), 9.6, 10.75, 'facade', top='slab'); mb.sweep([(*p, 10.7) for p in P], [(0, 0), (.14, .04), (.2, .16), (.2, .24), (0, .26)], 'trim', closed=True)
        ys = sorted(P, key=lambda p: p[1]); 
        for q in (ys[1], ys[-2]): cx = sum(p[0] for p in P) / len(P); trophy(mb, (q[0] + (cx - q[0]) * .4, q[1] + (.9 if q is ys[1] else -.9), 10.95), 0 if q is ys[1] else math.pi, .85)
    for x, y, r in ((-44.0, -75.6, math.pi / 2), (26.0, -81.0, math.pi / 2)):     # Víťazné brány
        z = zat(x, y); t = MB(); 
        for s in (-1, 1): t.box((s * 2.35, 0, -1), (1.5, 1.5, 6.3), 'facade'); t.box((s * 2.35, 0, 0), (1.75, 1.75, .7), 'trim'); t.box((s * 2.35, 0, 4.9), (1.8, 1.8, .35), 'trim'); t.box((s * 2.35, 0, 5.25), (1.3, 1.3, .5), 'trim')
        for y_ in (-.4, .4):
            W = Wall((-1.7, y_), (1.7, y_)) if y_ < 0 else Wall((1.7, y_), (-1.7, y_)); o = O(W.L / 2, 0, 2.9, 4.1, 'seg', rise=.5, door=1); plate(t, W, 0, 5.0, [o], 'facade'); ring(t, W, o, 0, .28, 0, .1, 'trim')
        W = Wall((-1.7, -.4), (1.7, -.4)); reveal(t, W, O(1.7, 0, 2.9, 4.1, 'seg', rise=.5, door=1), 0, -.8, 'trim'); t.box((0, 0, 5), (3.4, 1.0, .25), 'trim')
        for s in (-1, 1): trophy(t, (s * 2.35, 0, 5.75), 0, .75)
        mb.merge(t, Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z'))
    x, y = -7.55, -69.99; z = zat(x, y) - .1; mb.lathe((x, y, z), [(2.6, 0), (2.6, .12), (2.0, .14), (2.0, .14)], 'granite', 32, smooth=False); mb.lathe((x, y, z + .1), [(1.75, 0), (1.32, 3.5), (1.32, 3.6)], 'granite', 40); mb.lathe((x, y, z + 3.7), [(1.36, 0), (1.36, .12), (0, .13)], 'bronze', 32)

def horse_rider(mb, c, z):
    """jazdec na vzopätom koni (kôň je CC0 model, jazdec vlastný)"""
    t = MB(); B = 'bronze'
    t.lathe((0, 0, 0), [(.0, -.05), (.24, 0), (.27, .22), (.22, .42), (.3, .72), (.24, .88), (.09, .95), (.09, 1.02)], B, 14, sy=.72); t.lathe((0, 0, 1.0), [(0, 0), (.13, .06), (.15, .18), (.17, .24), (.13, .34), (.04, .46), (0, .56)], B, 14)
    for s in (-1, 1): t.tube([(s * .16, .05, .05), (s * .42, .38, -.12), (s * .42, .3, -.62), (s * .42, .46, -.7)], [.15, .13, .08, .06], B, 8)
    t.tube([(.26, 0, .8), (.52, .1, .72), (.62, .3, 1.0)], [.1, .08, .06], B, 8); t.tube([(.62, .3, .6), (.62, .3, 2.4)], [.03, .015], B, 6); t.tube([(-.26, 0, .8), (-.5, .15, .55), (-.4, .42, .5)], [.1, .08, .06], B, 8)
    t.lathe((-.5, .4, .45), [(0, -.42), (.32, -.3), (.42, 0), (.32, .3), (0, .42)], B, 14, sx=.3)
    for i in range(6): 
        f = lambda k, u: V((-.34 + .68 * k / 6, -.22 - .55 * u + .05 * math.sin(k * 2.2), .8 - 1.15 * u)); t.quad(f(i, 0), f(i + 1, 0), f(i + 1, 1), f(i, 1), B); t.quad(f(i, 1), f(i + 1, 1), f(i + 1, 0), f(i, 0), B)
    mb.merge(t, Matrix.Translation((c[0], c[1], z)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(1.25, 4) @ Matrix.Rotation(.18, 4, 'X'))

def hedges(mb):
    for h in D['hedges']:
        o = h['o']; n = len(o); zs = [zat(*p) for p in o]; H = .62; ar = sum(o[i][0] * o[(i + 1) % n][1] - o[(i + 1) % n][0] * o[i][1] for i in range(n)) / 2
        for r, sg in [(o, 1 if ar > 0 else -1)] + [(q, -1 if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) > 0 else 1) for q in h['h']]:
            r2 = r if sg > 0 else r[::-1]; u = 0
            for a, b in zip(r2, r2[1:] + r2[:1]):
                L = math.dist(a, b); za, zb = zat(*a), zat(*b); mb.face([(*a, za - .15), (*b, zb - .15), (*b, zb + H), (*a, za + H)], 'hedge', [(u, 0), (u + L, 0), (u + L, H), (u, H)]); u += L
        top = [(*p, zat(*p) + H) for p in (o if ar > 0 else o[::-1])]; mb.poly(top, 'hedge', [[(*p, zat(*p) + H) for p in q] for q in h['h']])

def garden(mb):
    c = (43.4, 123.5); z = zat(*c); P = [(c[0] + 4.7 * math.cos(math.pi / 8 + k * math.pi / 4), c[1] + 4.7 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    mb.sweep([(*p, z - .1) for p in P], [(.35, 0), (.35, .2), (.18, .24), (.14, .5), (.3, .62), (.3, .74), (-.35, .76), (-.38, .3)], 'statue', closed=True); mb.poly([(*p, z + .42) for p in ring_poly(P, -.3)], 'water')
    R = random.Random(4)
    for k in range(70):
        a = R.random() * 6.28; r = 1.5 * R.random() ** .6; h = (1.5 - r) * .75; s = .2 + R.random() * .16; mb.lathe((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + .3 + h), [(0, -s * .6), (s * .9, -s * .3), (s, .1 * s), (s * .6, s * .5), (0, s * .6)], 'rubble', 6, smooth=False, a0=R.random(), a1=R.random() * 0 + 6.2832 + 0, sy=.8) if False else mb.box((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + .2 + h * .8), (s * 1.6, s * 1.3, s), 'rubble', R.random() * 3)
    for (x, y), r in (((14.2, 73.6), 0), ((58.6, 66.8), 0), ((29.0, 38.7), 0), ((37.3, 36.7), 0), ((36, 107), .3), ((49, 105), -.3), ((40, 141), 2), ((53, 139), 4), ((28.5, 104), 1), ((56, 98), 2), ((31, 141), 0), ((58, 136), 3)): putto(mb, (x, y), zat(x, y), r)
    g = next(w for w in D['walls'] if w['kind'] == 'garden')
    for i in range(0, len(g['pts']), 8): urn(mb, g['pts'][i][:2], g['pts'][i][2] + .42, .8)
    for a, b in (((12.5, 40.5), (14.5, 69)), ((55, 32), (62.5, 62))):          # citrusy v bielych debnách
        for k in range(7):
            x, y = lerp(a, b, (k + .5) / 7); z = zat(x, y); mb.box((x, y, z + .06), (.7, .7, .62), 'trim'); [mb.box((x + i * .33, y + j * .33, z), (.08, .08, .78), 'trim') for i in (-1, 1) for j in (-1, 1)]; PLANT.append((x, y, z + .6))
PLANT = []

def build(coll):
    out = {}; T = terrain(coll)
    mb = MB(); ramp = MB()
    for w in D['walls']: wall_rib(mb, w)
    # terasa pod čestným nádvorím: oporné piliere a oblúkové vstupy
    w = next(w for w in D['walls'] if w['id'] == 115596635); q = [p for p in w['pts'] if -24 < p[0] < 24 and p[1] < -84]
    for k, a in enumerate(q[2:-2:6]):
        i = w['pts'].index(a); b = w['pts'][min(i + 1, len(w['pts']) - 1)]; W_ = Wall(a[:2], b[:2]); n = W_.n if zat(*W_.P(0, 0, 3).xy) < zat(*W_.P(0, 0, -3).xy) else -W_.n; g = min(a[3], zat(a[0] + n.x * 2.5, a[1] + n.y * 2.5)); an = math.atan2(n.y, n.x); H = a[2] - g
        mb.box((a[0] + n.x * 1.2, a[1] + n.y * 1.2, g - .6), (1.5, 1.2, H * .6 + .6), 'rubble', an); mb.box((a[0] + n.x * .95, a[1] + n.y * .95, g + H * .6 - .1), (1.0, 1.1, H * .3), 'rubble', an); mb.box((a[0] + n.x * 1.0, a[1] + n.y * 1.0, g + H * .88), (1.2, 1.3, .16), 'slab', an)
        if k % 2 and i + 3 < len(w['pts']):
            c = w['pts'][i + 3]; X_ = Wall(c[:2], w['pts'][i + 4][:2]) if n.dot(Wall(c[:2], w['pts'][i + 4][:2]).n) > 0 else Wall(w['pts'][i + 4][:2], c[:2]); o = O(X_.L / 2, g, 1.7, 2.8, 'round', s='g', door=1); mb.poly([X_.P(u, z, .86) for u, z in outline(o)], 'black'); ring(mb, X_, o, 0, .3, .8, .98, 'ashlar')
    out['Walls'] = mb.obj('Walls', coll); mb = MB()
    for s in D['steps']: stairs(mb, ramp, s)
    out['Steps'] = mb.obj('Steps', coll)
    # chrbát prejazdu: Čestné nádvorie -> brána paláca
    mb = MB(); B = {b['id']: b for b in D['blds']}; near = {5131386: (-5.1, 3.4, 2, 9.2, 'm', 6), 5131387: (-6.9, -2.9, 1, -.3, 'h', 5), 5131401: (-1.7, 6.2, 2, 10.6, 'm', 3.6), 115596633: (-6.2, 4.2, 3, 9.2, 'm', 4.5), 369605108: (.5, 9.4, 1, 17.9, 'h', 0), 369605106: (3.3, 8.6, 1, 12.0, 'h', 4.5),
            37409838: (-25.5, -12.2, 3, -6.0, 'h', 0), 37409846: (-16, -4.6, 3, 0.0, 'h', 0), 37409828: (-6.2, -1.6, 1, -.2, 'h', 0), 1021784569: (-8.9, -5.9, 1, -3.9, 'h', 0)}
    for i, (g, e, f, r, k, d) in near.items():
        b = B.get(i)
        if not b: print('chýba', i); continue
        m = b['maxd']; hf = (mansard if k == 'm' else hip)(m, r - e)
        kw = dict(mt='facade', floors=f, dorm=d)
        if i == 369605108: kw.update(wt='round', win=(1.7, 5.0), gap=6.5, passage=None)
        if i == 369605106: kw.update(wt='round', win=(1.5, 3.4), gap=2.9)
        if i == 37409838: kw.update(mt='ashlar', gap=5.5, win=(.7, 1.2), passage=(3.6, 4.6))
        if i == 37409846: kw.update(mt='rubble', gap=4.0, win=(.8, 1.2), passage=None)
        if i == 37409828: kw.update(mt='ochre', roof='roof_metal', gap=9, passage=(2.6, 3.6))
        if i == 1021784569: kw.update(passage=None, gap=9)
        if i == 37409828: viedenska(mb, b['pts']); continue
        building(mb, b, g, e, hf, **kw)
    import zapad
    for x, y in zapad.KRUHY:      # tehlové kruhy v dlažbe
        n = 20
        for k in range(n):
            q = [V((x + r * math.cos(a), y + r * math.sin(a), 0)) for a, r in ((2 * math.pi * k / n, .42), (2 * math.pi * k / n, 1.05), (2 * math.pi * (k + 1) / n, 1.05), (2 * math.pi * (k + 1) / n, .42))]; mb.face([V((p.x, p.y, zat(p.x, p.y) + .025)) for p in q], 'x_b5705f')
    for off, dash in ((0, 1), (4.9, 0), (-4.9, 0)):
        P_ = zapad.CESTY[0][1]; d = 0
        for a, b in zip(P_[1:], P_[2:]):
            W = Wall(a, b); m_ = int(W.L / 1.5)
            for k in range(m_):
                if dash and (k // 2) % 2: continue
                f = [W.P(W.L * (k + i) / m_, 0, off + s_ * .07) for i, s_ in ((0, 1), (1, 1), (1, -1), (0, -1))]; f = [V((v.x, v.y, zat(v.x, v.y) + .035)) for v in f]; mb.face(f if newell(f).z > 0 else f[::-1], 'c_white')
    # Leopoldova brána: portál v múre
    honour(mb); out['Buildings'] = mb.obj('Buildings', coll); mb = MB()
    for b in D['blds']:                    # okolité domy
        cx, cy = b['pts'][0]; mx = sum(p[0] for p in b['pts']) / len(b['pts']); my = sum(p[1] for p in b['pts']) / len(b['pts'])
        if not (-130 < mx < 165 and -145 < my < 225) and b['id'] not in near: continue      # rieši town.py zo ZBGIS a laserových výšok
        if b['id'] in near or b['id'] in (115596648, 115596652, 37409839, 950103752, 115596636, 1128325902, 1128398716, 1128350262, 1551846980, 8160490) or 244267967 < b['id'] < 244267982: continue
        if -128 < cx < 160 and -140 < cy < 215 and b['id'] not in (39447402, 39447403) and b['base'] > -12: print('preskočené', b['id'], b['base'])
        e = max(b['base'] + 3, b['lo'] - .3); hi = max(b['hi'], e + .3); flat = hi - e < 1.6 or b['tags'].get('roof:shape') == 'flat'; k = max(1, round((e - b['base']) / 3.2)); mt = ('facade', 'ochre', 'ochre2', 'facade', 'grey_pl')[b['id'] % 5]; e = min(e, hi - .5)
        building(mb, b, b['base'], e, hip(b['maxd'], .4 if flat else hi - e), mt, k, 0, passage=None, roof='roof_metal' if flat else 'roof')
    out['Town_near'] = mb.obj('Town_near', coll); mb = MB()
    hedges(mb); out['Hedges'] = mb.obj('Hedges', coll); mb = MB(); garden(mb); horse_rider(mb, (-7.55, -69.99), zat(-7.55, -69.99) + 5.75)
    scena(mb); out['Garden'] = mb.obj('Garden', coll); r = ramp.obj('Ramps', coll)
    return T, [o for o in out.values() if o], r
