"""Výšky z DSM v okne: ./vysky.py x0,y0,x1,y1[,podstava] …  (vypíše max, p98, medián nad podstavou a polohu maxima)"""
import numpy as np, math, sys, os
q = np.load(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/out/dsm_centre_hi.npz'); g, b = q['z'], q['b']; KY = 6378137 * math.pi / 180; KX = KY * math.cos(math.radians(48.142319)); h, w = g.shape
x_, y_ = [(b[0] - 17.1001165) * KX, (b[2] - 17.1001165) * KX], [(b[1] - 48.142319) * KY, (b[3] - 48.142319) * KY]; dx, dy = (x_[1] - x_[0]) / (w - 1), (y_[1] - y_[0]) / (h - 1)
def win(x0, y0, x1, y1): return g[int((y_[1] - y1) / dy):int((y_[1] - y0) / dy) + 1, int((x0 - x_[0]) / dx):int((x1 - x_[0]) / dx) + 1]
if __name__ == '__main__':
    print('krok', round(dx, 2), round(dy, 2))
    for a in sys.argv[1:]:
        v = [float(k) for k in a.split(',')]; z = win(*v[:4]); o = v[4] if len(v) > 4 else 0; i, j = np.unravel_index(np.nanargmax(z), z.shape); print(a, 'max', round(float(np.nanmax(z) - o), 1), 'pri', (round(v[0] + j * dx, 1), round(v[3] - i * dy, 1)), 'p98', round(float(np.nanpercentile(z, 98) - o), 1), 'med', round(float(np.nanmedian(z) - o), 1))
