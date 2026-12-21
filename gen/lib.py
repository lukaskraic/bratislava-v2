"""Stavebné prvky pre Blender: sieť s materiálmi a UV v metroch, steny s otvormi, rímsy, okná, strechy."""
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

V = Vector

def mat(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    return m

class MB:
    """Zbiera plochy. UV sú v metroch, mierku textúry rieši až materiál."""
    def __init__(self):
        self.v, self.f, self.m, self.uv, self.sm = [], [], [], [], []
        self.mats = {}

    def mi(self, name):
        return self.mats.setdefault(name, len(self.mats))

    def face(self, pts, mt, uv=None, smooth=False):
        pts = [V(p) for p in pts]
        if uv is None:
            uv = planar(pts)
        b = len(self.v)
        self.v += [tuple(p) for p in pts]
        self.f.append(tuple(range(b, b + len(pts))))
        self.m.append(self.mi(mt))
        self.uv += [tuple(u) for u in uv]
        self.sm.append(smooth)

    def quad(self, a, b, c, d, mt, uv=None, smooth=False):
        self.face((a, b, c, d), mt, uv, smooth)

    def box(self, c, s, mt, rot=0.0, skip=()):
        """c = stred spodnej podstavy, s = rozmery, rot okolo z"""
        hx, hy, h = s[0] / 2, s[1] / 2, s[2]
        co, si = math.cos(rot), math.sin(rot)
        def P(x, y, z):
            return V((c[0] + x * co - y * si, c[1] + x * si + y * co, c[2] + z))
        p = [P(-hx, -hy, 0), P(hx, -hy, 0), P(hx, hy, 0), P(-hx, hy, 0), P(-hx, -hy, h), P(hx, -hy, h), P(hx, hy, h), P(-hx, hy, h)]
        for n, q in (('b', (3, 2, 1, 0)), ('t', (4, 5, 6, 7)), ('s', (0, 1, 5, 4)), ('e', (1, 2, 6, 5)), ('n', (2, 3, 7, 6)), ('w', (3, 0, 4, 7))):
            if n not in skip:
                self.face([p[i] for i in q], mt)

    def prism(self, poly, z0, z1, mt, top=None, bottom=False, side=True):
        """poly CCW v pôdoryse"""
        n = len(poly)
        if side:
            u = 0
            for i in range(n):
                a, b = poly[i], poly[(i + 1) % n]
                L = math.dist(a[:2], b[:2])
                self.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], mt, [(u, z0), (u + L, z0), (u + L, z1), (u, z1)])
                u += L
        if top is not False:
            self.poly([(p[0], p[1], z1) for p in poly], top or mt)
        if bottom:
            self.poly([(p[0], p[1], z0) for p in reversed(poly)], mt)

    def poly(self, pts, mt, holes=(), uv=None):
        """ľubovoľný rovinný mnohouholník s dierami; normála podľa poradia pts"""
        pts = [V(p) for p in pts]
        loops = [pts] + [[V(p) for p in h] for h in holes]
        allp = [p for l in loops for p in l]
        n = newell(pts)
        uvs = planar(allp, n) if uv is None else uv
        for t in tessellate_polygon(loops):
            a, b, c = (allp[i] for i in t)
            cr = (b - a).cross(c - a)
            if cr.length < 1e-9:
                continue
            if cr.dot(n) < 0:
                t = (t[0], t[2], t[1])
            self.face([allp[i] for i in t], mt, [uvs[i] for i in t])

    def lathe(self, c, prof, mt, seg=16, a0=0.0, a1=2 * math.pi, smooth=True, sx=1.0, sy=1.0):
        """prof = [(r, z)] zdola nahor"""
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        ang = [a0 + (a1 - a0) * i / seg for i in range(seg + 1)]
        l = [0]
        for i in range(1, len(prof)):
            l.append(l[-1] + math.dist(prof[i], prof[i - 1]))
        rm = max(p[0] for p in prof)
        P = lambda k, a: (c[0] + prof[k][0] * math.cos(a) * sx, c[1] + prof[k][0] * math.sin(a) * sy, c[2] + prof[k][1])
        for k in range(len(prof) - 1):
            for i in range(seg):
                a, b = ang[i], ang[i + 1]
                pts = [P(k, a), P(k, b), P(k + 1, b), P(k + 1, a)]
                uv = [(a * rm, l[k]), (b * rm, l[k]), (b * rm, l[k + 1]), (a * rm, l[k + 1])]
                if prof[k][0] < 1e-6:
                    pts, uv = pts[1:], uv[1:]
                elif prof[k + 1][0] < 1e-6:
                    pts, uv = pts[:3], uv[:3]
                self.face(pts, mt, uv, smooth)

    def tube(self, pts, r, mt, seg=8, smooth=True):
        pts = [V(p) for p in pts]
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            up = V((0, 0, 1)) if abs(d.z) < 0.95 else V((1, 0, 0))
            s = d.cross(up).normalized(); t = s.cross(d)
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rings.append([p + s * rr * math.cos(2 * math.pi * k / seg) + t * rr * math.sin(2 * math.pi * k / seg) for k in range(seg)])
        u = 0
        for i in range(len(pts) - 1):
            L = (pts[i + 1] - pts[i]).length
            for k in range(seg):
                k2 = (k + 1) % seg
                rr = r[i] if isinstance(r, (list, tuple)) else r
                a, b = k / seg * 6.28 * rr, (k + 1) / seg * 6.28 * rr
                self.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]][::-1], mt, [(a, u), (b, u), (b, u + L), (a, u + L)][::-1], smooth)
            u += L

    def sweep(self, path, prof, mt, closed=False, smooth=False, caps=True):
        """prof = [(vysunutie von, z)] zdola nahor; von = vpravo od smeru cesty"""
        n = len(path); P = [V((p[0], p[1], p[2] if len(p) > 2 else 0)) for p in path]
        off = mitres([(p.x, p.y) for p in P], closed)
        lens = [0]
        for i in range(n if closed else n - 1):
            lens.append(lens[-1] + (P[(i + 1) % n] - P[i]).length)
        pl = [0]
        for i in range(1, len(prof)):
            pl.append(pl[-1] + math.dist(prof[i], prof[i - 1]))
        Q = lambda i, k: V((P[i].x + off[i][0] * prof[k][0], P[i].y + off[i][1] * prof[k][0], P[i].z + prof[k][1]))
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for k in range(len(prof) - 1):
                self.face([Q(i, k), Q(j, k), Q(j, k + 1), Q(i, k + 1)], mt, [(lens[i], pl[k]), (lens[i + 1], pl[k]), (lens[i + 1], pl[k + 1]), (lens[i], pl[k + 1])], smooth)
        if caps and not closed:
            self.poly([Q(0, k) for k in range(len(prof))][::-1], mt)
            self.poly([Q(n - 1, k) for k in range(len(prof))], mt)

    def merge(self, o, M=None):
        b = len(self.v)
        if M is None:
            self.v += o.v
        else:
            self.v += [tuple(M @ V(p)) for p in o.v]
        inv = {i: n for n, i in o.mats.items()}
        flip = M is not None and M.determinant() < 0
        k = 0
        for f, m, s in zip(o.f, o.m, o.sm):
            uv = o.uv[k:k + len(f)]; k += len(f)
            ff = tuple(b + i for i in f)
            if flip:
                ff, uv = ff[::-1], uv[::-1]
            self.f.append(ff); self.m.append(self.mi(inv[m])); self.sm.append(s); self.uv += uv

    def obj(self, name, coll=None, weld=False, auto_smooth=None):
        if not self.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for n in self.mats:
            me.materials.append(mat(n))
        me.polygons.foreach_set('material_index', self.m)
        me.polygons.foreach_set('use_smooth', self.sm)
        ul = me.uv_layers.new(name='UVMap')
        ul.data.foreach_set('uv', [c for u in self.uv for c in u])
        if weld:
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            bm.to_mesh(me); bm.free()
        me.update()
        ob = bpy.data.objects.new(name, me)
        (coll or bpy.context.scene.collection).objects.link(ob)
        return ob

def newell(p):
    n = V((0, 0, 0))
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n += V(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    return n.normalized() if n.length > 1e-12 else V((0, 0, 1))

def planar(pts, n=None):
    n = n or newell(pts)
    if abs(n.z) > 0.92:
        return [(p.x, p.y) for p in pts]
    s = V((-n.y, n.x, 0)).normalized()
    t = n.cross(s)
    return [(p.dot(s), p.dot(t)) for p in pts]

def mitres(p, closed):
    n = len(p); out = []
    def nr(a, b):
        d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d) or 1e-9
        return (d[1] / L, -d[0] / L)
    for i in range(n):
        a = nr(p[i - 1], p[i]) if (closed or i > 0) else None
        b = nr(p[i], p[(i + 1) % n]) if (closed or i < n - 1) else None
        a, b = a or b, b or a
        m = (a[0] + b[0], a[1] + b[1]); L = math.hypot(*m)
        if L < 1e-6:
            out.append(a); continue
        m = (m[0] / L, m[1] / L); c = max(0.3, m[0] * a[0] + m[1] * a[1])
        out.append((m[0] / c, m[1] / c))
    return out

def outline(o, grow=0.0, seg=8):
    """obrys otvoru v rovine steny (u, z), CCW; o: u stred, z spodok, w, h, a = 'flat'|'seg'|'round'"""
    w, u, z0, h = o['w'] / 2 + grow, o['u'], o['z'] - (grow if not o.get('door') else 0), o['h']
    top = o['z'] + h + grow
    a = o.get('a', 'flat')
    if a == 'flat':
        return [(u - w, z0), (u + w, z0), (u + w, top), (u - w, top)]
    rise = w if a == 'round' else o.get('rise', 0.16 * 2 * w)
    R = (w * w + rise * rise) / (2 * rise); cz = top - R; t = math.asin(min(1, w / R))
    if a == 'round':
        seg = max(seg, 12)
    arc = [(u + R * math.sin(t * (1 - 2 * k / seg)), cz + R * math.cos(t * (1 - 2 * k / seg))) for k in range(seg + 1)]
    return [(u - w, z0), (u + w, z0)] + arc

class Wall:
    """Rovina steny p0->p1, vonkajšia strana je vpravo od smeru. P(u, z, off) -> bod, off = von."""
    def __init__(s, p0, p1):
        s.p0 = V((p0[0], p0[1], 0)); d = V((p1[0], p1[1], 0)) - s.p0
        s.L = d.length; s.d = d / s.L; s.n = V((s.d.y, -s.d.x, 0))
    def P(s, u, z, off=0.0):
        return s.p0 + s.d * u + s.n * off + V((0, 0, z))

def plate(mb, W, z0, z1, ops, mt, off=0.0, u0=0.0, u1=None, flip=False, zlines=None):
    """stena s otvormi rozdelená na bunky po radoch"""
    u1 = W.L if u1 is None else u1
    ops = [o for o in ops if o['u'] > u0 and o['u'] < u1 and o['z'] < z1 and o['z'] + o['h'] > z0]
    rows = {}
    for o in ops:
        rows.setdefault(o.get('row', round(o['z'] + o['h'] / 2, 0)), []).append(o)
    rs = sorted(rows.values(), key=lambda r: min(o['z'] for o in r))
    zs = [z0]
    for a, b in zip(rs, rs[1:]):
        zs.append((max(o['z'] + o['h'] for o in a) + min(o['z'] for o in b)) / 2)
    zs.append(z1)
    def out(pts, holes=()):
        P3 = [W.P(u, z, off) for u, z in pts]; H3 = [[W.P(u, z, off) for u, z in h] for h in holes]
        uv = [(u, z) for u, z in pts] + [(u, z) for h in holes for u, z in h]
        if flip:
            P3 = P3[::-1]; k = len(pts); uv = uv[:k][::-1] + uv[k:]
        mb.poly(P3, mt, H3, uv)
    if not rs:
        out([(u0, z0), (u1, z0), (u1, z1), (u0, z1)]); return
    for r, za, zb in zip(rs, zs, zs[1:]):
        r = sorted(r, key=lambda o: o['u'])
        us = [u0] + [((a['u'] + a['w'] / 2) + (b['u'] - b['w'] / 2)) / 2 for a, b in zip(r, r[1:])] + [u1]
        for o, ua, ub in zip(r, us, us[1:]):
            h = outline(o)
            if o['z'] <= za + 1e-4:      # dvere: otvor siaha po spodok bunky
                b = o['z'] = za
                arc = h[2:] if o.get('a', 'flat') != 'flat' else [h[2], h[3]]
                pl = [(ua, za), (o['u'] - o['w'] / 2, za)] + list(reversed(arc)) + [(o['u'] + o['w'] / 2, za), (ub, za), (ub, zb), (ua, zb)]
                seen = []
                for p in pl:
                    if not seen or math.dist(p, seen[-1]) > 1e-6:
                        seen.append(p)
                out(seen)
            else:
                out([(ua, za), (ub, za), (ub, zb), (ua, zb)], [h])

def reveal(mb, W, o, off0, off1, mt, sill=None):
    """ostenie medzi rovinami off0 (von) a off1 (dnu); normály do otvoru"""
    h = outline(o); n = len(h); u = 0
    for i in range(n):
        a, b = h[i], h[(i + 1) % n]
        L = math.dist(a, b)
        if i == 0 and o.get('door'):
            continue
        m = sill if (i == 0 and sill) else mt
        mb.face([W.P(*a, off0), W.P(*b, off0), W.P(*b, off1), W.P(*a, off1)][::-1] if False else [W.P(*b, off0), W.P(*a, off0), W.P(*a, off1), W.P(*b, off1)][::-1], m,
                [(u + L, 0), (u, 0), (u, off0 - off1), (u + L, off0 - off1)][::-1])
        u += L

def ring(mb, W, o, g0, g1, off0, off1, mt):
    """rám (šambrána) okolo otvoru medzi zväčšením g0 a g1, predná plocha v off1"""
    a, b = outline(o, g0), outline(o, g1); n = len(a)
    for i in range(n):
        j = (i + 1) % n
        if o.get('door') and i == 0:
            continue
        mb.quad(W.P(*b[i], off1), W.P(*b[j], off1), W.P(*a[j], off1), W.P(*a[i], off1), mt)
        mb.quad(W.P(*b[i], off0), W.P(*b[j], off0), W.P(*b[j], off1), W.P(*b[i], off1), mt)
        mb.quad(W.P(*a[j], off0), W.P(*a[i], off0), W.P(*a[i], off1), W.P(*a[j], off1), mt)

def wbox(mb, W, u0, u1, z0, z1, o0, o1, mt):
    p = [W.P(u, z, o) for o in (o0, o1) for z in (z0, z1) for u in (u0, u1)]
    for q in ((4, 5, 7, 6), (1, 0, 2, 3), (0, 4, 6, 2), (5, 1, 3, 7), (6, 7, 3, 2), (0, 1, 5, 4)):
        mb.face([p[i] for i in q], mt)

def window(mb, W, o, off, glass='glass', frame='win_wood', cols=2, rows=3, t=0.07, both=True):
    """okno: rám, stĺpik, priečky a sklo v rovine off"""
    u, w, z0, z1 = o['u'], o['w'], o['z'], o['z'] + o['h']
    h = outline(o)
    mb.poly([W.P(a, b, off - t / 2) for a, b in h], glass, uv=[(a, b) for a, b in h])
    fr = dict(o); ring(mb, W, fr, -0.10, 0.0, off - t, off, frame)
    if both:
        a, b = outline(o, -0.10), outline(o, 0.0)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mb.quad(W.P(*a[i], off - t), W.P(*a[j], off - t), W.P(*b[j], off - t), W.P(*b[i], off - t), frame)
    zt = z1 - (0 if o.get('a', 'flat') == 'flat' else (o.get('rise', 0.16 * w) * 0.15))
    wbox(mb, W, u - 0.055, u + 0.055, z0, zt, off - t - 0.01, off + 0.02, frame)
    for c in range(1, cols * 2):
        if c != cols:
            x = u - w / 2 + w * c / (cols * 2); wbox(mb, W, x - 0.018, x + 0.018, z0, zt - 0.03, off - t + 0.01, off - 0.005, frame)
    for r in range(1, rows + 1):
        if r < rows or o.get('a', 'flat') != 'flat':
            z = z0 + (z1 - (0 if o.get('a', 'flat') == 'flat' else o.get('rise', 0.16 * w)) - z0) * r / rows
            hh = 0.045 if r == rows - 1 and rows > 2 else 0.018
            wbox(mb, W, u - w / 2, u + w / 2, z - hh, z + hh, off - t + 0.005, off - 0.003 + (0.02 if hh > 0.02 else 0), frame)

def ring_poly(poly, d):
    """odsadenie CCW mnohouholníka von o d"""
    m = mitres(poly, True)
    return [(p[0] + q[0] * d, p[1] + q[1] * d) for p, q in zip(poly, m)]

def arch_z(x, half, spring, rise):
    """výška segmentovej / valenej klenby v osovej vzdialenosti x"""
    R = (half * half + rise * rise) / (2 * rise)
    return spring + math.sqrt(max(0, R * R - x * x)) - (R - rise)

def export(coll_objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll_objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_image_format='NONE', export_yup=True,
                              export_apply=False, export_tangents=False, export_animations=False, export_materials='EXPORT')
