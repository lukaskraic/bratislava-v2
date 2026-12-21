import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import palace, site_ as site
from lib import *
G = site.ROOT + '/godot/models/'; os.makedirs(G, exist_ok=True); c = bpy.context.scene.collection; t = time.time()
mb, win, Ws, gates, ops, U = palace.build()
P = [mb.obj('Palace'), win.obj('PalaceWin')]; export(P, G + 'palace.glb')
T, S, R = site.build(c); export(T, G + 'terrain.glb'); export(S, G + 'site.glb'); export([R], G + 'ramps.glb')
json.dump(dict(grid=[[x, y, round(site.zat(x, y), 2)] for x in range(-210, 211, 2) for y in range(-140, 236, 2)], trees=[[x, y, round(site.zat(x, y), 2), h, k] for x, y, h, k in site.D['trees']], plants=site.PLANT, points=[dict(kind=p['kind'], x=p['x'], y=p['y'], z=round(site.zat(p['x'], p['y']), 2), dir=p['tags'].get('direction')) for p in site.D['points']]), open(site.ROOT + '/godot/data.json', 'w'))
print('polys', {o.name: len(o.data.polygons) for o in P + S}, 'terén', sum(len(o.data.polygons) for o in T), round(time.time() - t, 1), 's')
bpy.ops.wm.save_as_mainfile(filepath=site.ROOT + '/out/hrad.blend')
