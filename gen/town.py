"""Mesto: fasády, strechy, terén, Dóm sv. Martina s interiérom, Michalská brána, radničná veža, Most SNP. Vstup: out/town.json z town_prep.py."""
import sys, os, json, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from lib import *
from palace import O
import pamiatky as PM
from veze import veze
from lode import lode
bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = json.load(open(ROOT + '/out/town.json')); Z = np.load(ROOT + '/out/tterrain.npy').astype(float); X0, Y0 = -378., -700.; R = random.Random(4); BB = (-214, 180, -222, 225); WALK = (180, -335, 775, 425)
def zat(x, y):
    j = min(max(x - X0, 0), Z.shape[1] - 1.001); i = min(max(y - Y0, 0), Z.shape[0] - 1.001); a, b = int(i), int(j); s, t = i - a, j - b
    return float((Z[a, b] * (1 - t) + Z[a, b + 1] * t) * (1 - s) + (Z[a + 1, b] * (1 - t) + Z[a + 1, b + 1] * t) * s)
def inpoly(x, y, P):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
        j = i
    return c
def dseg(x, y, L):
    m = 1e9
    for (ax, ay), (bx, by) in zip(L, L[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); m = min(m, math.hypot(ax + dx * t - x, ay + dy * t - y))
    return m
STREETS = [[(476, -25), (478, 60), (480, 200), (490, 300)], [(478, -22), (560, 22), (640, 72)], [(482, 165), (560, 118), (600, 110)], [(570, 125), (605, 205), (590, 240)], [(385, -170), (480, -115), (640, -45), (740, 0)], [(655, 95), (690, 20)], [(355, -110), (470, -50)]]
SKIP = lambda b: b['name'] and 'Dóm' in b['name'] or b['walk'] and b['id'] and (math.dist(b['c'], (493.7, 312)) < 3 or math.dist(b['c'], (636.8, 166.3)) < 3)
I = {}; cells = {}; SIGN = []
def inst(k, x, y, z, a, sx=1., sz=1.): I.setdefault(k, []).extend([round(x, 2), round(y, 2), round(z, 2), round(a, 3), round(sx, 2), round(sz, 2)])
def cell(x, y, k): return cells.setdefault((k, int(x // 90), int(y // 90)), MB())
PAL = ['c_cream', 'c_white', 'c_ochre', 'c_sand', 'c_pink', 'c_green', 'c_blue', 'c_grey', 'c_yellow', 'c_peach']; PW = [5, 5, 4, 4, 2, 2, 1.4, 3, 3, 3]
ROOF = dict(tile='roof_town', tile2='roof_old', dark='roof_dark', copper='copper', zinc='zinc', flat='roof_flat')
FIX = {'Múzeum mesta': ('c_white', 'roof_old'), 'Primaciálny': ('c_pink', 'roof_old'), 'Univerzitná': ('c_cream', 'roof'), 'Carlton': ('c_sand', 'roof_dark'), 'Slovenská národná gal': ('c_white', 'roof_dark'), 'Bratislava magistrát': ('c_sand', 'roof_old')}
POI = D['poi']
OVR = {'28A099B2': ('x_c3cdb9', 'roof_old', 'w_shut', 5)}      # podľa fotky: šedozelený dom so zelenými okenicami na Hlavnom námestí
def svetla(h):
    """farby z fotiek odčítané v tieni by dali tmavé domy; omietka má jas aspoň 0,62"""
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]; l = (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255
    if l >= .62: return h
    k = .68 / max(l, .05); m = sum(c) / 3 * k; return ''.join(f'{int(max(0, min(255, m + (v * k - m) * .75))):02x}' for v in c)
def house(b):
    pas = [(p, w) for p, w in b['pas'] if math.dist(p[:2], p[2:]) > 2]
    x, y = b['c']; rr = random.Random(b['id']); mt = rr.choices(PAL, PW)[0]; old = inpoly(x, y, D['old']) or x < 330; e = b['e']; walk = b['walk']; W_ = cell(x, y, 'ColW'); T_ = cell(x, y, 'Roof'); rm = ROOF[b['rc']]; fx = next((v for k, v in FIX.items() if b['name'] and b['name'].startswith(k)), None)
    if fx: mt, rm = fx
    sp = PM.SPEC.get((b['id'] or '')[:8])
    if sp and sp.get('skip'): return
    if sp: fx = mt, rm = sp['mt'], sp['rm']
    for t in b['roof']:
        p = [V(q) for q in t]; n = newell(p)
        if n.length < .5: continue
        if n.z < 0: p.reverse()
        T_.face(p, rm)
    h = e - b['base']; nf = b['lv'] if b['lv'] and 2.5 < h / b['lv'] < 5.4 else max(1, round((h - .5) / (3.7 if old else 3.2))); nf = sp['lv'] if sp else nf; style = 'w_plain'; door = False; long_ = max((math.dist(w[:2], w[2:4]) for w in b['walls'] if not w[4] and w[5] == 0), default=0)
    segs = []; ob = {} if sp else b.get('obs', {}); own = max((o for l in ob.values() for o in l), key=lambda o: o[8], default=None)
    near = sorted(D['pool'], key=lambda p: math.dist(p[:2], b['c']))[:9]; local = lambda q: 'x_' + svetla(q.choice(near)[2])
    if not fx: mt = 'x_' + svetla(own[2]) if own else local(rr) if near and math.dist(near[0][:2], b['c']) < 160 else mt
    for i, w in enumerate(b['walls']):
        L = math.dist(w[:2], w[2:4]); cs = []; cut = lambda p, q, o: cs.append([p, q, o])
        def gap(p, q):
            if q - p < .05: return
            n = max(1, round((q - p) / 15)) if walk and old and not fx and q - p > 21 else 1
            for k in range(n): cut(p + (q - p) * k / n, p + (q - p) * (k + 1) / n, None)
        if str(i) in ob:
            l = [list(o) for o in ob[str(i)]]; l[0][0] = 0 if l[0][0] < 3 else l[0][0]; l[-1][1] = L if L - l[-1][1] < 3 else l[-1][1]
            for p, q in zip(l, l[1:]):
                if 0 < q[0] - p[1] < 3: p[1] = q[0]
            u = 0
            for o in l: gap(u, o[0]); cut(o[0], o[1], o); u = o[1]
            gap(u, L)
        elif walk and old and not fx and not w[4] and w[5] == 0 and L > 21: gap(0, L)
        else: segs.append((w, False, None)); continue
        for p, pw in pas:      # hranica domov nesmie preťať prejazd
            for x, y in (p[:2], p[2:]):
                dx, dy = (w[2] - w[0]) / L, (w[3] - w[1]) / L; u = (x - w[0]) * dx + (y - w[1]) * dy
                if abs((x - w[0]) * dy - (y - w[1]) * dx) > .5: continue
                for c0, c1 in zip(cs, cs[1:]):
                    if abs(c0[1] - u) < pw / 2 + .5: v = u + pw / 2 + .6 if u + pw / 2 + .6 < c1[1] - 1 else u - pw / 2 - .6; c0[1] = c1[0] = v
        for p, q, o in cs:
            if q - p > .05: segs.append(([w[0] + (w[2] - w[0]) * p / L, w[1] + (w[3] - w[1]) * p / L, w[0] + (w[2] - w[0]) * q / L, w[1] + (w[3] - w[1]) * q / L, 0, 0], True, o))
    mod = any(k in str(b['name']) for k in ('Národná rada', 'River Center')); ov = OVR.get((b['id'] or '')[:8])
    if mod: mt = 'x_e4e1d8'; fx = True
    if ov: mt, rm_, _, nf = ov; fx = True
    mt0, prev = mt, None; ORN = dict(plain=['w_plain', 'w_sill'], moderate=['w_corn', 'w_sill'], rich=['w_ped']); style = st0 = rr.choice(ORN[own[6]] if own and own[6] in ORN else ['w_plain', 'w_sill', 'w_sill', 'w_corn'] if old else ['w_plain', 'w_sill']); nf0 = nf
    if ov: style = st0 = ov[2]
    for wi, (w, part, o) in enumerate(segs):
        a, c = w[:2], w[2:4]; L = math.dist(a, c); mt, style, nf, cols, gf = mt0, st0, nf0, None, None
        if L < .05: continue
        if part:
            q = random.Random(f'{a[0]:.1f}{a[1]:.1f}'); door = False; long_ = L
            if o:
                mt = mt0 if fx else 'x_' + svetla(o[2]); style = st0 if ov else q.choice(ORN.get(o[6], ['w_sill'])); gf = o[5]
                if o[3] and 2.6 < h / o[3] < 5.4: nf = o[3]
                if o[4] and 1.8 < L / o[4] < 4.6: cols = o[4]
            elif not fx: mt = local(q) if near and prev else mt; style = st0 if ov else q.choice(['w_plain', 'w_sill', 'w_corn'])
            prev = mt
        W = Wall(a, c); PO = []
        for p, pw in pas:
            for x, y in (p[:2], p[2:]):
                d_ = V((x, y, 0)) - W.p0; u = d_.dot(W.d)
                if abs(d_.dot(W.n)) < .5 and .6 < u < L - .6 and L > 2.6: pw_ = min(pw, L - .6); PO.append(O(min(max(u, pw_ / 2 + .2), L - pw_ / 2 - .2), 0, pw_, 3.6 if e - zat(x, y) > 4.6 else 2.6, 'seg', rise=pw_ * .28, s='g', door=1))
        g = [zat(*W.P(u, 0, .8).xy) for u in np.linspace(0, L, max(2, int(L / 4) + 1))]; lo, hi = min(g) - .6, max(g)
        if w[4]:
            if PO: o_ = PO[0]; lo = o_['z'] = zat(*W.P(o_['u'], 0).xy) - .3; o_['h'] += .3; plate(W_, W, lo, max(e, lo + 4), [o_], mt); continue
            pr = w[6]; pts = [(0, lo)] + [(L, lo)] + [(L * k / (len(pr) - 1), max(pr[k], lo + .5)) for k in range(len(pr) - 1, -1, -1)]; W_.poly([W.P(u, z) for u, z in pts], mt, uv=pts); continue
        if PO:
            o_ = PO[0]; z_ = zat(*W.P(o_['u'], 0, .3).xy) - .3; o_['z'] = z_; o_['h'] += .3; zt_ = z_ + o_['h'] + .3; hw_ = o_['w'] / 2
            for u0, u1 in ((0, o_['u'] - hw_ - .15), (o_['u'] + hw_ + .15, L)): W_.quad(W.P(u0, lo), W.P(u1, lo), W.P(u1, zt_), W.P(u0, zt_), mt, [(u0, lo), (u1, lo), (u1, zt_), (u0, zt_)])
            plate(W_, W, z_, zt_, [o_], mt, u0=o_['u'] - hw_ - .15, u1=o_['u'] + hw_ + .15); W_.quad(W.P(0, zt_), W.P(L, zt_), W.P(L, e), W.P(0, e), mt, [(0, zt_), (L, zt_), (L, e), (0, e)]); ring(T_, W, o_, 0, .22, 0, .08, 'c_stone')
        else: W_.quad(W.P(0, lo), W.P(L, lo), W.P(L, e), W.P(0, e), mt, [(0, lo), (L, lo), (L, e), (0, e)])
        if L < .6: continue
        T_.sweep([(*W.P(0, 0).xy, e), (*W.P(L, 0).xy, e)], [(0, -.6), (.08, -.55), (.1, -.35), (.32, -.18), (.36, 0), (.36, .1), (0, .14)] if walk else [(0, -.3), (.35, -.05), (.35, .1), (0, .12)], 'trim', caps=walk)
        if mod:      # Národná rada: kamenný obklad a pásové okná so zvislými lamelami
            nk = max(1, round((e - hi) / 3.7)); H_ = (e - hi) / nk
            if L > 2.2:
                for k in range(nk):
                    z0, z1 = hi + k * H_ + H_ * .3, hi + k * H_ + H_ * .8; T_.quad(W.P(.7, z0, .02), W.P(L - .7, z0, .02), W.P(L - .7, z1, .02), W.P(.7, z1, .02), 'cityglass', [(0, 0), (L, 0), (L, 1.7), (0, 1.7)])
                    for a_, b_ in ((z0 - .12, z0), (z1, z1 + .12)): wbox(T_, W, .55, L - .55, a_, b_, 0, .14, 'trim')
                    for u in np.arange(.7, L - .6, 1.35): wbox(T_, W, u - .035, u + .035, z0, z1, 0, .11, 'metal_dark')
            continue
        if sp and (wi in sp['own'] or 'kostol' in sp): PM.okras(b, wi, W_, T_, W, hi, e); continue
        ang = math.atan2(W.d.y, W.d.x); mx, my, _ = W.P(L / 2, 0, 3); shop = walk and w[5] == 0 and L > 4.5 and any(dseg(mx, my, s) < (11 if k != 4 else 34) for k, s in enumerate(STREETS)); f0 = hi + .15; fh = (e - f0 - .5) / nf
        if fh < 2.3: nf_ = max(1, int((e - f0 - .5) / 2.7)); fh = (e - f0 - .5) / nf_
        else: nf_ = nf
        if e - f0 < 2.4: continue
        if walk:
            for u0, u1 in ([(0, L)] if not PO else [(0, PO[0]['u'] - PO[0]['w'] / 2 - .22), (PO[0]['u'] + PO[0]['w'] / 2 + .22, L)]): u1 > u0 and wbox(T_, W, u0, u1, lo, hi + .55, 0, .07, 'c_plinth')
            if nf_ > 1 and w[5] == 0: wbox(T_, W, 0, L, f0 + fh - .1, f0 + fh + .12, 0, .1, 'trim')
        pois = [p for p in POI if walk and -8 < (V((p[0], p[1], 0)) - W.p0).dot(W.n) < 2.5 and 0 < (V((p[0], p[1], 0)) - W.p0).dot(W.d) < L] if w[5] == 0 else []; shop = (bool(pois) or shop and rr.random() < .35) and L > 3.5 if gf is None else gf in ('shop', 'arcade') and L > 3.5; n = cols or (max(1, int(L / (2.9 if old else 3.0))) if L > 1.9 else 0)
        for m in range(n):
            u = L * (m + .5) / n
            for f in range(nf_):
                z = f0 + fh * f; hw = min(1.9, fh * .56)
                if f == 0 and PO and abs(u - PO[0]['u']) < PO[0]['w'] / 2 + .8: continue
                if f == 0 and walk and w[5] == 0:
                    if not door and L > .6 * long_ and m == n // 2: door = True; inst(rr.choice(['door', 'door', 'door2']), *W.P(u, hi), ang, 1, min(1.1, fh / 3.7)); continue
                    if shop and L / n > 2.6:
                        q = rr.random(); inst('shop_a' if gf == 'arcade' or style == 'w_ped' or o and o[7] != 'rect' else ('shop_b', 'shop_c', 'shop_d')[int(abs(a[0] * 7 + a[1] * 3)) % 3], *W.P(u, hi), ang, 1, min(1.15, fh / 3.6))
                        if q < .15: inst('awning', *W.P(u, hi + min(2.95, fh * .8)), ang)
                        continue
                    inst('w_bar', *W.P(u, z + fh * .3), ang, 1, hw / 1.8 * .9); continue
                inst(style if w[5] == 0 and walk else 'w_plain', *W.P(u, z + fh * .26), ang, 1, hw / 1.8)
        if part: wbox(T_, W, 0, .22, hi + .5, e - .5, 0, .05, 'trim')
        if shop and rr.random() < .8: inst('lantern', *W.P(L * .5 + .1, hi + 3.6), ang)
        for p in pois[:3]:
            if p[2] and len(p[2]) < 26: u = min(max((V((p[0], p[1], 0)) - W.p0).dot(W.d), 1.4), L - 1.4); SIGN.append([*[round(v, 2) for v in W.P(u, hi + min(3.0, fh * .84), .38)], round(ang, 3), p[2]])
        if any(p[4] or p[3] in ('cafe', 'restaurant', 'bar', 'pub') and rr.random() < .35 for p in pois) and L > 5:
            for u in np.arange(2, min(L - 1.5, 12), 3.4): 
                p = W.P(u, 0, 3.6); inst('cafe', p.x, p.y, zat(p.x, p.y), ang + rr.random())
    for (ax, ay, bx, by), pw in pas:
        W = Wall((ax, ay), (bx, by)); n = max(1, int(W.L / 3)); hh = 3.6 if e - b['base'] > 4.6 else 2.6; q = pw / 2; pf = [(q * (1 - 2 * k / 8), hh - pw * .28 * (2 * k / 8 - 1) ** 2) for k in range(9)]; pf = [(q, -.5)] + pf + [(-q, -.5)]
        for i in range(n):
            u0, u1 = W.L * i / n, W.L * (i + 1) / n; z0, z1 = zat(*W.P(u0, 0).xy), zat(*W.P(u1, 0).xy)
            for (o0, h0), (o1, h1) in zip(pf, pf[1:]): W_.quad(W.P(u0, z0 + h0, o0), W.P(u1, z1 + h0, o0), W.P(u1, z1 + h1, o1), W.P(u0, z0 + h1, o1), mt)
    if (b['id'] or '').startswith('F5D12577'): SIGN.append(PM.sndstred(b, W_, T_, zat(727, -6)))
    if b['rc'] != 'flat' and not sp and walk and b['roof'] and b['r'] - e > 1.5:
        tris = sorted(b['roof'], key=lambda t: -max(p[2] for p in t))
        for k in range(min(3, 1 + b['area'] // 160)): q = tris[min(len(tris) - 1, k * 3)]; i = max(q, key=lambda p: p[2]); inst('chimney', i[0], i[1], i[2] - .9, rr.random() * .4)
        for w in b['walls']:
            L = math.dist(w[:2], w[2:4]); sl = (b['r'] - e) / b['m']
            if not w[4] and w[5] == 0 and L > 7 and sl > .5 and rr.random() < .55:
                W = Wall(w[:2], w[2:4])
                for u in np.arange(2.2, L - 1.5, 4.6): inst('dormer', *W.P(u, e + sl * 1.2, -1.2), math.atan2(W.d.y, W.d.x))
for b in D['b']:
    if not SKIP(b): house(b)
print('domy', round(time.time() - t0, 1))
# ---------------------------------------------------------------- pomocné pre gotiku a veže
def pointed(w, h, n=7):
    """lomený oblúk: (u, z) od spodku, CCW"""
    s = h - w * .87; arc = [(w / 2 - w * (1 - math.cos(k / n * math.pi / 3)), s + w * math.sin(k / n * math.pi / 3)) for k in range(n + 1)]; return [(-w / 2, 0), (w / 2, 0)] + arc + [(-u, z) for u, z in reversed(arc[:-1])]
def gwall(mb, W, z0, z1, ops, m_out, m_in, th=1.3, inner=None):
    """múr s lomenými oknami: vonkajšia aj vnútorná strana, ostenia, vitráž, kružba"""
    for off, mt, fl in ((0, m_out, False), (-th, m_in, True)):
        if mt is None: continue
        a, b = (0, W.L) if not fl or inner is None else inner; us = sorted(ops, key=lambda o: o[0]); ed = [a] + [(p[0] + q[0]) / 2 for p, q in zip(us, us[1:])] + [b]
        if not us: ed = [a, b]
        for i in range(len(ed) - 1):
            pl = [(ed[i], z0), (ed[i + 1], z0), (ed[i + 1], z1), (ed[i], z1)]; holes = []
            if us:
                u, z, w, h, k = us[i]; hh = [(u + q, z + r) for q, r in pointed(w, h)]
                if k == 'door' : pl = [(ed[i], z0), (u - w / 2, z0)] + [p for p in hh[2:]][::-1][0:] + [(u + w / 2, z0), (ed[i + 1], z0), (ed[i + 1], z1), (ed[i], z1)]
                else: holes = [hh]
            P = [W.P(*p, off) for p in pl]; H = [[W.P(*p, off) for p in h_] for h_ in holes]; uv = pl + [q for h_ in holes for q in h_]
            if fl: P = P[::-1]; uv = pl[::-1] + [q for h_ in holes for q in h_]
            mb.poly(P, mt, H, uv)
    for u, z, w, h, k in ops:
        hh = [(u + q, z + r) for q, r in pointed(w, h)]; n = len(hh)
        for i in range(n):
            a, b = hh[i], hh[(i + 1) % n]
            if k == 'door' and i == 0: continue
            mb.quad(W.P(*a, 0), W.P(*a, -th), W.P(*b, -th), W.P(*b, 0), 'dom_trim')
        for off in (0, -th) if m_in else (0,): 
            g = [(u + q * (1 + .4 / w), z - (.0 if k == 'door' else .15) + r * (1 + .3 / h)) for q, r in pointed(w, h)]; s = .08 if off == 0 else -.08
            for i in range(1 if k == 'door' else 0, n):
                j = (i + 1) % n; mb.quad(W.P(*g[i], off + s), W.P(*g[j], off + s), W.P(*hh[j], off + s), W.P(*hh[i], off + s), 'dom_trim'); mb.quad(W.P(*g[i], off), W.P(*g[j], off), W.P(*g[j], off + s), W.P(*g[i], off + s), 'dom_trim')
        if k == 'door': continue
        mb.poly([W.P(*p, -th / 2) for p in hh], 'stained', uv=[(p[0] - u + w / 2, p[1] - z) for p in hh])
        for c in range(1, 3 if w > 1.5 else 2): x = u - w / 2 + w * c / (3 if w > 1.5 else 2); wbox(mb, W, x - .05, x + .05, z, z + h - w * .62, -th / 2 - .09, -th / 2 + .09, 'dom_trim')
        r = w * .24; c = V((u, 0, z + h - w * .5)); q = [W.P(u + r * math.cos(a), z + h - w * .45 + r * math.sin(a), -th / 2) for a in np.linspace(0, 2 * math.pi, 13)]; mb.tube(q, .055, 'dom_trim', 5)
def frame(o, a): return Matrix.Translation(V(o)) @ Matrix.Rotation(a, 4, 'Z')
# ---------------------------------------------------------------- Dóm sv. Martina
def dom():
    ang = math.atan2(13.6, 42.4); o = (332.75, -46.9); fl = zat(*(frame((*o, 0), ang) @ V((18, 15.5, 0))).xy) + .12; M = frame((*o, fl), ang); t = MB(); NV = 13.2; E0, E1 = 14.2, 20.4; NL = 44.5; CL = 70.2; CV = 6.6
    S = 'dom_stone'; IN = 'c_white'
    # loď: severná a južná stena, západná a východná
    un = [15.6, 22.6, 29.8, 37, 42.0]; opsN = [(NL - 18, -.12, 2.7, 4.6, 'door')] + [(NL - u, 5.2, 1.9, 7.4, 'w') for u in (25.2, 32.5, 39.7)]
    gwall(t, Wall((NL, NV), (0, NV)), -.12, E0, opsN, S, IN, inner=(1.3, NL - 13.2)); gwall(t, Wall((0, -NV), (NL, -NV)), -.12, E0, [(u, 4.2, 1.9, 8.4, 'w') for u in (17.6, 25.2, 32.5, 39.7)], 'dom_plaster', IN, inner=(13.2, NL - 1.3))
    gwall(t, Wall((0, NV), (0, -NV)), -.12, E0, [(4.5, 5, 1.6, 6, 'w'), (2 * NV - 4.5, 5, 1.6, 6, 'w')], 'dom_plaster', None); t.quad(V((13.2, -NV, -.12)), V((13.2, NV, -.12)), V((13.2, NV, 16.5)), V((13.2, -NV, 16.5)), IN)
    for s in (-1, 1): W = Wall((NL, s * NV if s < 0 else CV), (NL, -CV if s < 0 else NV)); gwall(t, W, -.12, E0, [(W.L / 2 + s * .6, 5, 1.5, 6.5, 'w')], S, IN)
    # chór
    apse = [(44.5, -CV), (62.5, -CV), (68.4, -3.0), (68.4, 3.0), (62.5, CV), (44.5, CV)]
    for a, b in zip(apse, apse[1:]):
        W = Wall(a, b); n = 3 if W.L > 12 else 1; gwall(t, W, -.12, E1, [(W.L * (k + .5) / n, 4.6, 1.8 if W.L > 5 else 1.7, 13.2, 'w') for k in range(n)], 'dom_trim', IN, 1.0)
    # vnútorný štít medzi loďou a chórom (víťazný oblúk)
    hh = pointed(9.6, 14.4, 10); pl = [(-11.9, 0), (-4.8, 0)] + hh[2:][::-1] + [(4.8, 0), (11.9, 0), (11.9, 17), (-11.9, 17)]
    t.poly([V((43.2, -u, z)) for u, z in pl][::1], IN); 
    for (a, z), (b, y) in zip(hh[1:], hh[2:]): t.quad(V((43.2, a, z)), V((45.5, a, z)), V((45.5, b, y)), V((43.2, b, y)), 'dom_trim')
    for q in (((13.2, 11.9), (43.2, 11.9)), ((43.2, -11.9), (13.2, -11.9))): t.quad(V((*q[0], 14.1)), V((*q[1], 14.1)), V((*q[1], 15.9)), V((*q[0], 15.9)), IN)
    # podlaha a stupne
    t.box((28.5, 0, -.3), (31, 23.8, .3), 'tiles', skip=('b',)); t.poly([V((x, y, .02)) for x, y in [(43, -5.6), (62.2, -5.6), (67.4, -2.6), (67.4, 2.6), (62.2, 5.6), (43, 5.6)]], 'tiles')
    for k in range(3): t.box((58 + k * .5, 0, 0), (9 - k, 8.5 - k * 1.2, .17 * (k + 1)), 'marble')
    t.box((18, NV - .65, -.12), (2.7, 1.5, .1), 'slab')
    # piliere, klenby
    pu = [13.2, 20.7, 28.2, 35.7, 43.2]; pv = [-11.9, -4.6, 4.6, 11.9]; sp = 9.0
    for u in pu[1:-1]:
        for v in (-4.6, 4.6): t.lathe((u, v, 0), [(.95, 0), (.95, .5), (.8, .7), (.68, .9), (.68, sp - .3), (.85, sp - .1), (.85, sp + .1)], 'dom_trim', 8, a0=math.pi / 8, a1=math.pi * 2.125, smooth=False)
    pa = lambda x, w: math.sqrt(max(0, w * w - (abs(x) + w / 2) ** 2))       # lomený oblúk nad rozpätím w
    def vault(u0, u1, v0, v1, z0, top, ribs=True, n=14):
        a, b = u1 - u0, v1 - v0; ka, kb = top / (a * .866), top / (b * .866); f = lambda s, r: z0 + max(pa((s - .5) * a, a) * ka, pa((r - .5) * b, b) * kb)
        g = [[V((u0 + a * i / n, v0 + b * j / n, f(i / n, j / n))) for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n): t.quad(g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j], IN, smooth=True)
        for w in ([g[i][i] for i in range(n + 1)], [g[i][n - i] for i in range(n + 1)], g[0], g[n], [r[0] for r in g], [r[n] for r in g], [g[i // 2][n // 2 + (i + 1) // 2] if i <= n else 0 for i in range(n + 1)] if False else None):
            if w: t.tube([p - V((0, 0, .06)) for p in w], .13, 'dom_trim', 6)
        t.lathe((u0 + a / 2, v0 + b / 2, z0 + top - .25), [(0, 0), (.38, .05), (.38, .25)], 'gold', 12)
    for u0, u1 in zip(pu, pu[1:]):
        for v0, v1 in zip(pv, pv[1:]): vault(u0, u1, v0, v1, sp, 6.6)
    for k in range(3): vault(45.5 + k * 5.67, 45.5 + (k + 1) * 5.67, -5.6, 5.6, 10.5, 6.4)
    vault(62.5, 67.6, -4.6, 4.6, 10.5, 6.2)
    for s in (-1, 1): t.quad(*[V(p) for p in ((62.5, s * 5.6, 10), (67.6, s * 2.9, 10), (67.6, s * 2.9, 17), (62.5, s * 5.6, 17))][::s], IN)
    # zariadenie: lavice, oltár, kazateľnica, organ
    for k in range(17):
        for s in (-1, 1): x = 17.5 + k * 1.15; t.box((x, s * 2.75, .42), (.42, 3.0, .06), 'wood_dark'); t.box((x - .22, s * 2.75, .1), (.05, 3.0, .85), 'wood_dark'); [t.box((x, s * 2.75 + q * 1.53, 0), (.55, .07, 1.02), 'wood_dark') for q in (-1, 1)]
    t.quad(V((14.5, -.8, .015)), V((57, -.8, .015)), V((57, .8, .015)), V((14.5, .8, .015)), 'carpet_red')
    for s in (-1, 1):
        for k in range(8): t.box((47 + k * 1.15, s * 4.9, 0), (1.05, .7, 1.1), 'wood_dark'); t.box((47 + k * 1.15, s * 5.35, 0), (1.1, .15, 3.0), 'wood_dark'); t.lathe((47 + k * 1.15, s * 5.3, 3.0), [(.5, 0), (.3, .25), (.05, .8), (0, 1.0)], 'wood_dark', 4)
    t.box((60, 0, .51), (1.2, 3.2, 1.0), 'marble'); t.box((60, 0, 1.51), (1.4, 3.5, .1), 'marble'); t.box((64.6, 0, .02), (1.2, 4.2, 1.6), 'marble')
    for v in (-1.8, -.6, .6, 1.8): t.box((64.8, v, 1.6), (.35, 1.1, 5 - abs(v) * .8), 'gold'); t.lathe((64.8, v, 6.6 - abs(v) * .8), [(.35, 0), (.25, .4), (.1, 1.2), (0, 1.7)], 'gold', 6)
    for v in (-1.8, -.6, .6, 1.8): t.lathe((64.55, v, 2.3), [(.26, 0), (.3, .5), (.2, 1.2), (.12, 1.35), (.15, 1.55), (0, 1.75)], 'statue', 10)
    for v in (-1.3, 1.3): [t.lathe((60, v + q * .25, 1.61), [(.08, 0), (.02, .06), (.02, .5), (0, .5)], 'gold', 8) for q in (-1, 0, 1)]
    t.lathe((35.7, 5.6, 2.2), [(.1, -.6), (.4, -.3), (.75, 0), (.8, .1), (.75, 1.0), (.85, 1.1)], 'dom_trim', 8, smooth=False); t.lathe((35.7, 5.6, 0), [(.3, 0), (.18, .3), (.18, 1.7)], 'dom_trim', 8); t.lathe((35.7, 5.6, 4.9), [(1.0, 0), (1.0, .2), (.5, .6), (.15, 1.8), (0, 2.4)], 'wood_dark', 8, smooth=False)
    t.box((15.2, 0, 5.0), (4, 9.0, .35), 'wood_dark'); t.box((17.15, 0, 5.35), (.12, 9.0, 1.0), 'wood_dark')
    for v in np.arange(-3.6, 3.7, .24): h = 2.2 + 1.9 * abs(math.cos(v * 1.3)); t.lathe((14.6, v, 6.6), [(.03, 0), (.09, .35), (.09, h)], 'silver', 8)
    t.box((14.2, 0, 5.35), (1.0, 8.2, 1.3), 'wood_dark')
    for s in (-1, 1): [t.box((17, s * 4.2, 0), (.35, .35, 5), 'dom_trim')]
    # opory
    for s in (-1, 1):
        for u in (.6, 14, 21.4, 28.9, 36.1, 43.8):
            for d, h in ((1.9, 7.0), (1.2, 11.6)): t.box((u, s * (NV + d / 2), -3.8), (1.15, d, h + 3.8), 'dom_trim'); t.poly([V(p) for p in ((u - .65, s * NV, h + 1.1), (u - .65, s * (NV + d + .1), h), (u + .65, s * (NV + d + .1), h), (u + .65, s * NV, h + 1.1))][::s], 'dom_trim')
        for u in (50.5, 56.5, 62.3):
            for d, h in ((2.0, 9.5), (1.3, 17.2)): t.box((u, s * (CV + d / 2), -3.8), (1.0, d, h + 3.8), 'dom_trim'); t.poly([V(p) for p in ((u - .55, s * CV, h + 1.1), (u - .55, s * (CV + d + .1), h), (u + .55, s * (CV + d + .1), h), (u + .55, s * CV, h + 1.1))][::s], 'dom_trim')
            t.lathe((u, s * (CV + .7), 17.4), [(.42, 0), (.42, 1.4), (.55, 1.5), (.0, 4.0)], 'dom_trim', 4, smooth=False)
    for y in (-3.0, 3.0): t.box((69.2, y * 1.05, -3.8), (1.8, 1.0, 16.7), 'dom_trim', rot=.4 * (1 if y > 0 else -1))
    # sokel, rímsy, portál
    ext = [(0, -NV), (NL, -NV), (NL, -CV), *apse[1:-1], (NL, CV), (NL, NV)]
    t.sweep([(*p, -3.8) for p in ext], [(0, 0), (.28, 0), (.28, 4.6), (0, 4.9)], S); t.sweep([(*p, E0 - .5) for p in ((0, -NV), (NL, -NV))], [(0, 0), (.1, .05), (.45, .4), (.45, .6)], 'dom_trim'); t.sweep([(*p, E1 - .5) for p in apse], [(0, 0), (.1, .05), (.45, .4), (.45, .6)], 'dom_trim')
    t.sweep([(NL, NV, E0 - .5), (0, NV, E0 - .5)], [(0, 0), (.1, .05), (.45, .4), (.45, .6)], 'dom_trim')
    for s in (-1, 1): t.box((18 + s * 2.1, NV + 1.1, -.5), (.9, 2.2, 6.2), 'dom_trim'); t.lathe((18 + s * 2.1, NV + 2.0, 5.7), [(.35, 0), (.35, .8), (0, 2.6)], 'dom_trim', 4, smooth=False)
    t.poly([V((18 - 2.9, NV + 2.4, 5.5)), V((18 + 2.9, NV + 2.4, 5.5)), V((18 + 2.9, NV, 7.4)), V((18 - 2.9, NV, 7.4))][::-1], 'roof')
    # strechy
    RN, RC = 37.6, 33.4; o_ = .7; P = lambda *a: V(a)
    t.quad(P(-.2, -NV - o_, E0 - .5), P(NL + .3, -NV - o_, E0 - .5), P(NL + .3, 0, RN), P(-.2, 0, RN), 'roof'); t.quad(P(NL + .3, NV + o_, E0 - .5), P(-.2, NV + o_, E0 - .5), P(-.2, 0, RN), P(NL + .3, 0, RN), 'roof')
    t.poly([P(0, NV, E0), P(0, -NV, E0), P(0, 0, RN - .2)], 'dom_plaster'); t.poly([P(NL, -NV, E0), P(NL, NV, E0), P(NL, 0, RN - .2)], 'dom_plaster')
    ro = ring_poly([(44, -CV), (62.5, -CV), (68.4, -3), (68.4, 3), (62.5, CV), (44, CV)], .7); rd = [(44, 0, RC), (62.5, 0, RC)]
    t.quad(P(*ro[0], E1 - .1), P(*ro[1], E1 - .1), P(*rd[1]), P(*rd[0]), 'roof'); t.quad(P(*ro[4], E1 - .1), P(*ro[5], E1 - .1), P(*rd[0]), P(*rd[1]), 'roof')
    for a, b in ((1, 2), (2, 3), (3, 4)): t.face([P(*ro[a], E1 - .1), P(*ro[b], E1 - .1), P(*rd[1])], 'roof')
    t.tube([P(-.2, 0, RN), P(NL + .3, 0, RN)], .16, 'roof_ridge', 6); t.tube([P(*rd[0]), P(*rd[1])], .16, 'roof_ridge', 6)
    t.lathe((61.5, 0, RC - .4), [(.8, 0), (.8, 2.4), (1.1, 2.6), (.5, 3.6), (.1, 6.4), (0, 7)], 'copper', 8, smooth=False)
    # veža
    TC = 5.4; H = 5.6; TZ = 46.
    for a, b in (((TC - H, -H), (TC + H, -H)), ((TC + H, -H), (TC + H, H)), ((TC + H, H), (TC - H, H)), ((TC - H, H), (TC - H, -H))):
        W = Wall(a, b); gwall(t, W, -1.5, TZ, [(H, 33.0, 2.3, 7.2, 'w')], 'dom_plaster', None, .7); ax = Matrix(((W.d.x, 0, W.n.x, 0), (W.d.y, 0, W.n.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        f = MB(); dark = W.n.y > .5 or W.n.x > .5      # čierny ciferník je na strane do mesta, k hradu ostali len ručičky
        if dark:
            f.box((0, 0, 0), (2.5, 2.5, .08), 'black')
            for h_ in range(12): f.box((1.0 * math.sin(h_ * math.pi / 6), 1.0 * math.cos(h_ * math.pi / 6), .08), (.09, .26, .03), 'gold', rot=-h_ * math.pi / 6)
        f.box((0, .36, .09), (.1, .95, .03), 'gold'); f.box((-.24, -.12, .09), (.6, .1, .03), 'gold', rot=.4); t.merge(f, Matrix.Translation(W.P(H, 42.4, .03)) @ ax)
        f = MB(); f.lathe((0, 0, 0), [(1.35, 0), (1.35, .1), (1.05, .1), (1.05, .02)], 'dom_trim', 24); f.lathe((0, 0, 0), [(1.05, .02), (0, .021)], 'black', 24)
        for h_ in range(8): f.box((.55 * math.cos(h_ * math.pi / 4), .55 * math.sin(h_ * math.pi / 4), .02), (1.0, .1, .06), 'dom_trim', rot=h_ * math.pi / 4)
        f.lathe((0, 0, 0), [(.3, .02), (.3, .1), (0, .1)], 'dom_trim', 12); t.merge(f, Matrix.Translation(W.P(H, 29.5, .03)) @ ax)
    sq = [(TC - H, -H), (TC + H, -H), (TC + H, H), (TC - H, H)]
    for z in (20, 26.5): t.sweep([(*p, z) for p in sq], [(0, 0), (.18, .08), (.22, .25), (0, .35)], 'dom_trim', closed=True)
    t.sweep([(*p, TZ - .8) for p in sq], [(0, 0), (.2, .1), (.3, .5), (.8, .8), (.9, 1.1), (.9, 1.35), (0, 1.6)], 'dom_trim', closed=True)
    ZH = TZ + .6; oc = [math.pi / 8 + k * math.pi / 4 for k in range(8)]; o8 = dict(a0=math.pi / 8, a1=math.pi * 2.125, smooth=False)
    def row(q, r, z):      # q = 0 štvorec, 1 osemuholník
        o_ = []
        for a in oc:
            sx, sy = math.copysign(1, math.cos(a)), math.copysign(1, math.sin(a)); o_.append(V((TC + (sx * 6.5) * (1 - q) + r * math.cos(a) * q, (sy * 6.5) * (1 - q) + r * math.sin(a) * q, ZH + z)))
        return o_
    rows = [row(0, 0, 0), row(.42, 5.4, .75), row(.75, 5.3, 1.6), row(1, 5.25, 2.6)]
    for a, b in zip(rows, rows[1:]):
        for k in range(8):
            q = [a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]]; t.face(q if (a[k] - a[(k + 1) % 8]).length > .01 else [q[0], q[2], q[3]], 'copper')
    dome_ = [(5.25, 2.6), (5.45, 2.8), (5.45, 3.0), (5.1, 3.2), (4.95, 3.5), (4.9, 4.6), (4.75, 6.0), (4.4, 7.6), (3.8, 9.2), (3.0, 10.7), (2.3, 11.6), (2.15, 11.9)]
    t.lathe((TC, 0, ZH), dome_, 'copper', 8, **o8)
    for a in oc: t.tube([(TC + (r + .03) * math.cos(a), (r + .03) * math.sin(a), ZH + z) for r, z in dome_[4:]], .09, 'gold', 5)
    for k in range(8):
        a, b = oc[k], oc[k] + math.pi / 4
        for u in (.2, .4, .6, .8):
            L_ = lambda r, z: V((TC + r * (math.cos(a) * (1 - u) + math.cos(b) * u) + .03 * math.cos((a + b) / 2), r * (math.sin(a) * (1 - u) + math.sin(b) * u) + .03 * math.sin((a + b) / 2), ZH + z)); t.tube([L_(r, z) for r, z in dome_[4:]], .035, 'copper', 4); t.lathe(tuple(L_(4.95, 3.5)), [(.2, 0), (.1, .35), (.14, .6), (0, 1.15)], 'gold', 5)
    t.lathe((TC, 0, ZH), [(5.46, 2.8), (5.56, 2.9), (5.46, 3.02)], 'gold', 8, **o8); t.lathe((TC, 0, ZH), [(2.15, 11.8), (2.5, 11.95), (2.5, 12.2), (0, 12.2)], 'copper', 8, **o8)
    for k in range(8):      # otvorená lucerna: stĺpiky, zábradlie, oblúčiky
        a, b = oc[k], oc[k] + math.pi / 4; c_ = [V((TC + 2.0 * math.cos(q), 2.0 * math.sin(q), ZH + 12.2)) for q in (a, b)]; t.tube([c_[0], c_[0] + V((0, 0, 6.0))], .17, 'copper', 6)
        for u in (1 / 3, 2 / 3): p = c_[0].lerp(c_[1], u); t.tube([p, p + V((0, 0, 5.4))], .07, 'copper', 5)
        for z in (.15, 1.1): t.tube([c_[0] + V((0, 0, z)), c_[1] + V((0, 0, z))], .05, 'copper', 4)
        for u in np.arange(.1, 1, .1): p = c_[0].lerp(c_[1], u); t.tube([p, p + V((0, 0, 1.1))], .02, 'copper', 4)
    t.lathe((TC, 0, ZH), [(1.7, 17.3), (2.15, 17.3), (2.15, 18.6), (2.35, 18.8), (2.8, 19.0), (2.8, 19.2), (2.3, 19.7), (2.0, 20.5), (1.95, 20.9), (1.8, 21.0), (.5, 36.5)], 'copper', 8, **o8); t.lathe((TC, 0, ZH), [(2.81, 18.95), (2.88, 19.05), (2.81, 19.15)], 'gold', 8, **o8)
    t.lathe((TC, 0, ZH), [(.5, 12.2), (.5, 17.4)], 'black', 8)
    for a in oc: t.tube([(TC + 1.82 * math.cos(a), 1.82 * math.sin(a), ZH + 21), (TC + .52 * math.cos(a), .52 * math.sin(a), ZH + 36.5)], .06, 'gold', 5)
    t.lathe((TC, 0, ZH + 36.4), [(.5, 0), (.75, .15), (.75, .3), (.45, .45)], 'copper', 8, **o8); t.box((TC, 0, ZH + 36.85), (1.2, 1.2, .5), 'gold'); t.lathe((TC, 0, ZH + 37.35), [(.45, 0), (.58, .4), (.5, .7), (.25, 1.05), (0, 1.14)], 'gold', 12); t.box((TC, 0, ZH + 38.45), (.06, .06, .4), 'gold'); t.box((TC, 0, ZH + 38.65), (.06, .26, .06), 'gold')
    m = MB(); m.merge(t, M); return m, M, fl
# ---------------------------------------------------------------- mestské veže
def michal():
    a = math.atan2(309.7 - 307.4, 498.5 - 491.5); g = zat(493.7, 312) + .02; M = frame((493.7, 311.8, g), a); t = MB(); hx, hy = 3.9, 4.1; H = 26.
    for s, (p, q) in ((1, ((-hx, -hy), (hx, -hy))), (1, ((hx, hy), (-hx, hy)))):
        W = Wall(p, q); ops = [O(hx, -.6, 3.5, 5.2, 'round', row=0, s='g', door=1)] + [O(hx, z, .95, 1.4, 'flat', row=k + 1, s='w') for k, z in enumerate((9, 13.4, 17.6, 21.8))]; plate(t, W, -.6, H, ops, 'c_white')
        for o in ops: reveal(t, W, o, 0, -.3 if o['s'] == 'w' else -.5, 'dom_trim'); ring(t, W, o, 0, .2, 0, .08, 'dom_trim'); o['s'] == 'w' and window(t, W, o, -.2, 'cityglass', 'win_wood', 1, 3, .06, False)
        wbox(t, W, hx - .8, hx + .8, 6.3, 8.0, 0, .12, 'dom_trim')
    for p, q in (((hx, -hy), (hx, hy)), ((-hx, hy), (-hx, -hy))): W = Wall(p, q); plate(t, W, -.6, H, [], 'c_white')
    ar = [(1.75 * math.cos(math.pi * k / 12), 2.85 + 1.75 * math.sin(math.pi * k / 12)) for k in range(13)]
    for s in (-1, 1): t.quad(*[V(p) for p in ((s * 1.75, -hy, -.6), (s * 1.75, hy, -.6), (s * 1.75, hy, 2.85), (s * 1.75, -hy, 2.85))][::-s if s > 0 else 1], 'rubble')
    for (x, z), (y, w) in zip(ar, ar[1:]): t.quad(V((x, -hy, z)), V((x, hy, z)), V((y, hy, w)), V((y, -hy, w)), 'rubble')
    sq = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; t.sweep([(*p, H - .6) for p in sq], [(0, 0), (.15, .1), (.5, .5), (.55, .8), (0, 1.1)], 'dom_trim', closed=True); r = 3.75; o8 = dict(a0=math.pi / 8, a1=math.pi * 2.125, smooth=False)
    t.lathe((0, 0, H + .4), [(r + .5, -.1), (r, .6), (r, 9.2), (r + .15, 9.3), (r + .6, 9.8), (r + .6, 10.1)], 'c_white', 8, **o8)
    for k in range(8):
        c = k * math.pi / 4; W = Wall((3.47 * math.cos(c) + 1.4 * math.sin(c), 3.47 * math.sin(c) - 1.4 * math.cos(c)), (3.47 * math.cos(c) - 1.4 * math.sin(c), 3.47 * math.sin(c) + 1.4 * math.cos(c)))
        if k % 2: ob = O(1.4, H + 3, 1.0, 2.4, 'round', s='w'); ring(t, W, ob, 0, .16, 0, .1, 'dom_trim'); t.poly([W.P(u, z, .04) for u, z in outline(ob)], 'cityglass')
        else: f = MB(); f.lathe((0, 0, 0), [(1.15, 0), (1.15, .12), (1.0, .12), (0, .1)], 'c_white', 24); f.box((0, .3, .12), (.08, .8, .03), 'black'); f.box((.22, 0, .12), (.5, .08, .03), 'black'); f.lathe((0, 0, 0), [(1.0, .125), (1.05, .15), (1.15, .125)], 'gold', 24); t.merge(f, Matrix.Translation(W.P(1.4, H + 6.6, .02)) @ Matrix(((W.d.x, 0, W.n.x, 0), (W.d.y, 0, W.n.y, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    t.lathe((0, 0, H + 10.4), [(4.3, 0), (3.9, .5), (3.5, 1.1), (3.6, 2.0), (3.3, 3.2), (2.3, 4.3), (1.5, 4.8), (1.9, 5.0), (1.9, 5.2), (1.2, 5.4), (1.2, 7.8), (1.7, 8.0), (1.7, 8.2), (1.3, 8.6), (1.35, 9.3), (.9, 10.2), (.35, 10.9), (.2, 12.4), (0, 12.6)], 'copper', 8, **o8); t.lathe((0, 0, H + 22.8), [(.35, 0), (.4, .4), (.25, 1.1), (.14, 1.25), (.17, 1.5), (0, 1.7)], 'gold', 10)
    m = MB(); m.merge(t, M); return m
def radnica():
    a = math.atan2(165.7 - 160.0, 643.5 - 634.9); g = zat(632, 158) - .3; M = frame((636.8, 166.3, g), a); t = MB(); hx, hy = 5.0, 4.2; sq = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; o8 = dict(a0=math.pi / 8, a1=math.pi * 2.125, smooth=False)
    for i in range(4):
        W = Wall(sq[i], sq[(i + 1) % 4]); ops = [O(W.L / 2, z, 1.1, 2.2, 'round', row=k, s='w') for k, z in enumerate((8, 14, 20))]; plate(t, W, -1, 26, ops, 'c_yellow')
        for o in ops: reveal(t, W, o, 0, -.3, 'trim'); ring(t, W, o, 0, .2, 0, .08, 'trim'); window(t, W, o, -.2, 'cityglass', 'win_wood', 1, 3, .06, False)
        for s in (0, 1): wbox(t, W, 0 if s else W.L - .9, .9 if s else W.L, -1, 26, 0, .09, 'c_white')
    for z in (6.6, 12.8, 18.8): t.sweep([(*p, z) for p in sq], [(0, 0), (.15, .06), (.2, .25), (0, .35)], 'c_white', closed=True)
    t.sweep([(*p, 25.6) for p in sq], [(0, 0), (.2, .1), (.8, .5), (.8, .8), (-1, .8)], 'c_white', closed=True); q = ring_poly(sq, .65)
    for i in range(4):
        W = Wall(q[i], q[(i + 1) % 4]); wbox(t, W, 0, W.L, 27.3, 27.5, -.2, .02, 'c_white'); [wbox(t, W, u, u + .14, 26.4, 27.3, -.17, -.03, 'c_white') for u in np.arange(.1, W.L, .38)]
    k = 3.4; s2 = [(-k, -k), (k, -k), (k, k), (-k, k)]
    for i in range(4):
        W = Wall(s2[i], s2[(i + 1) % 4]); o = O(k, 27.5, 1.3, 2.6, 'round', row=0, s='w'); plate(t, W, 26.3, 33.6, [o], 'c_yellow'); reveal(t, W, o, 0, -.4, 'trim'); ring(t, W, o, 0, .2, 0, .1, 'trim'); t.poly([W.P(u, z, -.35) for u, z in outline(o)], 'black')
        f = MB(); f.lathe((0, 0, 0), [(1.05, 0), (1.05, .12), (.92, .12), (0, .1)], 'c_white', 24); f.box((0, .25, .12), (.07, .7, .03), 'black'); f.box((.2, 0, .12), (.45, .07, .03), 'black'); t.merge(f, Matrix.Translation(W.P(k, 32, .02)) @ Matrix(((W.d.x, 0, W.n.x, 0), (W.d.y, 0, W.n.y, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        for s in (0, 1): wbox(t, W, 0 if s else W.L - .5, .5 if s else W.L, 26.3, 33.6, 0, .1, 'c_white')
    t.sweep([(*p, 33.3) for p in s2], [(0, 0), (.15, .05), (.6, .4), (.65, .7), (0, .9)], 'c_white', closed=True)
    t.lathe((0, 0, 33.9), [(5.2, 0), (4.3, .5), (3.8, 1.4), (3.6, 2.4), (2.9, 3.4), (1.7, 4.2), (1.2, 4.5), (1.5, 4.7), (1.0, 4.9), (1.0, 6.6), (1.4, 6.8), (1.1, 7.3), (.6, 8.2), (.2, 9.2), (.1, 11), (0, 11.2)], 'copper', 8, **o8)
    for x, y in q: t.lathe((x * .93, y * .93, 27.5), [(.3, 0), (.18, .3), (.3, .6), (.12, 1.1), (0, 1.5)], 'c_white', 8)
    m = MB(); m.merge(t, M); return m
def fountain():
    """Rolandova (Maximiliánova) fontána"""
    x, y = 597.5, 116; g = zat(x, y); t = MB(); c = (x, y, g)
    t.lathe(c, [(5.2, -.3), (5.2, .16), (4.7, .16), (4.7, .32), (4.2, .32), (4.2, .4)], 'granite', 8, smooth=False); t.lathe(c, [(3.9, .3), (4.0, 1.0), (4.15, 1.2), (4.15, 1.32), (3.7, 1.32), (3.6, .9), (3.6, .5)], 'dom_trim', 16, smooth=False); t.lathe(c, [(3.65, 1.1), (0, 1.1)], 'water', 24)
    t.lathe(c, [(.9, .4), (.8, 1.6), (.5, 1.9), (.45, 2.6), (.9, 2.9), (1.5, 3.1), (1.6, 3.25), (1.3, 3.2), (.4, 3.2), (.35, 4.6), (.5, 4.8), (.5, 5.0), (.0, 5.0)], 'dom_trim', 14)
    t.lathe((x, y, g + 5), [(.24, 0), (.2, .5), (.3, 1.0), (.26, 1.35), (.1, 1.5), (.15, 1.72), (0, 1.95)], 'statue', 12); t.tube([(x + .3, y, g + 5.1), (x + .34, y, g + 7.2)], .025, 'metal_dark', 5)
    for k in range(4): a = k * math.pi / 2 + .4; t.lathe((x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), g + 1.5), [(.2, 0), (.24, .4), (.16, .8), (.12, .9), (.14, 1.1), (0, 1.25)], 'statue', 8)
    return t
def bridge():
    t = MB(); B = D['bridge']; pts = []; f0 = zat(B[0][0], B[0][1])
    n = len(B); dz = [b[2] for b in B]; k1 = 21; top = -52.0
    for i, b in enumerate(B): s = min(1, i / 17); pts.append((b[0], b[1], f0 + .05 + (top - f0) * (s * s * (3 - 2 * s))))
    prof = [(-10.5, -.5), (-10.5, .25), (-10.1, .25), (-10.1, 0), (10.1, 0), (10.1, .25), (10.5, .25), (10.5, -.5), (6, -2.4), (-6, -2.4), (-10.5, -.5)]
    for a, b in zip(prof, prof[1:]):
        for p, q in zip(pts, pts[1:]):
            w = Wall(p[:2], q[:2]); f = lambda P, o: V((P[0] + w.n.x * o[0], P[1] + w.n.y * o[0], P[2] + o[1])); t.quad(f(p, a), f(q, a), f(q, b), f(p, b), 'asphalt' if a[1] == b[1] == 0 else 'concrete')
    d = 0      # jazdné pruhy a zvodidlá
    for p, q in zip(pts, pts[1:]):
        w = Wall(p[:2], q[:2]); L = math.dist(p, q); f = lambda u, o, h: V((p[0] + (q[0] - p[0]) * u + w.n.x * o, p[1] + (q[1] - p[1]) * u + w.n.y * o, p[2] + (q[2] - p[2]) * u + h))
        def pas(o, u0, u1, b=.07):
            c = [f(u0, o + b, .03), f(u1, o + b, .03), f(u1, o - b, .03), f(u0, o - b, .03)]; t.face(c if newell(c).z > 0 else c[::-1], 'c_white')
        for o in (-.16, .16, -7.7, 7.7): pas(o, 0, 1)
        for o in (-3.8, 3.8):
            for k in range(int(L / 3)):
                if k % 3 == 0: pas(o, k * 3 / L, min(1, (k * 3 + 3) / L))
        for s in (-1, 1):
            for h0, h1 in ((.5, .8),):
                c = [f(0, s * 8.6, h0), f(1, s * 8.6, h0), f(1, s * 8.6, h1), f(0, s * 8.6, h1)]; t.face(c, 'silver'); t.face(c[::-1], 'silver')
            for k in range(max(1, int(L / 4))): v = f(k * 4 / L, s * 8.7, 0); t.box(tuple(v), (.09, .09, .8), 'metal_dark')
    for i, p in enumerate(pts):
        gz = B[i][3]
        if p[2] - gz > 4.5 and i % 3 == 0 and p[1] > -300: [t.box((p[0] + s * 4, p[1], gz - 1), (1.6, 1.2, p[2] - gz - 1.2), 'concrete') for s in (-1, 1)]
    for s in (-1, 1):
        W = [(p[0] + s * 10.3, p[1], p[2] + 1.1) for p in pts]; t.tube(W, .05, 'metal_dark', 5); t.tube([(a, b, c - .45) for a, b, c in W], .03, 'metal_dark', 4)
    px, py = 331, -625; g = -66
    for s in (-1, 1): t.tube([(px + s * 13, py, g), (px + s * 4.5, py - 14, g + 84)], [2.4, 1.7], 'concrete', 4, False)
    t.lathe((px, py - 14, g + 78), [(3, 0), (9, 3.4), (16, 5.2), (16.4, 6.0)], 'concrete', 40); t.lathe((px, py - 14, g + 78), [(16.2, 6.0), (15.6, 8.6)], 'cityglass', 40); t.lathe((px, py - 14, g + 78), [(16.6, 8.6), (16.6, 9.2), (6, 10.4), (0, 10.6)], 'concrete', 40)
    for y in (-520, -430, -345): [t.tube([(px + s * 1, py - 13, g + 77), (px - 6 + s * 1, y, top)], .28, 'c_white', 6) for s in (-1, 1)]
    for s in (-1, 1): t.tube([(px + s, py - 14, g + 77), (px + 4 + s, -745, -58)], .3, 'c_white', 6)
    return t
def citywall():
    t = MB()
    for m in D['walls']:
        if m['p'][0][0] < 268 and m['p'][-1][0] < 268: continue
        c = m['k'] == 'city_wall'; mt = 'citywall' if c else 'rubble'
        for k, (ax, ay, bx, by, lo, hi, sg, *tp) in enumerate(m['s']):
            if math.dist((ax, ay), (bx, by)) < .1 or ax < 270: continue
            W = Wall((ax, ay), (bx, by)); th = .55 if c else .3; top = max(hi + (1.6 if c else .75), lo + min(m['h'], 9) if m['h'] else hi, lo + (4.2 if c else 1.0)); top = max(tp[0], hi + .9) if tp else top; th = .9 if c else th; wbox(t, W, -.05, W.L + .05, lo - 1.2, top, -th, th, mt); hi - lo > .8 and wbox(t, W, -.05, W.L + .05, lo - 1.2, hi + .06, *((th, 2.3) if sg > 0 else (-2.3, -th)), 'slab')
            if c: wbox(t, W, -.05, W.L + .05, top, top + .12, -th - .05, th + .05, 'slab')
            else: wbox(t, W, -.05, W.L + .05, top, top + .1, -th - .06, th + .06, 'slab')
    return t
def smallbridges():
    t = MB()
    for b in D['bridges']:
        p = b['p']; L = sum(math.dist(x, y) for x, y in zip(p, p[1:])); z0, z1 = zat(*p[0]), zat(*p[-1]); d = 0; w = b['w'] / 2 + .3
        for a, c in zip(p, p[1:]):
            l = math.dist(a, c)
            if l < .1: continue
            W = Wall(a, c); n = max(1, int(l / 5))
            for k in range(n):
                u0, u1 = l * k / n, l * (k + 1) / n; h0, h1 = [z0 + (z1 - z0) * (d + u) / L + .04 for u in (u0, u1)]; Q = lambda u, h, o, dz: W.P(u, h + dz, o)
                t.quad(Q(u0, h0, w, 0), Q(u1, h1, w, 0), Q(u1, h1, -w, 0), Q(u0, h0, -w, 0), 'asphalt'); t.quad(Q(u0, h0, -w, -.7), Q(u1, h1, -w, -.7), Q(u1, h1, w, -.7), Q(u0, h0, w, -.7), 'concrete')
                for s in (-1, 1):
                    t.quad(Q(u0, h0, s * w, -.7), Q(u1, h1, s * w, -.7), Q(u1, h1, s * w, .15), Q(u0, h0, s * w, .15), 'concrete')
                    for dz in (.55, 1.05): t.tube([Q(u0, h0, s * (w - .06), dz), Q(u1, h1, s * (w - .06), dz)], .03, 'metal_dark', 5)
                    t.tube([Q(u0, h0, s * (w - .06), 0), Q(u0, h0, s * (w - .06), 1.05)], .03, 'metal_dark', 5)
            d += l
    return t
def rails():
    t = MB()
    def strip(p, off, w, mt, dash=None, dz=.03):
        d = 0
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b)
            if L < .05: continue
            W = Wall(a, b); n = max(1, int(L / 2)) if not dash else max(1, int(L / dash))
            for k in range(n):
                if dash and (k + int(d)) % 2: continue
                q = [W.P(L * (k + i) / n, 0, off + s_ * w / 2) for i, s_ in ((0, 1), (1, 1), (1, -1), (0, -1))]; f = [V((v.x, v.y, zat(v.x, v.y) + dz)) for v in q]; f = f[::-1] if newell(f).z < 0 else f; t.face(f, mt)
            d += n
    for p in D['tram']: [strip(p, o, .07, 'silver') for o in (-.5, .5)]
    for p in D['mark']:
        if p[0][0] > 262: strip(p, 0, .12, 'c_white', 3.0, .035)
    return t
# ---------------------------------------------------------------- stavebnica opakovaných dielov (miestne: x pozdĺž steny, -y von)
def kit():
    W = Wall((-5, 0), (5, 0)); K = {}
    def win(k, w=1.05, h=1.8, surr='trim', a='flat', bars=3, frame_='win_white'):
        t = MB(); o = O(5, 0, w, h, a, rise=.14, s='w'); t.poly([W.P(u, z, .012) for u, z in outline(o)], 'cityglass', uv=[(u - 5, z) for u, z in outline(o)]); ring(t, W, o, -.075, 0, .01, .045, frame_); wbox(t, W, 4.965, 5.035, 0, h, .012, .05, frame_); wbox(t, W, 5 - w / 2, 5 + w / 2, h * .66, h * .66 + .06, .012, .05, frame_)
        if bars > 3: [wbox(t, W, 5 - w / 2, 5 + w / 2, h * q, h * q + .025, .012, .035, frame_) for q in (.22, .44)]
        ring(t, W, o, 0, .16, 0, .1, surr); K[k] = t; return t
    t = win('w_plain'); t = win('w_sill'); wbox(t, W, 4.28, 5.72, -.2, -.08, 0, .2, 'trim')
    t = win('w_corn'); wbox(t, W, 4.28, 5.72, -.2, -.08, 0, .2, 'trim'); wbox(t, W, 4.3, 5.7, 1.96, 2.18, 0, .1, 'trim'); wbox(t, W, 4.2, 5.8, 2.18, 2.3, 0, .26, 'trim'); [wbox(t, W, 5 + s * .6 - .07, 5 + s * .6 + .07, -.45, -.2, 0, .12, 'trim') for s in (-1, 1)]
    t = win('w_ped'); wbox(t, W, 4.28, 5.72, -.2, -.08, 0, .2, 'trim'); wbox(t, W, 4.2, 5.8, 2.0, 2.1, 0, .24, 'trim'); f = [(4.15, 2.1), (5.85, 2.1), (5, 2.62)]; t.poly([W.P(u, z, .1) for u, z in f], 'trim')
    for a, b in ((f[1], f[2]), (f[2], f[0])): t.quad(W.P(*a, .28), W.P(b[0], b[1], .28), W.P(b[0], b[1], 0), W.P(*a, 0), 'trim'); t.quad(W.P(*a, .28), W.P(*b, .28), W.P(b[0], b[1] - .11, .28), W.P(a[0], a[1] - .0, .28), 'trim')
    t = win('w_shut'); wbox(t, W, 4.28, 5.72, -.2, -.08, 0, .2, 'trim')
    for s in (-1, 1):
        c = 5 + s * .88; wbox(t, W, c - .27, c + .27, 0, 1.8, .02, .08, 'shutter'); [wbox(t, W, c - .21, c + .21, z, z + .03, .08, .1, 'shutter') for z in np.arange(.12, 1.7, .13)]
    t = win('w_bar', 1.05, 1.6, bars=4, frame_='win_wood'); [t.tube([W.P(u, 0, .09), W.P(u, 1.6, .09)], .012, 'metal_dark', 4) for u in np.arange(4.6, 5.5, .16)]
    t = MB(); o = O(5, 0, 1.9, 3.1, 'round', s='d', door=1); t.poly([W.P(u, z, .02) for u, z in outline(o)], 'wood_door'); ring(t, W, o, 0, .3, 0, .16, 'c_stone'); wbox(t, W, 4.98, 5.02, 0, 2.15, .02, .06, 'black'); wbox(t, W, 4.05, 5.95, 2.15, 2.25, .02, .1, 'wood_door')
    [wbox(t, W, 5 + s * .47 - .3, 5 + s * .47 + .3, z, z + h, .02, .06, 'wood_door') for s in (-1, 1) for z, h in ((.2, .6), (.95, 1.0))]; wbox(t, W, 4.8, 5.2, 2.95, 3.5, 0, .24, 'c_stone'); K['door'] = t; t2 = MB(); t2.merge(t); t2.mats = {('door_green' if n == 'wood_door' else n): i for n, i in t.mats.items()}; t2.m = list(t.m); K['door2'] = t2
    t = MB(); o = O(5, 0, 2.0, 2.9, 'round', s='d', door=1); t.poly([W.P(u, z, .015) for u, z in outline(o)], 'shopglass', uv=[(u - 5, z) for u, z in outline(o)]); ring(t, W, o, -.09, 0, .01, .07, 'metal_dark'); ring(t, W, o, 0, .24, 0, .12, 'c_stone'); wbox(t, W, 4, 6, 1.95, 2.05, .01, .07, 'metal_dark'); wbox(t, W, 4.97, 5.03, 0, 1.95, .01, .07, 'metal_dark'); wbox(t, W, 4, 6, 0, .4, .01, .05, 'metal_dark'); K['shop_a'] = t
    t = MB(); o = O(5, 0, 2.1, 2.7, 'flat', s='d', door=1); t.poly([W.P(u, z, .015) for u, z in outline(o)], 'shopglass', uv=[(u - 5, z) for u, z in outline(o)]); ring(t, W, o, 0, .2, 0, .09, 'c_stone'); ring(t, W, o, -.09, 0, .01, .07, 'shop_wood'); wbox(t, W, 3.95, 6.05, 2.12, 2.2, .01, .07, 'shop_wood'); wbox(t, W, 5.28, 5.36, 0, 2.12, .01, .07, 'shop_wood'); wbox(t, W, 3.95, 5.3, 0, .45, .01, .06, 'shop_wood'); K['shop_b'] = t
    for k_, w_ in (('shop_c', 'shop_red'), ('shop_d', 'shop_blue')): t2 = MB(); t2.merge(t); t2.mats = {(w_ if n == 'shop_wood' else n): i for n, i in t.mats.items()}; t2.m = list(t.m); K[k_] = t2
    t = MB(); [t.quad(W.P(3.8 + k * .4, .0, 1.25), W.P(4.2 + k * .4, .0, 1.25), W.P(4.2 + k * .4, .65, .02), W.P(3.8 + k * .4, .65, .02), 'cloth_a' if k % 2 else 'cloth_b') for k in range(6)]; [t.quad(W.P(3.8 + k * .4, -.22, 1.25), W.P(4.2 + k * .4, -.22, 1.25), W.P(4.2 + k * .4, 0, 1.25), W.P(3.8 + k * .4, 0, 1.25), 'cloth_a' if k % 2 else 'cloth_b') for k in range(6)]; K['awning'] = t
    t = MB(); t.tube([(0, 0, .3), (0, -.35, .45), (0, -.8, .4)], .02, 'metal_dark', 6); t.lathe((0, -.8, -.35), [(.1, 0), (.17, .5)], 'lampglass', 6, smooth=False); t.lathe((0, -.8, .15), [(.22, 0), (.05, .2), (0, .28)], 'metal_dark', 6, smooth=False); K['lantern'] = t
    t = MB(); t.lathe((0, 0, 0), [(.28, 0), (.05, .06), (.05, .72), (.45, .73), (.45, .77), (0, .78)], 'metal_dark', 12); t.lathe((0, 0, 0), [(.025, .7), (.025, 2.6)], 'metal_dark', 6); t.lathe((0, 0, 2.25), [(1.45, 0), (.05, .55), (0, .56)], 'cloth_a', 8, smooth=False)
    for k in range(4): a = k * math.pi / 2; c = (.85 * math.cos(a), .85 * math.sin(a)); t.box((*c, .43), (.42, .42, .05), 'wood_oak', rot=a); t.box((c[0] + .2 * math.cos(a), c[1] + .2 * math.sin(a), .48), (.04, .42, .45), 'wood_oak', rot=a); [t.box((c[0] + q * .17, c[1] + r * .17, 0), (.03, .03, .43), 'metal_dark') for q in (-1, 1) for r in (-1, 1)]
    K['cafe'] = t
    t = MB(); t.box((0, 0, -1), (1.1, .6, 2.8), 'c_grey'); t.box((0, 0, 1.8), (1.25, .75, .14), 'slab'); [t.lathe((x, 0, 1.94), [(.12, 0), (.1, .4), (0, .4)], 'roof', 8) for x in (-.3, .3)]; K['chimney'] = t
    t = MB(); t.quad(V((-.55, 0, -.3)), V((.55, 0, -.3)), V((.55, 0, 1.05)), V((-.55, 0, 1.05)), 'c_white'); t.quad(V((-.38, -.02, .0)), V((.38, -.02, .0)), V((.38, -.02, .9)), V((-.38, -.02, .9)), 'cityglass'); t.face([V((-.7, -.1, 1.0)), V((.7, -.1, 1.0)), V((0, -.1, 1.6))], 'c_white')
    for s in (-1, 1): t.face([V((s * .55, 0, -.3)), V((s * .55, 0, 1.05)), V((s * .55, 2.0, 1.05))][::s], 'c_white'); t.face([V((s * .75, -.18, .98)), V((0, -.18, 1.68)), V((0, 2.6, 1.68)), V((s * .75, 2.2, .98))][::s], 'roof_old')
    K['dormer'] = t
    t = MB(); t.lathe((0, 0, -.1), [(.09, 0), (.09, .85), (.11, .87), (.11, .93), (.05, 1.0), (0, 1.02)], 'metal_dark', 8); K['bollard'] = t
    t = MB(); t.quad(V((-.6, -.03, -.06)), V((.6, -.03, -.06)), V((.6, -.03, 1.9)), V((-.6, -.03, 1.9)), 'trim'); t.quad(V((-.46, -.05, .06)), V((.46, -.05, .06)), V((.46, -.05, 1.76)), V((-.46, -.05, 1.76)), 'cityglass'); K['far_w'] = t
    t = MB(); t.quad(V((-1.0, -.04, 0)), V((1.0, -.04, 0)), V((1.0, -.04, 2.6)), V((-1.0, -.04, 2.6)), 'shopglass'); K['far_s'] = t
    return [m.obj('kit_' + k) for k, m in K.items()]
# ---------------------------------------------------------------- terén
def terrain(M):
    obs = []; inv = M.inverted(); fl = M.translation.z
    for i in range(int(-65 - Y0), int(-15 - Y0)):
        for j in range(int(328 - X0), int(405 - X0)):
            p = inv @ V((X0 + j, Y0 + i, 0))
            if .8 < p.x < 44 and abs(p.y) < 12.4 or 43 < p.x < 67 and abs(p.y) < 5.8: Z[i, j] = fl - .45
    GY, GX = np.gradient(Z)
    X = [-378, -300, -214, -120, 0, 90, 180, 270] + list(range(300, 781, 60)) + [860, 940, 1020, 1100]; Y = [-700, -620, -540, -460, -400, -340, -280, -222, -160, -100, -40, 20, 80, 140, 190, 225, 285, 345, 425, 500, 590, 680]
    for x0, x1 in zip(X, X[1:]):
        for y0, y1 in zip(Y, Y[1:]):
            if x0 >= BB[0] and x1 <= 270 and y0 >= BB[2] and y1 <= BB[3]: continue
            st = 1 if x0 >= 180 and x1 <= 780 and y0 >= -340 and y1 <= 425 else (4 if (x1 - x0) % 4 == 0 and (y1 - y0) % 4 == 0 else 2 if (x1 - x0) % 2 == 0 and (y1 - y0) % 2 == 0 else 1); i0, i1, j0, j1 = int(y0 - Y0), int(y1 - Y0), int(x0 - X0), int(x1 - X0)
            z = Z[i0:i1 + 1:st, j0:j1 + 1:st]; ny, nx = z.shape; xx, yy = np.meshgrid(x0 + np.arange(nx) * st, y0 + np.arange(ny) * st); v = np.stack([xx, yy, z], -1).reshape(-1, 3); a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); q = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
            e = [np.arange(nx), (np.arange(nx) + (ny - 1) * nx)[::-1], (np.arange(ny) * nx)[::-1], np.arange(ny) * nx + nx - 1]; vs = [v]; qs = [q]; b = len(v)
            for r in e: s = v[r].copy(); s[:, 2] -= 1.5; vs.append(s); k = np.arange(len(r) - 1); qs.append(np.stack([b + k, b + k + 1, r[1:], r[:-1]], 1)); b += len(r)
            v = np.concatenate(vs); q = np.concatenate(qs); me = bpy.data.meshes.new('t'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4)); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.materials.append(mat('terrain_t')); me.update(calc_edges=True); ii = np.clip((v[:, 1] - Y0).astype(int), 0, Z.shape[0] - 1); jj = np.clip((v[:, 0] - X0).astype(int), 0, Z.shape[1] - 1); nn = np.stack([-GX[ii, jj], -GY[ii, jj], np.ones(len(ii))], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); me.normals_split_custom_set_from_vertices(nn.astype(np.float32)); o = bpy.data.objects.new(f'ColT_{x0}_{y0}', me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    f = np.load(ROOT + '/out/tfar.npz'); fx, fy, fz = f['x'], f['y'], f['z'].astype(float); wl = D['water']; mb = MB(); n = len(fx)
    fz = np.where(fz < wl + 1.2, wl - 5, fz)
    for i in range(n - 1):
        for j in range(n - 1):
            if fx[j] > -340 and fx[j + 1] < 1060 and fy[i] > -660 and fy[i + 1] < 640: continue
            dn = 2.5 if fx[j + 1] > -378 and fx[j] < 1102 and fy[i + 1] > -700 and fy[i] < 684 else 0
            mb.face([V((fx[b], fy[a], fz[a, b] - dn)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], 'ortho_far', [(b / (n - 1), a / (n - 1)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], True)
    mb.quad(V((-12800, -12800, wl)), V((12800, -12800, wl)), V((12800, 12800, wl)), V((-12800, 12800, wl)), 'river')
    q_ = np.load(ROOT + '/out/obzor.npz'); ax, zo = q_['ax'], q_['z']      # skutočný obzor do 12,8 km
    for i in range(len(ax) - 1):
        for j in range(len(ax) - 1):
            if max(abs(ax[i]), abs(ax[i + 1])) <= 1456 and max(abs(ax[j]), abs(ax[j + 1])) <= 1456: continue
            c_ = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)); mb.face([V((ax[b], ax[a], zo[a, b] - (3 if max(abs(ax[a]), abs(ax[b])) < 1456 else 0))) for a, b in c_], 'obzor', [((ax[b] + 12800) / 25600, (ax[a] + 12800) / 25600) for a, b in c_], True)
    pb = MB(); PN = ['pan_a', 'pan_b', 'pan_c', 'pan_d']
    for b in json.load(open(ROOT + '/out/obzor_b.json')):
        p, z0, h = b['p'], b['z'], b['h']; m_ = 'pan_o' if b['off'] or h > 75 else PN[int(abs(p[0][0]) / 160 + abs(p[0][1]) / 210) % 4]; u = 0
        for a, c in zip(p, p[1:] + p[:1]): l = math.dist(a, c); pb.face([V((*a, z0 - 4)), V((*c, z0 - 4)), V((*c, z0 + h)), V((*a, z0 + h))], m_, [(u, -4), (u + l, -4), (u + l, h), (u, h)]); u += l
        pb.poly([V((*q, z0 + h)) for q in p], 'roof_flat')
    obs.append(pb.obj('Sidlisko'))
    obs.append(mb.obj('Far')); return obs
def mozaika():
    m = MB(); x0, y0, x1, y1 = 638, -62, 704, -11
    for x in range(x0, x1):
        for y in range(y0, y1): m.face([V((a, b, zat(a, b) + .022)) for a, b in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1))], 'mozaika', [((a - x0) / (x1 - x0), (b - y0) / (y1 - y0)) for a, b in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1))], True)
    return m
G = ROOT + '/godot/models/'; dm, M, fl = dom(); T = terrain(M); print('terén', round(time.time() - t0, 1)); obs = [m.obj(f'{k[0]}_{k[1]}_{k[2]}') for k, m in cells.items()]
for n, m in (('ColDom', dm), ('ColMichal', michal()), ('ColRadnica', radnica()), ('ColFont', fountain()), ('ColBridge', bridge()), ('ColWall', citywall()), ('ColKlar', PM.klarveza(zat)), ('ColVeze', veze(zat, D['b'])), ('ColSochy', PM.sochy(zat)), ('Rails', rails()), ('Mozaika', mozaika()), ('ColLode', lode(D['water'], zat)), ('ColLavky', smallbridges())): obs.append(m.obj(n))
export([o for o in obs if o], G + 'town.glb'); export([o for o in T if o], G + 'tterrain.glb'); export(kit(), G + 'kit.glb')
for x, y in D['bollards']: inst('bollard', x, y, zat(x, y), 0)
lamps = D['lamps']
fr = [f for f in D['furn'] if f[0] != 'tree' or not any(dseg(f[1], f[2], s) < 3 for s in STREETS[:4])]
json.dump(dict(signs=SIGN, forest=D['forest'], inst=I, furn=fr, lamps=[[x, y, round(zat(x, y), 2)] for x, y in lamps], dom=[[round(c, 2) for c in M @ V(p)] for p in ((20, 0, 8), (28, 0, 8), (36, 0, 8), (50, 0, 9), (58, 0, 9), (24, 9, 6), (24, -9, 6), (38, 9, 6), (38, -9, 6))], domang=math.degrees(math.atan2(13.6, 42.4)), floor=fl), open(ROOT + '/godot/town.json', 'w'))
print('hotovo', round(time.time() - t0, 1), 's; polys', sum(len(o.data.polygons) for o in obs + T if o), {k: len(v) // 6 for k, v in I.items()})
