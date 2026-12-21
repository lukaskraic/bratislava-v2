"""Vlastná dlaždicová textúra: rady kamenných platní ako v pešej zóne Starého Mesta (4,8 m = 1024 px)."""
import numpy as np, cv2, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/godot/tex/'; N = 2048; rg = np.random.default_rng(8); rows = 12; h = np.zeros((N, N), np.float32); col = np.zeros((N, N, 3), np.float32)
def noise(s, o=4):
    a = np.zeros((N, N), np.float32)
    for k in range(o):
        n = max(2, int(s * 2 ** k)); g = rg.random((n, n)).astype(np.float32); g = np.pad(g, ((1, 2), (1, 2)), 'wrap'); u = (np.arange(N) / N * n + 1).astype(np.float32); a += cv2.remap(g, *np.meshgrid(u, u), cv2.INTER_CUBIC) / 2 ** k
    return (a - a.mean()) / a.std()
fine, mid = noise(180, 3), noise(8, 5); PAL = np.array([[150, 143, 130], [138, 134, 126], [160, 150, 132], [126, 125, 121], [146, 142, 134]], np.float32)
for r in range(rows):
    y0, y1 = r * N // rows, (r + 1) * N // rows; w = rg.uniform(.75, 1.5, 9); x = np.concatenate([[0], np.cumsum(w / w.sum() * N)]).astype(int); s = int(rg.integers(0, N))
    for a, b in zip(x, x[1:]):
        c = PAL[rg.integers(0, 5)] * rg.uniform(.88, 1.1); yy, xx = np.mgrid[y0:y1, a:b]; d = np.minimum(np.minimum(yy - y0, y1 - 1 - yy), np.minimum(xx - a, b - 1 - xx)) + mid[y0:y1, a:b] * .5; m = np.clip((d - 2.4) / 7, 0, 1); ix = (xx + s) % N; h[yy, ix] = m * (1 + rg.uniform(-.12, .12)); col[yy, ix] = c * m[..., None] + np.array([78, 72, 62]) * (1 - m[..., None])
h += fine * .035 + mid * .03; col *= (1 + .05 * fine + .05 * mid)[..., None]; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 3.0; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 3.0
n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
P = [cv2.IMWRITE_JPEG_QUALITY, 93]; cv2.imwrite(R + 'pavers_row_diff.jpg', np.clip(col, 0, 255)[..., ::-1], P); cv2.imwrite(R + 'pavers_row_nor.jpg', ((n * .5 + .5) * 255)[..., ::-1], P); cv2.imwrite(R + 'pavers_row_arm.jpg', np.dstack([np.zeros_like(h), np.clip(.82 - .1 * h + .04 * mid, 0, 1) * 255, np.clip(.55 + .45 * h, 0, 1) * 255]), P)
