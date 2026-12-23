"""src/panor/wet.npz → data/rain/wet.webp: R,G 노멀(동,북) B 웅덩이, wet2.webp: R 거칠기 G 비 맞음"""
import numpy as np, cv2
z = np.load('src/panor/wet.npz'); n = z['n'].astype(np.float32); w = z['w'].astype(np.float32); H, W = 4096, 1756
rs = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA); n, w = rs(n), rs(w); e = lambda v: np.clip(np.round(v * 255), 0, 255).astype(np.uint8); q = lambda v: e(np.sign(v) * np.sqrt(np.abs(np.clip(v, -1, 1))) * .5 + .5)
cv2.imwrite('data/rain/wet.webp', np.dstack([e(w[..., 0]), q(n[..., 1]), q(n[..., 0])]), [cv2.IMWRITE_WEBP_QUALITY, 93]); cv2.imwrite('data/rain/wet2.webp', cv2.resize(np.dstack([0 * e(w[..., 1]), e(w[..., 2]), e(w[..., 1])]), (878, 2048), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 90])
