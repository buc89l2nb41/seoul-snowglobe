"""성문 앞 광장(실제 크기, 1 = 1m)을 만들고 빛을 구워 웹용으로 내보낸다.
blender -b -P src/plaza.py -- [bake=표본수] [shot=이름:x,y,z,tx,ty,tz,렌즈] [spp=] [light=1]   x 동쪽, y 북쪽, z 위. 성문은 남쪽(-y)을 본다"""
import bpy, sys, os, json, math, random, gzip, time
import numpy as np
from mathutils import Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
OPT = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}
random.seed(7); rg = np.random.default_rng(7); R = random.uniform; pi = math.pi; TAU = 2 * pi; sin, cos = math.sin, math.cos
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
A = lambda *a: np.array(a, float)
def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def vn(x, y, s=0):
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    h = lambda a, b: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453))[0]
    return ((h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v) * 2 - 1
def fbm(x, y, s=0, o=4): return sum(vn(np.asarray(x) * 2 ** k, np.asarray(y) * 2 ** k, s + k) * .5 ** k for k in range(o)) / 1.6

# ---------------------------------------------------------------- 모으기
G = {}
def put(k, P, F, tint=(1, 1, 1), smooth=True, hint=None):
    """P: n×3, F: 삼각형/사각형 목록. hint: 바깥 방향(벡터) 또는 'c'(중심에서 바깥)"""
    P = np.asarray(P, float).reshape(-1, 3); T = []
    if isinstance(F, np.ndarray) and F.shape[1] == 4: T = np.concatenate([F[:, (0, 1, 2)], F[:, (0, 2, 3)]])
    else:
        I = []
        for f in F:
            o = len(I); f = f if smooth else (I.extend(f), range(o, o + len(f)))[1]
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1]))
        T = np.array(T, int).reshape(-1, 3)
    t = np.broadcast_to(np.asarray(tint, float), P.shape)
    if not smooth and isinstance(F, np.ndarray): I = F.reshape(-1); n4 = np.arange(len(F))[:, None] * 4; T = np.concatenate([n4 + A(0, 1, 2).astype(int), n4 + A(0, 2, 3).astype(int)])
    if not smooth: P, t = P[I], t[I]
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ok = np.linalg.norm(c, axis=1) > 1e-10; T, c = T[ok], c[ok]
    if hint is not None:
        h = P[T].mean(1) - P.mean(0) if isinstance(hint, str) else np.broadcast_to(np.asarray(hint, float), c.shape)
        if smooth and not isinstance(hint, str): bad = np.full(len(T), (c * h).sum() < 0)
        else: bad = (c * h).sum(1) < 0 if not smooth else np.full(len(T), (c * h).sum() < 0)
        T[bad] = T[bad][:, ::-1]; c[bad] *= -1
    N = np.zeros_like(P); [np.add.at(N, T[:, i], c) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    G.setdefault(k, []).append((P, N, t.copy(), T))
def quads(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu if wrap else nu - 1), np.arange(nv - 1)); a, b = j * nu + i, j * nu + (i + 1) % nu; return np.stack([a, b, b + nu, a + nu], -1).reshape(-1, 4)
def grid(k, P, tint=(1, 1, 1), hint=(0, 0, 1), keep=None, wrap=False):
    nv, nu = P.shape[:2]; F = quads(nu, nv, wrap)
    if keep is not None: F = F[keep.reshape(-1)[F].all(1)]
    if len(F): put(k, P, F, np.asarray(tint).reshape(-1, 3) if np.ndim(tint) == 3 else tint, True, hint)
CUBE = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(k, x, y, z, w, d, h, tint=(1, 1, 1), rz=0., bev=0.):
    c, s = cos(rz), sin(rz)
    if max(w, d, h) > 1.:                                 # 큰 판은 빛이 고르게 담기게 잘게 나눈다
        q = lambda l: np.linspace(-l / 2, l / 2, max(2, int(l / .45) + 2)); T_ = lambda a, b, e: np.stack([x + a * c - b * s, y + a * s + b * c, z + h / 2 + e], -1)
        for i in (-1, 1):
            a, b = np.meshgrid(q(w), q(d)); grid(k, T_(a, b, i * h / 2 + 0 * a), tint, (0, 0, i)); a, b = np.meshgrid(q(w), q(h)); grid(k, T_(a, i * d / 2 + 0 * a, b), tint, (-s * i, c * i, 0)); a, b = np.meshgrid(q(d), q(h)); grid(k, T_(i * w / 2 + 0 * a, a, b), tint, (c * i, s * i, 0))
        return
    V = lambda e, zz: [(x + (a * (w / 2 - e)) * c - (b * (d / 2 - e)) * s, y + (a * (w / 2 - e)) * s + (b * (d / 2 - e)) * c, zz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if bev:
        P = V(bev, z) + V(0, z + bev) + V(0, z + h - bev) + V(bev, z + h); F = [(3, 2, 1, 0), (12, 13, 14, 15)] + [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(3) for i in range(4)]
    else: P, F = V(0, z) + V(0, z + h), CUBE
    put(k, P, F, tint, False)
def rod(k, a, b, r, n=10, r2=None, tint=(1, 1, 1), cap=None):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2
    L_ = (b - a).length; m = max(2, int(L_ / .30) + 1) if L_ > .7 else 2          # 긴 막대는 빛이 중간중간 담기게 나눈다
    P = [a.lerp(b, j / (m - 1)) + (u * cos(i / n * TAU) + w * sin(i / n * TAU)) * (r + (r2 - r) * j / (m - 1)) for j in range(m) for i in range(n)]; put(k, P, quads(n, m, True), tint, True, 'c')
    put(k, P[-n:], [tuple(range(n))], cap or tint, False, tuple(d)); put(k, P[:n], [tuple(range(n))], cap or tint, False, tuple(-d))
def lathe(k, prof, x=0, y=0, z=0, n=24, tint=(1, 1, 1), smooth=True, sy=1., rz=0., wob=None):
    a = np.arange(n) / n * TAU + rz; r = np.array([p[0] for p in prof])[:, None]; h = np.array([p[1] for p in prof])[:, None] * np.ones((1, n)); q = r * (1 if wob is None else wob(a[None], h)); X, Y = np.cos(a) * q, np.sin(a) * q * sy
    put(k, np.stack([x + X, y + Y, z + h], -1), quads(n, len(prof), True), tint, smooth, 'c')
def ball(k, x, y, z, rx, ry=None, rz=None, n=16, tint=(1, 1, 1), bump=0., s=3.):
    ry, rz = ry or rx, rz or rx; t = np.linspace(0, pi, n // 2 + 1)[:, None]; a = np.arange(n)[None] / n * TAU; X, Y, Z = np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t) * np.ones_like(a); q = 1 + bump * vn(X * s + x * 9 + Z * 2, Y * s + y * 9 - Z)
    put(k, np.stack([x + X * rx * q, y + Y * ry * q, z + Z * rz * q], -1), quads(n, n // 2 + 1, True), tint, True, 'c')
SK = 0
def cushion(k, fn, u0, u1, v0, v1, lu, lv, hint, tint, step=.2, dep=.05, rough=.012, keep=None):
    """돌 하나: fn(u,v)->(P)에서 가장자리가 둥글게 들어간 면. lu, lv는 실제 길이(m)"""
    global SK; SK += 1
    def ax(l): e = [0, min(.010, l * .06), min(.024, l * .12), min(.055, l * .24)]; m = np.linspace(e[3], l - e[3], max(2, int(l / step) + 1)); return np.concatenate([e[:3], m, [l - e[2], l - e[1], l]])
    U, V = np.meshgrid(ax(lu), ax(lv)); d = np.minimum(np.minimum(U, lu - U), np.minimum(V, lv - V)); fu, fv = u0 + (u1 - u0) * U / lu, v0 + (v1 - v0) * V / lv; e = 1e-3
    P = fn(fu, fv); N = np.cross(fn(fu + e * (u1 - u0), fv) - P, fn(fu, fv + e * (v1 - v0)) - P); N /= np.linalg.norm(N, axis=-1, keepdims=True); H = hint(P) if callable(hint) else np.asarray(hint, float); N *= np.sign((N * H).sum(-1, keepdims=True))
    off = -dep * .62 * (1 - np.clip(d / .024, 0, 1)) ** 2 + (rough * vn(U * 2.3 + SK * 7.3, V * 2.3 + SK * 3.7) + rough * .8 * vn(U * 6 + SK, V * 6)) * np.clip(d / .05, 0, 1) + R(-.010, .010)
    P2 = P + N * off[..., None]; grid(k, P2, tint, N.mean((0, 1)), keep(P) if keep else None)
def stint(a=.14): g = 1 + R(-a, a); w = R(-.035, .035); return (g * (1 + w), g, g * (1 - w))

# ---------------------------------------------------------------- 땅과 눈
BW, BD, BH = 26., 10., 6.2; FY = -BD / 2; DOORS = [(-7.4, 1.6, 3.9), (0, 2.1, 4.8), (7.4, 1.6, 3.9)]
def hill(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return 17 * np.exp(-((x - 26) ** 2 / 700 + (y - 78) ** 2 / 520)) + 8 * np.exp(-((x + 45) ** 2 / 500 + (y - 60) ** 2 / 400)) + 3.2 * sm(27, 44, np.abs(x)) + 2.4 * sm(-34, -46, y) + 1.5 * sm(24, 40, y)
def snow(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); wob = .55 * fbm(y * .35, x * .2, 3) + .22 * vn(x * 1.7, y * 1.7, 5)
    pth = sm(3.3, 2.3, np.abs(x) + wob) * sm(24, 20, y); side = sm(2.1, 1.3, np.abs(np.abs(x) - 7.4) + wob) * sm(-12, -7.5, y) * sm(12, 7.5, y); arc = sm(1.5, .7, np.abs(np.abs(y) - 9.2 + wob * .8)) * sm(8.4, 7, np.abs(x)); pth = np.maximum(pth, np.maximum(side, arc))
    h = .15 + .10 * fbm(x * .22, y * .22, 1) + .035 * fbm(x * .9, y * .9, 2) + .016 * vn(x * 3.3, y * 3.3, 8)
    for wx in (23.2,): h += .55 * np.exp(-np.maximum(0, wx - np.abs(x)) / .9) * (y < 0)
    h += .45 * np.exp(-np.abs(np.abs(y) - BD / 2) / .7) * sm(9.4, 11.5, np.abs(x)) + .10 * np.exp(-np.abs(np.abs(np.abs(x) - 3.1)) / .45) * (np.abs(y) > 6)
    low = -.035 + .062 * fbm(x * .8, y * .8, 4, 3) + .022 * vn(x * 5, y * 5, 6); inside = sm(5.0, 3.4, np.abs(y)) * (np.abs(x) < 13)
    return hill(x, y) + (h * (1 - pth) + low * pth) * (1 - inside) - .12 * inside
def axis(*seg): return np.unique(np.round(np.concatenate([np.arange(a, b, s) for a, b, s in seg]), 3))
gx = axis((-75, -26, 2.2), (-26, -9, .34), (-9, -4, .24), (-4, 4, .13), (4, 9, .24), (9, 26, .34), (26, 96, 2.2)); gy = axis((-60, -36, 1.8), (-36, -26, .4), (-26, 12, .2), (12, 26, .34), (26, 125, 2.4)); X, Y = np.meshgrid(gx, gy)
Z = snow(X, Y); hole = (np.abs(X) < 12.6) & (np.abs(Y) < 4.6); hole &= ~np.any([np.abs(X - c) < r + .5 for c, r, h in DOORS], 0); grid('snow', np.stack([X, Y, Z], -1), keep=~hole)
def slabs(x0, x1, y0, y1):
    y = y0
    while y < y1 - .2:
        d = R(.55, .95); x = x0 + R(-.25, .25)
        while x < x1:
            w = R(.55, 1.25); t = stint(.22); h = R(-.012, .012); tx, ty = R(-.008, .008), R(-.008, .008)
            cushion('stone', lambda u, v, tx=tx, ty=ty, h=h: np.stack([u, v, h + (u - x) * tx + (v - y) * ty], -1), x + .012, x + w - .012, y + .012, y + d - .012, w - .024, d - .024, (0, 0, 1), [t[0] * .72, t[1] * .76, t[2] * .84], .3, .05, .008); x += w
        y += d
slabs(-2.9, 2.9, -33, 21)
for s in (-1, 1): slabs(s * 7.4 - 1.65, s * 7.4 + 1.65, -9.5, 9.5)
for s in (-1, 1): [slabs(min(s * 2.9, s * 5.8), max(s * 2.9, s * 5.8), q - .9, q + .9) for q in (-9.2, 9.2)]
grid('stone', np.stack([*np.meshgrid(np.linspace(-13, 13, 27), np.linspace(-36, 24, 61)), np.full((61, 27), -.075)], -1), (.35, .34, .33))

# ---------------------------------------------------------------- 성문 돌벽
def inarch(P, pad):
    x, z = P[..., 0], P[..., 2]; o = np.zeros(x.shape, bool)
    for c, r, h in DOORS: o |= (np.abs(x - c) < r + pad) & ((z < h - r) | (np.hypot(x - c, z - (h - r)) < r + pad))
    return o
def wall(o, u, n, L, H, rows, arch=False, wmin=.9, wmax=1.8, tint=1.):
    o, u, n = A(*o), A(*u), A(*n); rh = H / rows; f = lambda a, b: o + a[..., None] * u + b[..., None] * A(0, 0, 1); keep = (lambda P: ~inarch(P, .26)) if arch else None
    for j in range(rows):
        x = 0.
        while x < L - .05:
            w = R(wmin, wmax); w = L - x if L - x - w < .5 else w; cushion('stone', f, x, x + w, j * rh, (j + 1) * rh, w, rh, n, [q * tint for q in stint()], keep=keep); x += w
    U, V = np.meshgrid(np.linspace(0, L, int(L / .25) + 1), np.linspace(0, H, int(H / .25) + 1)); P = f(U, V) - n * .045; grid('stone', P, (.3, .29, .28), n, ~inarch(P, .07) if arch else None)
wall((-BW / 2, FY, 0), (1, 0, 0), (0, -1, 0), BW, BH, 9, True); wall((-BW / 2, -FY, 0), (1, 0, 0), (0, 1, 0), BW, BH, 9, True)
for s in (-1, 1): wall((s * BW / 2, FY, 0), (0, 1, 0), (s, 0, 0), BD, BH, 9)
grid('snow', (lambda U, V: np.stack([U, V, BH + .05 + .05 * fbm(U, V, 9)], -1))(*np.meshgrid(np.linspace(-BW / 2 + .1, BW / 2 - .1, 80), np.linspace(FY + .1, -FY - .1, 32))))
for c, r, h in DOORS:                                     # 홍예: 왼쪽 아래에서 둥글게 돌아 오른쪽 아래로 가는 선
    hs = h - r; Lp = 2 * hs + pi * r
    def prof(s, t, c=c, r=r, hs=hs, Lp=Lp):
        s = np.asarray(s, float); a = np.clip((s - hs) / r, 0, pi); x = np.where(s < hs, -(r + t), np.where(s > hs + pi * r, r + t, -np.cos(a) * (r + t))); z = np.where(s < hs, s, np.where(s > hs + pi * r, Lp - s, hs + np.sin(a) * (r + t))); return c + x, z
    nb = max(3, round(hs / .62)); na = int(round(pi * r / .62)) | 1; cuts = list(np.linspace(0, hs, nb + 1)) + list(np.linspace(hs, hs + pi * r, na + 1))[1:] + list(np.linspace(hs + pi * r, Lp, nb + 1))[1:]
    for sd in (-1, 1):
        for a, b in zip(cuts, cuts[1:]):
            q = stint(.10); f = lambda u, v, sd=sd: np.stack([prof(u, v)[0], np.full_like(u, sd * (BD / 2 + .09)), prof(u, v)[1]], -1); cushion('stone', f, a, b, 0, .62, (b - a) * 1.12, .62, (0, sd, 0), [w * 1.10 for w in q], .16, .045)
        S_, Y_ = np.meshgrid(np.linspace(0, Lp, 60), [BD / 2 - .06, BD / 2 + .085]); x, z = prof(S_, .62); o = np.stack([x, sd * Y_, z], -1); d = o - A(c, 0, hs); grid('stone', o, (.8, .78, .75), d[:, :, :], None) if False else put('stone', o, quads(60, 2), (.8, .78, .75), True, (0, 0, 1))
    y = -BD / 2 - .09; j = 0
    while y < BD / 2 + .08:
        d = min(1.13, BD / 2 + .09 - y)
        for a, b in zip(cuts, cuts[1:]): cushion('stone', lambda u, v: np.stack([prof(u, 0)[0], v, prof(u, 0)[1]], -1), a, b, y, y + d, b - a, d, lambda P: np.stack([c - P[..., 0], 0 * P[..., 0], np.minimum(0, hs - P[..., 2])], -1), [w * .92 for w in stint()], .22, .045, .01)
        y += d
    S_, Y_ = np.meshgrid(np.linspace(0, Lp, 70), np.linspace(-BD / 2 - .05, BD / 2 + .05, 30)); x, z = prof(S_, .05); P = np.stack([x, Y_, z], -1); m = P[15, 35]; F = quads(70, 30); q = P.reshape(-1, 3)[F]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); s_ = np.sign((nn * (A(c, 0, hs) - q.mean(1)) * A(1, 0, 1)).sum()); put('stone', P, F if s_ > 0 else F[:, ::-1], (.3, .29, .28))
    for s in (-1, 1):                                     # 활짝 열린 문짝
        x = c + s * (r - .11); L_ = r * .96; y0 = .4; hh = hs - .08; ink = (.42, .055, .035)
        for i in range(5): box('wood', x, y0 + (i + .5) * L_ / 5, .05, .09, L_ / 5 - .008, hh, [q * R(.85, 1.1) for q in ink], 0, .008)
        for zz in (.35, hh * .5, hh - .3):
            box('metal', x - s * .05, y0 + L_ / 2, zz - .06, .02, L_, .12, (.05, .05, .055))
            for i in range(9): ball('metal', x - s * .065, y0 + (i + .5) * L_ / 9, zz, .034, n=10, tint=(.62, .40, .13))
# 여장(난간)
for sd in (-1, 1):
    for i in range(21):
        x = -BW / 2 + .62 + i * (BW - 1.24) / 20; y = sd * (BD / 2 - .3); f = lambda u, v, y=y, sd=sd: np.stack([u, np.full_like(u, y + sd * .25), v], -1); cushion('stone', f, x - .55, x + .55, BH, BH + .8, 1.1, .8, (0, sd, 0), stint(), .3); box('stone', x, y, BH, 1.08, .44, .79, (.8, .78, .75)); box('tile', x, y, BH + .8, 1.16, .66, .09, (.09, .095, .11), 0, .02)
        U, V = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 7)); grid('snow', np.stack([x + U * .57, y + V * .32, BH + .87 + .13 * (1 - np.abs(U) ** 4) * (1 - np.abs(V) ** 4) * (1 + .3 * vn(U * 2 + i, V * 2))], -1))

# ---------------------------------------------------------------- 지붕
RED, GRN, BLU, CRM = (.36, .045, .030), (.030, .19, .145), (.035, .11, .33), (.70, .60, .42); DK = (.085, .09, .105)
def roof(x0, y0, z0, w, d, h, lift, snow_, pitch=.34, rafter=True):
    K = 1.12; hw, hd = w / 2, d / 2; rw = hw - hd / K
    def S(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); e = np.clip(np.minimum((hw - np.abs(x)) * K, hd - np.abs(y)) / hd, 0, 1); ax, ay = np.clip(np.abs(x) / hw, 0, 1), np.clip(np.abs(y) / hd, 0, 1); return z0 + h * e ** 1.35 + lift * ax ** 5 * ay ** 3 + lift * .28 * ax ** 4 * (1 - e)
    U, V = np.meshgrid(np.linspace(-hw, hw, int(w / .3)), np.linspace(-hd, hd, int(d / .3))); grid('tile', np.stack([x0 + U, y0 + V, S(U, V)], -1), DK)
    grid('wood', np.stack([x0 + U * .985, y0 + V * .985, S(U * .985, V * .985) - .17], -1), (.30, .24, .15), (0, 0, -1))
    Q = np.array([(cos(q / 6 * pi), sin(q / 6 * pi)) for q in range(7)])
    def run(fixed, sgn, alongY):                          # 수키와 한 줄: 겹치는 턱까지
        end = min(hd, (hw - abs(fixed)) * K) if alongY else (hd - abs(fixed)) / K
        if end < .35: return
        n = max(1, int(end / .36)); t = np.concatenate([[i, i + .93] for i in range(n)]) / n * end; big = np.tile([1., .84], n); lim = hd if alongY else hw; c = -sgn * (lim - t + .05 * (t == 0)); f = np.full_like(c, fixed); x, y = (f, c) if alongY else (c, f); z = S(x, y) - .01; r = pitch * .30
        P = np.zeros((len(t), 7, 3)); P[..., 0] = (x0 + x)[:, None] + (Q[None, :, 0] * r * big[:, None] if alongY else 0); P[..., 1] = (y0 + y)[:, None] + (0 if alongY else Q[None, :, 0] * r * big[:, None]); P[..., 2] = z[:, None] + Q[None, :, 1] * r * big[:, None]; g_ = R(.75, 1.3)
        grid('tile', P, [q * g_ for q in DK]); o = (0, -sgn, 0) if alongY else (-sgn, 0, 0); a = np.arange(14) / 14 * TAU; cc = P[0].mean(0) * A(1, 1, 0) + A(0, 0, z[0] + .02); e1 = A(1, 0, 0) if alongY else A(0, 1, 0); rr = r * 1.08; D = [cc + A(*o) * .02 + e1 * cos(q) * rr + A(0, 0, sin(q) * rr) for q in a]; put('tile', D, [tuple(range(14))], [q * 1.5 for q in DK], False, o)
        put('tile', [p + A(*o) * .025 for p in [cc + (q - cc) * .55 for q in D]], [tuple(range(14))], [q * 2.2 for q in DK], False, o)
    for i in range(int(w / pitch)): x = -hw + (i + .5) * w / int(w / pitch); run(x, 1, True); run(x, -1, True)
    for i in range(int(d / pitch)): y = -hd + (i + .5) * d / int(d / pitch); run(y, 1, False); run(y, -1, False)
    if rafter:                                            # 서까래와 부연
        for ax in (0, 1):
            L_, M_ = (w, hd) if ax == 0 else (d, hw)
            for i in range(int(L_ / .38)):
                q = -L_ / 2 * .965 + i * .38
                for s in (-1, 1):
                    T_ = lambda a, b: (x0 + a, y0 + b) if ax == 0 else (x0 + b, y0 + a); H_ = lambda a, b: float(S(a, b) if ax == 0 else S(b, a)); qi = q * (1 - .10 * abs(q) / (L_ / 2))
                    rod('wood', (*T_(qi, s * (M_ - 3.0)), max(z0 - .05, H_(q, s * (M_ - 1.4)) - .62)), (*T_(q, s * (M_ - .85)), H_(q, s * (M_ - .85)) - .37), .085, 10, tint=[c * R(.85, 1.1) for c in GRN], cap=(.55, .42, .22)); a_, b_ = Vector((*T_(q, s * (M_ - 1.5)), H_(q, s * (M_ - 1.5)) - .30)), Vector((*T_(q, s * (M_ - .10)), H_(q, s * (M_ - .10)) - .235)); rod('wood', a_, b_, .068, 4, tint=GRN, cap=(.62, .16, .08))
    for j in range(5): box('tile' if j % 2 else 'stone', x0, y0, z0 + h - .12 + j * .13, 2 * rw + .5 - j * .06, .46 - j * .03, .125, DK if j % 2 else (1.05, 1.0, .93), 0, .02)
    for s in (-1, 1):
        box('stone', x0 + s * (rw + .1), y0, z0 + h - .1, .42, .5, 1.25, (.95, .92, .86), 0, .06); box('stone', x0 + s * (rw + .28), y0, z0 + h + .85, .5, .4, .42, (.95, .92, .86), 0, .08)
        for t in (-1, 1):
            u = np.linspace(0, 1, 26); x, y = s * (rw + (hw * .985 - rw) * u), t * hd * .985 * u; z = S(x, y); p = [(x0 + a, y0 + b, c + .10) for a, b, c in zip(x, y, z)]
            for a, b in zip(p, p[1:]): rod('tile', a, b, .22, 8, tint=[q * 1.2 for q in DK]); rod('stone', A(*a) + A(0, 0, .2), A(*b) + A(0, 0, .2), .13, 8, tint=(.95, .92, .86))
            for i in range(5): u = .66 + i * .07; x, y = s * (rw + (hw - rw) * u), t * hd * u; ball('stone', x0 + x, y0 + y, S(x, y) + .56, .11, .11, .22, 10, (.9, .87, .8), .3)
    U, V = np.meshgrid(np.linspace(-hw, hw, int(w / .13)), np.linspace(-hd, hd, int(d / .13))); ex, ey = (hw - np.abs(U)) * K, hd - np.abs(V); e = np.clip(np.minimum(ex, ey) / hd, 0, 1); c = sm(-.10, .22, fbm(U * .33 + x0 + 5, V * .33 + z0, 11) * .8 + .5 * snow_ - .42 + .30 * sm(0, .5, e)) * sm(0, .22, np.minimum(ex, ey))
    t = (.34 + .06 * vn(U * 1.1, V * 1.1, 12) + .05 * np.cos((U if True else V) / (w / int(w / pitch)) * TAU) * (ey < ex) * (1 - sm(.3, .9, e))) * c; grid('snow', np.stack([x0 + U, y0 + V, S(U, V) - .06 + t], -1), keep=c > .012)
def dancheong(x, y, z, w, d, h, s, ax=0):
    """보 끝의 단청 띠"""
    seq = tuple((l, tuple(v * .62 for v in c)) for l, c in ((.10, (.62, .55, .42)), (.12, RED), (.05, (.62, .55, .42)), (.14, BLU), (.05, (.75, .60, .22)), (.18, (.05, .30, .22)), (.05, (.62, .55, .42)), (.10, (.62, .20, .10))))
    for e in (-1, 1):
        q = w / 2
        for l, c in seq: (box('wood', x + e * (q - l / 2), y + s * (d / 2 + .004), z + .02, l - .006, .016, h - .04, c) if ax == 0 else box('wood', y + s * (d / 2 + .004), x + e * (q - l / 2), z + .02, .016, l - .006, h - .04, c)); q -= l
def hall(z, w, d, h, bays, dbays):
    box('wood', 0, 0, z - .1, w + 1.2, d + 1.2, .12, (.16, .09, .05)); box('wood', 0, 0, z, w - .7, d - .7, h, (.10, .045, .03))
    for ax, L_, D_, nb in ((0, w, d, bays), (1, d, w, dbays)):
        bw = L_ / nb; B = (lambda k, a, b, zz, l, t, hh, c, bev=0: box(k, a, b, zz, l, t, hh, c, 0, bev)) if ax == 0 else (lambda k, a, b, zz, l, t, hh, c, bev=0: box(k, b, a, zz, t, l, hh, c, 0, bev))
        for s in (-1, 1):
            for i in range(nb + 1):
                a, b = -L_ / 2 + i * bw, s * D_ / 2; p = (a, b) if ax == 0 else (b, a)
                if ax == 0 or 0 < i < nb: rod('wood', (*p, z), (*p, z + h), .21, 20, .19, RED); rod('stone', (*p, z - .02), (*p, z + .10), .33, 16, .28, (.9, .88, .84))
            for i in range(nb):
                a = -L_ / 2 + (i + .5) * bw; b = s * (D_ / 2 - .05); ww = bw - .42; h0, h1 = h * .20, h * .74; B('win', a, b - s * .07, z + h0, ww, .02, h1 - h0, (1, 1, 1)); B('wood', a, b, z, ww, .10, h0, RED, .01); B('wood', a, b, z + h1, ww, .14, .14, GRN, .01); nl = 4; lw = ww / nl
                for q in range(nl):
                    c = a - ww / 2 + (q + .5) * lw
                    for e in (-1, 1): B('wood', c + e * (lw / 2 - .035), b, z + h0, .065, .08, h1 - h0, [v * R(.85, 1.1) for v in GRN])
                    for zz in (h0, h1 - .07): B('wood', c, b, z + zz, lw, .08, .07, GRN)
                    for m in range(1, 5): B('wood', c - lw / 2 + m * lw / 5, b, z + h0, .022, .045, h1 - h0, GRN)
                    for m in range(1, 9): B('wood', c, b, z + h0 + m * (h1 - h0) / 9, lw - .08, .04, .022, GRN)
                B('wood', a, s * D_ / 2, z + h - .62, bw, .24, .30, (.045, .24, .18), .015); B('wood', a, s * D_ / 2, z + h - .30, bw + .3 * (i in (0, nb - 1)), .30, .30, (.05, .20, .24), .015)
                dancheong(a, 0, z + h - .62, bw - .42, D_ + .24, .30, s, ax); dancheong(a, 0, z + h - .30, bw - .05, D_ + .30, .30, s, ax)
            n = int(L_ / .82)
            for i in range(n + 1):                        # 공포
                a = -L_ / 2 + i * L_ / n; b = s * D_ / 2
                for q in range(4): c = ((.05, .27, .21), (.06, .16, .40), (.42, .09, .05))[(q + i) % 3]; B('wood', a, b + s * (.05 + q * .17), z + h + .03 + q * .19, .13, .62, .13, c, .012); B('wood', a, b + s * (.05 + q * .17), z + h + .03 + q * .19 + .06, .46 - q * .03, .13, .10, [v * .9 for v in c], .012); B('wood', a, b + s * (.375 + q * .17), z + h + .055 + q * .19, .09, .02, .08, (.72, .62, .45))
            for q in range(3): B('wood', 0, s * (D_ / 2 + .10 + q * .22), z + h + .16 + q * .19, L_ + .4 + q * .4, .09, .09, (.045, .24, .18))
z1 = BH + .22; hall(z1, 17.4, 6., 3.1, 5, 2); rz1 = z1 + 3.1 + .62; roof(0, 0, rz1, 23.6, 12.2, 3.0, 1.15, .95)
z2 = rz1 + 2.45; hall(z2, 14.2, 4.2, 1.95, 5, 1); rz2 = z2 + 1.95 + .62; roof(0, 0, rz2, 20.6, 10.2, 3.9, 1.1, 1.05)
# 현판: 雪花門 (옛 현판처럼 오른쪽부터 읽는다)
py = -4.2 / 2 - 1.05; pz = z2 + .55; tilt = .16
box('wood', 0, py, pz, 3.5, .12, 1.45, (.30, .05, .035), 0, .03); box('wood', 0, py - .055, pz + .14, 3.2, .05, 1.17, (.012, .012, .014))
c = bpy.data.curves.new('t', 'FONT'); c.body = '門花雪'; c.size = 1.0; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .02; c.resolution_u = 5; c.font = bpy.data.fonts.load(next(p for p in ('C:/Windows/Fonts/batang.ttc', 'C:/Windows/Fonts/malgunbd.ttf') if os.path.exists(p))); o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
put('metal', [(v.co.x, py - .09 - v.co.z, pz + .72 + v.co.y) for v in m.vertices], [tuple(p.vertices) for p in m.polygons], (.80, .55, .20), False); bpy.data.objects.remove(o)

# ---------------------------------------------------------------- 담장
def fence(ax, fixed, a0, a1, h=2.7, t=.9):
    L_ = a1 - a0; T_ = lambda a, b: (a, fixed + b, 0) if ax == 0 else (fixed + b, a, 0); u = (1, 0, 0) if ax == 0 else (0, 1, 0)
    for s in (-1, 1): wall(T_(a0, s * t / 2), u, (0, s, 0) if ax == 0 else (s, 0, 0), L_, h, 6, False, .5, 1.1, .92)
    n = int(L_ / .34); H_ = lambda b: h + .12 + .52 * (1 - abs(b) / .85) ** 1.15; bs = np.linspace(-.85, .85, 9)
    for sgn in (-1, 1): q = np.array([[(*T_(a, b)[:2], H_(b)) for a in np.linspace(a0, a1, int(L_ / .5))] for b in bs]); grid('tile', q, DK)
    q = np.array([[(*T_(a, b)[:2], h + .06) for a in np.linspace(a0, a1, int(L_ / .5))] for b in (-.82, .82)]); grid('wood', q, (.2, .16, .1), (0, 0, -1))
    for i in range(n):
        a = a0 + (i + .5) * L_ / n
        for s in (-1, 1): rod('tile', (*T_(a, s * .88)[:2], H_(.85) + .02), (*T_(a, s * .08)[:2], H_(.08) + .02), .095, 8, tint=[v * R(.8, 1.3) for v in DK], cap=[v * 1.8 for v in DK])
    rod('tile', (*T_(a0, 0)[:2], h + .68), (*T_(a1, 0)[:2], h + .68), .17, 10, tint=DK)
    U, V = np.meshgrid(np.linspace(a0, a1, int(L_ / .2)), np.linspace(-.86, .86, 13)); th = .24 * sm(-.35, .25, fbm(U * .5, V * .7 + fixed, 21) + .15) * (1 - np.abs(V / .86) ** 5) + .02; zz = h + .12 + .52 * (1 - np.abs(V) / .861) ** 1.15 + th * 1.25 - .02; P = np.stack([U, fixed + V, zz] if ax == 0 else [fixed + V, U, zz], -1); grid('snow', P, keep=th > .03)
for s in (-1, 1): fence(0, 0, *sorted((s * 13, s * 24.4))); fence(1, s * 24, -34, -.45); fence(1, s * 24, .45, 24)
fence(0, 24, -24.4, 24.4)

# ---------------------------------------------------------------- 메타볼로 빚는 것: 해태
def meta(k, els, tint, res=.045, M=None, rough=0.):
    mb = bpy.data.metaballs.new('m'); mb.resolution = res; mb.threshold = .35
    for x, y, z, rx, ry, rz in els: e = mb.elements.new(type='ELLIPSOID'); e.co = (x, y, z); e.radius = 1.; e.size_x, e.size_y, e.size_z = rx * 1.12, ry * 1.12, rz * 1.12; e.stiffness = 3.
    o = bpy.data.objects.new('m', mb); sc.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = np.array([v.co[:] for v in m.vertices]); F = [tuple(p.vertices) for p in m.polygons]; bpy.data.objects.remove(o)
    if rough: P += rough * np.stack([vn(P[:, 1] * 9, P[:, 2] * 9, 1), vn(P[:, 0] * 9, P[:, 2] * 9, 2), vn(P[:, 0] * 9, P[:, 1] * 9, 3)], -1)
    put(k, M(P) if M else P, F, tint, True, 'c')
def place(x, y, z, rz=0., s=1.): c, q = cos(rz) * s, sin(rz) * s; return lambda P: np.asarray(P) @ np.array([[c, q, 0], [-q, c, 0], [0, 0, s]]) + A(x, y, z)
def haetae(x, y, rz):
    for a, z, h in ((2.0, 0, .42), (1.75, .42, .75), (1.95, 1.17, .22)):
        for i in range(4): t = i * pi / 2; n = A(cos(t), sin(t), 0); u = A(-sin(t), cos(t), 0); cushion('stone', lambda p, q: A(x, y, z) + n * a / 2 + p[..., None] * u + q[..., None] * A(0, 0, 1), -a / 2, a / 2, 0, h, a, h, n, stint(.06), .2, .03)
        U, V = np.meshgrid(np.linspace(-a / 2 + .02, a / 2 - .02, 6), np.linspace(-a / 2 + .02, a / 2 - .02, 6)); grid('stone', np.stack([x + U, y + V, np.full_like(U, z + h - .005)], -1))
    M = place(x, y, 1.39, rz, 1.18); E = [(0, .28, .42, .44, .52, .44), (0, -.02, .72, .37, .36, .50), (0, -.16, .55, .34, .30, .42), (0, -.12, 1.16, .30, .30, .28)]
    for s in (-1, 1): E += [(s * .34, .34, .28, .20, .36, .30), (s * .34, -.02, .10, .14, .30, .12), (s * .21, -.36, .42, .125, .14, .44), (s * .22, -.46, .09, .15, .20, .11)]
    E += [(0, -.16, 1.42, .37, .36, .33), (0, -.46, 1.30, .25, .20, .17), (0, -.42, 1.13, .21, .17, .10), (0, -.58, 1.40, .10, .09, .075)] + [(s * .17, -.42, 1.56, .13, .11, .075) for s in (-1, 1)] + [(s * .32, -.05, 1.62, .09, .07, .14) for s in (-1, 1)] + [(0, .74, .50, .13, .14, .34), (0, .80, .86, .17, .15, .20)]
    meta('stone', E, (.96, .94, .90), .04, M, .012)
    for s in (-1, 1):
        for (q, w, e), r in (((.165, -.545, 1.475), .062),): p = M([[s * q, w, e]])[0]; ball('stone', *p, r * 1.18, n=18, tint=(1.05, 1.02, .98))
        for i in range(4): p = M([[s * (.05 + i * .055), -.60 + i * .035, 1.205]])[0]; ball('stone', *p, .035, .03, .045, 8, (1.05, 1.02, .98))
    for i in range(150): a = R(-2.5, 2.5) + pi / 2; z = R(.80, 1.60); r = .345 + .03 * sin(z * 9); p = M([[cos(a) * r, sin(a) * r * .95 - .08, z]])[0]; ball('stone', *p, .062, .062, .056, 12, (.93, .91, .87))
    p = M([[0, -.14, 1.76]])[0]; ball('snow', *p, .27, .27, .085, 26, bump=.10); p = M([[0, .34, .90]])[0]; ball('snow', *p, .28, .34, .085, 26, bump=.10)
    for i in range(10): a = R(0, TAU); ball('snow', x + cos(a) * .85, y + sin(a) * .85, 1.38, R(.12, .24), R(.12, .24), .055, 24, bump=.15)
for s in (-1, 1): haetae(s * 8.6, -14.2, -s * .18)

# ---------------------------------------------------------------- 청사초롱과 석등
LAMP = []
def lamp(x, y, z, p, c=(1., .42, .13), r=.14): LAMP.append(dict(p=(x, y, z), w=p, c=c, r=r))
def silk(x, y, z, s=1.):
    """청사초롱: z는 매단 고리 높이"""
    n = 28; w = lambda a, h: 1 + .018 * np.cos(a * 8); L_ = [(.20, 0), (.235, .03), (.245, .10), (.245, .34), (.235, .41), (.20, .44)]; zz = z - .72 * s
    lathe('lan', [(r * s, h * s) for r, h in L_], x, y, zz + .20 * s, n, (1., .16, .07), wob=w); lathe('lan', [(r * s, h * s) for r, h in ((.20, 0), (.24, .02), (.245, .06), (.245, .19), (.20, .20))], x, y, zz, n, (.10, .22, 1.), wob=w)
    for h in (-.01, .195, .635): lathe('metal', [(.19 * s, 0), (.252 * s, .005), (.252 * s, .025), (.19 * s, .03)], x, y, zz + h * s, n, (.62, .42, .15))
    rod('metal', (x, y, zz + .66 * s), (x, y, z), .008, 6, tint=(.5, .35, .13)); rod('cloth', (x, y, zz - .32 * s), (x, y, zz), .030, 8, .014, (.5, .05, .04)); lamp(x, y, zz + .28 * s, 120 * s)
def post(x, y, s):
    z = float(snow(x, y)) - .05; tn = (.20, .085, .045); lathe('stone', [(.26, 0), (.26, .22), (.20, .30), (0.05, .31)], x, y, z, 8, smooth=False); rod('wood', (x, y, z + .2), (x, y, z + 3.05), .058, 12, .045, tn); P = [Vector((x + s * .95 * t, y, z + 2.95 + .28 * sin(t * pi * .75))) for t in np.linspace(0, 1, 9)]
    for a, b in zip(P, P[1:]): rod('wood', a, b, .036, 10, tint=tn)
    rod('wood', (x, y, z + 2.45), (x + s * .5, y, z + 3.17), .024, 8, tint=tn); ball('snow', x, y, z + 3.10, .085, .085, .075, 12); [ball('snow', *(p + Vector((0, 0, .045))), .07, .045, .03, 8, bump=.4) for p in P[2:8]]; silk(P[-1].x, y, P[-1].z - .03)
for y in (-9.4, -16.6, -23.8): [post(s * 3.9, y, -s) for s in (-1, 1)]
for s in (-1, 1): post(s * 3.9, 11.5, -s)
for c, r, h in DOORS: silk(c, -1.6, h - .1, .95); silk(c, 3.2, h - .1, .95)
def seokdeung(x, y):
    q = dict(n=8, smooth=False, rz=pi / 8); z = float(snow(x, y)) - .1; lathe('stone', [(.62, 0), (.62, .28), (.50, .42), (.30, .50)], x, y, z, **q); lathe('stone', [(.17, .48), (.19, .9), (.17, 1.35)], x, y, z, **q); lathe('stone', [(.22, 1.33), (.44, 1.50), (.44, 1.58), (.30, 1.62)], x, y, z, **q); lathe('win', [(.235, 1.63), (.235, 2.12)], x, y, z, **q)
    for i in range(8): a = pi / 8 + i * pi / 4; box('stone', x + cos(a) * .27, y + sin(a) * .27, z + 1.6, .10, .10, .54, rz=a)
    for h in (1.6, 2.08): lathe('stone', [(.24, 0), (.31, 0), (.31, .07), (.24, .07)], x, y, z + h, **q)
    lathe('stone', [(.30, 2.13), (.60, 2.18), (.56, 2.27), (.20, 2.50), (.12, 2.54), (.14, 2.66), (.05, 2.80)], x, y, z, **q); lathe('snow', [(.555, 2.26), (.50, 2.36), (.22, 2.58), (.13, 2.60)], x, y, z, 24); lamp(x, y, z + 1.86, 80, r=.1)
for s in (-1, 1): seokdeung(s * 6.2, 15.5)

# ---------------------------------------------------------------- 사람과 비둘기
def person(x, y, rz, H, coat, hood=True, scarf=(.6, .55, .45), hat=(.1, .1, .12), child=False):
    M = place(x, y, max(float(snow(x, y)), .0) + .01, rz, H / 1.75); n0 = {k: len(v) for k, v in G.items()}
    z = np.linspace(.40, 1.46, 64); w = np.interp(z, (.40, .7, 1.0, 1.25, 1.38, 1.46), (.265, .27, .262, .255, .215, .11)); q = np.abs(np.sin((z - .40) / 1.06 * pi * 11)) ** .45; lathe('cloth', [(a * (.93 + .07 * b), c) for a, b, c in zip(w, q, z)] , n=44, tint=coat, sy=.74, wob=lambda a, h: 1 + .02 * np.cos(a * 5 + h * 7) + .015 * vn(a * 4, h * 14)); lathe('cloth', [(.02, .43), (.262, .40)], n=44, tint=[c * .3 for c in coat], sy=.74)
    for s in (-1, 1):
        a, b, c = A(s * .150, .01, 1.375), A(s * .335, .03, 1.24), A(s * .262, -.10, .90); t = np.linspace(0, 1, 44); C = np.array([(1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c for u in t]); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); rr = (.098 - .024 * t) * (.95 + .05 * np.abs(np.sin(ln / .0964 * pi)) ** .5); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; e1 = np.cross(D, A(0, 1, 0)); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(D, e1); an = np.arange(18) / 18 * TAU
        put('cloth', C[:, None] + (e1[:, None] * np.cos(an)[None, :, None] + e2[:, None] * np.sin(an)[None, :, None]) * rr[:, None, None], quads(18, 44, True), coat, True, 'c'); ball('cloth', *(C[-1] + A(0, -.012, -.02)), .050, .055, .06, 14, (.04, .035, .035))
        rod('cloth', (s * .10, 0, .05), (s * .105, 0, .46), .072, 14, .092, (.035, .04, .055)); meta('cloth', [(s * .105, -.05, .055, .062, .15, .065), (s * .105, .02, .10, .062, .08, .08)], (.05, .035, .03), .025)
    lathe('cloth', [(.10, 1.40), (.145, 1.42), (.155, 1.47), (.146, 1.53), (.130, 1.58), (.122, 1.603), (.106, 1.606), (.09, 1.56)], n=36, tint=scarf, sy=1.0, wob=lambda a, h: 1 + .05 * np.cos(a * 9 + h * 40)); box('cloth', .07, -.198, 1.10, .11, .03, .36, scarf, .05, .01)
    meta('skin', [(0, -.02, 1.62, .078, .088, .108), (0, -.055, 1.575, .055, .055, .055), (0, -.108, 1.612, .014, .02, .022)], (.62, .40, .29), .022)
    for s in (-1, 1): ball('cloth', s * .030, -.1035, 1.632, .010, .006, .0055, 8, (.02, .015, .012))
    ball('cloth', 0, .028, 1.625, .094, .092, .115, 20, (.022, .015, .012))      # 머리카락
    if hood:
        meta('cloth', [(0, .035, 1.655, .150, .150, .165), (0, .055, 1.52, .150, .130, .11)], coat, .028)
        for i in range(34): a = i / 34 * TAU; [ball('fur', cos(a) * .118 + R(-.008, .008), -.092 + .028 * cos(a) ** 2 + R(-.01, .01), 1.632 + sin(a) * .142 + R(-.008, .008), R(.022, .034), n=8, tint=[q * R(.8, 1.2) for q in [1]][0] * A(.34, .27, .20), bump=.5, s=7) for _ in range(2)]
        ball('cloth', 0, -.045, 1.690, .088, .070, .066, 20, (.022, .015, .012))
    else: ball('cloth', 0, .008, 1.695, .102, .112, .092, 24, hat, .02, 6); lathe('cloth', [(.098, 1.655), (.112, 1.660), (.113, 1.706), (.10, 1.712)], n=28, tint=[c * 1.15 for c in hat], sy=1.08); ball('fur', 0, .02, 1.795, .038, n=12, tint=[min(1, c * 1.6) for c in hat], bump=.35, s=6)
    for k, v in G.items():
        for i in range(n0.get(k, 0), len(v)): P, N, t, T = v[i]; c, s = cos(rz), sin(rz); v[i] = (M(P), N @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]), t, T)
person(-1.25, -10.6, pi + .12, 1.66, (.60, .57, .52), True); person(-.45, -10.45, pi - .25, 1.78, (.030, .034, .045), False, (.42, .06, .05), (.20, .20, .22)); person(1.75, -13.2, pi + .7, 1.20, (.55, .07, .06), False, (.75, .72, .62), (.70, .62, .45)); person(5.4, -18.2, .9, 1.72, (.10, .14, .10), True, (.25, .2, .15))
def pigeon(x, y, rz):
    M = place(x, y, max(float(snow(x, y)), .005), rz, 1.); g_ = (.19, .21, .25); meta('feather', [(0, .01, .135, .062, .105, .062), (0, -.07, .165, .046, .05, .052), (0, -.095, .225, .030, .032, .05), (0, .13, .125, .035, .09, .022)], g_, .012, M); meta('feather', [(0, -.105, .268, .029, .034, .029)], (.12, .14, .19), .009, M)
    P = lambda *p: tuple(M([p])[0]); rod('metal', P(0, -.132, .268), P(0, -.162, .260), .0075, 8, .002, (.10, .09, .09)); [ball('metal', *P(s * .025, -.115, .275), .0055, n=8, tint=(.7, .22, .03)) for s in (-1, 1)]; rod('skin', P(-.022, 0, .0), P(-.022, .005, .09), .005, 6, tint=(.6, .16, .12)); rod('cloth', P(.022, -.004, .005), P(.022, .004, .085), .011, 10, tint=(.80, .78, .72))
    for s in (-1, 1): [rod('skin', P(s * .022, -.0, .004), P(s * .022 + e * .018, -.04, .002), .004, 5, tint=(.6, .16, .12)) for e in (-1, 0, 1)]
    lathe('cloth', [(.036, 0), (.047, .008), (.047, .026), (.034, .034)], *P(0, -.088, .195), 18, (.55, .05, .04))
pigeon(1.1, -17.4, 2.4)
# ---------------------------------------------------------------- 남산타워
tx, ty = 26., 78.; tz = float(hill(tx, ty)) - .5
lathe('plaster', [(5, 0), (3.2, 3), (1.9, 6), (1.55, 24), (2.2, 25.2), (4.8, 26.2), (5.1, 27)], tx, ty, tz, 36, (.62, .62, .64)); lathe('win', [(4.7, 27), (4.7, 28.4)], tx, ty, tz, 36); lathe('plaster', [(4.7, 28.4), (5.2, 28.5), (5.2, 29.3), (4.0, 30.2), (3.0, 30.5), (3.0, 32), (1.6, 32.6), (1.0, 33.2), (.75, 40), (.4, 40.5), (.25, 50)], tx, ty, tz, 36, (.62, .62, .64)); ball('beacon', tx, ty, tz + 50.2, .38, n=10)
# 나무 자리
TREE = []
def tree(x, y, h): TREE.append((round(x, 2), round(y, 2), round(float(snow(x, y)) - .15, 2), round(h, 2), round(R(0, TAU), 2), random.randrange(3)))
for x, y, h in ((-12.5, -9.5, 7.5), (-16, -7, 9.5), (-19.8, -10.5, 8), (-17, -15.5, 6.2), (-21, -18, 9), (-20.5, -25, 7.5), (-14.5, -28.5, 6), (12.8, -9, 8.5), (16.5, -6.5, 7), (20.3, -9.5, 9.6), (17.5, -16, 6.8), (21.2, -20, 8.4), (19.6, -27, 7), (13.5, -29.5, 6.4), (-9.5, 14, 6.5), (-15, 9.5, 8.5), (-19, 17, 9), (10.5, 13.5, 7), (15.5, 10, 9), (19.5, 16.5, 8), (-12, 20, 7), (13, 20.5, 7.4), (9.5, -21.5, 4.2), (-10.2, -20.5, 3.8), (-7, -35.5, 7), (7.5, -36.5, 8), (-13, -38, 9), (14, -39, 9.5), (0.5, -41, 9), (-21, -37, 8), (22, -38, 9)): tree(x, y, h)
for _ in range(1500):
    if len(TREE) > 270: break
    x, y = R(-62, 70), R(27, 105)
    if math.hypot(x - tx, y - ty) > 9 and all(math.hypot(x - t[0], y - t[1]) > 3.2 for t in TREE): tree(x, y, R(5, 10))

# ---------------------------------------------------------------- Blender 메시, 빛, 굽기
def mat(n, c, e=0., rough=.8):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; mu = m.node_tree.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (*c, 1); m.node_tree.links.new(a.outputs[0], mu.inputs[6]); m.node_tree.links.new(mu.outputs[2], b.inputs['Base Color'])
    if e: m.node_tree.links.new(mu.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = e
    return m
KIND = dict(stone=((.36, .335, .30), 0), snow=((.86, .89, .93), 0), wood=((1, 1, 1), 0), tile=((1, 1, 1), 0), metal=((1, 1, 1), 0), cloth=((1, 1, 1), 0), fur=((1, 1, 1), 0), feather=((1, 1, 1), 0), skin=((1, 1, 1), 0), plaster=((1, 1, 1), 0), win=((1., .40, .115), 1.15), lan=((1, 1, 1), 2.2), beacon=((1, .06, .04), 20))
OB = {}; stat = []
for k, L_ in G.items():
    o = 0; T = []
    for P, N, t, F in L_: T.append(F + o); o += len(P)
    P, N, t, T = (np.concatenate([q[i] for q in L_]) for i in range(3)).__iter__().__class__ and (np.concatenate([q[0] for q in L_]), np.concatenate([q[1] for q in L_]), np.concatenate([q[2] for q in L_]), np.concatenate(T))
    m = bpy.data.meshes.new(k); m.vertices.add(len(P)); m.vertices.foreach_set('co', P.astype(np.float32).ravel()); m.loops.add(T.size); m.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); m.update()
    a = m.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([t, np.ones((len(t), 1))], 1).astype(np.float32).ravel()); m.materials.append(mat(k, *KIND[k])); b = bpy.data.objects.new(k, m); sc.collection.objects.link(b); OB[k] = (b, P, N, t, T); stat.append((k, len(P), len(T)))
print('STAT', stat, 'VERTS', sum(s[1] for s in stat), 'TRIS', sum(s[2] for s in stat), 'LAMPS', len(LAMP), 'TREES', len(TREE))
OB['lan'][0].visible_shadow = False; OB['lan'][0].visible_diffuse = False
for x, y, z, h, _, _ in TREE[:31]:                          # 굽기용 나무 그림자
    m = bpy.data.meshes.new('occ'); n = 9; m.from_pydata([(x + cos(i / n * TAU) * h * .17, y + sin(i / n * TAU) * h * .17, z + h * .16) for i in range(n)] + [(x, y, z + h * .95)], [], [(i, (i + 1) % n, n) for i in range(n)]); m.materials.append(bpy.data.materials.get('occ') or mat('occ', (.05, .09, .07))); a = m.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [1.] * (n + 1) * 4); sc.collection.objects.link(bpy.data.objects.new('occ', m))
for l in LAMP: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['w']; d.color = l['c']; d.shadow_soft_size = l['r']; b = bpy.data.objects.new('l', d); b.location = l['p']; sc.collection.objects.link(b)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N_ = w.node_tree; bg = N_.nodes.get('Background') or N_.nodes.new('ShaderNodeBackground'); e = N_.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.abspath('src/sky.hdr')); N_.links.new(e.outputs[0], bg.inputs[0]); out = next((n for n in N_.nodes if n.type == 'OUTPUT_WORLD'), None) or N_.nodes.new('ShaderNodeOutputWorld'); N_.links.new(bg.outputs[0], out.inputs[0])
sc.render.engine = 'CYCLES'; C = sc.cycles; pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
for d in pf.devices: d.use = d.type == 'OPTIX'
C.device = 'GPU'; C.max_bounces = 6; C.sample_clamp_indirect = 6; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(OPT.get('ev', 1.3))
if 'shot' in OPT:
    C.samples = int(OPT.get('spp', 32)); C.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 500
    for q in OPT['shot'].split('/'): nm, v = q.split(':'); v = [float(i) for i in v.split(',')]; cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); cd.lens = v[6]; sc.render.filepath = os.path.abspath(f'test/{nm}.png'); bpy.ops.render.render(write_still=True)
if 'bake' in OPT:
    C.samples = int(OPT['bake']); C.use_denoising = False; C.use_adaptive_sampling = False; IR = 8.; head = dict(irr=IR, meshes=[], lamps=[dict(p=[round(v, 3) for v in l['p']], w=l['w']) for l in LAMP], trees=TREE); buf = b''
    def add(a):
        global buf; o = len(buf); buf += a.tobytes(); buf += b'\0' * (-len(buf) % 4); return o
    for k, (b, P, N, t, T) in OB.items():
        E = np.full((len(P), 4), 0., np.float32)
        if k not in ('win', 'lan', 'beacon'):
            a = b.data.attributes.new('bake', 'FLOAT_COLOR', 'POINT'); b.data.attributes.active_color = a; [q.select_set(False) for q in sc.objects]; b.select_set(True); bpy.context.view_layer.objects.active = b; t0 = time.time(); OB['snow'][0].location.z = -.09 if k == 'stone' else 0; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); a = b.data.attributes['bake']; a.data.foreach_get('color', E.ravel() if False else (q := np.zeros(E.size, np.float32))); E = q.reshape(-1, 4) * pi; print('BAKED', k, len(P), round(time.time() - t0, 1), 'mean', E[:, :3].mean(0).round(3), 'p99', np.percentile(E[:, :3], 99).round(2), flush=True)
        if k == 'snow':                                    # 돌 밑에 묻힌 눈은 어둡게 구워져 가장자리로 번진다: 보이는 이웃 빛으로 채운다
            ng = Z.size; e = E[:ng, :3].reshape(*Z.shape, 3).copy(); slab = ((np.abs(X) < 3.4) & (np.abs(Y + 6) < 28)) | ((np.abs(X) < 9.6) & (np.abs(Y) < 10.6)); okm = ~(slab & (Z < .022)); ac = e * okm[..., None]; wt = okm.astype(float)
            for _ in range(24):
                sh = lambda q: sum(np.roll(np.roll(q, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)); a2, w2 = sh(ac), sh(wt); f = (wt == 0) & (w2 > 0); ac[f] = (a2 / np.maximum(w2, 1e-9)[..., None])[f]; wt[f] = 1
            E[:ng, :3] = np.where((wt > 0)[..., None], ac, e).reshape(-1, 3)
        if k == 'stone':                                   # 홍예석 뒤에 가려진 벽 가장자리도 이웃 빛으로 채운다
            from mathutils.kdtree import KDTree
            pl = (np.abs(np.abs(P[:, 1]) - 5) < .075) & (np.abs(P[:, 0]) < 13); hid = np.nonzero(pl & inarch(P, .68))[0]; vis = np.nonzero(pl & ~inarch(P, .74) & inarch(P, 1.5))[0]; kd = KDTree(len(vis)); [kd.insert(P[i], j) for j, i in enumerate(vis)]; kd.balance()
            for i in hid: E[i, :3] = np.mean([E[vis[q[1]], :3] for q in kd.find_n(P[i], 5)], 0)
        lo, hi = P.min(0), P.max(0); sc_ = float((hi - lo).max()); Q = np.zeros((len(P), 4), np.uint16); Q[:, :3] = np.round((P - lo) / sc_ * 65535); n8 = np.zeros((len(P), 4), np.int8); n8[:, :3] = np.round(N * 127); c8 = np.full((len(P), 4), 255, np.uint8); tm = max(1., float(t.max())); c8[:, :3] = np.round(np.sqrt(np.clip(t / tm, 0, 1)) * 255); e16 = np.zeros((len(P), 4), np.uint16); e16[:, :3] = np.round(np.sqrt(np.clip(E[:, :3] / IR, 0, 1)) * 65535)
        head['meshes'].append(dict(k=k, n=len(P), i=int(T.size), lo=[float(v) for v in lo], s=sc_, tm=tm, pos=add(Q), nrm=add(n8), tint=add(c8), irr=add(e16), idx=add(T.astype(np.uint32).ravel())))
    xs, ys = np.arange(-25, 25.01, .25), np.arange(-36, 25.01, .25); XX, YY = np.meshgrid(xs, ys); hh = np.maximum(snow(XX, YY), np.where((np.abs(XX) < 9.2) & (np.abs(YY) < 9.6) | (np.abs(XX) < 3), 0., -9)); head['ground'] = dict(x0=-25, y0=-36, d=.25, nx=len(xs), ny=len(ys), o=add((np.round(hh * 1000)).astype(np.int16).ravel())); head['doors'] = DOORS
    j = json.dumps(head).encode(); j += b' ' * (-len(j) % 4); raw = np.uint32(len(j)).tobytes() + j + buf; open('data/plaza.bin', 'wb').write(gzip.compress(raw, 7)); print('SAVED', len(raw), os.path.getsize('data/plaza.bin'))
