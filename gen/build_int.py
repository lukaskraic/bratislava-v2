"""Interiér -> godot/models/interior.glb + lightmapy. Argumenty za --: nobake | spp N | only a,b,c"""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import palace, interior as I
from lib import *
ROOT = I.ROOT; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; T0 = time.time(); log = lambda *a: print('INT', round(time.time() - T0, 1), 's', *a, flush=True)
mb, win, Ws, gates, ops, U = palace.build(); shell = mb.obj('Palace'); r = I.build([(W, o, palace.T_OUT) for W, o in zip(Ws, ops)] + [(W, o, palace.T_IN) for W, o in gates]); log('geometria', len(r))
# prototypy rekvizít
proto = {}; tex = {}; LIM = dict(Chandelier_03=9000, lantern_chandelier_01=2500, ArmChair_01=1800, WoodenChair_01=1500, gothic_statue=7000, marble_bust_01=5000, cannon_01=9000, treasure_chest=4000, wine_barrel_01=1500)
for m in sorted({p[1] for p in I.PROPS}):
    old = set(bpy.data.objects); d = f'{ROOT}/assets/models/{m}/'; bpy.ops.import_scene.gltf(filepath=d + m + '.gltf'); new = [o for o in bpy.data.objects if o not in old]; me = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in me]; bpy.context.view_layer.objects.active = me[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    if len(me) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); n = sum(len(p.vertices) - 2 for p in o.data.polygons); L = LIM.get(m, 4000)
    if n > L: k = o.modifiers.new('d', 'DECIMATE'); k.ratio = L / n; bpy.ops.object.modifier_apply(modifier='d')
    for mt in o.data.materials:
        im = {}
        for nd in mt.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image: f = os.path.basename(nd.image.filepath); im['diff' if '_diff' in f or 'color' in f else 'nor' if '_nor' in f else 'arm' if '_arm' in f else 'x_' + f] = f'{m}/textures/{f}'
        nm = 'ph_' + mt.name.split('.')[0]; tex[nm] = im; mt.name = nm
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); lo, hi = c.min(0), c.max(0); proto[m] = (o, lo, hi)
    for x in new:
        try:
            if x != o and x.type != 'MESH': bpy.data.objects.remove(x)
        except ReferenceError: pass
log('rekvizity', {k: len(v[0].data.polygons) for k, v in proto.items()})
from mathutils import Matrix
P = {k: [] for k in r}
for key, m, p, yaw, s, hang, solid in I.PROPS:
    o, lo, hi = proto[m]; c = (lo + hi) / 2; b = Matrix.Translation(p) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-c[0], -c[1], -(hi[2] if hang else lo[2]))); q = bpy.data.objects.new('p', o.data.copy()); q.matrix_world = b; bpy.context.scene.collection.objects.link(q); P[key].append(q)
    if solid: I.col(p, (hi[0] - lo[0]) * s * .9, (hi[1] - lo[1]) * s * .9, yaw, p[2], max(.7, min(2.5, (hi[2] - lo[2]) * s)))
RA, RD, RP, RG = {}, {}, {}, {}
for k, q in r.items():
    RA[k] = q.A.obj('A_' + k, weld=True); RD[k] = o = q.D.obj('D_NoCol_' + k)
    if 'nobake' not in A:       # dlhé lišty potrebujú viac bodov, inak ich svetlo určia konce schované v stene
        bm = bmesh.new(); bm.from_mesh(o.data)
        for lim in (8, 4, 2, 1): e = [e for e in bm.edges if e.calc_length() > lim * 1.1]; bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
        bm.to_mesh(o.data); bm.free()
    if q.G.f: RG[k] = q.G.obj('G_NoCol_' + k)
    if P[k]:
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P[k]]; bpy.context.view_layer.objects.active = P[k][0]; bpy.ops.object.join(); RP[k] = bpy.context.view_layer.objects.active; RP[k].name = 'P_NoCol_' + k; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o, *_ in proto.values(): bpy.data.objects.remove(o)
colo = I.COL.obj('IntCol'); log('spojené', {n: sum(len(o.data.polygons) for o in d.values()) // 1000 for n, d in (('A', RA), ('D', RD), ('P', RP))}, sum(len(o.data.polygons) for d in (RA, RD, RP) for o in d.values()))
S = {}
for k, o in RA.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active_index = 0; l = o.data.uv_layers.new(name='LM'); o.data.uv_layers.active = l; area = sum(p.area for p in o.data.polygons); S[k] = 1024
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=2.5 / S[k], margin_method='FRACTION' if False else 'ADD', area_weight=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    l = o.data.uv_layers['LM']; u = np.empty(len(o.data.loops) * 2, np.float32); l.uv.foreach_get('vector', u); u = u.reshape(-1, 2); u = (u - u.min(0)) / max(np.ptp(u, 0).max(), 1e-6) * .99 + .005; l.uv.foreach_set('vector', u.ravel())
for n, (k, o) in enumerate(RA.items()):
    l = o.data.uv_layers['LM']; u = np.empty(len(o.data.loops) * 2, np.float32); l.uv.foreach_get('vector', u); u = u.reshape(-1, 2); t = n % 16; u = (u + np.array([t % 4, t // 4])) / 4; l.uv.foreach_set('vector', u.astype(np.float32).ravel()); o.name = f'A_{n // 16}_{k}'
log('rozvinuté')
if 'nobake' not in A:
    spp = int(A[A.index('spp') + 1]) if 'spp' in A else 128; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 1; sc.cycles.sample_clamp_indirect = 4; sc.cycles.caustics_reflective = False; sc.render.use_persistent_data = True
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes.get('Background'); bg.inputs[1].default_value = 0 if bg else 0
    CLR = dict(parquet=(.42, .24, .12), parquet2=(.38, .21, .1), tiles=(.38, .31, .24), marble=(.6, .55, .47), brick=(.42, .22, .15), wood_dark=(.12, .07, .04), wood_oak=(.45, .3, .18), carpet=(.2, .14, .08), carpet_red=(.3, .03, .04), damask=(.3, .04, .05), gold=(.6, .42, .16), setts=(.33, .32, .3), ashlar=(.55, .48, .38), sandstone=(.6, .5, .35), balustrade=(.35, .34, .33), marble_pink=(.4, .27, .25), metal_dark=(.03, .03, .03), grey_panel=(.09, .09, .1), roof=(.45, .2, .1))
    for m in bpy.data.materials:
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(b.outputs[0], o_.inputs[0]); b.inputs[0].default_value = (*(CLR.get(m.name) or ((.3, .25, .2) if m.name.startswith(('ph_', 'pic_')) else (.78, .76, .71))), 1); im = nt.nodes.new('ShaderNodeTexImage'); im.name = 'BAKE'; nt.nodes.active = im
    LD, LL = [], []
    def light(kind, loc, power, col, lst, **k):
        l = bpy.data.lights.new('l', kind); l.energy = power; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new('l', l); o.location = loc; sc.collection.objects.link(o); lst.append(o); return o
    for p, n, w, h, out in I.WINL:
        o = light('AREA', p, math.pi * w * h * (8.0 if out else 5.0), (.86, .93, 1.0), LD, shape='RECTANGLE', size=w * .95, size_y=h * .95); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (n + V((0, 0, -.12))).to_track_quat('-Z', 'Y')
    az, el = math.radians(212), math.radians(42); s = light('SUN', (0, 0, 80), 15.0, (1, .93, .82), LD, angle=.01); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = V((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y')
    for k, p, pw, kind, rad in I.LAMPS:
        if kind == 's': light('SPOT', p, pw * 5.2, (1, .92, .82), LL, shadow_soft_size=rad, spot_size=2.4, spot_blend=.8)
        else: light('POINT', p, pw * (2.3 if kind == 'p' and pw > 200 else 1.25), (1, .88, .72), LL, shadow_soft_size=rad)
    for l, (k, *_ ) in zip(LL, I.LAMPS):
        if k.startswith('pivnica'): l.data.energy *= 3.2
    for o in list(RG.values()) + [colo]: o.hide_render = True
    for o in RP.values():      # svietidlá nesmú zatieniť vlastný zdroj
        o.visible_shadow = True
    ATL = {}
    for n, o in enumerate(RA.values()): q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); ATL.setdefault(n // 16, []).append(q); o.hide_render = True
    for g, L in ATL.items(): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); ATL[g] = bpy.context.view_layer.objects.active
    LMD = ROOT + '/out/lm/'; os.makedirs(LMD, exist_ok=True); log('svetlá', len(LD), len(LL)); only = A[A.index('only') + 1].split(',') if 'only' in A else list(r)
    small = [o for k in only for o in (RD.get(k), RP.get(k)) if o]
    for tag, on, off in (('d', LD, LL), ('l', LL, LD)):
        for o in on: o.hide_render = False
        for o in off: o.hide_render = True
        for g, o in ATL.items():
            N = 4096 if tag == 'd' else 2048; sc.cycles.samples = spp // 2 if tag == 'd' else spp * 3; im = bpy.data.images.new(f'lm{g}_{tag}', N, N, float_buffer=True, is_data=True)
            for m in o.data.materials: m.node_tree.nodes['BAKE'].image = im
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='IMAGE_TEXTURES', margin=5, margin_type='EXTEND'); a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{LMD}lm{g}_{tag}.npy', a.reshape(N, N, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im); log('atlas', g, tag)
        log('lightmapy', tag)
        bpy.ops.object.select_all(action='DESELECT')
        for o in small: a = o.data.color_attributes.new(name=tag, type='FLOAT_COLOR', domain='POINT'); o.data.color_attributes.active_color = a; o.select_set(True)
        bpy.context.view_layer.objects.active = small[0]; sc.cycles.samples = spp; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); sc.cycles.samples = spp; log('vrcholy', tag)
    for o in small:
        n = len(o.data.vertices); v = {}
        for t in 'dl': a = np.empty(n * 4, np.float32); o.data.color_attributes[t].data.foreach_get('color', a); v[t] = a.reshape(-1, 4)[:, :3] @ np.array([.3, .5, .2])
        z = np.ones((n, 4), np.float32); z[:, 0] = np.sqrt(np.clip(v['d'] / 4, 0, 1)); z[:, 1] = np.sqrt(np.clip(v['l'] / 4, 0, 1)); z[:, 2] = 0
        me = o.data; L_ = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L_); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', st); mi_ = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi_); own = np.repeat(np.arange(len(st)), np.diff(np.append(st, len(L_))))
        for c in (0, 1):
            for _ in range(2): fm = np.maximum.reduceat(z[L_, c], st); np.maximum.at(z[:, c], L_, fm[own] * .72)
            for i_, m_ in enumerate(me.materials):
                if m_ and m_.name.startswith('pic_'):
                    f_ = np.where(mi_ == i_)[0]; V_ = [L_[st[q_]:st[q_] + 4] for q_ in f_]
                    if len(V_):       # celý obraz má jas svojho okolia
                        cs = np.array([np.mean([me.vertices[v_].co[:] for v_ in vv], 0) for vv in V_]); val = fm[f_]
                        for q_, vv in enumerate(V_): z[vv, c] = val[np.linalg.norm(cs - cs[q_], axis=1) < 2.2].max() * .95
        for t in 'dl': o.data.color_attributes.remove(o.data.color_attributes[t])
        a = o.data.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='POINT'); a.data.foreach_set('color', z.ravel()); o.data.color_attributes.active_color = a
bpy.ops.object.select_all(action='DESELECT'); shell.hide_set(True)
for o in [*RA.values(), *RD.values(), *RP.values(), *RG.values(), colo]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=(GL := ROOT + '/out/interior.tmp.glb'), use_selection=True, export_format='GLB', export_image_format='NONE', export_yup=True, export_tangents=False, export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Col', export_active_vertex_color_when_no_material=False)
json.dump(dict(rooms=[dict(key=k, name=q.name, poly=[[round(x, 3) for x in p] for p in q.poly], z=q.zf, h=q.h) for k, q in r.items()], doors=I.DOORS, tex=tex, lamps=[(k, p, w) for k, p, w, *_ in I.LAMPS]), open(ROOT + '/godot/interior.json', 'w'), ensure_ascii=False)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/out/interior.blend'); log('hotovo', os.path.getsize(GL) // 1000000, 'MB'); os.replace(GL, ROOT + '/godot/models/interior.glb')
