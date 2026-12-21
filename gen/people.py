"""Postavy: MakeHuman (CC0) -> atlas textúr + animácia zapečená do textúry vrcholov (chôdza, státie, rozhovor, sedenie).
BLENDER_USER_RESOURCES=assets/mpfb/blender blender -b -P gen/people.py -- <index postáv|all>"""
import bpy, sys, os, json, math, numpy as np
from mathutils import Matrix, Vector as V
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); AD = R + '/assets/mpfb/blender/mpfb/data/'; OUT = R + '/godot/people/'; os.makedirs(OUT, exist_ok=True)
import addon_utils
addon_utils.enable('bl_ext.user_default.mpfb'); from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
# pohlavie 1=muž, vek (.5=25 r., 1=90 r.), váha, svaly, výška, koža, odev, topánky, vlasy, obočie
WHO = [(1, .5, .5, .55, .55, 'young_caucasian_male', 'male_casualsuit04', 'shoes05', 'short02', 1), (1, .62, .62, .5, .6, 'middleage_caucasian_male', 'male_casualsuit01', 'shoes01', 'short01', 2),
       (1, .7, .6, .5, .5, 'middleage_caucasian_male', 'male_elegantsuit01', 'shoes03', 'short04', 3), (1, .5, .45, .5, .65, 'young_caucasian_male2', 'male_casualsuit06', 'shoes06', 'short04', 4),
       (1, .85, .6, .4, .42, 'old_caucasian_male', 'male_casualsuit03', 'shoes04', 'short01', 5), (1, .58, .68, .5, .5, 'middleage_caucasian_male', 'male_casualsuit05', 'shoes02', None, 6),
       (1, .5, .5, .5, .45, 'young_asian_male', 'male_casualsuit02', 'shoes05', 'short03', 7), (0, .5, .45, .5, .5, 'young_caucasian_female', 'female_casualsuit01', 'shoes05', 'ponytail01', 8),
       (0, .5, .42, .5, .55, 'young_caucasian_female2', 'female_casualsuit02', 'shoes06', 'long01', 9), (0, .62, .55, .5, .5, 'middleage_caucasian_female', 'female_elegantsuit01', 'shoes04', 'bob01', 10),
       (0, .84, .62, .4, .35, 'old_caucasian_female', 'female_elegantsuit01', 'shoes03', 'short03', 11), (0, .5, .5, .5, .45, 'young_asian_female', 'female_casualsuit01', 'shoes06', 'bob01', 12),
       (0, .6, .6, .45, .5, 'middleage_caucasian_female', 'female_casualsuit01', 'shoes02', 'bob02', 8), (0, .5, .5, .5, .5, 'young_caucasian_female', 'female_sportsuit01', 'shoes05', 'braid01', 9)]
def cyc(keys):      # periodická hladká krivka cez kľúče (fáza, stupne)
    from numpy import interp
    p = np.array([k[0] for k in keys]); v = np.array([k[1] for k in keys]); x = np.linspace(0, 1, 256, endpoint=False); y = interp(x, np.r_[p - 1, p, p + 1], np.r_[v, v, v]); F = np.fft.rfft(y); F[7:] = 0; y = np.fft.irfft(F, 256)
    return lambda t: float(np.interp(t % 1 * 256, np.arange(257), np.r_[y, y[0]]))
HIP = cyc([(0, 28), (.1, 24), (.25, 8), (.4, -6), (.52, -11), (.62, 0), (.74, 22), (.86, 31), (.95, 29)]); KNEE = cyc([(0, 5), (.14, 17), (.3, 8), (.42, 7), (.5, 14), (.6, 36), (.72, 61), (.84, 38), (.95, 6)]); ANK = cyc([(0, 0), (.07, -6), (.3, 6), (.45, 10), (.52, 4), (.62, -17), (.76, 0), (.9, 2)])
FR = dict(walk=20, stand=8, talk=12, sit=4)
def pose(act, t, sex):
    """uhly kostí v osiach postavy: [os, stupne]; x = predklon/ohyb, y = úklon, z = otočenie"""
    s = math.sin(2 * math.pi * t); c = math.cos(2 * math.pi * t); P = {}
    if act == 'walk':
        for sd, ph in (('l', 0), ('r', .5)):
            q = t + ph; P['thigh_' + sd] = [('x', HIP(q))]; P['calf_' + sd] = [('x', -KNEE(q))]; P['foot_' + sd] = [('x', ANK(q))]; sw = -math.cos(2 * math.pi * (q - .04))
            P['upperarm_' + sd] = [('x', 19 * sw + 2)]; P['lowerarm_' + sd] = [('x', 22 + 9 * sw)]
        P['pelvis'] = [('z', -5 * c), ('x', -3)]; P['spine_01'] = [('z', 4 * c)]; P['spine_02'] = [('z', 4 * c), ('x', -1)]; P['neck_01'] = [('z', -3 * c), ('x', -2)]
    elif act == 'sit':
        for sd, k in (('l', 1), ('r', -1)): P['thigh_' + sd] = [('x', 84), ('y', -5 * k)]; P['calf_' + sd] = [('x', -84)]; P['upperarm_' + sd] = [('x', 26 + 2 * s)]; P['lowerarm_' + sd] = [('x', 58), ('z', 14 * k)]
        P['spine_01'] = [('x', 3 + s)]; P['neck_01'] = [('z', 16 * s), ('x', -4)]
    else:
        for sd, k in (('l', 1), ('r', -1)): P['thigh_' + sd] = [('x', 2), ('y', -3 * k - 1.2 * s)]; P['calf_' + sd] = [('x', -4)]; P['foot_' + sd] = [('x', 2), ('y', 1.2 * s)]; P['upperarm_' + sd] = [('x', 3 + s)]; P['lowerarm_' + sd] = [('x', 14)]
        P['spine_01'] = [('y', 1.5 * s)]; P['neck_01'] = [('z', 14 * math.sin(2 * math.pi * t + 1)), ('x', -3)]
        if act == 'talk': P['upperarm_r'] = [('x', 28 + 8 * s), ('y', 6)]; P['lowerarm_r'] = [('x', 82 + 14 * math.sin(4 * math.pi * t)), ('z', -20)]; P['upperarm_l'] = [('x', 12)]; P['lowerarm_l'] = [('x', 42 + 6 * c), ('z', 16)]; P['neck_01'] = [('z', 5 * s), ('x', -3 + 3 * math.sin(4 * math.pi * t))]
    return P
def make(i):
    sex, age, wt, mu, ht, skin, cl, sh, hair, br = WHO[i]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    b = HS.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict=dict(gender=float(sex), age=age, muscle=mu, weight=wt, height=ht, proportions=.6, cupsize=.5, firmness=.5, race=dict(asian=float('asian' in skin), caucasian=float('asian' not in skin), african=0.)))
    rig = HS.add_builtin_rig(b, 'game_engine')
    A = [(AD + f'clothes/{cl}/{cl}.mhclo', 'Clothes', 'cloth'), (AD + f'clothes/{sh}/{sh}.mhclo', 'Clothes', 'shoes'), (AD + f'eyebrows/eyebrow{br:03d}/eyebrow{br:03d}.mhclo', 'Eyebrows', 'brow'), (AD + 'eyes/low-poly/low-poly.mhclo', 'Eyes', 'eye')]
    if hair: A.append((AD + f'hair/{hair}/{hair}.mhclo', 'Hair', 'hair'))
    parts = [(b, 'skin')]
    for f, ty, k in A: parts.append((HS.add_mhclo_asset(f, b, asset_type=ty, subdiv_levels=0, material_type='MAKESKIN'), k))
    dg = bpy.context.evaluated_depsgraph_get; B = rig.data.bones; print('kosti', [x.name for x in B][:60]) if i == 0 else None
    # zvislé ruky: uhol od pokojovej pózy po cieľový smer
    def down(sd):
        a, e = B['upperarm_' + sd].head_local, B['lowerarm_' + sd].head_local; h = B['hand_' + sd].head_local; k = 1 if a.x > 0 else -1; tgt = V((.07 * k, 0, -1)).normalized(); q = (e - a).normalized().rotation_difference(tgt); d2 = q @ (h - e).normalized(); q2 = d2.rotation_difference(V((.0 * k, -.05, -1)).normalized()); return q.to_matrix(), q2.to_matrix()
    DN = {s: down(s) for s in 'lr'}; AX = dict(x=V((-1, 0, 0)), y=V((0, 1, 0)), z=V((0, 0, 1)))      # postava hľadí do -y
    def setpose(P):
        for pb in rig.pose.bones:
            Q = Matrix.Identity(3); n = pb.name
            for ax, an in P.get(n, []): Q = Matrix.Rotation(math.radians(an), 3, AX[ax]) @ Q
            if n.startswith('upperarm_') and n[-1] in 'lr' and n.count('_') == 1: Q = Q @ DN[n[-1]][0]
            if n.startswith('lowerarm_') and n.count('_') == 1: D0, D1 = DN[n[-1]]; Q = D0.transposed() @ Q @ D1 @ D0
            if n.split('_')[0] in ('index', 'middle', 'ring', 'pinky') and n[-1] in 'lr': k = 1 if pb.bone.head_local.x > 0 else -1; d = (pb.bone.tail_local - pb.bone.head_local).normalized(); ax = d.cross(V((0, -1, 0))); Q = Matrix.Rotation(math.radians(-16 * k), 3, V((0, 1, 0)))
            if Q == Matrix.Identity(3): pb.matrix_basis = Matrix.Identity(4); continue
            M = pb.bone.matrix_local.to_3x3(); pb.matrix_basis = (M.inverted() @ Q @ M).to_4x4()
        bpy.context.view_layer.update()
    # zlúčená sieť z vyhodnotených dielov; vrchol = (diel, pôvodný vrchol, uv)
    CELL = dict(cloth=(0, 0, .5), skin=(.5, 0, .5), shoes=(0, .5, .25), hair=(.25, .5, .25), eye=(.5, .5, .125), brow=(.625, .5, .125)); key = {}; vid = []; uvs = []; tris = []; part = []
    setpose({}); d = dg(); base = []
    for pi, (o, k) in enumerate(parts):
        e = o.evaluated_get(d); m = e.to_mesh(); m.calc_loop_triangles(); uv = m.uv_layers.active.data if k != 'skin' else (m.uv_layers.get('UVMap') or m.uv_layers[0]).data; cx, cy, cs = CELL[k]; base.append(len(m.vertices))
        used = set()
        for T in m.loop_triangles:
            tr = []
            for l, vi in zip(T.loops, T.vertices):
                u, w = uv[l].uv; kk = (pi, vi, round(u, 4), round(w, 4))
                if kk not in key: key[kk] = len(vid); vid.append((pi, vi)); uvs.append((cx + (u % 1.0001) * cs, cy + (1 - w % 1.0001) * cs)); part.append(k)
                tr.append(key[kk])
            tris.append(tr)
        e.to_mesh_clear()
    # skryté časti tela (pod odevom) MakeHuman maskuje sám; zuby a helpery tu nie sú
    off = np.cumsum([0] + base[:-1]); idx = np.array([off[a] + v for a, v in vid]); n = len(vid); P_ = []; N_ = []; meta = {}
    T_ = np.array(tris); foot = [B['ball_l'].name if 'ball_l' in B else 'foot_l']; fy = []
    for act, nf in FR.items():
        meta[act] = [len(P_), nf]
        for f in range(nf):
            setpose(pose(act, f / nf, sex)); d = dg(); co = []; no = []
            for o, _ in parts:
                e = o.evaluated_get(d); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); w = np.array(e.matrix_world); a = a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; co.append(a); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('normal', a); no.append(a.reshape(-1, 3)); e.to_mesh_clear()
            co = np.concatenate(co)[idx]; no = np.concatenate(no)[idx]; co[:, 2] -= co[:, 2].min(); 
            if act == 'walk': fy.append((rig.matrix_world @ rig.pose.bones['foot_l'].head).y)
            P_.append(np.c_[co[:, 0], co[:, 2], co[:, 1]]); N_.append(np.c_[no[:, 0], no[:, 2], no[:, 1]])      # Godot: y hore, chôdza do -z
    P_ = np.array(P_, np.float32); N_ = np.array(N_, np.float32); fy = np.array(fy); a_, b_ = 2, 9; stride = float(abs(fy[b_] - fy[a_]) / (b_ - a_) * 20)
    # LOD: zjednodušená sieť, vrcholy pripojené na najbližší vrchol plnej siete
    lods = [T_]; me = bpy.data.meshes.new('l'); r0 = P_[meta['stand'][0]]; me.from_pydata(r0.tolist(), [], T_.tolist()); ul = me.uv_layers.new(); ul.data.foreach_set('uv', np.array(uvs)[np.array([l.vertex_index for l in me.loops])].ravel()); ob = bpy.data.objects.new('l', me); bpy.context.scene.collection.objects.link(ob)
    from mathutils.kdtree import KDTree
    pt = np.array(part); kd = {}
    for k in set(part):
        ii = np.where(pt == k)[0]; t = KDTree(len(ii)); [t.insert(r0[j], int(j)) for j in ii]; t.balance(); kd[k] = t
    import bmesh
    for tgt in (2600, 520):
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); m2 = bpy.data.meshes.new('d'); bm.to_mesh(m2); bm.free(); o2 = bpy.data.objects.new('d', m2); bpy.context.scene.collection.objects.link(o2); md = o2.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tgt / len(m2.polygons)); bpy.context.view_layer.update(); e = o2.evaluated_get(dg()); m3 = e.to_mesh(); m3.calc_loop_triangles(); uv = m3.uv_layers.active.data; tt = []
        for T in m3.loop_triangles:
            tr = []
            for l, vi in zip(T.loops, T.vertices):
                u, w = uv[l].uv; k = next((k for k, (cx, cy, cs) in CELL.items() if cx <= u <= cx + cs and cy <= w <= cy + cs), 'cloth'); k = k if k in kd else 'cloth'; c = kd[k].find_n(m3.vertices[vi].co, 6); j = min(c, key=lambda q: q[2] + .35 * math.dist(uvs[q[1]], (u, w)))[1]; tr.append(j)
            if len(set(tr)) == 3: tt.append(tr)
        lods.append(np.array(tt)); e.to_mesh_clear()
    np.savez(R + f'/out/person{i}.npz', P=P_, N=N_, uv=np.array(uvs, np.float32), l0=lods[0], l1=lods[1], l2=lods[2])
    tx = {}
    for (o, k) in parts:
        if k == 'skin': f = [x for x in os.listdir(AD + 'skins/' + skin) if x.endswith('.png')]; tx[k] = AD + f'skins/{skin}/{f[0]}'; continue
        nm = dict(cloth=f'clothes/{cl}', shoes=f'clothes/{sh}', brow=f'eyebrows/eyebrow{br:03d}', hair=f'hair/{hair}', eye='eyes/materials')[k]; f = [x for x in os.listdir(AD + nm) if x.endswith('.png') and not any(q in x for q in ('normal', '_ao', 'spec', 'bump'))]; f = ([x for x in f if 'brown_eye' in x or 'brown.' in x] or f) if k == 'eye' else f; tx[k] = AD + nm + '/' + f[0]
    json.dump(dict(anim=meta, stride=stride, h=float(r0[:, 1].max()), n=n, cell=CELL, tex=tx, sex=sex, cl=cl), open(R + f'/out/person{i}.json', 'w')); print('postava', i, 'vrcholy', n, 'trojuholníky', [len(l) for l in lods], 'krok %.2f' % stride, 'výška %.2f' % r0[:, 1].max(), {k: os.path.basename(v) for k, v in tx.items()})
a = sys.argv[sys.argv.index('--') + 1:]
for i in (range(len(WHO)) if a[0] == 'all' else [int(q) for q in a]): make(i)
