"""Stromy: kmeň s vetvami a listové karty s normálami od stredu koruny; 3 veľké, 2 strihané, ker; hrubá verzia do diaľky."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def tree(name, seed, kind, far=False):
    R = random.Random(seed); mb = MB(); nrm = []; tips = []; rnd = lambda s: V((R.uniform(-s, s), R.uniform(-s, s), R.uniform(-s, s)))
    if kind == 'ball': H, cr, cz, rz, tr = 1.0, .36, .66, .34, .022
    elif kind == 'bush': H, cr, cz, rz, tr = 1.0, .62, .45, .5, .02
    else: H, cr, cz, rz, tr = 1.0, R.uniform(.30, .37), .60, .40, .022
    ctr = V((0, 0, cz)); pts = [V((0, 0, -.03)), V((R.uniform(-.01, .01), 0, .15)), V((R.uniform(-.02, .02), R.uniform(-.02, .02), .34)), V((R.uniform(-.03, .03), R.uniform(-.03, .03), .62)), V((0, 0, .86))]
    mb.tube(pts, [tr * 1.35, tr, tr * .85, tr * .5, tr * .15], 'bark', 5 if far else 9)
    if not far:
        for k in range(14 if kind == 'big' else 8):
            t = .30 + .5 * k / 14 if kind == 'big' else .42 + .3 * k / 8; b = V((0, 0, t)); an = k * 2.4 + R.uniform(-.4, .4); r = cr * R.uniform(.65, .95) * math.sqrt(max(.15, 1 - ((t + .1 - cz) / rz) ** 2)); e = b + V((math.cos(an) * r, math.sin(an) * r, R.uniform(.08, .2))); m = (b + e) / 2 + V((0, 0, -.02)) + rnd(.02); mb.tube([b, m, e], [tr * .42, tr * .26, tr * .08], 'bark', 5)
            for _ in range(3): e2 = e + rnd(.1); mb.tube([m, (m + e2) / 2 + rnd(.02), e2], [tr * .2, tr * .12, tr * .04], 'bark', 4)
    nv = len(mb.v)
    lob = [(rnd(1).normalized() * R.uniform(.45, .7), R.uniform(.38, .55)) for _ in range(16)] if kind == 'big' else []
    n = {'big': 950, 'ball': 420, 'bush': 200}[kind]; n = n // 7 if far else n; s0 = {'big': .062, 'ball': .085, 'bush': .16}[kind] * (2.35 if far else 1); i = 0
    while i < n:
        if lob: c, r = lob[R.randrange(16)]; d = rnd(1).normalized(); q = c + d * r * R.uniform(.72, 1.02)
        else: d = rnd(1).normalized(); q = d * R.uniform(.8, 1.0)
        if q.length > 1.12: continue
        p = ctr + V((q.x * cr, q.y * cr, q.z * rz)); 
        if p.z < .2 and kind == 'big': continue
        i += 1; out = (V((q.x, q.y, q.z * .8 + .15)) + d * .5).normalized(); f = (out + rnd(.75)).normalized(); a = f.cross(V((0, 0, 1)) if abs(f.z) < .9 else V((1, 0, 0))).normalized(); b = f.cross(a); w = R.uniform(0, 6.28); a, b = a * math.cos(w) + b * math.sin(w), b * math.cos(w) - a * math.sin(w); s = s0 * R.uniform(.75, 1.25)
        mb.face([p - a * s - b * s, p + a * s - b * s, p + a * s + b * s, p - a * s + b * s], 'leaf', [(0, 0), (1, 0), (1, 1), (0, 1)], True); nrm += [out] * 4
    o = mb.obj(name); me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); base = [tuple(v.normal) for v in me.vertices[:nv]]; me.normals_split_custom_set_from_vertices(base + [tuple(x) for x in nrm]); return o
obs = []
for nm, sd, k in (('big0', 3, 'big'), ('big1', 8, 'big'), ('big2', 21, 'big'), ('ball0', 5, 'ball'), ('ball1', 6, 'ball'), ('bush0', 7, 'bush')): obs += [tree(nm, sd, k), tree(nm + '_far', sd, k, True)]
export(obs, ROOT + '/godot/models/trees.glb'); print({o.name: len(o.data.polygons) for o in obs})
