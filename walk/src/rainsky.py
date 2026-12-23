"""비 오는 저녁 하늘: 낮게 깔린 비구름. src/rain.hdr"""
import numpy as np, cv2
W, H = 4096, 2048
th = (np.arange(H) + .5) / H * np.pi; el = np.pi / 2 - th; az = (np.arange(W) + .5) / W * 2 * np.pi - np.pi
A, E = np.meshgrid(az, el); d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * -np.sin(A), np.sin(E)], -1).astype(np.float32); up = np.clip(d[..., 2], 0, 1)
def lerp(t, pts): xs = [p[0] for p in pts]; return np.stack([np.interp(t, xs, [p[1][i] for p in pts]) for i in range(3)], -1)
S = lerp(up, [(0, (.215, .225, .265)), (.08, (.185, .200, .250)), (.3, (.125, .143, .195)), (1, (.080, .096, .145))]).astype(np.float32)
sun = np.array([-.86, -.5, 0.]); g = np.clip((d * sun).sum(-1), 0, 1); S += ((g ** 3) * np.exp(-up * 6))[..., None] * np.array([.10, .065, .045])
def nz(px, py, s): g = np.pad(np.random.default_rng(s).random((256, 256)).astype(np.float32), 4, mode='wrap'); return cv2.remap(g, (px % 256 + 4).astype(np.float32), (py % 256 + 4).astype(np.float32), cv2.INTER_CUBIC)
def fbm(px, py, s, o=7):
    q = w = 0; a = 1
    for k in range(o): f = 2.03 ** k; q = q + a * nz(px * f + 17 * k, py * f + 5 * k, s + k); w += a; a *= .53
    return q / w
px, py = d[..., 0] / (up + .22), d[..., 1] / (up + .22); wx, wy = fbm(px * .9 + 40, py * .9 + 9, 90, 4) * 1.5, fbm(px * .9 + 3, py * .9 + 70, 70, 4) * 1.5
q = fbm(px * .95 + wx, py * 1.25 + wy, 0); r = fbm(px * 2.6 + wx * 2, py * 3.1 + wy, 30, 6); k = np.clip((q - .36) / .30, 0, 1) * .75 + np.clip((r - .3) / .4, 0, 1) * .25
fade = np.clip(up / .10, 0, 1)[..., None]; S *= 1 + fade * ((.52 + .92 * k)[..., None] - 1)
S[E < 0] = np.array([.075, .080, .095]); cv2.imwrite('src/rain.hdr', S[..., ::-1].astype(np.float32)); cv2.imwrite('test/rainsky.jpg', np.clip((S[::4, ::4, ::-1] * 1.8) ** (1 / 2.2) * 255, 0, 255))
