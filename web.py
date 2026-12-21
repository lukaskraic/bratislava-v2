#!/usr/bin/env python3
"""Zostaví webovú verziu: godot/ → build/webproj (menšie textúry, 7 postáv) → build/web (hra rozdelená na časti pod 45 MB)."""
import os, shutil, subprocess, json, glob, gzip, re, sys, concurrent.futures as cf
import cv2
R = os.path.dirname(os.path.abspath(__file__)); G = R + '/godot'; W = R + '/build/webproj'; O = R + '/build/web'; os.makedirs(O, exist_ok=True); os.makedirs(W, exist_ok=True)
KEEP = [0, 1, 2, 5, 6, 8, 12]
def new(a, b): return not os.path.exists(b) or os.path.getmtime(a) > os.path.getmtime(b)
def imp(dst, mode, extra='', lq=.82):
    p = dst + '.import'
    s = f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode={mode}\ncompress/lossy_quality={lq}\nmipmaps/generate=true\ncompress/rdo_quality_loss=2.0\ndetect_3d/compress_to=0\n{extra}'
    if not os.path.exists(p) or f'compress/mode={mode}\n' not in open(p).read() or f'quality={lq}\n' not in open(p).read(): open(p, 'w').write(s)
def img(a, b, mx, mode, q=90, extra='', lq=.82):
    if new(a, b):
        i = cv2.imread(a, cv2.IMREAD_UNCHANGED); h, w = i.shape[:2]; k = min(1, mx / max(h, w))
        if k < 1: i = cv2.resize(i, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
        os.makedirs(os.path.dirname(b), exist_ok=True); cv2.imwrite(b, i, [cv2.IMWRITE_JPEG_QUALITY, q] if b.endswith('.jpg') else [])
    imp(b, mode, extra, lq)
TER = ('leafy_grass', 'forest_leaves_02', 'cobblestone_square', 'stone_pavers', 'gravel_floor_02', 'asphalt_04', 'brick_gravel', 'patterned_cobblestone', 'castle_wall_slates', 'pavers_row', 'mossy_cobblestone', 'old_stone_wall')      # idú do textúrového poľa, musia mať rovnaký formát
J = []; USED = set(re.findall(r'"([a-z0-9_]+)"', open(G + '/scripts/mats.gd').read())) - {'clay_roof_tiles_03x'}
for f in glob.glob(G + '/tex/*'):
    n = os.path.basename(f); b = f'{W}/tex/{n}'
    if n.endswith('.import') or n.startswith('.'): continue
    if n.endswith('.hdr'): J.append((f, b, 2048 if 'day' in n else 1024, 0))
    elif re.match(r't?splat', n): J.append((f, b, 2400, 0))
    elif n.startswith('lm'): J.append((f, b, 4096, 1, 90, '', .97))
    elif n.startswith('leaf_'): J.append((f, b, 1024, 1))
    elif n in ('mozaika.png', 'obzor.jpg', 'ortho_far.jpg'): J.append((f, b, 4096, 1))
    elif n.rsplit('_', 1)[0] in USED: J.append((f, b, 512 if n.endswith('_arm.jpg') else 1024, 1 if n.rsplit('_', 1)[0] in TER else 4))
for f in glob.glob(G + '/models/phtex/*.*') + glob.glob(G + '/models/ph/**/*.*', recursive=True):
    if f.endswith(('.jpg', '.png')): J.append((f, f.replace(G, W), 512 if 'diff' in f else 256, 4))
for f in glob.glob(G + '/pics/*.jpg'): J.append((f, f.replace(G, W), 1024, 1))
for i in KEEP: J.append((f'{G}/people/p{i}.png', f'{W}/people/p{i}.png', 1024, 1))
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: img(*j), J))
def cp(a, b):
    if new(a, b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)
for d in ('scripts', 'shaders', 'scenes', 'snd'):
    for f in glob.glob(f'{G}/{d}/*'): cp(f, f.replace(G, W))
for f in glob.glob(G + '/*.json') + glob.glob(G + '/*.bin'): cp(f, f.replace(G, W))
for i in KEEP: cp(f'{G}/people/p{i}.bin', f'{W}/people/p{i}.bin')
json.dump([p for p in json.load(open(G + '/people/people.json')) if p['i'] in KEEP], open(W + '/people/people.json', 'w'))
for f in glob.glob(G + '/models/*.glb') + [x for x in glob.glob(G + '/models/ph/**/*', recursive=True) if x.endswith(('.gltf', '.bin'))]:
    b = f.replace(G, W); cp(f, b)
    if f.endswith('.glb'):
        s = open(f + '.import').read(); s = re.sub(r'(?m)^(uid|path|dest_files|source_file)=.*\n', '', s); s = s.replace('meshes/create_shadow_meshes=true', 'meshes/create_shadow_meshes=false')
        if os.path.basename(f) in ('terrain.glb', 'tterrain.glb'): s = s.replace('meshes/generate_lods=false', 'meshes/generate_lods=true')
        if not os.path.exists(b + '.import'): open(b + '.import', 'w').write(s)
p = open(G + '/project.godot').read().replace('"Forward Plus"', '"GL Compatibility"').replace('[rendering]\n', '[rendering]\nrenderer/rendering_method="gl_compatibility"\nrenderer/rendering_method.web="gl_compatibility"\ntextures/vram_compression/import_s3tc_bptc=true\n')
p = p.replace('use_taa=true', 'use_taa=false\nanti_aliasing/quality/msaa_3d=1').replace('directional_shadow/size=4096', 'directional_shadow/size=2048').replace('soft_shadow_filter_quality=3', 'soft_shadow_filter_quality=1').replace('threshold_pixels=1.0', 'threshold_pixels=2.0').replace('screen_space_aa=1', 'screen_space_aa=0')
p = re.sub(r'\[importer_defaults\]\n.*?\n(?=\[)', '', p, flags=re.S); open(W + '/project.godot', 'w').write(p)
shutil.copy(R + '/web/shell.html', W + '/shell.html')
open(W + '/export_presets.cfg', 'w').write(f'''[preset.0]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter="*.json,*.bin"
exclude_filter="shell.html"
export_path=""
[preset.0.options]
custom_template/release="{R}/assets/web_sablony/web_nothreads_release.zip"
variant/extensions_support=false
variant/thread_support=false
vram_texture_compression/for_desktop=true
vram_texture_compression/for_mobile=false
html/custom_html_shell="res://shell.html"
html/canvas_resize_policy=2
html/focus_canvas_on_start=true
''')
if '--len-projekt' in sys.argv: sys.exit()
def godot(*a):
    r = subprocess.run(['godot', '--headless', '--path', W, *a], capture_output=True, text=True, errors='replace'); e = [l for l in (r.stdout + r.stderr).splitlines() if re.search('error', l, re.I) and 'Condition' not in l]; print(a[0], r.returncode, *e[:12], sep='\n  ')
godot('--import'); [os.remove(f) for f in glob.glob(O + '/*')]; godot('--export-release', 'Web', O + '/index.html')
d = gzip.compress(open(O + '/index.pck', 'rb').read(), 6); n = 0; S = 45_000_000
for k in range(0, len(d), S): open(f'{O}/hra{n}.bin', 'wb').write(d[k:k + S]); n += 1
raw = os.path.getsize(O + '/index.pck'); os.remove(O + '/index.pck'); h = open(O + '/index.html').read().replace('__CASTI__', str(n)).replace('__BAJTY__', str(len(d))).replace('__SUROVE__', str(raw)); open(O + '/index.html', 'w').write(h); open(O + '/.nojekyll', 'w').close()
print('pck', raw // 10**6, 'MB, na stiahnutie', len(d) // 10**6, 'MB v', n, 'častiach; spolu', sum(os.path.getsize(f) for f in glob.glob(O + '/*')) // 10**6, 'MB')
