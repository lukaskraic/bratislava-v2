"""Pamiatky centra: fasády podľa fotografií na zameraných pôdorysoch a výškach (ZBGIS + DSM)."""
import math, numpy as np
from lib import *
from palace import O
CREAM, PINK, SAND = 'x_eadfbf', 'x_e6cdc6', 'x_d8c39a'
# id domu: omietka, strecha, počet podlaží; 'own' = steny s vlastnou fasádou
SPEC = {
    '48E5B937': dict(mt='c_white', rm='roof_old', lv=2, own={3: 'radnica'}), '22498E87': dict(mt='x_e9e4d6', rm='roof_old', lv=2, own={4: 'jezuiti', 5: 'slepa'}),
    '074E2709': dict(mt=PINK, rm='roof_old', lv=4, own={6: 'primac'}), '919746A2': dict(mt=PINK, rm='roof_old', lv=4, own={}),
    'F5D12577': dict(mt=CREAM, rm='zinc', lv=3, own={3: 'snd', 7: 'snd'}), '6A3D4160': dict(skip=1), '96555FF2': dict(mt=CREAM, rm='zinc', lv=3, own={}), 'C33AECD4': dict(mt=CREAM, rm='zinc', lv=3, own={}), '660B680A': dict(mt=CREAM, rm='zinc', lv=3, own={}), '379EE131': dict(mt=CREAM, rm='zinc', lv=3, own={}),
    '6BAED6E3': dict(mt=CREAM, rm='roof_dark', lv=3, own={1: 'reduta', 3: 'redutaW', 5: 'reduta'}), '591F6FD1': dict(mt=CREAM, rm='roof_dark', lv=3, own={}), '976AD7EB': dict(mt=CREAM, rm='roof_dark', lv=3, own={}),
    '524369BF': dict(mt='x_ddd5c2', rm='roof_old', lv=1, own={0: 'klar', 1: 'klarZ', 2: 'klarZ', 3: 'klar', 4: 'klar'}),
    # kostoly: farba podľa fotiek, hodnota = (výška parapetu ako podiel steny, šírka okna, oblúk)
    'EB1F4F10': dict(mt='x_cdc4ac', rm='roof_old', lv=1, own={}, kostol=(.45, .95, 'round')), '8BA4B522': dict(mt='x_e9dfc6', rm='copper', lv=1, own={}, kostol=(.35, 1.2, 'round')), '50D6576C': dict(mt='x_e9dfc6', rm='roof_old', lv=1, own={}, kostol=(.42, 1.4, 'round')),
    'E9D1BDC8': dict(mt='x_ead9b0', rm='roof_dark', lv=1, own={}, kostol=(.42, 1.5, 'round')), '0D4480A4': dict(mt='x_efe3c4', rm='zinc', lv=1, own={}, kostol=(.4, 1.3, 'round')), '9C6984E7': dict(mt='x_ecdcc6', rm='roof_old', lv=1, own={}, kostol=(.5, 1.7, 'round')),
    '75EB0014': dict(mt='x_ecdcc6', rm='roof_old', lv=1, own={}, kostol=(.35, 1.1, 'round')), 'D2AFCFEE': dict(mt='x_efe2bc', rm='roof_old', lv=1, own={}, kostol=(.4, 1.3, 'round')), 'EF8FFEC5': dict(mt='x_ece0c4', rm='roof_old', lv=1, own={}, kostol=(.45, 1.6, 'round')),
}
def kostol(b, W, T, X, g, e):
    """stena kostola: vysoké oblúkové okná v osiach, lizény medzi nimi, sokel"""
    q, w, a = SPEC[b['id'][:8]]['kostol']; h = e - g; n = int((X.L - 1.6) / 5.2)
    if b['id'].startswith('EB1F4F10') and X.n.x < -.8: n = 0      # západné priečelie sv. Mikuláša je bez okien
    if X.L < 3 or h < 4: return
    wbox(W, X, 0, X.L, g - 1, g + .8, 0, .1, 'x_9f978a')
    for k in range(n):
        u = X.L * (k + .5) / n; win(T, X, u, g + h * q, w, h * (.88 - q), a, 'trim', c=1, r=6)
    for k in range(n + 1 if n else 0): u = max(.45, min(X.L - .45, X.L * k / n)); wbox(W, X, u - .4, u + .4, g, e - .1, 0, .14, SPEC[b['id'][:8]]['mt'])
def win(t, W, u, z, w, h, a='flat', fr='trim', g=.2, off=.06, c=1, r=3, d=.1, wood='win_wood', glass='cityglass'):
    o = O(u, z, w, h, a, s='w'); ring(t, W, o, 0, g, 0, d, fr); window(t, W, o, off, glass, wood, c, r, .05, False); return o
def cb(t, c, s, m, rot=0.):
    """kváder so stredom v c"""
    t.box((c[0], c[1], c[2] - s[2] / 2), s, m, rot)
def oculus(t, W, u, z, r, fr='trim', glass='cityglass'):
    n = 20; q = [(u + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]; t.poly([W.P(a, b, .04) for a, b in q], glass, uv=q); s = 1 + .22 / r
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        A, B = (u + (a - u) * s, z + (b - z) * s), (u + (c - u) * s, z + (d - z) * s); t.quad(W.P(a, b, .1), W.P(*A, .1), W.P(*B, .1), W.P(c, d, .1), fr); t.quad(W.P(*A, .1), W.P(*A, 0), W.P(*B, 0), W.P(*B, .1), fr)
def pil(t, W, u, z0, z1, w=.8, d=.16, m='trim'):
    wbox(t, W, u - w / 2, u + w / 2, z0, z1, 0, d, m); wbox(t, W, u - w * .62, u + w * .62, z0, z0 + .45, 0, d + .07, m); wbox(t, W, u - w * .6, u + w * .6, z1 - .75, z1 - .12, 0, d + .1, m); wbox(t, W, u - w * .7, u + w * .7, z1 - .12, z1, 0, d + .16, m)
def tym(t, W, u, z, w, h, d=.35, m='trim', f=None, o0=0):
    """trojuholníkový štít"""
    a, b, c = (u - w / 2, z), (u + w / 2, z), (u, z + h); t.poly([W.P(*p, d - .12) for p in (a, b, c)], f or m, uv=[a, b, c]); wbox(t, W, u - w / 2 - .12, u + w / 2 + .12, z - .16, z, o0, d + .06, m); k = .12 + .02 * w
    for s, e in ((a, c), (c, b)):
        p = [W.P(s[0], s[1], q) for q in (o0, d + .06)] + [W.P(e[0], e[1], q) for q in (d + .06, o0)]; q = [V((v.x, v.y, v.z + k)) for v in p]; t.face(q, m); t.quad(p[1], p[2], q[2], q[1], m); t.face(p[::-1], m)
def bal(t, W, u0, u1, z, o=0., m='trim', h=.95):
    wbox(t, W, u0, u1, z, z + .16, o - .3, o + .02, m); wbox(t, W, u0, u1, z + h - .16, z + h, o - .32, o + .04, m); n = max(2, int((u1 - u0) / .42))
    for k in range(n):
        u = u0 + (u1 - u0) * (k + .5) / n
        if k % 8 == 0: wbox(t, W, u - .22, u + .22, z, z + h, o - .3, o + .02, m)
        else: t.lathe(W.P(u, z + .16, o - .14), [(.07, 0), (.11, .2), (.05, .48), (.08, h - .32)], m, 6)
def clovek(t, c, h=1.9, m='statue', arm=0, a=0.):
    """postava: plášť, trup, hlava, ruky"""
    s = h / 1.9; x, y, z = c; t.lathe((x, y, z), [(.32 * s, 0), (.3 * s, .3 * s), (.24 * s, .8 * s), (.2 * s, 1.0 * s), (.25 * s, 1.3 * s), (.24 * s, 1.48 * s), (.08 * s, 1.58 * s), (.07 * s, 1.63 * s)], m, 10, sy=.72); t.lathe((x, y, z + 1.6 * s), [(.05 * s, 0), (.115 * s, .08 * s), (.125 * s, .17 * s), (.09 * s, .28 * s), (0, .32 * s)], m, 10)
    for q in (-1, 1): X = lambda r, dz, f=0: (x + math.cos(a) * r * q * s - math.sin(a) * f * s, y + math.sin(a) * r * q * s + math.cos(a) * f * s, z + dz * s); t.tube([X(.23, 1.45), X(.36, 1.15, .06), X(.3, .92, .26)] if not (arm and q > 0) else [X(.23, 1.45), X(.45, 1.62, .1), X(.6, 2.05, .12)], .065 * s, m, 6)
def vaza(t, c, h=1.4, m='statue'): t.lathe(c, [(.3, 0), (.3, .12), (.12, .22), (.16, .4), (.4, .8), (.42, .95), (.3, 1.0), (.34, 1.1), (.12, 1.3), (0, 1.4)], m, 10)
def rust(t, W, u0, u1, z0, z1, m, st=.52):
    for k in range(int((z1 - z0) / st)): wbox(t, W, u0, u1, z0 + st * k + .05, z0 + st * (k + 1), 0, .09, m)

def radnica(b, W, T, X, g, e):
    L = X.L
    for k in range(5): win(T, X, 8.6 + k * 3.1, g + 5.9, 1.65, 2.0, fr='x_8b7f6e', g=.24, c=1, r=2, d=.14)
    for u in (24.6, 29.0): win(T, X, u, g + 5.9, 1.35, 1.9, fr='x_8b7f6e', c=1, r=2)
    for u in (9.5, 13.5, 18.5, 22): win(T, X, u, g + 1.7, .95, 1.25, fr='x_8b7f6e', c=1, r=2)
    o = O(3.9, g - .1, 3.0, 4.2, 'round', s='g', door=1); T.poly([X.P(u, z, .03) for u, z in outline(o)], 'black'); ring(T, X, o, 0, .5, 0, .22, 'dom_trim')
    o = O(27, g - .1, 2.0, 3.1, 'round', s='g', door=1); T.poly([X.P(u, z, .03) for u, z in outline(o)], 'wood_door'); ring(T, X, o, 0, .3, 0, .14, 'dom_trim')
    # gotický arkier nad prejazdom
    p = [(2.0, 0), (2.5, 1.15), (5.3, 1.15), (5.8, 0)]; z0, z1 = g + 5.2, g + 9.6
    for (u, d), (v, f) in zip(p, p[1:]):
        w = Wall(X.P(u, 0, d).xy, X.P(v, 0, f).xy); wbox(T, w, 0, w.L, z0, z1, -.2, 0, 'dom_trim'); n = 3 if w.L > 2 else 1
        for k in range(n): win(T, w, w.L * (k + .5) / n, z0 + 1.5, w.L / n * .62, 2.1, 'round', 'dom_trim', .1, r=2)
        for (r0, h0), (r1, h1) in (((1, 0), (.35, -1.3)), ((1, z1 - z0), (.1, z1 - z0 + 1.7))): T.face([X.P(u, z0 + h0, d * r0), X.P(v, z0 + h0, f * r0), X.P(v, z0 + h1, f * r1), X.P(u, z0 + h1, d * r1)], 'dom_trim' if h0 == 0 else 'roof_old')
    # tri vikiere so stupňovitým rámom a kosoštvorcovým dekorom
    sl = (b['r'] - b['e']) / b['m']
    for u in (9.0, 15.4, 23.2):
        zb = e + .15; w = 2.0; f = MB(); wbox(T, X, u - w / 2, u + w / 2, zb, zb + 2.7, -2.3, .06, 'x_e2c4bb'); win(T, X, u, zb + .75, .95, 1.35, 'flat', 'c_white', .14, .1, 1, 2, .16); tym(T, X, u, zb + 2.7, w + .2, 1.7, .16, 'c_white', 'x_e2c4bb', -2.6)
        for s in (-1, 1):
            for k in range(6): wbox(T, X, u + s * .82 - .09, u + s * .82 + .09, zb + .2 + k * .42, zb + .4 + k * .42, .06, .1, 'c_white')
            T.lathe(X.P(u + s * 1.0, zb + 2.75, .1), [(.1, 0), (.16, .2), (.05, .45), (0, .6)], 'c_white', 6)
        T.lathe(X.P(u, zb + 4.5, .1), [(.1, 0), (.18, .25), (.05, .5), (0, .75)], 'c_white', 6)
def jezuiti(b, W, T, X, g, e):
    L = X.L; c = L / 2
    for u in (c - 8.6, c - 4.4, c + 4.4, c + 8.6): win(T, X, u, g + 4.0, 1.75, 6.2, 'round', 'x_cfc8b8', .22, c=1, r=6, wood='metal_dark')
    for u in (c - 8.6, c, c + 8.6): oculus(T, X, u, g + 12.9, .85, 'x_cfc8b8')
    for u in (.6, L - .6, c - 6.5, c + 6.5): pil(T, X, u, g, e - .5, 1.1, .14, 'x_f3efe4')
    o = O(c, g - .1, 2.2, 4.0, 'flat', s='g', door=1); T.poly([X.P(u, z, .04) for u, z in outline(o)], 'wood_door'); ring(T, X, o, 0, .45, 0, .3, 'dom_trim')
    for s in (-1, 1): pil(T, X, c + s * 1.9, g, g + 4.6, .5, .5, 'dom_trim')
    wbox(T, X, c - 2.5, c + 2.5, g + 4.6, g + 5.1, 0, .6, 'dom_trim'); wbox(T, X, c - 1.1, c + 1.1, g + 5.1, g + 7.6, 0, .35, 'dom_trim'); tym(T, X, c, g + 7.7, 2.8, 1.0, .45, 'dom_trim')
    for u, z, s in ((c, g + 8.7, 1.), (c - 1.9, g + 5.1, .8), (c + 1.9, g + 5.1, .8)): vaza(T, X.P(u, z, .25), m='gold' if s == 1. else 'dom_trim')
    r = max((p for t in b['roof'] for p in t), key=lambda p: p[2]); T.tube([(r[0], r[1], r[2] - .3), (r[0], r[1], r[2] + 3)], .06, 'metal_dark', 5); T.lathe((r[0], r[1], r[2] + 1.2), [(0, 0), (.28, .28), (0, .56)], 'gold', 10)
def primac(b, W, T, X, g, e):
    L = X.L; n = 13; c = L / 2; f = [g + 1.5, g + 5.6, g + 9.3, g + 15.0]; top = e - .5
    for k in range(n):
        u = L * (k + .5) / n; mid = abs(k - 6) <= 2
        if k != 6: win(T, X, u, f[0], 1.35, 2.5, fr=SAND, r=4, wood='win_white', d=.12)
        win(T, X, u, f[1], 1.35, 1.7, fr=SAND, r=2, wood='win_white', d=.12); win(T, X, u, f[2], 1.45, 3.1, fr='trim', r=4, wood='win_white', d=.14); win(T, X, u, f[3], 1.35, 1.7, fr='trim', r=2, wood='win_white')
        wbox(T, X, u - 1.0, u + 1.0, f[2] + 3.45, f[2] + 3.62, 0, .3, SAND); (tym if k % 2 == 0 else lambda *a, **q: wbox(T, X, u - 1.1, u + 1.1, f[2] + 3.62, f[2] + 3.85, 0, .4, SAND))(T, X, u, f[2] + 3.75, 2.2, .7, .3, SAND)
    for k in range(n + 1): pil(T, X, min(max(L * k / n, .5), L - .5), g + 8.4, top, .75, .2, 'trim'); wbox(T, X, *(lambda u: (u - .4, u + .4))(min(max(L * k / n, .5), L - .5)), g, g + 7.7, 0, .12, 'x_f0e4dc')
    wbox(T, X, 0, L, g + 7.7, g + 8.4, 0, .32, 'trim'); wbox(T, X, 0, L, top, top + .5, 0, .4, 'trim')
    for u in np.arange(.3, L, .55): wbox(T, X, u, u + .26, top + .5, top + .78, 0, .62, 'trim')
    wbox(T, X, 0, L, top + .78, top + 1.1, 0, .85, 'trim')
    # portikus: 4 stĺpy s balkónom
    for u in (c - 5.2, c - 2.4, c + 2.4, c + 5.2): W.lathe(X.P(u, g - .2, 2.6), [(.62, 0), (.62, .45), (.5, .5), (.46, 5.6), (.42, 6.4), (.6, 6.55), (.6, 6.8)], SAND, 16)
    wbox(W, X, c - 6.1, c + 6.1, g + 6.6, g + 7.5, 0, 3.3, SAND); bal(T, X, c - 6.1, c + 6.1, g + 7.5, 3.3, SAND)
    for s in (-1, 1): y = Wall(X.P(c + s * 6.1, 0, 0 if s < 0 else 3.3).xy, X.P(c + s * 6.1, 0, 3.3 if s < 0 else 0).xy); bal(T, y, 0, y.L, g + 7.5, .0, SAND)
    o = O(c, g - .1, 3.0, 5.2, 'round', s='g', door=1); T.poly([X.P(u, z, .04) for u, z in outline(o)], 'black'); ring(T, X, o, 0, .4, 0, .2, SAND)
    # štít, atika, sochy a kardinálsky klobúk
    w = L * 5 / n; tym(T, X, c, top + 1.2, w + 1.6, 3.6, .8, 'trim', 'x_b7ab9d', -2.5); a = top + 1.1
    for u0, u1 in ((.2, c - w / 2 - .9), (c + w / 2 + .9, L - .2)):
        bal(T, X, u0, u1, a, .25, 'trim', 1.2)
        for k, q in enumerate(np.linspace(u0 + .5, u1 - .5, 4)): (clovek if k % 2 else vaza)(T, X.P(q, a + 1.2, .1), 2.1 if k % 2 else 1.4)
    h = a + 3.8; wbox(T, X, c - 1.1, c + 1.1, h - .5, h + 1.4, -.6, .5, 'statue'); clovek(T, X.P(c - 1.7, h - .7, .1), 1.8); clovek(T, X.P(c + 1.7, h - .7, .1), 1.8); T.lathe(X.P(c, h + 1.4, 0), [(.25, 0), (.3, .25), (1.35, .35), (1.4, .5), (.7, .6), (.62, 1.05), (.35, 1.25), (0, 1.3)], 'metal_dark', 18)
def snd(b, W, T, X, g, e):
    L = X.L; z1, z2 = g + 5.4, g + 10.4; top = e - .4; F = b['_c']; n = max(1, round(L / 3.4)); skip = lambda u: math.dist(X.P(u, 0).xy, F) < 6.9
    rust(T, X, 0, L, g + 1.0, z1 - .4, SAND); wbox(T, X, 0, L, z1 - .4, z1, 0, .28, 'trim'); wbox(T, X, 0, L, z2 + .2, z2 + .5, 0, .2, 'trim')
    for k in range(n):
        u = L * (k + .5) / n
        if skip(u): continue
        win(T, X, u, g + 1.7, 1.2, 2.5, 'seg', 'trim', .22, .12, d=.2); win(T, X, u, z1 + 1.0, 1.3, 2.7, 'flat', 'trim', .2, d=.14); tym(T, X, u, z1 + 4.05, 2.1, .6, .28); win(T, X, u, z2 + 1.2, 1.2, 1.8, 'flat', 'trim', .16, r=2)
    for k in range(n + 1):
        u = min(max(L * k / n, .45), L - .45)
        if not skip(u): pil(T, X, u, z1 + .1, top, .6, .16, 'trim')
    bal(T, X, 0, L, e + .12, .2, 'trim', 1.2)
def sndstred(b, W, T, g):
    """oblúkový stred priečelia s lodžiou, nápisom a kupolou"""
    d = V((17.3, -29.8, 0)).normalized(); nv = V((d.y, -d.x, 0)); c0 = V((*b['_c'], 0)); e = b['e'] + 1.6; R_ = 6.1; P = []
    for k in range(9): a = math.pi * (k / 8 - .5); P.append(c0 + d * (R_ * math.sin(a)) + nv * (2.6 * math.cos(a) + .4))
    P = [c0 - d * R_ - nv * 1.5] + P + [c0 + d * R_ - nv * 1.5]; pz = lambda z: [(p.x, p.y, z) for p in P]; z1 = g + 5.4; z2 = g + 13.0
    for i, (p, q) in enumerate(zip(P, P[1:])):
        x = Wall(p.xy, q.xy); m = x.L / 2
        if x.L < .6: continue
        wbox(W, x, 0, x.L, z2, e, -.6, 0, CREAM); wbox(W, x, 0, x.L, z1 - .5, z1, -3.0 if 0 < i < 9 else -.6, .12, 'trim'); wbox(W, x, 0, x.L, g - .6, e, -2.4, -1.9, CREAM)
        for u in (0, x.L): W.lathe(x.P(u, z1, -.3), [(.42, 0), (.42, .5), (.3, .6), (.27, 6.2), (.44, 6.7), (.46, 7.6)], 'trim', 12)
        for u in (0,): W.lathe(x.P(u, g - .3, -.3), [(.62, 0), (.62, 5.2)], SAND, 4, smooth=False)
        win(T, Wall(x.P(0, 0, -1.9).xy, x.P(x.L, 0, -1.9).xy), m, z1 + .6, min(1.5, x.L * .7), 4.0, 'round', 'trim', .14); o = O(m, g - .1, min(1.6, x.L * .75), 3.9, 'round', s='g', door=1); y = Wall(x.P(0, 0, -1.88).xy, x.P(x.L, 0, -1.88).xy); T.poly([y.P(u, z, .02) for u, z in outline(o)], 'shopglass'); ring(T, y, o, 0, .15, 0, .1, 'wood_door')
        bal(T, x, 0, x.L, z1, -.05, 'trim'); 2 <= i <= 7 and oculus(T, x, m, z2 + 1.3, .5, 'trim', 'black'); wbox(T, x, 0, x.L, e - .1, e + .5, -.4, .55, 'trim'); wbox(T, x, 0, x.L, z2 + 2.5, z2 + 2.7, -.1, .15, 'trim')
    D = [(1, 0), (.99, 1.6), (.93, 3.0), (.8, 4.1), (.6, 4.9), (.36, 5.3), (.34, 5.7)]; cen = c0 - nv * 1.6
    ringp = [c0 + d * (R_ * .98 * math.cos(2 * math.pi * k / 24)) + nv * (-1.6 + 4.2 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    for (s0, h0), (s1, h1) in zip(D, D[1:]):
        for p, q in zip(ringp, ringp[1:] + ringp[:1]): L_ = lambda v, s, h: V((cen.x + (v.x - cen.x) * s, cen.y + (v.y - cen.y) * s, e + .5 + h)); T.quad(L_(p, s0, h0), L_(p, s1, h1), L_(q, s1, h1), L_(q, s0, h0), 'zinc', smooth=True)
    T.poly([V((cen.x + (v.x - cen.x) * .4, cen.y + (v.y - cen.y) * .4, e + 6.2)) for v in ringp], 'zinc')
    f = c0 + nv * 2.7; cb(T, (f.x, f.y, e + 1.1), (1.6, 3.4, 1.3), 'trim', math.atan2(nv.y, nv.x)); clovek(T, (f.x, f.y, e + 1.7), 2.5, 'bronze', 1, math.atan2(d.y, d.x)); [clovek(T, (*(f + d * s).xy, e + 1.4), 1.6, 'bronze', 0, math.atan2(d.y, d.x)) for s in (-1.4, 1.4)]; [clovek(T, (*(c0 + d * s + nv * 1.2).xy, e + .5), 1.8, 'statue', 1) for s in (-5, 5)]
    return [round(v, 2) for v in (*(c0 + nv * 3.08).xy, e - .75)] + [round(math.atan2(d.y, d.x), 3), 'SLOVENSKÉ NÁRODNÉ DIVADLO']
def reduta(b, W, T, X, g, e):
    L = X.L; c = L / 2; rust(T, X, 0, L, g + .9, g + 6.4, 'x_efe6cb', .6); wbox(T, X, 0, L, g + 6.4, g + 6.8, 0, .3, 'trim'); o = O(c, g - .1, 4.0, 5.4, 'round', s='g', door=1); T.poly([X.P(u, z, .12) for u, z in outline(o)], 'wood_door'); ring(T, X, o, 0, .6, 0, .3, 'trim')
    win(T, X, c, g + 9.0, 2.6, 6.4, 'round', 'trim', .35, .1, 2, 6, .25, 'win_white'); [win(T, X, c + s * 2.7, g + 9.0, 1.3, 4.9, 'round', 'trim', .25, .1, 1, 5, .2, 'win_white') for s in (-1, 1)]; oculus(T, X, c, g + 17.0, .75)
    for s in (-1, 1):
        for q in (4.6, L / 2 - .8): pil(T, X, c + s * q, g + 6.9, e - .6, .9, .28, 'trim')
        if L > 14: win(T, X, c + s * 6.4, g + 9, 1.3, 3.2, 'flat', 'trim', .2, wood='win_white'); win(T, X, c + s * 6.4, g + 14, 1.3, 2.2, 'flat', 'trim', .2, r=2, wood='win_white')
    # vlnitý štít s kartušou
    h = [(-5.4, 0), (-5.3, 1.7), (-4.4, 1.9), (-3.7, 3.4), (-2.2, 3.9), (-1.5, 5.0), (0, 5.5)]; h = h + [(-a, z) for a, z in h[-2::-1]]; p = [(c + a, e + .1 + z) for a, z in h]
    for o_ in (.3, -.5): q = p if o_ > 0 else p[::-1]; T.poly([X.P(u, z, o_) for u, z in q][::-1 if o_ > 0 else 1], CREAM, uv=q[::-1 if o_ > 0 else 1])
    for (u, z), (v, w) in zip(p, p[1:]): T.quad(X.P(u, z, .5), X.P(v, w, .5), X.P(v, w, -.5), X.P(u, z, -.5), 'trim'); T.quad(X.P(u, z - .3, .5), X.P(v, w - .3, .5), X.P(v, w, .5), X.P(u, z, .5), 'trim')
    oculus(T, Wall(X.P(0, 0, .3).xy, X.P(L, 0, .3).xy), c, e + 2.4, .8, 'trim', 'trim'); [vaza(T, X.P(c + q, e + z, 0), 1.6) for q, z in ((-4.9, 2.0), (4.9, 2.0), (0, 5.6))]
def redutaW(b, W, T, X, g, e):
    L = X.L; n = round(L / 4.0); rust(T, X, 0, L, g + .9, g + 6.2, 'x_efe6cb', .6); wbox(T, X, 0, L, g + 6.2, g + 6.6, 0, .3, 'trim')
    for k in range(n):
        u = L * (k + .5) / n; win(T, X, u, g + 1.8, 1.7, 3.3, 'round', 'trim', .25, .12, d=.2) if k != n // 2 else None; win(T, X, u, g + 8.0, 1.9, 4.4, 'flat', 'trim', .22, .06, 1, 5, .16, 'win_white'); win(T, X, u, g + 14.6, 1.9, 2.8, 'seg', 'trim', .22, .06, 1, 3, .16, 'win_white'); wbox(T, X, u - 1.2, u + 1.2, g + 12.9, g + 13.7, 0, .2, 'trim')
        z = e + 1.2; wbox(T, X, u - .8, u + .8, z, z + 2.0, -2.2, -.2, 'trim'); win(T, Wall(X.P(0, 0, -.2).xy, X.P(L, 0, -.2).xy), u, z + .4, .9, 1.3, 'round', 'trim', .12, r=2, wood='win_white')
    for k in range(n + 1): pil(T, X, min(max(L * k / n, .5), L - .5), g + 6.7, e - .6, .75, .24, 'trim')
    u = L * (n // 2 + .5) / n; o = O(u, g - .1, 2.4, 4.2, 'round', s='g', door=1); T.poly([X.P(a, z, .12) for a, z in outline(o)], 'wood_door'); ring(T, X, o, 0, .5, 0, .3, 'trim'); wbox(W, X, u - 2.4, u + 2.4, g + 6.4, g + 6.8, 0, 1.4, 'trim'); bal(T, X, u - 2.4, u + 2.4, g + 6.8, 1.4)
def klar(b, W, T, X, g, e):
    L = X.L; n = max(1, round(L / 4.6))
    for k in range(n + 1):
        u = min(max(L * k / n, .5), L - .5); zt = e - 1.6
        for o0, z in ((1.5, g + (e - g) * .45), (.95, zt)): wbox(W, X, u - .45, u + .45, g - .8, z, 0, o0, 'x_cfc4ac'); T.face([X.P(u - .5, z, o0 + .08), X.P(u + .5, z, o0 + .08), X.P(u + .5, z + 1.1, 0), X.P(u - .5, z + 1.1, 0)], 'dom_trim')
        if k < n: win(T, X, L * (k + .5) / n, g + 4.6, 1.15, 7.4, 'round', 'dom_trim', .22, c=1, r=6, wood='metal_dark')
def klarZ(b, W, T, X, g, e):
    if X.L < 5: return
    h = b['r'] - e; n = 7
    for k in range(n):       # stupňovitý štít
        for s in (0, 1): u0 = X.L / 2 * k / n; u0, u1 = (u0, u0 + X.L / 2 / n + .02) if s == 0 else (X.L - u0 - X.L / 2 / n - .02, X.L - u0); wbox(T, X, u0, u1, e - .2, e + h * (k + 1) / n + .7, -.7, .05, 'x_ddd5c2'); wbox(T, X, u0 - .06, u1 + .06, e + h * (k + 1) / n + .7, e + h * (k + 1) / n + .82, -.76, .12, 'dom_trim')
    oculus(T, X, X.L / 2, e - 1.5, .8, 'dom_trim')
def klarveza(zat):
    """päťboká gotická veža na opornom pilieri; vrchol 39 m podľa DSM"""
    t = MB(); x, y = 388.9, 162.2; g = zat(x - 1, y - 3); a = math.atan2(15.6, 30.4); m = 'ashlar'; P5 = dict(a0=a + math.pi / 5, a1=a + math.pi / 5 + 2 * math.pi, smooth=False)
    M = MB(); cb(M, (0, -1.0, 7), (3.4, 3.2, 16), m); cb(M, (0, -2.2, 3), (2.6, 2.4, 8), m); cb(M, (0, -.6, 15.6), (3.9, 3.9, 1.0), 'dom_trim'); from mathutils import Matrix; t.merge(M, Matrix.Translation(V((x, y, g))) @ Matrix.Rotation(a, 4, 'Z')); c = (x, y, g + 15.8)
    t.lathe(c, [(1.5, 0), (2.25, 1.0), (2.25, 1.4), (1.95, 1.6), (1.95, 6.6), (2.3, 6.9), (2.3, 7.2), (1.8, 7.4), (1.75, 11.8), (2.15, 12.1), (2.1, 12.5), (1.55, 12.6), (.2, 22.4), (.12, 22.6)], m, 5, **P5); t.lathe((x, y, g + 38.2), [(.1, 0), (.42, .25), (.12, .5), (.1, .75), (.3, .95), (0, 1.3)], 'dom_trim', 8)
    for k in range(5):
        q = a + math.pi / 5 + 2 * math.pi * k / 5; r = a + math.pi / 5 + 2 * math.pi * (k + 1) / 5
        for z, h, w, R_ in ((2.0, 4.0, 1.1, 1.95), (7.9, 3.6, 1.1, 1.78)):
            X = Wall((x + R_ * math.cos(q), y + R_ * math.sin(q)), (x + R_ * math.cos(r), y + R_ * math.sin(r))); o = O(X.L / 2, c[2] + z, w, h, 'round', s='w'); t.poly([X.P(u, v, .03) for u, v in outline(o)], 'black'); ring(t, X, o, 0, .16, 0, .14, 'dom_trim'); wbox(t, X, X.L / 2 - .05, X.L / 2 + .05, o['z'], o['z'] + h * .8, .03, .1, 'dom_trim'); tym(t, X, X.L / 2, o['z'] + h + .15, 1.9, 1.2, .22, 'dom_trim')
        for R_, z, h in ((2.2, 7.2, 2.4), (2.0, 12.4, 3.0)): t.lathe((x + R_ * math.cos(q), y + R_ * math.sin(q), c[2] + z), [(.2, -.6), (.2, h * .45), (.3, h * .5), (.12, h * .62), (0, h)], 'dom_trim', 5, smooth=False)
        for k2 in range(1, 7): s = k2 / 7; R_ = 1.55 * (1 - s) + .2 * s; t.lathe((x + R_ * math.cos(q), y + R_ * math.sin(q), c[2] + 12.6 + 9.8 * s), [(0, -.14), (.16, 0), (0, .16)], 'dom_trim', 5)
    return t
def sochy(zat):
    """stĺpy, sochy a fontány na polohách z OSM"""
    t = MB(); Z_ = lambda x, y: zat(x, y)
    def sokel(x, y, w, h, m='granite', a=0.): g = Z_(x, y); cb(t, (x, y, g + .1), (w + .5, w + .5, .4), m, a); cb(t, (x, y, g + h / 2), (w, w, h), m, a); cb(t, (x, y, g + h), (w + .16, w + .16, .14), m, a); return g + h + .07
    # Morový stĺp (vrchol 10,6 m podľa DSM)
    x, y = 371.1, -184.4; g = Z_(x, y)
    for k in range(3): t.lathe((x, y, g + k * .17 - .3), [(4.6 - k * .45, 0), (4.6 - k * .45, .47), (0, .47)], 'dom_trim', 8, smooth=False)
    p = [(x + 3.1 * math.cos(math.pi * k / 4 + math.pi / 8), y + 3.1 * math.sin(math.pi * k / 4 + math.pi / 8)) for k in range(8)]
    for a, b in zip(p, p[1:] + p[:1]): bal(t, Wall(a, b), 0, math.dist(a, b), g + .5, 0, 'dom_trim')
    cb(t, (x, y, g + 1.4), (1.7, 1.7, 2.0), 'dom_trim'); cb(t, (x, y, g + 2.5), (2.0, 2.0, .22), 'dom_trim'); t.lathe((x, y, g + 2.6), [(.6, 0), (.6, .25), (.42, .4), (.36, 4.9), (.6, 5.3), (.6, 5.5)], 'dom_trim', 14); clovek(t, (x, y, g + 8.1), 1.7); t.lathe((x, y, g + 9.7), [(.05, 0), (.45, .45), (.05, .9)], 'gold', 12, sy=.2)
    for k in range(4): a = k * math.pi / 2 + math.pi / 4; q = (x + 1.75 * math.cos(a), y + 1.75 * math.sin(a)); cb(t, (*q, g + 1.1), (.75, .75, 1.3), 'dom_trim'); clovek(t, (*q, g + 1.75), 1.8, a=a)
    # Mariánsky stĺp pred jezuitským kostolom
    x, y = 616, 178; g = Z_(x, y)
    for k in range(4): cb(t, (x, y, g - .2 + k * .17), (4.4 - k * .7, 4.4 - k * .7, .4), 'dom_trim', .6)
    cb(t, (x, y, g + 1.6), (1.3, 1.3, 2.0), 'dom_trim', .6); cb(t, (x, y, g + 2.65), (1.6, 1.6, .2), 'dom_trim', .6); t.lathe((x, y, g + 2.7), [(.5, 0), (.5, .2), (.38, .3), (.31, 5.0), (.52, 5.4), (.52, 5.6)], 'dom_trim', 14); clovek(t, (x, y, g + 8.3), 1.8)
    # Hviezdoslav: sediaca postava na podstavci
    x, y = 588.7, -75.4; z = sokel(x, y, 2.6, 1.7, 'granite', .5); cb(t, (x, y, z + .5), (1.1, 1.0, 1.0), 'bronze', .5); clovek(t, (x, y, z + .55), 2.5, 'bronze', 0, .5); cb(t, (x + .55, y - .3, z + .45), (.9, .9, .9), 'bronze', .5)
    # Ganymedova fontána pred SND
    x, y = 709.5, -18.0; g = Z_(x, y); c = (x, y, g); t.lathe(c, [(4.9, -.3), (4.9, .22), (4.4, .22), (4.35, .8), (4.5, .95), (4.1, .95), (4.0, .5)], 'dom_trim', 28); t.lathe(c, [(4.1, .7), (0, .7)], 'water', 28); t.lathe(c, [(1.1, .3), (.9, 1.3), (.5, 1.7), (.45, 2.3), (1.6, 2.9), (1.7, 3.05), (.5, 3.0), (.4, 3.7), (.55, 3.9), (0, 3.95)], 'bronze', 18); clovek(t, (x, y, g + 3.9), 1.6, 'bronze', 1); t.tube([(x - 1.2, y - .5, g + 5.6), (x, y, g + 5.0), (x + 1.2, y + .5, g + 5.6)], .16, 'bronze', 6)
    for k in range(4): a = k * math.pi / 2 + .5; clovek(t, (x + 1.5 * math.cos(a), y + 1.5 * math.sin(a), g + .7), 1.15, 'bronze', 0, a)
    # Čumil v kanáli
    x, y = 649.5, 58.2; g = Z_(x, y); t.lathe((x, y, g + .005), [(.62, 0), (.62, .03), (.4, .03), (.38, 0)], 'metal_dark', 18); t.lathe((x, y, g), [(.24, 0), (.27, .18), (.1, .3)], 'bronze', 10, sy=.7); t.lathe((x, y, g + .27), [(.07, 0), (.13, .08), (.15, .16), (.17, .19), (.12, .27), (0, .3)], 'bronze', 10); t.tube([(x - .45, y - .3, g + .06), (x, y - .38, g + .1), (x + .45, y - .3, g + .06)], .07, 'bronze', 6)
    # Napoleonovský vojak opretý o lavičku, Schöne Náci, strážnik, Andersen, sv. Ján Nepomucký, sv. Michal
    x, y = 588.6, 130.1; g = Z_(x, y); clovek(t, (x, y, g), 1.55, 'bronze', 0, 2.2); t.lathe((x, y, g + 1.5), [(.28, 0), (.1, .16), (0, .2)], 'bronze', 10, sx=1.3, sy=.5); t.lathe((611.9, 93.5, Z_(611.9, 93.5)), [(0, 0)] and [(.02, 0), (.01, .1)], 'silver', 5); clovek(t, (611.9, 93.5, Z_(611.9, 93.5)), 1.85, 'silver', 1, 1.); t.lathe((612.25, 93.9, Z_(611.9, 93.5) + 1.98), [(.17, 0), (.1, .02), (.1, .2), (0, .2)], 'silver', 10)
    clovek(t, (631.4, 131.1, Z_(631.4, 131.1)), 1.9, 'x_7d8a99', 0, .6); clovek(t, (410.2, -152.2, sokel(410.2, -152.2, 1.0, .5)), 2.1, 'bronze', 0, 1.); clovek(t, (419.6, -29.1, sokel(419.6, -29.1, 1.2, 1.8)), 2.0, 'bronze')
    for x, y in ((364.9, -2.1), (719.6, 122.0), (514.6, 356.9), (510.0, 365.0), (391.4, 13.5)): clovek(t, (x, y, sokel(x, y, .95, 1.9, 'dom_trim')), 2.0, 'statue', int(y == 365.0))
    return t
def okras(b, i, W, T, X, g, e):
    k = SPEC[b['id'][:8]]['own'].get(i); f = globals().get(k or ('kostol' if 'kostol' in SPEC[b['id'][:8]] else '')); b['_c'] = (728.0, -5.6)
    if f: f(b, W, T, X, g, e)
