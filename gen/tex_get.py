"""Stiahne CC0 textúry z Poly Haven (2k jpg) do godot/tex:  tex_get.py meno [meno…]"""
import sys, json, os, urllib.request, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/godot/tex/'; G = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'generic-client'}), timeout=60).read()
def one(n):
    f = json.loads(G('https://api.polyhaven.com/files/' + n)); o = []
    for k, s in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm')):
        p = f'{R}{n}_{s}.jpg'
        if not os.path.exists(p): open(p, 'wb').write(G(f[k]['2k']['jpg']['url']))
        o.append(os.path.getsize(p) // 1000)
    return n, o
with cf.ThreadPoolExecutor(4) as ex: [print(*r) for r in ex.map(one, sys.argv[1:])]
