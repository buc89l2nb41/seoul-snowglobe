"""360도 장면을 웹용으로: 색(투명 = 하늘) webp + 거리(로그 8비트) 무손실 webp"""
import cv2, numpy as np, sys, os, glob, json
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); R='rain' in sys.argv; SRC,DST,SKY=('src/panor','data/rain/pano','data/rain/dusk.webp') if R else ('src/pano','data/pano','data/dusk.webp'); os.makedirs(DST, exist_ok=True); cv2.setNumThreads(2)
def one(i):
    im = cv2.imread(f'{SRC}/{i}.png', -1); a = im[..., 3]; c = im[..., :3].astype(np.float32); w = (a > 200).astype(np.float32)[..., None]; H, W = a.shape; out = c * w; ww = w[..., 0].copy(); q, m = out, ww            # 하늘 자리에는 이웃 색을 번져 넣어 가장자리 띠를 막는다
    fill = np.zeros_like(c); got = np.zeros((H, W), np.float32)
    for k in (1, 2, 3, 5, 7):
        s = 1 << k; m2 = cv2.resize(ww, (W // s, H // s), interpolation=cv2.INTER_AREA); q2 = cv2.resize(out, (W // s, H // s), interpolation=cv2.INTER_AREA) / np.maximum(m2, 1e-4)[..., None]; g = cv2.resize((m2 > .02).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST) * (got == 0); fill += cv2.resize(q2, (W, H), interpolation=cv2.INTER_NEAREST) * g[..., None]; got += g
    c = np.where(a[..., None] > 200, c, fill); im = np.dstack([np.clip(c, 0, 255).astype(np.uint8), a]); cv2.imwrite(f'{DST}/{i}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 88])
    d = np.load(f'{SRC}/{i}.npy'); v = np.where(d > 400, 255, np.clip(np.round(254 * np.log(np.maximum(d, .25) / .25) / np.log(800)), 0, 254)).astype(np.uint8); cv2.imwrite(f'{DST}/{i}_d.webp', v, [cv2.IMWRITE_WEBP_QUALITY, 101]); return i, os.path.getsize(f'{DST}/{i}.webp'), os.path.getsize(f'{DST}/{i}_d.webp')
ids = sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(SRC+'/*.npy')); ids = [i for i in ids if '-f' in sys.argv or not os.path.exists(f'{DST}/{i}_d.webp') or os.path.getmtime(f'{DST}/{i}_d.webp') < os.path.getmtime(f'{SRC}/{i}.npy')]
if os.path.exists(SRC+'/sky/0.png'): cv2.imwrite(SKY, cv2.imread(SRC+'/sky/0.png'), [cv2.IMWRITE_WEBP_QUALITY, 90])
with ThreadPoolExecutor(3) as ex: [print(*r, flush=True) for r in ex.map(one, ids)]
