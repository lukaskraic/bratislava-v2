"""Kostolné veže a vežičky Starého Mesta. Poloha, šírka a výška vrcholu sú z DSM (z = m n. m. - 204,6), tvar podľa fotiek z ulice."""
import math
from lib import *
from palace import O
O8 = dict(a0=math.pi / 8, a1=math.pi * 2.125, smooth=False)
def sq(h): return [(-h, -h), (h, -h), (h, h), (-h, h)]
def rot(x, y, z, a): return Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(a, 4, 'Z')
def kriz(t, z, h=1.1):
    t.lathe((0, 0, z), [(.05, 0), (.17, .15), (.17, .3), (0, .45)], 'gold', 8); t.box((0, 0, z + .4), (.06, .06, h), 'gold'); t.box((0, 0, z + .4 + h * .6), (.5, .06, .06), 'gold')
def etaz(t, h, z0, z1, mt, okno=None, lizeny='c_white', sklo='shutter_dark'):
    """štvorcové podlažie veže s oknom (z, šírka, výška) na každej strane a lizénami na nárožiach"""
    p = sq(h)
    for i in range(4):
        W = Wall(p[i], p[(i + 1) % 4]); ops = [O(h, okno[0], okno[1], okno[2], 'round', row=0, s='w')] if okno else []; plate(t, W, z0, z1, ops, mt)
        for o in ops:
            reveal(t, W, o, 0, -.35, 'trim'); ring(t, W, o, 0, .2, 0, .09, 'trim'); t.poly([W.P(u, z, -.3) for u, z in outline(o)], 'black')
            for k in range(int(okno[2] / .32)): z = okno[0] + .12 + k * .32; (z < okno[0] + okno[2] - okno[1] * .45) and wbox(t, W, h - okno[1] / 2, h + okno[1] / 2, z, z + .07, -.27, -.1, 'win_wood')      # žalúzie
        if lizeny:
            for s in (0, 1): wbox(t, W, 0 if s else W.L - .75, .75 if s else W.L, z0, z1, 0, .1, lizeny)
def rimsa(t, h, z, mt, k=.55): t.sweep([(*p, z) for p in sq(h)], [(0, 0), (k * .3, .08), (k * .8, .32), (k, .5), (k, .62), (0, .75)], mt, closed=True)
def mikulas(t, g, top):
    r = -11.6 - g      # hrebeň
    t.prism(sq(1.75), r - .9, r + .2, 'x_cdc4ac'); t.lathe((0, 0, r), [(2.75, .1), (2.6, .3), (1.5, 1.5), (1.45, 1.7)], 'copper', 4, a0=math.pi / 4, a1=math.pi * 2.25, smooth=False)
    for x, y in sq(.95): t.box((x, y, r + 1.6), (.2, .2, 2.6), 'black')
    for z in (1.7, 2.5): [t.tube([(*a, r + z), (*b, r + z)], .06, 'black', 4) for a, b in zip(sq(.95), sq(.95)[1:] + sq(.95)[:1])]
    t.lathe((0, 0, r + 2.2), [(0, 1.5), (.34, 1.35), (.42, .75), (.55, .3), (.6, .2)], 'bronze', 12)
    t.lathe((0, 0, r + 4.1), [(1.75, 0), (1.75, .12), (1.2, .5), (.75, .95), (.5, 1.3), (.62, 1.5), (.3, 1.8), (.1, 3.9), (0, 4.)], 'copper', 8, **O8); kriz(t, r + 7.9, .9)
def frantiskani(t, g, top):
    H = top - g + .8; s = 'dom_stone'; etaz(t, 2.45, -.5, 13, s, None, None); etaz(t, 2.4, 13, 22.5, s, (16.5, 1.1, 4.2), None); rimsa(t, 2.45, 12.7, s, .3); rimsa(t, 2.4, 22.2, s, .45)
    for x, y in sq(2.45): t.box((x, y, -.5), (.9, .9, 14), s, math.pi / 4); t.box((x * .97, y * .97, 13.4), (.62, .62, 9.6), s, math.pi / 4); t.lathe((x * .97, y * .97, 23), [(.42, 0), (.42, 1.6), (.58, 1.7), (.05, 4.4), (.16, 4.5), (0, 4.8)], s, 4, smooth=False)
    t.lathe((0, 0, 22.9), [(2.05, 0), (2.05, 6.6), (2.3, 6.8), (2.3, 7.1), (1.8, 7.2)], s, 8, **O8)
    for k in range(8):
        c = k * math.pi / 4; n = V((math.cos(c), math.sin(c), 0)); d = V((-math.sin(c), math.cos(c), 0)); P = lambda u, z, o=1.93: n * o + d * u + V((0, 0, 22.9 + z)); t.poly([P(u, z) for u, z in ((-.42, 1.1), (.42, 1.1), (.42, 4.3), (.25, 4.9), (0, 5.3), (-.25, 4.9), (-.42, 4.3))], 'black'); t.tube([P(0, 1.1, 1.95), P(0, 5.2, 1.95)], .05, s, 4)
        t.face([P(-.8, 5.6, 1.98), P(.8, 5.6, 1.98), P(0, 8.6, 1.75)], s)
    b = 30; t.lathe((0, 0, b), [(1.85, 0), (.18, H - b - .8), (.4, H - b - .6), (.4, H - b - .3), (0, H - b)], s, 8, **O8)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        for j in range(1, 9): f = j / 9; r = 1.85 * (1 - f) + .18 * f + .1; t.box((r * math.cos(a), r * math.sin(a), b + f * (H - b - .8)), (.26, .2, .26), s, a)
def loreta(t, g, top):
    H = top - g + 1; b = H - 10.5; m = 'x_efe3c6'; etaz(t, 2.75, -.5, b - 7.4, m, None); etaz(t, 2.7, b - 7.4, b, m, (b - 5.6, 1.15, 3.2)); rimsa(t, 2.75, b - 7.7, 'c_white', .35); rimsa(t, 2.7, b - .3, 'c_white')
    t.lathe((0, 0, b + .4), [(3.3, 0), (3.0, .5), (2.75, 1.3), (2.6, 2.2), (2.0, 3.1), (1.2, 3.7), (.95, 4.0), (1.1, 4.15), (.8, 4.3), (.8, 5.6), (1.1, 5.75), (.95, 6.3), (.5, 7.0), (.15, 7.8), (.08, 9.4), (0, 9.5)], 'copper', 8, **O8); kriz(t, b + 9.6, 1.)
def jezuiti(t, g, top):
    r = -37.2 - g; t.lathe((0, 0, r - 1.6), [(1.5, 0), (1.5, 2.4), (1.75, 2.55), (1.2, 3.0)], 'copper', 8, **O8)
    for k in range(8): a = math.pi / 8 + k * math.pi / 4; t.tube([(1.05 * math.cos(a), 1.05 * math.sin(a), r + 1.3), (1.05 * math.cos(a), 1.05 * math.sin(a), r + 3.8)], .12, 'copper', 5)
    t.lathe((0, 0, r + 3.7), [(1.45, 0), (1.45, .15), (1.25, .6), (1.15, 1.2), (.7, 1.9), (.3, 2.4), (.1, 4.4), (0, 4.5)], 'copper', 8, **O8); kriz(t, r + 8.1, .8)
def trinitari(t, g, top):
    H = top - g; m = 'x_ecd9c0'; etaz(t, 3.0, -.5, 11.5, m, (4.6, 1.0, 2.4)); etaz(t, 2.95, 11.5, 20, m, (14.2, 1.15, 2.8)); etaz(t, 2.8, 20, H - 2.2, m, (21.6, 1.1, 2.9)); rimsa(t, 3., 11.2, 'c_white', .4); rimsa(t, 2.95, 19.7, 'c_white', .6); rimsa(t, 2.8, H - 2.6, 'c_white', .6)
    t.lathe((0, 0, H - 1.9), [(4.75, 0), (3.6, .45), (1.4, 1.7), (.4, 2.6), (.3, 3.0), (0, 3.1)], 'zinc', 4, a0=math.pi / 4, a1=math.pi * 2.25, smooth=False); kriz(t, H + 1.1, 1.1)
def stit(m, b):
    """západný štít sv. Mikuláša: omietnutý trojuholník s dvoma kruhovými oknami a sedlo strechy až po štít"""
    from pamiatky import oculus
    w = max((w for w in b['walls']), key=lambda w: -(w[0] + w[2])); W = Wall(w[:2], w[2:4]); L, e = W.L, b['e']; H = -11.4 - e; k = 1.5
    m.poly([W.P(u, z, .02) for u, z in ((0, e - .3), (L, e - .3), (L / 2 + k, e + H), (L / 2 - k, e + H))], 'x_cdc4ac', uv=[(0, 0), (L, 0), (L / 2 + k, H), (L / 2 - k, H)])
    for a, c in (((-.25, e - .2), (L / 2 - k, e + H + .1)), ((L / 2 + k, e + H + .1), (L + .25, e - .2))): m.face([W.P(*a, .3), W.P(*c, .3), W.P(*c, -8.5), W.P(*a, -8.5)][::-1], 'roof_old')
    m.face([W.P(L / 2 - k, e + H + .1, .3), W.P(L / 2 + k, e + H + .1, .3), W.P(L / 2 + k, e + H + .1, -8.5), W.P(L / 2 - k, e + H + .1, -8.5)], 'roof_old')
    for s in (-1, 1): oculus(m, W, L / 2 + s * 1.7, e + 2.2, .42, 'dom_trim', 'black')
    wbox(m, W, 0, L, e - .35, e - .1, 0, .16, 'dom_trim')
V_ = [(mikulas, 222.2, 81.5, -5.8, 0.), (frantiskani, 621.5, 277.5, -22., .35), (loreta, 678.5, 305.8, -25.6, -.2), (jezuiti, 653.2, 201.5, -28., .5), (trinitari, 497.1, 420.1, -22.4, .1), (trinitari, 482.9, 412.9, -22.4, .8)]
def veze(zat, B):
    m = MB()
    for f, x, y, top, a in V_: g = zat(x, y); t = MB(); f(t, g, top); m.merge(t, rot(x, y, g, a))
    stit(m, next(b for b in B if b['id'].startswith('EB1F4F10'))); return m
