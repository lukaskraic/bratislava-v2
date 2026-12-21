"""Stiahne podklady obzoru: výškopis (Terrain Tiles, AWS Open Data) a Sentinel-2 cloudless 2016 (EOX, CC BY 4.0)."""
import math, os, concurrent.futures as cf, urllib.request
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/obzor/'; LA, LO = 48.142319, 17.1001165
def tile(z): n = 2 ** z; return (LO + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(LA))) / math.pi) / 2 * n
def get(u, f):
    if os.path.exists(f) and os.path.getsize(f) > 500: return 1
    try: d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'generic-client'}), timeout=20).read(); open(f, 'wb').write(d); return 1
    except Exception as e: print(u, e); return 0
J = []
for z, r, u, n in ((12, 2, 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', 'dem'), (13, 4, 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg', 's2')):
    tx, ty = [int(v) for v in tile(z)]
    J += [(u.format(z=z, x=x, y=y), f'{O}{n}_{x}_{y}.' + u[-3:]) for x in range(tx - r, tx + r + 1) for y in range(ty - r, ty + r + 1)]
with cf.ThreadPoolExecutor(6) as ex: print(sum(ex.map(lambda j: get(*j), J)), 'z', len(J))
