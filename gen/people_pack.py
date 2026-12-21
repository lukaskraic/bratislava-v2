"""out/person*.npz -> godot/people/p*.bin (animácia vrcholov, LOD siete) + atlas p*.webp. Zo šiat sa odstráni logo a farba látky sa oddelí, aby sa dala meniť."""
import numpy as np, json, os, cv2, glob, struct
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = R + '/godot/people/'; os.makedirs(OUT, exist_ok=True); S = 2048; M = []
def one(i):
    d = np.load(f'{R}/out/person{i}.npz'); m = json.load(open(f'{R}/out/person{i}.json')); P, N = d['P'], d['N']; f, n = P.shape[:2]; W = 2048; rows = -(-n // W); H = rows * f
    pos = np.zeros((H * W, 4), np.float16); nor = np.zeros((H * W, 4), np.uint8)
    for k in range(f): a = k * rows * W; pos[a:a + n, :3] = P[k]; nor[a:a + n, :3] = np.clip(N[k] * 127.5 + 127.5, 0, 255).astype(np.uint8)
    at = np.zeros((S, S, 4), np.uint8); at[..., 3] = 255
    for k, f_ in m['tex'].items():
        cx, cy, cs = m['cell'][k]; im = cv2.imread(f_, cv2.IMREAD_UNCHANGED); im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGRA) if im.ndim == 2 else cv2.cvtColor(im, cv2.COLOR_BGR2BGRA) if im.shape[2] == 3 else im; q = int(cs * S)
        if k not in ('hair', 'brow'): im[..., 3] = 255
        ao = f_.replace('_diffuse', '_ao')
        if ao != f_ and os.path.exists(ao): im[..., :3] = (im[..., :3] * (cv2.resize(cv2.imread(ao, 0), im.shape[1::-1])[..., None] / 255.)).astype(np.uint8)
        im = cv2.resize(im, (q, q), interpolation=cv2.INTER_AREA)
        if k == 'cloth' and m['cl'] in ('male_casualsuit02', 'male_casualsuit04', 'female_casualsuit01', 'female_casualsuit02', 'female_sportsuit01'):
            h = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(int); sh = (h[..., 0] > 100) & (h[..., 0] < 116) & (h[..., 1] > 140); org = ((h[..., 0] < 22) & (h[..., 1] > 90) & (h[..., 2] > 70))
            yy, xx = np.mgrid[0:q, 0:q] / q; reg = (yy < .4) | (xx > .7) & (yy > .5); sh &= reg
            near = cv2.dilate(cv2.morphologyEx(sh.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((61, 61))), np.ones((9, 9))) > 0; logo = near & ~sh & (org | (h[..., 1] < 120)) ; logo = cv2.dilate((logo & (cv2.blur(sh.astype(np.float32), (91, 91)) > .45)).astype(np.uint8), np.ones((7, 7))); im[..., :3] = cv2.inpaint(im[..., :3].copy(), logo, 5, cv2.INPAINT_TELEA)
            h = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(int); sh = cv2.morphologyEx(((h[..., 0] > 98) & (h[..., 0] < 118) & (h[..., 1] > 130)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))); sh = cv2.dilate(cv2.morphologyEx(sh, cv2.MORPH_CLOSE, np.ones((9, 9))), np.ones((3, 3))) > 0
            sh &= reg
            g = im[..., :3].max(2).astype(float); g = np.clip(g / max(1, np.percentile(g[sh], 60)) * 200, 0, 255)      # farebná maska: alfa 128 = prefarbiteľná látka
            for c in range(3): im[..., c] = np.where(sh, g, im[..., c])
            im[..., 3] = np.where(sh, 160, 255)
        if k == 'cloth' and m['cl'] == 'male_casualsuit06':
            h = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(int); yy = np.mgrid[0:q, 0:q][0] / q; md = cv2.medianBlur(im[..., :3].copy(), 91); far = (np.abs(im[..., :3].astype(int) - md).max(2) > 9) & (yy < .4) & (md.min(2) > 120); far = cv2.dilate(far.astype(np.uint8), np.ones((5, 5))) > 0; im[..., :3] = np.where(far[..., None], md, im[..., :3])
        y, x = int(cy * S), int(cx * S); at[y:y + q, x:x + q] = im
    cv2.imwrite(OUT + f'p{i}.png', at[:S * 3 // 4]); b = [d['l0'], d['l1'], d['l2']]
    with open(OUT + f'p{i}.bin', 'wb') as F:
        F.write(struct.pack('<7i', n, W, H, rows, *[len(q) * 3 for q in b])); F.write(pos.tobytes()); F.write(nor.tobytes()); F.write(d['uv'].astype(np.float32).tobytes()); [F.write(q[:, ::1].astype(np.int32).tobytes()) for q in b]
    return dict(i=i, anim=m['anim'], stride=round(m['stride'], 3), h=round(m['h'], 3), sex=m['sex'], tint=m['cl'] in ('male_casualsuit02', 'male_casualsuit04', 'female_casualsuit01', 'female_casualsuit02', 'female_sportsuit01'))
if __name__ == '__main__':
    import multiprocessing as mp
    I = sorted(int(os.path.basename(f)[6:-4]) for f in glob.glob(R + '/out/person*.npz'))
    with mp.Pool(5) as p: M = p.map(one, I)
    json.dump(M, open(OUT + 'people.json', 'w')); print(M)
