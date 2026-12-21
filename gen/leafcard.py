"""Namaľuje kartu s konárikom a listami (lipa / hrab) – vlastná textúra s alfou."""
import numpy as np, cv2, os, math
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/godot/tex/'; os.makedirs(OUT, exist_ok=True); N = 1536
def card(name, seed, hue, n, size, slim):
    R = np.random.default_rng(seed); rgb = np.zeros((N, N, 3), np.float32); a = np.zeros((N, N), np.float32); rgb[:] = np.array(hue) * .55
    tw = []
    for k in range(9):
        t = R.uniform(0, 2 * np.pi) if k else -np.pi / 2; r = R.uniform(.28, .44) * N; p = np.array([N / 2, N / 2]); e = p + r * np.array([math.cos(k * 2 * np.pi / 9 + R.uniform(-.2, .2)), math.sin(k * 2 * np.pi / 9)]); tw.append((p, e)); cv2.line(a, tuple(p.astype(int)), tuple(e.astype(int)), 1, 7, cv2.LINE_AA); cv2.line(rgb, tuple(p.astype(int)), tuple(e.astype(int)), (.12, .16, .2), 7, cv2.LINE_AA)
    for i in range(n):
        p, e = tw[R.integers(9)]; s = R.uniform(.12, 1.05); c = p + (e - p) * s + R.normal(0, N * .035, 2); d = math.atan2(*(e - p)[::-1]) + R.normal(0, .8); L = size * N * R.uniform(.7, 1.2)
        u = np.linspace(0, 1, 14); w = slim * L * np.sin(np.pi * u ** .72) * (1 - .25 * u); pts = np.concatenate([np.stack([u * L, w], 1), np.stack([u[::-1] * L, -w[::-1]], 1)]); M = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]]); q = c + pts @ M.T
        depth = .55 + .45 * i / n; col = np.array(hue) * depth * R.uniform(.8, 1.2) * np.array([R.uniform(.8, 1.1), 1, R.uniform(.85, 1.2)])
        cv2.fillPoly(a, [np.round(q * 16).astype(np.int32)], 1, cv2.LINE_AA, 4); cv2.fillPoly(rgb, [np.round(q * 16).astype(np.int32)], col.tolist(), cv2.LINE_AA, 4)
        half = c + np.concatenate([np.stack([u * L, w], 1), np.stack([u[::-1] * L, 0 * u], 1)]) @ M.T; cv2.fillPoly(rgb, [np.round(half * 16).astype(np.int32)], (col * 1.16).tolist(), cv2.LINE_AA, 4)
        tip = c + np.array([L * .95, 0]) @ M.T; cv2.line(rgb, tuple(c.astype(int)), tuple(tip.astype(int)), (col * 1.45).tolist(), 2, cv2.LINE_AA)
        for v in (.25, .45, .65):
            for sg in (-1, 1): b0 = c + np.array([v * L, 0]) @ M.T; b1 = c + np.array([(v + .16) * L, sg * slim * L * .7]) @ M.T; cv2.line(rgb, tuple(b0.astype(int)), tuple(b1.astype(int)), (col * 1.25).tolist(), 1, cv2.LINE_AA)
    o = np.dstack([np.clip(rgb, 0, 1), a]); cv2.imwrite(OUT + name, (cv2.resize(o, (768, 768), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8))
card('leaf_a.png', 1, (.13, .40, .27), 620, .062, .36); card('leaf_b.png', 5, (.12, .33, .19), 720, .052, .34)

def tile(name, seed, hue, n, L0):
    """dlaždica krušpánu: husté malé lístky, cez okraj sa opakuje; plus normálová mapa z hĺbky"""
    M_ = 1024; R = np.random.default_rng(seed); rgb = np.zeros((M_, M_, 3), np.float32); rgb[:] = np.array(hue) * .18; dep = np.zeros((M_, M_), np.float32)
    for i in range(n):
        c = R.uniform(0, M_, 2); d = R.uniform(0, 2 * np.pi); L = L0 * R.uniform(.7, 1.25); u = np.linspace(0, 1, 9); w = .3 * L * np.sin(np.pi * u ** .8); M = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]]); k = i / n; col = np.array(hue) * (.3 + .85 * k) * R.uniform(.8, 1.25)
        for ox in (-M_, 0, M_):
            for oy in (-M_, 0, M_):
                if not (-L < c[0] + ox < M_ + L and -L < c[1] + oy < M_ + L): continue
                f = lambda a, b: np.round((c + (ox, oy) + np.concatenate([np.stack([u * L, a], 1), np.stack([u[::-1] * L, b[::-1]], 1)]) @ M.T) * 16).astype(np.int32)
                cv2.fillPoly(rgb, [f(w, -w)], col.tolist(), cv2.LINE_AA, 4); cv2.fillPoly(rgb, [f(w, 0 * w)], (col * 1.25).tolist(), cv2.LINE_AA, 4); cv2.fillPoly(dep, [f(w, -w)], k, cv2.LINE_AA, 4); cv2.fillPoly(dep, [f(w, 0 * w)], k + .06, cv2.LINE_AA, 4)
    cv2.imwrite(OUT + name + '_diff.jpg', (np.clip(rgb, 0, 1) * 255).astype(np.uint8), [1, 93]); g = cv2.GaussianBlur(dep, (0, 0), 1.0); gx = (np.roll(g, -1, 1) - np.roll(g, 1, 1)) * 5; gy = (np.roll(g, -1, 0) - np.roll(g, 1, 0)) * 5; nn = np.dstack([np.ones_like(g), gy, -gx]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); cv2.imwrite(OUT + name + '_nor.jpg', ((nn * .5 + .5) * 255).astype(np.uint8), [1, 93])
    cv2.imwrite(OUT + name + '_arm.jpg', np.dstack([np.zeros_like(g), np.full_like(g, .6), .35 + .65 * dep]) * 255)
tile('boxwood', 3, (.16, .46, .30), 5200, 46)
