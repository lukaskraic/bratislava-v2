"""Lode a pontóny na nábreží. Poloha a rozmery podľa ortofota ZBGIS 2023 a OSM, tvar zovšeobecnený."""
import math
from lib import *
def lod(m, x0, x1, y, w, wl, decks, uhol=0., hull='lod_biela', pas='lod_modra', prova=-1, h1=1.9):
    """trup s provou, paluby s pásovými oknami, zábradlie, kormidelňa. prova = -1 na západ, 1 na východ"""
    L = x1 - x0; b = w / 2; n = max(5, w * .9); t = MB(); X = lambda u: (L / 2 - u) if prova > 0 else (u - L / 2)
    def obrys(k0, k1, s):
        q = [(k0 + n * (1 - math.cos(i / 6 * math.pi / 2)) , s * math.sin(i / 6 * math.pi / 2)) for i in range(7)]; p = [(X(u), -v) for u, v in q] + [(X(k1), -s), (X(k1), s)] + [(X(u), v) for u, v in q[::-1][:-1]]
        return p if prova < 0 else p[::-1]
    t.prism(obrys(.6, L, b * .94), -1.2, .5, pas); t.prism(obrys(0, L, b), .5, h1, hull); z = h1
    for d in range(decks):
        a, c = n * .7 + d * 3.5, L - 2 - d * 2.2; s = b - .55 - d * .15; P = [(X(a), -s), (X(c), -s), (X(c), s), (X(a), s)]; P = P if prova < 0 else P[::-1]
        t.prism(P, z, z + 2.7, hull)
        for i in range(4):
            W = Wall(P[i], P[(i + 1) % 4]); g = 1.0
            if W.L < 4: continue
            k = int((W.L - 1.2) / 2.0)
            for j in range(k): u = W.L * (j + .5) / k; t.quad(W.P(u - .72, z + .85, .03), W.P(u + .72, z + .85, .03), W.P(u + .72, z + 2.05, .03), W.P(u - .72, z + 2.05, .03), 'cityglass', [(0, 0), (1.4, 0), (1.4, 1.2), (0, 1.2)])
        q = [(X(a - 1.6), -s - .5), (X(c + .8), -s - .5), (X(c + .8), s + .5), (X(a - 1.6), s + .5)]; q = q if prova < 0 else q[::-1]; t.prism(q, z + 2.7, z + 2.84, hull, bottom=True); z += 2.84
        for i in range(4):
            W = Wall(q[i], q[(i + 1) % 4]); [t.tube([W.P(0, z + r, -.08), W.P(W.L, z + r, -.08)], .025, 'metal_light', 4) for r in (.5, 1.0)]; [t.tube([W.P(W.L * j / max(1, int(W.L / 2.2)), z, -.08), W.P(W.L * j / max(1, int(W.L / 2.2)), z + 1.0, -.08)], .025, 'metal_light', 4) for j in range(max(1, int(W.L / 2.2)))]
    u = n * .7 + decks * 3.5 + 4; t.box((X(u), 0, z), (3.6, w * .5, 2.3), hull); t.box((X(u - 1.85), 0, z + 1.0), (.06, w * .46, .95), 'cityglass'); t.box((X(u), 0, z + 2.3), (4.4, w * .6, .12), pas); t.tube([(X(u + 1), 0, z + 2.4), (X(u + 1), 0, z + 5.2)], .05, 'metal_light', 5)
    m.merge(t, Matrix.Translation(V(((x0 + x1) / 2, y, wl))) @ Matrix.Rotation(uhol, 4, 'Z'))
def ponton(m, x0, x1, y, w, wl, domcek=False, mt='lod_siva'):
    c = (x0 + x1) / 2; m.box((c, y, wl - .8), (x1 - x0, w, 1.7), mt)
    for x in (x0 + .4, x1 - .4): m.tube([(x, y + w / 2 + .3, wl - 4), (x, y + w / 2 + .3, wl + 6)], .22, 'metal_dark', 8)
    if domcek: m.box((c, y, wl + .9), ((x1 - x0) * .6, w * .7, 2.6), 'lod_biela'); m.box((c, y, wl + 3.5), ((x1 - x0) * .66, w * .9, .15), 'lod_modra'); m.box((c, y - w * .355, wl + 1.7), ((x1 - x0) * .52, .04, 1.1), 'cityglass')
def lavka(m, x, y0, y1, z0, z1):
    """mostík z nábrežia na pontón"""
    a, b = V((x, y0, z0)), V((x, y1, z1)); h = V((.7, 0, 0)); u = V((0, 0, .12)); m.quad(a - h, b - h, b + h, a + h, 'metal_light'); m.quad(a - h, a + h, b + h, b - h, 'metal_light'); m.quad(a - h + u, a + h + u, b + h + u, b - h + u, 'metal_light')
    for s in (-1, 1):
        for r in (.55, 1.05): m.tube([a + h * s + V((0, 0, r)), b + h * s + V((0, 0, r))], .03, 'metal_dark', 4)
        for k in range(9): p = a.lerp(b, k / 8) + h * s; m.tube([p, p + V((0, 0, 1.05))], .03, 'metal_dark', 4)
def lode(wl, zat):
    m = MB()
    ponton(m, 378.5, 429, -334.6, 6.4, wl, True, 'lod_zelena'); lod(m, 336, 444, -344.5, 13, wl, 3)
    lod(m, 463.5, 507, -331.3, 11.5, wl, 2, pas='lod_siva'); lod(m, 520.5, 573, -329.8, 11.5, wl, 3, .05)      # druhá je Botel Gracia
    ponton(m, 599, 619, -324.6, 6, wl, True); lod(m, 594.5, 632.5, -331.4, 7, wl, 1)
    ponton(m, 673, 707.5, -318.3, 5.6, wl, True); ponton(m, 740, 760, -316.3, 5.6, wl); lod(m, 650, 786, -327.2, 13, wl, 2, .05)
    ponton(m, 842, 877, -311.3, 5.8, wl, True); ponton(m, 878, 901, -310.8, 5, wl); ponton(m, 902.5, 942, -309.6, 5.8, wl, True)
    for px, y1 in ((218, -331.4), (378, -325.6), (515, -324), (575, -324), (717, -321.6), (912, -315.5), (1051, -313.5), (1380, -308.4), (1462, -306.7)):
        x = 330 + px / 2.537; y0 = y1 + 24
        while y0 > y1 + 6 and zat(x, y0 - 1) > wl + 4: y0 -= 1
        lavka(m, x, y0 + 1.5, y1 - 1.5, zat(x, y0 + 1.5) + .05, wl + .95)
    return m
