"""이어 붙여도 티가 안 나는 질감과 하늘을 numpy로 만든다. python src/textures.py
*_c: 색(평균 0.5 기준 곱), *_n: R,G=노멀 B=거칠기"""
import numpy as np, cv2, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); N = 1024; rg = np.random.default_rng(4)
fx = np.fft.fftfreq(N)[:, None] * N; fy = np.fft.fftfreq(N)[None] * N
def noise(beta, lo=1, hi=512, ax=1., ay=1.):
    """주기적인 1/f^beta 잡음, 평균 0 표준편차 1. ax, ay로 한쪽으로 늘인다"""
    f = np.sqrt((fx * ay) ** 2 + (fy * ax) ** 2); a = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1) ** beta, 0)
    z = np.fft.ifft2(np.fft.fft2(rg.normal(size=(N, N))) * a).real; return (z - z.mean()) / z.std()
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def cells(n, jitter=.9):
    """주기적인 보로노이: (가장 가까운 거리, 둘째 거리, 번호)"""
    p = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + .5 + (rg.random((n, n, 2)) - .5) * jitter) / n; yy, xx = np.mgrid[0:N, 0:N] / N; d1 = np.full((N, N), 9.); d2 = d1.copy(); idx = np.zeros((N, N), int); gx, gy = (xx * n).astype(int), (yy * n).astype(int)
    for oy in range(-2, 3):
        for ox in range(-2, 3):
            q = p[(gy + oy) % n, (gx + ox) % n]; dx = np.abs(xx - q[..., 0]); dy = np.abs(yy - q[..., 1]); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)) * n; i = ((gy + oy) % n) * n + (gx + ox) % n
            c = d < d1; d2 = np.where(c, d1, np.minimum(d2, d)); idx = np.where(c, i, idx); d1 = np.where(c, d, d1)
    return d1, d2, idx
def save(name, col, h, k, rough):
    """h: 높이, k: 요철 세기"""
    gx_ = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy_ = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx_ ** 2 + gy_ ** 2 + 1)
    n = np.stack([-gx_ / l * .5 + .5, gy_ / l * .5 + .5, np.clip(rough, 0, 1)], -1); w = lambda f, im: cv2.imwrite(f'data/{f}.webp', (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    w(name + '_c', col if col.ndim == 3 else np.repeat(col[..., None], 3, 2)); w(name + '_n', n)
rgb = lambda g, t: g[..., None] * np.array(t)
# 화강암: 정으로 쪼은 면 + 검은 운모와 흰 장석 알갱이 + 물때
big, mid, fine = noise(1.7, 1, 40), noise(1.1, 6, 200), noise(.3, 60, 512); d1, d2, idx = cells(230); val = rg.random(52900)[idx]; pit = sm(.55, .1, cells(46)[0]) * (rg.random(2116)[cells(46)[2]] > .4)
c = .50 + .05 * big + .035 * mid + .03 * fine; c = np.where(val < .13, c * .66, c); c = np.where(val > .88, c * 1.20, c); c *= 1 - .22 * sm(.6, 2.2, noise(1.6, 1, 30)); save('stone', rgb(c, (1.02, 1., .965)), .55 * mid + .5 * big + .22 * fine - .55 * pit, .24, .80 + .05 * mid - .08 * (val > .88))
# 눈: 뭉친 결 + 결정 알갱이
b, m, f = noise(2., 2, 30), noise(1.2, 10, 120), noise(.2, 90, 512); save('snow', rgb(.50 + .008 * b + .008 * m, (.985, 1., 1.02)), 1.1 * b + .55 * m + .2 * f, .13, .62 + .1 * f)
# 칠한 나무: 세로결, 갈라짐, 벗겨진 칠
g1, g2 = noise(1.2, 2, 400, 1., 14.), noise(.7, 20, 512, 1., 30.); crack = sm(1.75, 2.5, noise(1., 6, 300, 1., 22.)); ch = sm(1.3, 1.9, noise(1.3, 4, 200, 1., 2.)); c = .5 + .035 * g1 + .03 * g2 + .03 * noise(1.6, 1, 20); c = c * (1 - .6 * crack) * (1 - .3 * ch); save('wood', c, .35 * g1 + .35 * g2 - 1.6 * crack - .5 * ch, .2, .55 + .06 * g1 + .15 * ch)
# 기와: 구운 흙, 이끼 얼룩
m = noise(1.3, 3, 200); s = noise(1.8, 1, 24); f = noise(.3, 60, 512); save('tile', rgb(.5 + .06 * s + .05 * m + .02 * f, (.98, 1., 1.03)), .5 * m + .3 * f, .16, .60 + .09 * m)
# 하늘(등장방형, 선형광): 해 진 뒤 눈구름 + 유리 너머 방의 불빛
H, W = 1024, 2048; el = (.5 - (np.arange(H) + .5) / H)[:, None] * np.pi; az = ((np.arange(W) + .5) / W)[None] * 2 * np.pi; e = np.clip(np.sin(el), -1, 1) * np.ones((1, W))
def ramp(x, *st): p = [s[0] for s in st]; return np.stack([np.interp(x, p, [s[1][i] for s in st]) for i in range(3)], -1)
S = ramp(e, (-1, (.03, .03, .05)), (-.05, (.10, .085, .115)), (.02, (.20, .145, .165)), (.12, (.115, .112, .185)), (.35, (.045, .068, .16)), (.7, (.028, .050, .135)), (1, (.020, .040, .115)))
cl = sum(cv2.resize(np.tile(noise(1.75, 1, 90), (1, 2)), (W, H)) * w for w in (.7, .5)); cl = sm(-.9, 1.6, cl) * sm(0, .18, e); S = S * (1 - .42 * cl[..., None]) + cl[..., None] * np.array([.050, .046, .070]) * (1.15 - np.clip(e, 0, 1))[..., None]
yy, xx = np.mgrid[0:H, 0:W]
for _ in range(150):
    ex = np.radians(abs(rg.normal(0, 4.5)) + .8); ax_ = rg.random() * W; ay_ = (.5 - ex / np.pi) * H; r = rg.uniform(2.2, 5.5); x0, x1, y0, y1 = int(ax_ - r - 2), int(ax_ + r + 3), int(ay_ - r - 2), int(ay_ + r + 3); X = np.arange(x0, x1) % W; Y = np.arange(y0, min(H, y1)); d = np.hypot((np.arange(x0, x1) - ax_)[None], (Y - ay_)[:, None]); a = sm(r + 1, r - 1.5, d) * (.75 + .25 * (d / r) ** 2)
    S[Y[:, None], X[None]] += a[..., None] * np.array([(1, .50, .20), (1, .62, .32), (1, .20, .12), (.32, .52, 1), (1, .82, .62)][rg.integers(5)]) * rg.uniform(.08, .30)
S = S.astype(np.float32); cv2.imwrite('src/sky.hdr', S[..., ::-1]); q = np.clip(S / .8, 0, 1) ** (1 / 2.2) * 255 + rg.random(S.shape) - .5; cv2.imwrite('data/sky.webp', np.clip(q[..., ::-1] + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 93])
v = lambda f: cv2.resize(cv2.imread(f'data/{f}.webp'), (400, 400)); cv2.imwrite('test/tex.jpg', np.vstack([np.hstack([v(k + '_c') for k in ('stone', 'snow', 'wood', 'tile')]), np.hstack([v(k + '_n') for k in ('stone', 'snow', 'wood', 'tile')]), cv2.resize(cv2.imread('data/sky.webp'), (1600, 800))[:440]]))
