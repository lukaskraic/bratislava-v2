"""Lightmapy: odšumenie a zakódovanie sqrt(v/2) do PNG."""
import numpy as np, cv2, os, glob, concurrent.futures as cf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def go(p):
    a = np.load(p).astype(np.float32); a = np.sqrt(np.clip(np.nan_to_num(a) / 4, 0, 1)); m = cv2.medianBlur(a, 3); m = cv2.bilateralFilter(m, 7, .05, 2.2); m = cv2.bilateralFilter(m, 5, .04, 1.6)
    cv2.imwrite(R + '/godot/tex/' + os.path.basename(p)[:-4] + '.png', (np.clip(m[..., ::-1] + (np.random.default_rng(1).random(m.shape[:2])[..., None] - .5) / 255, 0, 1) * 255 + .5).astype(np.uint8)); return os.path.basename(p), round(float(a.mean()), 3)
with cf.ThreadPoolExecutor(3) as ex: print(*ex.map(go, sorted(glob.glob(R + '/out/lm/lm*.npy'))))
for t in glob.glob(R + '/godot/tex/lm*.png'):
    n = os.path.basename(t); open(t + '.import', 'w').write(f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://tex/{n}"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\ndetect_3d/compress_to=0\n')
