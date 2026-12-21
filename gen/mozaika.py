"""Mozaika v dlažbe pred historickou budovou SND: kruh, mestský erb a vlnovka. Prekreslené podľa ortofota ZBGIS -> godot/tex/mozaika.png (R = svetlý kameň, G = plocha mozaiky)."""
import os, math, cv2, numpy as np
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X0, Y0, X1, Y1, K = 638., -62., 704., -11., 32; w, h = int((X1 - X0) * K), int((Y1 - Y0) * K); SS = 2; Q = K * SS
yy, xx = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32); x = X0 + (xx + .5) / Q; y = Y1 - (yy + .5) / Q; L = np.zeros_like(x, bool); A = np.zeros_like(x, bool)
# kruh
dx, dy = x - 689.9, y + 25.1; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); c = r < 11.2; A |= c
for r0, r1 in ((10.35, 11.2), (6.7, 7.6), (3.5, 4.1), (0, .45)): L |= (r >= r0) & (r < r1)
def supiny(r0, r1, n, rows):
    """rybie šupiny: svetlé oblúčiky v prstencoch, každý ďalší posunutý o polovicu"""
    global L
    for k in range(rows):
        q0 = r0 + (r1 - r0) * k / rows; d = (r1 - r0) / rows * 1.05; u = ((a / (2 * math.pi) * n + .5 * (k % 2)) % 1 - .5) * 2 * math.pi * (q0 + d * .5) / n; v = r - q0; hw = math.pi * (q0 + d * .5) / n; e = np.hypot(u / hw, v / d); L |= (e > .74) & (e < 1.0) & (v >= 0)
supiny(7.6, 10.35, 44, 3); supiny(4.1, 6.7, 26, 3); L |= (r > .45) & (r < 3.5) & (np.abs(((a / (2 * math.pi) * 12) % 1) - .5) < .5 * (1 - r / 3.5)) & (r > .8)
# erb: štít s hradbou, bránou a troma vežami
pt = lambda px, py: (640 + px / 11.818, 40 - py / 11.818); P = [pt(*p) for p in ((225, 875), (365, 797), (412, 806), (442, 845), (450, 900), (430, 948), (385, 982), (290, 1012))]
m = np.zeros(x.shape, np.uint8); f = lambda P: np.int32([[(p[0] - X0) * Q, (Y1 - p[1]) * Q] for p in P]); cv2.fillPoly(m, [f(P)], 1); A |= m > 0; L |= m > 0
o = np.array(pt(350, 905)); up = np.array([-.95, -.31]); ri = np.array([up[1], -up[0]])
def dark(u0, u1, v0, v1, v=0): cv2.fillPoly(m, [f([o + ri * a_ + up * b_ for a_, b_ in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])], v)
m[:] = 1
for q in ((-3.4, 3.4, -3.4, -.2), (-3.2, -1.6, .5, 3.1), (-.9, .9, .5, 4.3), (1.6, 3.2, .5, 3.1)): dark(*q)
for q in ((-.75, .75, -3.4, -1.3), (-2.7, -2.1, 1.2, 2.2), (-.35, .35, 1.4, 2.8), (2.1, 2.7, 1.2, 2.2)): dark(*q, 1)
L &= m > 0
# vlnovka pozdĺž promenády
an = math.radians(27.5); u = (x - 648.5) * math.cos(an) + (y + 47.8) * math.sin(an); v = -(x - 648.5) * math.sin(an) + (y + 47.8) * math.cos(an); T = 3.3; s = u + 1.15 * np.sin(np.pi * v / T); B = (np.abs(v) < 2 * T) & (s > -12) & (s < 11); A |= B; L |= B & (((np.floor(v / T) + np.floor(s / 2.9)) % 2) == 0)
g = np.dstack([np.zeros_like(L), A, L]).astype(np.float32) * 255; cv2.imwrite(R_ + '/godot/tex/mozaika.png', cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA).astype(np.uint8)); print('mozaika', w, h)
