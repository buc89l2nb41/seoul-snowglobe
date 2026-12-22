"""실사 스노우볼: Blender Cycles 장면을 코드로 만든다.
사용: blender -b -P scene.py -- 출력.png 너비 높이 샘플수 [cam=globe|close]
단위: 1 = 약 5cm (유리구 반지름)"""
import bpy, sys, os, math, random, glob
import numpy as np
from math import sin, cos, pi, sqrt, hypot
from mathutils import Vector, noise as mn

A = sys.argv[sys.argv.index('--') + 1:]
OUT, W, H, SPP = A[0], int(A[1]), int(A[2]), int(A[3])
OPT = dict(a.split('=') for a in A[4:])
random.seed(5); R = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
TAU = 2 * pi
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def sm(a, b, x): x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x)
def nz(x, y, z=0.): return mn.noise(Vector((x, y, z)))          # -1..1
def fbm(x, y, z=0., o=4): return mn.fractal(Vector((x, y, z)), 1., 2., o)

# ---------------------------------------------------------------- 재질
class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.n = s.t.nodes; s.b = s.n.get('Principled BSDF'); s.o = s.n.get('Material Output')
    def add(s, typ, **k):
        n = s.n.new('ShaderNode' + typ)
        for a, v in k.items():
            if a[0] == '_': setattr(n, a[1:], v)
            else: n.inputs[a.replace('_', ' ')].default_value = v
        return n
    def link(s, a, b): s.t.links.new(a, b)
    def set(s, **k):
        for a, v in k.items():
            i = s.b.inputs[a.replace('_', ' ')]
            if hasattr(v, 'is_output'): s.link(v, i)
            else: i.default_value = v
        return s
    def coord(s, scale=(1, 1, 1), kind='Object'):
        c = s.add('TexCoord'); m = s.add('Mapping'); m.inputs['Scale'].default_value = scale
        s.link(c.outputs[kind], m.inputs['Vector']); return m.outputs[0]
    def noise(s, vec, scale, detail=6, rough=.55, dist=0.):
        n = s.add('TexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=dist); s.link(vec, n.inputs['Vector']); return n.outputs[0]
    def ramp(s, fac, *st):
        r = s.add('ValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for i, (p, c) in enumerate(st): e[i].position = p; e[i].color = (*c, 1) if len(c) == 3 else c
        s.link(fac, r.inputs[0]); return r.outputs[0]
    def rng(s, fac, a, b, lo=0., hi=1.):
        r = s.add('MapRange');
        for i, v in zip((1, 2, 3, 4), (lo, hi, a, b)): r.inputs[i].default_value = v
        s.link(fac, r.inputs[0]); return r.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s.add('Mix', _data_type='RGBA', _blend_type=mode)
        for v, i in ((f, 0), (a, 6), (b, 7)):
            if hasattr(v, 'is_output'): s.link(v, m.inputs[i])
            else: m.inputs[i].default_value = v if i == 0 else ((*v, 1) if len(v) == 3 else v)
        return m.outputs[2]
    def bump(s, h, dist, strength=1., prev=None):
        b = s.add('Bump', Strength=strength, Distance=dist); s.link(h, b.inputs['Height'])
        if prev: s.link(prev, b.inputs['Normal'])
        return b.outputs[0]

M = {}
def paint(name, c, rough=.5, var=.18, bump=.0012, dirt=.35, coat=0., scale=22):
    """붓질한 미니어처 도료: 색 얼룩, 틈새 때, 미세 요철"""
    m = Mat(name); v = m.coord(); n = m.noise(v, scale); d = [x * (1 - var * 1.6) for x in c]; l = [min(1, x * (1 + var)) for x in c]
    col = m.ramp(n, (.32, d), (.68, l))
    ao = m.add('AmbientOcclusion', Distance=.03); ao.samples = 6
    col = m.mix(m.rng(ao.outputs[1], dirt, 0., .25, .95), col, [x * .22 for x in c])
    m.set(Base_Color=col, Roughness=m.rng(m.noise(v, 60), rough - .1, rough + .12, .3, .7), Coat_Weight=coat, Coat_Roughness=.15, Normal=m.bump(m.noise(v, 110, 3), bump)); M[name] = m.m; return m
paint('red', (.34, .035, .022), .42, coat=.15); paint('green', (.022, .17, .125), .45); paint('blue', (.03, .10, .30), .45)
paint('white', (.72, .67, .58), .6); paint('tile', (.050, .053, .062), .5, .35, .002, .3, scale=40); paint('ridge', (.42, .39, .35), .7, .2, .002)
paint('stone', (.40, .36, .31), .82, .3, .004, .55, scale=16); paint('path', (.27, .245, .22), .8, .35, .004, .5, scale=14); paint('dark', (.02, .016, .014), .7)
paint('wood', (.13, .055, .025), .55, .35); paint('gold', (.75, .48, .14), .28); M['gold'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
paint('tower', (.62, .61, .60), .4); paint('skin', (.66, .40, .27), .5, .06); paint('coatA', (.52, .05, .055), .7); paint('coatB', (.70, .62, .48), .75); paint('hair', (.02, .013, .01), .5); paint('jeans', (.05, .09, .2), .8)

def emit(name, c, s, var=0.):
    m = Mat(name); m.set(Base_Color=(*c, 1), Emission_Color=(*c, 1), Emission_Strength=s, Roughness=.6)
    if var: m.set(Emission_Strength=m.rng(m.noise(m.coord(), 14, 3), s * (1 - var), s * (1 + var), .3, .7))
    M[name] = m.m
emit('win', (1., .42, .12), 1.5, .5); emit('arch', (1., .34, .08), .30, .6); emit('lanR', (1., .10, .04), 2.6); emit('lanB', (.10, .24, 1.), 2.2); emit('bulb', (1., .50, .17), 26); emit('beacon', (1., .08, .05), 14)

def snowmat():
    m = Mat('snow'); v = m.coord(); g = m.noise(v, 260, 2)
    m.set(Base_Color=(.86, .885, .92, 1), Roughness=.62, Subsurface_Weight=.75, Subsurface_Radius=(.6, .8, 1.), Subsurface_Scale=.022, Specular_IOR_Level=.35, Sheen_Weight=.12)
    m.set(Normal=m.bump(g, .0035, .8, m.bump(m.noise(v, 38, 6, .6), .010, .8))); M['snow'] = m.m
snowmat()
def brush():
    m = Mat('brush'); a = m.add('Attribute', _attribute_name='tip'); f = a.outputs['Fac']
    n = m.noise(m.coord(), 9, 2); col = m.mix(n, (.012, .055, .024), (.035, .115, .045)); m.set(Base_Color=m.mix(m.rng(f, 0, 1, .50, .82), col, (.82, .85, .88)), Roughness=.65); M['brush'] = m.m
brush()

# ---------------------------------------------------------------- 메시 모으기
class Mesh:
    def __init__(s): s.v, s.f, s.sm = [], [], []
    def add(s, v, f, smooth=False):
        o = len(s.v); s.v += [tuple(p) for p in v]; s.f += [tuple(i + o for i in q) for q in f]; s.sm += [smooth] * len(f)
L = {}
def me(k): return L.setdefault(k, Mesh())
OFF = [0, 0, 0, 0.]   # 현재 부품의 이동과 회전
def tf(p):
    c, s = cos(OFF[3]), sin(OFF[3]); return (p[0] * c - p[1] * s + OFF[0], p[0] * s + p[1] * c + OFF[1], p[2] + OFF[2])
def box(k, x, y, z, w, d, h, rz=0., jit=0.):
    c, s = cos(rz), sin(rz); v = []
    for dz in (0, h):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, py = a * w / 2 + R(-jit, jit), b * d / 2 + R(-jit, jit); v.append(tf((x + px * c - py * s, y + px * s + py * c, z + dz + R(-jit, jit))))
    me(k).add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def lathe(k, prof, x=0, y=0, z=0, n=32, smooth=True):
    v = []; f = []
    for r, h in prof:
        for i in range(n): a = i / n * TAU; v.append(tf((x + cos(a) * r, y + sin(a) * r, z + h)))
    for j in range(len(prof) - 1):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, b, b + n, a + n))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof) - 1) * n + i for i in range(n))); me(k).add(v, f, smooth)
def rod(k, a, b, r, n=8, r2=None):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); v = []; r2 = r if r2 is None else r2
    for p, q in ((a, r), (b, r2)):
        for i in range(n): t = i / n * TAU; v.append(tf(p + (u * cos(t) + w * sin(t)) * q))
    me(k).add(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], True); me(k).add([v[i] for i in range(n)], [tuple(range(n))[::-1]]); me(k).add(v[n:], [tuple(range(n))])
def ball(k, x, y, z, rx, ry=None, rz=None, n=16, bump=0., sc_=8):
    ry = ry or rx; rz = rz or rx; v = []; f = []; m = n // 2
    for j in range(m + 1):
        for i in range(n):
            t, a = j / m * pi, i / n * TAU; d = Vector((sin(t) * cos(a), sin(t) * sin(a), cos(t))); q = 1 + bump * nz(d.x * 1.5 + x * sc_, d.y * 1.5 + y * sc_, d.z * 1.5 + z * sc_)
            v.append(tf((x + d.x * rx * q, y + d.y * ry * q, z + d.z * rz * q)))
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    me(k).add(v, f, True)
def grid(k, nx, ny, fn, keep=None):
    v = [tf(fn(i / nx, j / ny)) for j in range(ny + 1) for i in range(nx + 1)]
    me(k).add(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], True)

# ---------------------------------------------------------------- 기와지붕
def roof(x0, y0, z0, w, d, h, lift, snow=1., pitch=.0165):
    K = 1.12
    def S(x, y):
        ex, ey = (w / 2 - abs(x)) * K, d / 2 - abs(y); e = clamp(min(ex, ey) / (d / 2))
        return z0 + h * e ** 1.4 + lift * (abs(x) / (w / 2)) ** 5 * (abs(y) / (d / 2)) ** 3 + lift * .25 * (abs(x) / (w / 2)) ** 4 * (1 - e)
    grid('tile', 90, 44, lambda u, v: (x0 + (u - .5) * w, y0 + (v - .5) * d, S((u - .5) * w, (v - .5) * d)))
    grid('wood', 60, 30, lambda u, v: (x0 + (u - .5) * w * .985, y0 + (v - .5) * d * .985, S((u - .5) * w * .985, (v - .5) * d * .985) - .010))
    def tube(path, r):
        v = []; f = []; m = 7
        for i, (p, side, up, big) in enumerate(path):
            for q in range(m): a = q / (m - 1) * pi; v.append(tf(p + side * cos(a) * r * big + up * sin(a) * r * big * 1.05))
        for i in range(len(path) - 1):
            for q in range(m - 1): a = i * m + q; f.append((a, a + m, a + m + 1, a + 1))
        me('tile').add(v, f, True); me('tile').add(v[:m], [tuple(range(m))])
    def run(fixed, sgn, alongY):
        half = (w / 2 if alongY else d / 2)
        end = min(d / 2, (w / 2 - abs(fixed)) * K) if alongY else min(d / 2, d / 2 - abs(fixed)) / K
        if end < .012: return
        n = max(2, int(end / .013)); P = []
        for i in range(n + 1):
            for big in ((1., .86) if i < n else (1.,)):
                t = min(1, (i + (.0 if big == 1. else .96)) / n) * end; lim = d / 2 if alongY else w / 2; c = -sgn * (lim - t + .004 * (i == 0))
                x, y = (fixed, c) if alongY else (c, fixed); P.append((Vector((x0 + x, y0 + y, S(x, y) - .001)), Vector((1, 0, 0)) if alongY else Vector((0, 1, 0)), Vector((0, 0, 1)), big))
        tube(P, pitch * .33)
    for i in range(int(w / pitch)):
        x = -w / 2 + (i + .5) * pitch; run(x, 1, True); run(x, -1, True)
    for i in range(int(d / pitch)):
        y = -d / 2 + (i + .5) * pitch; run(y, 1, False); run(y, -1, False)
    # 서까래
    for i in range(int(w / .021)):
        x = -w / 2 * .95 + i * .021
        for s in (-1, 1): rod('green', (x0 + x * .97, y0 + s * d * .30, z0 + h * .12), (x0 + x, y0 + s * d * .492, S(x, s * d * .485) - .0125), .0042, 7)
    for i in range(int(d / .021)):
        y = -d / 2 * .92 + i * .021
        for s in (-1, 1): rod('green', (x0 + s * w * .40, y0 + y, z0 + h * .12), (x0 + s * w * .492, y0 + y, S(s * w * .488, y) - .0125), .0042, 7)
    # 용마루, 내림마루
    rw = w / 2 - d / 2 / K
    for j in range(4): box('ridge' if j % 2 else 'tile', x0, y0, z0 + h - .004 + j * .007, 2 * rw + .02 - j * .004, .017 - j * .001, .0066)
    for s in (-1, 1):
        box('ridge', x0 + s * rw, y0, z0 + h, .017, .02, .046); box('ridge', x0 + s * (rw + .006), y0, z0 + h + .036, .016, .017, .016)
        for t in (-1, 1):
            p = None
            for i in range(15):
                u = i / 14; x, y = s * (rw + (w / 2 * .985 - rw) * u), t * d / 2 * .985 * u; q = (x0 + x, y0 + y, S(x, y) + .007)
                if p: rod('ridge', p, q, .0078, 8)
                p = q
            for i in range(4): u = .70 + i * .065; ball('ridge', x0 + s * (rw + (w / 2 - rw) * u), y0 + t * d / 2 * u, S(s * (rw + (w / 2 - rw) * u), t * d / 2 * u) + .021, .0052, .0052, .0095, 8)
    # 지붕에 쌓인 눈
    def sn(u, v):
        x, y = (u - .5) * w * 1.0, (v - .5) * d * 1.0; ex, ey = (w / 2 - abs(x)) * K, d / 2 - abs(y); e = clamp(min(ex, ey) / (d / 2))
        c = sm(-.12, .30, fbm(x * 9 + x0 * 7, y * 9 + 3.1, z0 * 5) * .75 + .42 * snow - .47 + .35 * sm(.0, .5, e)) * sm(0, .05, min(ex, ey) + .012)
        t = .026 * c * (1 + .35 * nz(x * 30, y * 30)); near = sm(.03, 0, abs(ex - ey) * .7) * .008 + sm(.02, 0, abs(y)) * .012 * (abs(x) < rw)
        return (x0 + x, y0 + y, S(x, y) - .006 + t + near * c)
    grid('snow', 150, 90, sn)

# ---------------------------------------------------------------- 유리구 안 (지면 z=0, 구 중심 z=GC)
GC = .44
def ground(x, y):
    r = hypot(x, y); hill = .20 * math.exp(-((x - .40) ** 2 / .075 + (y - .52) ** 2 / .05)) + .10 * math.exp(-((x + .5) ** 2 / .06 + (y - .5) ** 2 / .05))
    pth = sm(.135, .085, abs(x + .02 * sin(y * 9))) * sm(-.02, -.10, y)
    return .030 + hill + .022 * fbm(x * 3.2, y * 3.2, 1) + .006 * fbm(x * 14, y * 14, 2) - .030 * pth + .02 * sm(.6, .85, r) * (1 - pth)
def gmesh():
    v = []; f = []; nr, na = 110, 260; rad = lambda z: sqrt(max(0, .985 ** 2 - (z - GC) ** 2))
    v.append(tf((0, 0, ground(0, 0))))
    for i in range(1, nr + 1):
        for j in range(na):
            a = j / na * TAU; r = i / nr * .895; x, y = cos(a) * r, sin(a) * r; v.append((x, y, ground(x, y)))
    for j in range(na): f.append((0, 1 + j, 1 + (j + 1) % na))
    for i in range(nr - 1):
        for j in range(na): a, b = 1 + i * na + j, 1 + i * na + (j + 1) % na; f.append((a, a + na, b + na, b))
    o = len(v)
    for j in range(na): a = j / na * TAU; v.append((cos(a) * .885, sin(a) * .885, -.09))
    for j in range(na): a, b = 1 + (nr - 1) * na + j, 1 + (nr - 1) * na + (j + 1) % na; f.append((a, o + j, o + (j + 1) % na, b))
    me('snow').add(v, f, True)
gmesh()
# 박석 길
pts = []
for _ in range(4000):
    x, y = R(-.13, .13), R(-.86, -.06)
    if hypot(x, y) < .86 and all(hypot(x - a, y - b) > .036 for a, b in pts): pts.append((x, y))
for x, y in pts:
    n = random.randint(6, 8); q = R(0, 6); rr = R(.0175, .022); v = []
    for h, k in ((-.02, 1.), (.0025, 1.), (.0055, .88)):
        for i in range(n): a = q + i / n * TAU; k2 = k * (1 + .14 * sin(i * 2.4 + q)); v.append((x + cos(a) * rr * k2, y + sin(a) * rr * k2, ground(x, y) + h))
    me('path').add(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(2 * n + i for i in range(n))])
    if R(0, 1) < .4: ball('snow', x + R(-.018, .018), y + R(-.018, .018), ground(x, y) + .003, R(.009, .02), R(.009, .02), .0045, 14, .5, 40)

# 광화문을 닮은 성문
GY, Z0 = .10, .012; BW, BD, BH = .80, .30, .205; FY = GY - BD / 2
ARC = [(-.225, .042, .085), (0, .056, .100), (.225, .042, .085)]
def inarch(x, z, pad=0): return any(abs(x - cx) < r + pad and (z < h - r + 0 or hypot(x - cx, z - (h - r)) < r + pad) for cx, r, h in [(c, r, h + .02) for c, r, h in ARC])
box('stone', 0, GY + .035, Z0, BW * .97, BD - .085, BH)
rows = 7; rh = BH / rows
for side in (-1, 1):
    for j in range(rows):
        inset = j * .0035; x = -BW / 2 + inset;
        while x < BW / 2 - inset - .012:
            bw = min(R(.05, .085), BW / 2 - inset - x)
            seg = [(x, bw)]
            if side == -1:
                seg = []; N = 12; cur = None
                for i in range(N):
                    sx = x + (i + .5) * bw / N
                    if inarch(sx, (j + .5) * rh, .012): cur = None
                    elif cur is None: seg.append([x + i * bw / N, bw / N]); cur = 1
                    else: seg[-1][1] += bw / N
            for a, b in seg:
                if b > .008: box('stone', a + b / 2, GY + side * (BD / 2 - inset - .025), Z0 + j * rh, b - .0022, .05 + R(-.002, .002), rh - .0018, 0, .0007)
            x += bw
for s in (-1, 1):
    for j in range(rows):
        for i in range(5): box('stone', s * (BW / 2 - j * .0035 - .022), GY - BD / 2 + .05 + i * .05, Z0 + j * rh, .044, .0478, rh - .0018, 0, .0007)
for cx, r, h in ARC:
    h += .02; zc = Z0 + h - r; box('dark', cx, FY + .062, Z0, r * 2.3, .01, h + .01)
    n = 11
    for i in range(n):
        a0, a1 = pi * i / n + .02, pi * (i + 1) / n - .02; v = []
        for y in (FY - .004, FY + .05):
            for rr, a in ((r, a0), (r + .021, a0), (r + .021, a1), (r, a1)): v.append((cx + cos(a) * rr, y, zc + sin(a) * rr))
        me('stone').add(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for s in (-1, 1):
        for j in range(3): box('stone', cx + s * (r + .0105), FY + .023, Z0 + j * (h - r) / 3, .021, .054, (h - r) / 3 - .0015)
        box('red', cx + s * (r * .80), FY + .040, Z0, r * .40, .006, h - r * .35)       # 열린 문짝
        for u in range(3):
            for w_ in range(5): ball('gold', cx + s * (r * (.67 + u * .12)), FY + .036, Z0 + .014 + w_ * .017, .0022, n=8)
    box('arch', cx, FY + .052, Z0, r * 2.1, .002, h)
# 난간 여장
for i in range(20): box('stone', -BW / 2 + .035 + i * (BW - .07) / 19, FY + .030, Z0 + BH, .033, .016, .022, 0, .0006)
for i in range(20): box('ridge', -BW / 2 + .035 + i * (BW - .07) / 19, FY + .030, Z0 + BH + .022, .036, .021, .005)
def hall(z, w, d, h, bays):
    box('dark', 0, GY, z, w * .93, d * .80, h)
    fy = GY - d / 2; bw = w / bays
    for s in (-1, 1):
        for i in range(bays + 1): rod('red', (-w / 2 + i * bw, GY + s * d / 2, z), (-w / 2 + i * bw, GY + s * d / 2, z + h), .0078, 14)
        for i in range(bays):
            cx = -w / 2 + (i + .5) * bw; y = GY + s * (d / 2 - .004); ww = bw - .020
            box('win', cx, y + (-s) * .008, z + h * .20, ww, .002, h * .56)
            box('red', cx, y, z, ww, .007, h * .20); box('red', cx, y, z + h * .74, ww, .007, h * .05)
            for q in range(5): box('green', cx - ww / 2 + (q) * ww / 4, y, z + h * .18, .0034 if q % 2 else .0052, .006, h * .6)
            for q in range(1, 5): box('green', cx, y, z + h * (.2 + q * .112), ww, .0045, .0017)
            for q in range(8): box('green', cx - ww / 2 + (q + .5) * ww / 8, y, z + h * .18, .0014, .0045, h * .6)
    for s in (-1, 1): box('green', s * w / 2, GY, z + h * .1, .006, d * .92, h * .7)
    # 단청과 공포
    for k, (c, o, t) in enumerate((('green', .006, .013), ('red', .011, .008), ('blue', .016, .008))): box(c, 0, GY, z + h * .78 + k * .0125, w + o * 2, d + o * 2, t)
    n = int(w / .024); zz = z + h * .78 + .034
    for s in (-1, 1):
        for i in range(n + 1):
            x = -w / 2 + i * w / n
            for q in range(3): box(('green', 'blue', 'red')[(q + i) % 3], x, GY + s * (d / 2 + .008 + q * .010), zz + q * .0085, .0088, .030, .0066); box('white', x, GY + s * (d / 2 + .0235 + q * .010), zz + q * .0085 + .0015, .0045, .0015, .0035)
    n = int(d / .024)
    for s in (-1, 1):
        for i in range(n + 1):
            for q in range(3): box(('green', 'blue', 'red')[(q + i) % 3], s * (w / 2 + .008 + q * .010), GY - d / 2 + i * d / n, zz + q * .0085, .030, .0088, .0066)
    return zz + .022
z1 = Z0 + BH + .004; box('wood', 0, GY, z1 - .004, .66, .235, .006)
t1 = hall(z1, .60, .165, .092, 5); roof(0, GY, t1, .80, .335, .088, .036, .9)
box('dark', 0, GY, t1, .50, .13, .10); z2 = t1 + .088
t2 = hall(z2, .50, .115, .058, 5); roof(0, GY, t2, .70, .285, .112, .034, 1.)
box('dark', 0, GY - .085, z2 + .018, .098, .006, .034, 0); box('gold', 0, GY - .0885, z2 + .016, .104, .002, .038); box('dark', 0, GY - .090, z2 + .019, .097, .002, .032)
# 양옆 담장
for s in (-1, 1):
    for j in range(4):
        x = BW / 2 + .005
        while x < .70: b = R(.035, .055); box('stone', s * (x + b / 2), GY + .03, .02 + j * .023, b - .002, .04, .0215, 0, .0007); x += b
    roof(s * .57, GY + .03, .115, .29, .085, .026, .004, 1.2, .014)
    # 돌사자(해태)
    x, y = s * .30, -.20; g = ground(x, y) - .006; box('stone', x, y, g, .062, .072, .034); box('stone', x, y, g + .034, .05, .06, .008)
    z = g + .042; ball('stone', x, y + .010, z + .020, .0185, .023, .022, 18, .12, 30); ball('stone', x, y - .010, z + .030, .0145, .013, .019, 16); ball('stone', x, y - .014, z + .056, .0165, .0165, .0155, 18, .25, 60)
    ball('stone', x, y - .029, z + .051, .0085, .007, .0065, 12)
    for q in (-1, 1): rod('stone', (x + q * .009, y - .018, z), (x + q * .008, y - .014, z + .03), .0052, 10); ball('stone', x + q * .0135, y - .011, z + .067, .0045, .004, .0055, 10); ball('dark', x + q * .0065, y - .0285, z + .0595, .0018, n=8)
    ball('snow', x, y - .010, z + .0705, .013, .013, .0045, 16, .4, 40); ball('snow', x, y + .018, z + .039, .014, .016, .005, 16, .4, 40)
    # 청사초롱
    x, y = s * .165, -.17; g = ground(x, y); rod('wood', (x, y, g - .01), (x, y, g + .165), .0032); rod('wood', (x, y, g + .16), (x - s * .03, y - .006, g + .165), .0024)
    lx, ly = x - s * .03, y - .006; lathe('lanR', [(.006, 0), (.0125, .003), (.0135, .013), (.0125, .0225)], lx, ly, g + .1335, 20); lathe('lanB', [(.0125, 0), (.0135, .002), (.0125, .0105)], lx, ly, g + .123, 20); rod('gold', (lx, ly, g + .155), (lx, ly, g + .165), .0012); rod('red', (lx, ly, g + .122), (lx, ly, g + .106), .0016)
    ball('snow', x, y, g + .168, .006, .006, .004, 12)

# 남산타워
tx, ty = .40, .50; g = ground(tx, ty)
lathe('tower', [(.050, -.02), (.034, .02), (.017, .05), (.014, .26), (.020, .275), (.047, .285), (.050, .295), (.050, .302)], tx, ty, g, 32); lathe('win', [(.045, 0), (.045, .013)], tx, ty, g + .302, 32)
lathe('tower', [(.050, 0), (.052, .008), (.040, .016), (.030, .020), (.030, .034), (.016, .040), (.010, .046), (.0075, .10), (.004, .105), (.003, .19)], tx, ty, g + .315, 32); ball('beacon', tx, ty, g + .508, .0042, n=10)
ball('snow', tx, ty, g + .334, .034, .034, .006, 20, .3, 30)

# 병솔 나무 (진짜 스노우볼에 쓰는 철사 나무)
TV, TF, TT = [], [], []
def tree(x, y, h):
    g = ground(x, y) - .005; rod('wood', (x, y, g), (x, y, g + h), .0035 + h * .006, 8, .0012); lathe('wood', [(h * .09, 0), (h * .085, .010), (h * .03, .013)], x, y, g + .001, 16)
    n = int(15000 * h / .3)
    for i in range(n):
        t = random.random() ** .8; zz = g + h * (.12 + .88 * t); r = h * .30 * (1 - t) ** .85 * (1 + .10 * sin(t * 34)) + h * .012; a = R(0, TAU); l = r * R(.72, 1.04)
        d = Vector((cos(a), sin(a), R(-.32, .22))); s = Vector((-sin(a), cos(a), 0)) * .00075; up = Vector((0, 0, .00075)); o = Vector((x, y, zz)); e = o + d * l; k = len(TV); w = s if i % 2 else up
        mid = o + d * l * .55 + Vector((0, 0, R(-.003, .003))); snowy = .12 + .75 * (nz(x * 9 + cos(a) * 2, y * 9 + sin(a) * 2, t * 5) * .5 + .5)
        for p, q, tt in ((o, 1, 0), (mid, 1, .45), (e, .5, snowy)): TV.extend([tuple(p - w * q), tuple(p + w * q)]); TT.extend([tt, tt])
        TF.extend([(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)])
for x, y, h in ((-.53, -.18, .33), (-.66, .06, .27), (-.40, -.36, .20), (.55, -.20, .30), (.67, .04, .25), (.41, -.40, .17), (-.56, .40, .36), (-.34, .52, .30), (.15, .62, .26), (.66, .32, .27), (-.10, .60, .32), (-.62, -.38, .16), (.60, -.42, .15)): tree(x, y, h)

# 사람들
def person(x, y, rz, c, s=1., scarf='white', skirt=False):
    global OFF; OFF = [x, y, ground(x, y) + .002, rz]
    if skirt: lathe(c, [(.0135 * s, .006 * s), (.0125 * s, .012 * s), (.0075 * s, .033 * s), (.0085 * s, .040 * s), (.004 * s, .047 * s)], n=20)
    else: lathe(c, [(.0088 * s, .018 * s), (.0095 * s, .022 * s), (.0085 * s, .036 * s), (.0085 * s, .041 * s), (.004 * s, .047 * s)], n=20)
    for q in (-1, 1): rod('jeans' if not skirt else 'hair', (q * .004 * s, 0, 0), (q * .004 * s, 0, .021 * s), .0035 * s, 10); ball('hair', q * .004 * s, -.0025 * s, .002 * s, .0038 * s, .006 * s, .003 * s, 10); rod(c, (q * .0085 * s, 0, .041 * s), (q * .0115 * s, -.004 * s, .023 * s), .0031 * s, 10); ball('skin', q * .0117 * s, -.0045 * s, .0215 * s, .0026 * s, n=8)
    ball('skin', 0, 0, .0545 * s, .0066 * s, .0066 * s, .0076 * s, 16); ball('hair', 0, .0012 * s, .0565 * s, .0074 * s, .0072 * s, .0072 * s, 16); ball(scarf, 0, -.0005 * s, .0470 * s, .0072 * s, .0072 * s, .0032 * s, 14); box(scarf, .003 * s, -.0085 * s, .031 * s, .0045 * s, .002 * s, .016 * s)
    OFF = [0, 0, 0, 0.]
person(-.035, -.40, 2.7, 'coatA', 1.15, 'white', True); person(.002, -.392, 3.5, 'coatB', 1.25, 'green'); person(.075, -.27, .5, 'blue', .85, 'red')
# 붕대 감은 비둘기
OFF = [.085, -.52, ground(.085, -.52) + .004, .7]
ball('ridge', 0, 0, .011, .0062, .0105, .0062, 16); ball('ridge', 0, -.009, .0195, .0042, .0044, .0046, 14); rod('gold', (0, -.013, .019), (0, -.0175, .018), .0013, 6, .0003); ball('coatA', 0, -.0065, .0155, .0050, .0050, .0022, 12); rod('coatA', (-.002, 0, 0), (-.002, 0, .006), .0007, 6); rod('white', (.0025, -.001, 0), (.002, 0, .007), .0016, 8); box('tile', 0, .012, .009, .006, .010, .002)
OFF = [0, 0, 0, 0.]

# ---------------------------------------------------------------- 오브젝트로 굳히기
root = bpy.data.objects.new('inside', None); sc.collection.objects.link(root)
def obj(name, v, f, mat, smooth=None, parent=None, attr=None):
    d = bpy.data.meshes.new(name); d.from_pydata(v, [], f); d.materials.append(mat)
    if smooth is not None: d.polygons.foreach_set('use_smooth', smooth if isinstance(smooth, list) else [smooth] * len(f))
    if attr: a = d.attributes.new('tip', 'FLOAT', 'POINT'); a.data.foreach_set('value', attr)
    d.update(); o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = parent; return o
BASE = .60                                       # 받침대 높이 = 안쪽 지면
for k, m in L.items():
    o = obj('in_' + k, m.v, m.f, M[k], m.sm, root)
    if k in ('stone', 'path', 'ridge', 'wood', 'red', 'green'): b = o.modifiers.new('b', 'BEVEL'); b.width = .0016 if k in ('stone', 'path') else .0006; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 1.0
obj('trees', TV, TF, M['brush'], True, root, TT); root.location.z = BASE
L.clear()

# 떠다니는 눈송이
fm = Mat('flake'); fm.set(Base_Color=(.93, .95, .98, 1), Roughness=.4, Subsurface_Weight=.3, Subsurface_Scale=.01, Emission_Color=(.8, .88, 1, 1), Emission_Strength=.10); M['flake'] = fm.m
for _ in range(620):
    while True:
        p = Vector((R(-1, 1), R(-1, 1), R(-1, 1)))
        if p.length < .93 and p.z > -GC + .08: break
    r = R(.0032, .0088); ball('flake', p.x, p.y, p.z + GC, r, r * R(.6, 1), r * R(.35, .8), 8, .7, 90)
o = obj('flakes', L['flake'].v, L['flake'].f, M['flake'], True, root); L.clear()

# 유리: 물이 든 구. 그림자 광선은 통과시켜 안쪽을 밝힌다
g = Mat('glass'); nt = g
gl = g.add('BsdfGlass', IOR=1.34, Roughness=0.0); v = g.coord()
sm_ = g.noise(v, 2.2, 5, .6, 1.2); g.link(g.rng(sm_, 0., .035, .56, .80), gl.inputs['Roughness'])
g.link(g.bump(g.noise(v, 1.4, 1), .004, .25), gl.inputs['Normal'])
gs = g.add('BsdfGlossy', Roughness=.02); fr = g.add('Fresnel', IOR=1.5); mx0 = g.add('MixShader'); mul = g.add('Math', _operation='MULTIPLY'); mul.inputs[1].default_value = .55
g.link(fr.outputs[0], mul.inputs[0]); g.link(mul.outputs[0], mx0.inputs[0]); g.link(gl.outputs[0], mx0.inputs[1]); g.link(gs.outputs[0], mx0.inputs[2])
lp = g.add('LightPath'); mxm = g.add('Math', _operation='MAXIMUM'); g.link(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); g.link(lp.outputs['Is Diffuse Ray'], mxm.inputs[1])
tr = g.add('BsdfTransparent'); tr.inputs[0].default_value = (.96, .97, .97, 1); mx = g.add('MixShader'); g.link(mxm.outputs[0], mx.inputs[0]); g.link(mx0.outputs[0], mx.inputs[1]); g.link(tr.outputs[0], mx.inputs[2]); g.link(mx.outputs[0], g.o.inputs[0])
ball('glass', 0, 0, BASE + GC, 1, n=192); obj('globe', L['glass'].v, L['glass'].f, g.m, True); L.clear()

# ---------------------------------------------------------------- 받침대
def woodmat(name, dark, mid, light, coat, sc_=(1, 1, 1), rough=.35):
    m = Mat(name); v = m.coord(sc_); w = m.noise(v, 1.6, 4, .5, .6); big = m.add('TexNoise', Scale=5.5, Detail=9, Roughness=.62, Distortion=1.6); m.link(v, big.inputs['Vector'])
    wv = m.add('TexWave', _wave_type='BANDS', _bands_direction='Y', Scale=2.1, Distortion=7., Detail=4, **{'Detail_Scale': 1.2}); m.link(v, wv.inputs['Vector'])
    f = m.mix(.16, big.outputs[0], wv.outputs[0]); col = m.ramp(f, (.22, dark), (.5, mid), (.78, light)); fine = m.add('Mapping'); fine.inputs['Scale'].default_value = (1, 26, 26); m.link(v, fine.inputs[0]); p = m.noise(fine.outputs[0], 5, 4, .7)
    col = m.mix(m.rng(p, .75, 0, .33, .50), col, [x * .35 for x in dark]); col = m.mix(m.rng(w, 0, .4, .3, .7), col, (.5, .5, .5), 'MULTIPLY')
    r = m.rng(m.noise(m.coord(), 3.5, 7, .7), rough - .12, rough + .18, .3, .7)
    m.set(Base_Color=col, Roughness=r, Coat_Weight=coat, Coat_Roughness=.12, Normal=m.bump(p, .006, .35, m.bump(big.outputs[0], .01, .15))); M[name] = m.m
woodmat('walnut', (.028, .011, .005), (.075, .030, .013), (.15, .068, .030), .55, (.8, .8, 6), .30); woodmat('table', (.085, .038, .016), (.22, .112, .052), (.36, .21, .105), .10, (.16, 1.5, 1.5), .42)
br = Mat('brass'); v = br.coord((1, 1, 1)); br.set(Base_Color=br.mix(br.rng(br.noise(v, 7, 7), 0, 1, .42, .68), (.86, .62, .28), (.62, .40, .16)), Metallic=1., Roughness=br.rng(br.noise(v, 12, 8, .7), .30, .52, .3, .7), Normal=br.bump(br.noise(br.coord((1, 1, 40)), 30, 2), .0012, .4)); M['brass'] = br.m
pr = [(.98, 0), (1.04, .010), (1.06, .035), (1.055, .075), (1.03, .100), (.99, .115), (.965, .135), (.945, .17), (.925, .25), (.905, .34), (.895, .40), (.895, .425), (.925, .445), (.945, .470), (.945, .500), (.925, .525), (.905, .535)]
def dense(p, n=5):
    q = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(n): t = k / n; q.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return q + [p[-1]]
lathe('walnut', dense(pr), n=160)
def torus(k, z, r, t, n=160, m=14):
    v = []; f = []
    for i in range(n):
        for j in range(m): a, b = i / n * TAU, j / m * TAU; v.append((cos(a) * (r + cos(b) * t), sin(a) * (r + cos(b) * t), z + sin(b) * t))
    for i in range(n):
        for j in range(m): f.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    me(k).add(v, f, True)
torus('brass', .553, .905, .022); torus('brass', .122, .982, .010)
for i in range(120): a = i / 120 * TAU; ball('brass', cos(a) * .934, sin(a) * .934, .537, .0095, n=10)
for k in list(L): obj('base_' + k, L[k].v, L[k].f, M[k], L[k].sm)
L.clear()
# 명판: 곡면을 따라 휜 황동판과 새긴 글자
CA = math.radians(-90 + float(OPT.get('plate', -3)))
def bend(o, z, r):
    for v in o.data.vertices: x, y, d = v.co; a = CA + x / r; rr = r + d - (y) * .105; v.co = (cos(a) * rr, sin(a) * rr, z + y)
    o.data.update()
nx, ny, pw, ph = 80, 12, .56, .165; v = []; f = []
for z in (0, .010):
    for j in range(ny + 1):
        for i in range(nx + 1): v.append(((i / nx - .5) * pw, (j / ny - .5) * ph, z))
Q = (nx + 1) * (ny + 1)
for j in range(ny):
    for i in range(nx): a = j * (nx + 1) + i; f += [(a + Q, a + Q + 1, a + Q + nx + 2, a + Q + nx + 1)]
for i in range(nx): f += [(i, i + 1, i + 1 + Q, i + Q), (i + ny * (nx + 1) + Q, i + 1 + ny * (nx + 1) + Q, i + 1 + ny * (nx + 1), i + ny * (nx + 1))]
for j in range(ny): a = j * (nx + 1); f += [(a + Q, a + nx + 1 + Q, a + nx + 1, a), (a + nx, a + nx + nx + 1, a + nx + nx + 1 + Q, a + nx + Q)]
o = obj('plate', v, f, M['brass'], False); bend(o, .265, .925)
font = next((p for p in ('C:/Windows/Fonts/batang.ttc', 'C:/Windows/Fonts/malgunbd.ttf', 'C:/Windows/Fonts/malgun.ttf') if os.path.exists(p)), None)
def text(s, size, x, y, z, r, d):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .003; c.resolution_u = 6
    if font: c.font = bpy.data.fonts.load(font)
    o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for v in m.vertices: v.co.x += x; v.co.y += y; v.co.z += d
    m.materials.clear(); m.materials.append(M['engrave']); q = bpy.data.objects.new('txt', m); sc.collection.objects.link(q); bend(q, z, r)
en = Mat('engrave'); en.set(Base_Color=(.012, .006, .004, 1), Roughness=.75, Metallic=0.); M['engrave'] = en.m
text('서울', .112, 0, .018, .265, .925, .0095); text('S E O U L', .037, 0, -.054, .265, .925, .0095)
for s in (-1, 1): a = CA + s * .25 / .925; ball('brass', cos(a) * .937, sin(a) * .937, .265, .008, .008, .008, 12)

# ---------------------------------------------------------------- 탁자와 소품
y = -7.
while y < 7.5:
    w_ = R(1.5, 1.9); o = obj('plank', *(lambda v, f: (v, f))([(-14, 0, -.5), (14, 0, -.5), (14, w_ - .012, -.5), (-14, w_ - .012, -.5), (-14, 0, 0), (14, 0, 0), (14, w_ - .012, 0), (-14, w_ - .012, 0)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), M['table'], False)
    o.location = (R(-6, 6), y, 0); b = o.modifiers.new('b', 'BEVEL'); b.width = .02; b.segments = 3; y += w_
# 귤
tg = Mat('tang'); v = tg.coord(); vo = tg.add('TexVoronoi', Scale=62); tg.link(v, vo.inputs['Vector']); n = tg.noise(v, 2.5, 4)
tg.set(Base_Color=tg.ramp(n, (.3, (.72, .19, .010)), (.7, (.88, .33, .022))), Roughness=.36, Subsurface_Weight=.35, Subsurface_Radius=(1, .35, .08), Subsurface_Scale=.07, Coat_Weight=.15, Coat_Roughness=.25, Normal=tg.bump(tg.rng(vo.outputs[0], 0, 1, 0, .42), .0060, .55, tg.bump(tg.noise(v, 9, 5), .012, .4))); M['tang'] = tg.m
lf = Mat('leaf'); v = lf.coord(); lf.set(Base_Color=lf.ramp(lf.noise(v, 6, 5), (.3, (.012, .055, .010)), (.7, (.045, .14, .025))), Roughness=.33, Coat_Weight=.3, Normal=lf.bump(lf.noise(v, 22, 4), .01, .5)); M['leaf'] = lf.m
def tangerine(x, y, r, tilt, rz, leaf=False):
    v = []; f = []; n, m = 96, 48
    for j in range(m + 1):
        for i in range(n):
            t, a = j / m * pi, i / n * TAU; k = 1 + .018 * cos(a * 9 + 1) * math.exp(-(t / .5) ** 2) * sin(min(t * 3, pi / 2)) + .02 * nz(cos(a) * 1.3 + x, sin(a) * 1.3, t * 1.5); z = cos(t) * .80 - .085 * math.exp(-(t / .24) ** 2) + .05 * math.exp(-((pi - t) / .3) ** 2)
            v.append((sin(t) * cos(a) * k * r, sin(t) * sin(a) * k * r, z * r))
    for j in range(m):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    o = obj('tang', v, f, M['tang'], True); o.location = (x, y, r * (.80 - .8 * abs(tilt) * .12 - .035)); o.rotation_euler = (tilt, 0, rz); lathe('leaf', [(.055 * r * 1.6, .69 * r), (.04 * r, .735 * r), (.022 * r, .75 * r), (.022 * r, .81 * r)], n=9)
    if leaf:
        def lv(u, q): c = u; wd = .30 * r * sin(pi * min(1, c * 1.02)) ** .8 * (1 - .25 * c); s = (q - .5) * 2; return (c * 1.25 * r, s * wd, .80 * r + .16 * r * sin(c * 2.6) + .10 * r * abs(s) - .28 * r * c * c + .012 * r * sin(c * 30) * abs(s))
        grid('leaf', 40, 14, lv)
    for k in list(L): q = obj('stem', L[k].v, L[k].f, M[k], L[k].sm, o)
    L.clear()
tangerine(1.72, -.55, .52, .15, -.5, True); tangerine(2.55, .25, .56, -.35, 1.2)
# 머그잔
cm = Mat('ceramic'); v = cm.coord(); vo = cm.add('TexVoronoi', Scale=9); cm.link(v, vo.inputs['Vector']); cm.set(Base_Color=cm.mix(cm.rng(vo.outputs[0], 1, 0, .05, .11), (.70, .655, .575), (.16, .095, .05)), Roughness=.22, Coat_Weight=.4, Coat_Roughness=.06, Normal=cm.bump(cm.noise(v, 3, 3), .02, .25)); M['ceramic'] = cm.m
cf = Mat('coffee'); cf.set(Base_Color=(.028, .011, .004, 1), Roughness=.05); M['coffee'] = cf.m
OFF = [-2.15, 1.35, 0, 0.]; lathe('ceramic', dense([(.52, 0), (.60, .015), (.68, .08), (.72, .35), (.73, .9), (.74, 1.30), (.735, 1.335), (.70, 1.335), (.69, 1.28), (.68, .9), (.66, .3), (.55, .1)]), n=96); lathe('coffee', [(.685, 1.12), (.68, 1.121)], n=64)
p = None
for i in range(25): t = i / 24 * pi; q = (-.70 - sin(t) * .42, 0, .68 + cos(t) * .38); (rod('ceramic', p, q, .085, 16) if p else None); p = q
OFF = [0, 0, 0, 0.]
for k in list(L): obj('mug_' + k, L[k].v, L[k].f, M[k], L[k].sm)
L.clear()
# 탁자 위 전구 줄
wire = Mat('wire'); wire.set(Base_Color=(.05, .03, .015, 1), Roughness=.4, Metallic=.6); M['wire'] = wire.m; p = None
for i in range(150):
    t = i / 149; q = (-5 + 10.5 * t, 2.35 + .75 * sin(t * 9) + .25 * sin(t * 23), .03 + .05 * abs(sin(t * 31)))
    if p: rod('wire', p, q, .008, 6)
    if i % 5 == 0: ball('bulb', q[0], q[1], q[2] + .045, .034, .034, .05, 12)
    p = q
for k in list(L): obj('string_' + k, L[k].v, L[k].f, M[k], L[k].sm)
L.clear()

# ---------------------------------------------------------------- 창문과 바깥
WY = 7.2; wd = Mat('frame'); wd.set(Base_Color=(.10, .055, .03, 1), Roughness=.5); M['frame'] = wd.m; wl = Mat('wall'); wl.set(Base_Color=(.20, .14, .10, 1), Roughness=.9, Normal=wl.bump(wl.noise(wl.coord(), 3, 6), .05, .4)); M['wall'] = wl.m
for x in (-6.2, -1.9, 2.4, 6.7): box('frame', x, WY, .3, .22, .25, 9)
box('frame', 0, WY, 5.3, 14, .22, .18); box('frame', 0, WY - .2, .05, 15, .7, .35); box('wall', -11, WY, -3, 9.4, .4, 14); box('wall', 11.6, WY, -3, 9.4, .4, 14)
for k in list(L): obj('win_' + k, L[k].v, L[k].f, M[k], False)
L.clear()
sk = Mat('dusk'); c = sk.add('TexCoord'); sep = sk.add('SeparateXYZ'); sk.link(c.outputs['Generated'], sep.inputs[0]); col = sk.ramp(sep.outputs[2], (.0, (.055, .045, .075)), (.30, (.42, .20, .15)), (.42, (.34, .25, .32)), (.65, (.085, .14, .30)), (1., (.02, .05, .15)))
em = sk.add('Emission', Strength=1.15); sk.link(col, em.inputs[0]); sk.link(em.outputs[0], sk.o.inputs[0]); o = obj('sky', [(-60, 0, -14), (60, 0, -14), (60, 0, 34), (-60, 0, 34)], [(0, 1, 2, 3)], sk.m); o.location.y = 62
for i, (c, s) in enumerate((((1, .42, .10), 5.), ((1, .62, .26), 4.5), ((1, .10, .04), 5.), ((.22, .50, 1), 3.2), ((1., .82, .58), 4.))): emit('city%d' % i, c, s)
for i in range(330):
    d = R(24, 58); x = R(-.52, .52) * (d + 10); z = -1.2 - abs(random.gauss(0, 1.)) + (d - 20) * .05 + random.random() ** 3 * 5.5; r = R(.05, .11) * d / 34; ball('city%d' % random.choice((0, 0, 0, 1, 1, 2, 3, 4)), x, d, z, r, n=10)
for i in range(26):
    d = R(40, 58); x = R(-34, 34); h = R(1, 8); box('dark', x, d, -14, R(2, 5), 2, 13 + h)
M['dark'] = M['dark']
for k in list(L): obj('out_' + k, L[k].v, L[k].f, M[k], True if 'city' in k else False)
L.clear()

# ---------------------------------------------------------------- 조명
wn = bpy.data.worlds.new('w'); sc.world = wn; wn.use_nodes = True; N = wn.node_tree; bg = N.nodes.get('Background') or N.nodes.new('ShaderNodeBackground')
h = [p for p in glob.glob(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'studiolights', 'world', '*')) if 'interior' in p.lower()]
if h:
    e = N.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(h[0]); mp = N.nodes.new('ShaderNodeMapping'); tc = N.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = math.radians(float(OPT.get('env', 200))); N.links.new(tc.outputs['Generated'], mp.inputs[0]); N.links.new(mp.outputs[0], e.inputs[0]); N.links.new(e.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = float(OPT.get('envs', .30))
def area(loc, tgt, w, h, c, p, cam=False, gloss=True):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.color = c; l.energy = p; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; o.visible_transmission = False; o.visible_glossy = gloss; return o
area((5.2, -3.4, 5.4), (0, 0, .8), 2.0, 2.6, (1, .74, .48), 330, gloss=False); area((-3.6, 6.4, 4.6), (0, 0, .9), 5, 4, (.50, .68, 1.), 420, gloss=False); area((-6.5, -4, 3.2), (0, 0, 1), 1.6, 3.2, (.72, .82, 1.), 70)

# ---------------------------------------------------------------- 카메라와 렌더
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_width = 36; cd.dof.use_dof = True; cd.dof.aperture_blades = 9; cd.dof.aperture_rotation = .3
if OPT.get('cam') == 'close': loc, tgt, cd.lens, foc, cd.dof.aperture_fstop = Vector((-1.05, -6.2, 2.25)), Vector((.0, 0, 1.0)), 95, None, .62
else: loc, tgt, cd.lens, foc, cd.dof.aperture_fstop = Vector((-1.15, -10.4, 3.25)), Vector((.20, 0, 1.12)), 90, None, .36
cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = (Vector((0, -.14, 1.05)) - loc).length
sc.render.engine = 'CYCLES'; C = sc.cycles; pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
for d in pf.devices: d.use = d.type == 'OPTIX'
C.device = 'GPU'; C.samples = SPP; C.use_adaptive_sampling = True; C.adaptive_threshold = float(OPT.get('th', .012)); C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.max_bounces = 14; C.transmission_bounces = 12; C.transparent_max_bounces = 16; C.sample_clamp_indirect = 8; C.blur_glossy = .3
if 'crop' in OPT:
    x0, y0, x1, y1 = map(float, OPT['crop'].split(',')); sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0, x1, 1 - y1, 1 - y0
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as x: print(x)
sc.view_settings.exposure = float(OPT.get('ev', .35)); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = OUT
if 'save' in OPT: bpy.ops.wm.save_as_mainfile(filepath=OPT['save'])
import time; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SECONDS', round(time.time() - t, 1))
