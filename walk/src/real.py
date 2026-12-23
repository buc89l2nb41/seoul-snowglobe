"""광장을 사진처럼: plaza.py의 형태를 가져와 실제 재질, 발자국 난 눈, 바늘잎 나무를 입혀 Cycles로 그린다.
blender -b -P src/real.py -- shot=이름:x,y,z,tx,ty,tz,렌즈/... spp=64 res=960x540 ev=0"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/plaza.py', encoding='utf8').read()
src = src[:src.index('# ---------------------------------------------------------------- Blender 메시, 빛, 굽기')]
a = src.index('# ---------------------------------------------------------------- 사람과 비둘기'); b = src.index('# ---------------------------------------------------------------- 남산타워'); src = src[:a] + src[b:]   # 사람은 뺀다
src = src.replace(', .3, .05, .008); x += w', ', .07, .05, .008); x += w').replace("grid('snow', np.stack([X, Y, Z], -1), keep=~hole)", 'pass')
# 해태 대신 드므(궁궐 앞 쇠물독): 받침돌은 그대로 쓴다
a = src.index("    M = place(x, y, 1.39, rz, 1.18)"); b = src.index("for s in (-1, 1): haetae("); src = src.replace("ball('snow', x, y, z + 3.10, .085, .085, .075, 12)", "ball('snow', x, y, z + 3.075, .066, .062, .050, 24, bump=.45, s=5)"); a = src.index('    M = place(x, y, 1.39, rz, 1.18)'); b = src.index('for s in (-1, 1): haetae('); src = src[:a] + '''    pr = [(.36, 0), (.40, .02), (.41, .07), (.50, .16), (.66, .34), (.76, .54), (.80, .70), (.81, .78), (.90, .80), (.915, .83), (.90, .86), (.82, .865), (.775, .84), (.76, .74)]; lathe('iron', pr, x, y, 1.38, 96, (.05, .045, .042), wob=lambda a, h: 1 + .004 * vn(a * 3, h * 9))
    for h_, w_ in ((.60, .012), (.66, .008), (.30, .008)): q = np.interp(h_, [v[1] for v in pr[:8]], [v[0] for v in pr[:8]]); lathe('iron', [(q - .01, h_ - .02), (q + w_, h_ - .008), (q + w_, h_ + .008), (q, h_ + .02)], x, y, 1.38, 96)
    for i in range(4):
        t = i * pi / 2 + .5; c_ = A(x + cos(t) * .80, y + sin(t) * .80, 1.93); e_ = A(-sin(t), cos(t), 0); P_ = [c_ + e_ * .13 * cos(v) + A(cos(t), sin(t), 0) * (.035 + .05 * sin(v)) + A(0, 0, -.13 * sin(v)) for v in np.linspace(0, pi, 12)]
        for a_, b_ in zip(P_, P_[1:]): rod('iron', a_, b_, .017, 10)
    q_, t_ = np.meshgrid(np.linspace(0, .77, 40), np.linspace(0, TAU, 97)); hh = 1.38 + .80 + .13 * (1 - (q_ / .77) ** 2) + .035 * fbm(q_ * np.cos(t_) * 3 + x, q_ * np.sin(t_) * 3, 5) * sm(.77, .5, q_); grid('snow', np.stack([x + q_ * np.cos(t_), y + q_ * np.sin(t_), hh], -1))
    U, V = np.meshgrid(np.linspace(-.97, .97, 70), np.linspace(-.97, .97, 70)); rr_ = np.hypot(U, V); th = (.075 + .05 * fbm(U * 2.2 + x, V * 2.2, 8) + .012 * vn(U * 14, V * 14)) * sm(.97, .88, np.maximum(np.abs(U), np.abs(V))) * (1 - .5 * np.exp(-((rr_ - .5) / .12) ** 2)); grid('snow', np.stack([x + U, y + V, 1.385 + th - .012], -1))
''' + src[b:]
__file__ = HERE + '/plaza.py'; exec(compile(src, 'plaza.py', 'exec'))

# ---------------------------------------------------------------- 고운 눈밭과 발자국
snow0 = snow
def fine(x, y):
    h = snow0(x, y); wob = .55 * fbm(y * .35, x * .2, 3) + .22 * vn(x * 1.7, y * 1.7, 5); edge = np.exp(-((np.abs(x) + wob - 2.9) / .55) ** 2) * (np.abs(y) > 5); near = np.maximum(0, 1 - np.maximum(np.abs(x) - 12, 0) / 8)
    return h + near * (.030 * fbm(x * 2.6, y * 2.6, 31, 3) + .022 * (1 - np.abs(fbm(x * 1.5 + .4 * y, y * .55, 41, 3))) ** 3 + .010 * vn(x * 11, y * 11, 34) + .004 * vn(x * 29, y * 29, 35)) + edge * .05 * np.maximum(0, fbm(x * 6, y * 6, 36, 3))
gx = axis((-75, -26, 2.), (-26, -10, .12), (-10, 10, .035), (10, 26, .12), (26, 96, 2.)); gy = axis((-60, -36, 1.8), (-36, -32, .12), (-32, 14, .04), (14, 26, .09), (26, 125, 2.4)); X, Y = np.meshgrid(gx, gy); Z = fine(X, Y)
rs = random.Random(3)
def foot(x, y, a, s, d=.075):
    i0, i1 = np.searchsorted(gx, (x - .3, x + .3)); j0, j1 = np.searchsorted(gy, (y - .3, y + .3))
    if i1 - i0 < 3 or j1 - j0 < 3: return
    u, v = X[j0:j1, i0:i1] - x, Y[j0:j1, i0:i1] - y; c, q = cos(a), sin(a); f, l = u * c + v * q, (-u * q + v * c) * s; w = np.interp(f, (-.14, -.08, 0, .08, .15), (.036, .040, .034, .050, .034)); r = np.maximum(np.abs(l - .008 * np.sin(f * 12)) - w, np.abs(f) - .125 + .5 * np.maximum(0, np.abs(l) - .02)); k = 1 - sm(-.012, .014, r); rim = np.exp(-((r - .03) / .022) ** 2) * (.012 + .012 * vn(u * 40 + x, v * 40 + y)); z = Z[j0:j1, i0:i1]; dd = d * (.8 + .35 * sm(-.05, .13, np.abs(f))); g0 = np.maximum(z - dd, -.01 + .01 * vn(u * 30, v * 30)); Z[j0:j1, i0:i1] = z * (1 - k) + np.minimum(z, g0) * k + rim * (z > .04)
def trail(x, y, a, n, turn=.05):
    s = 1
    for i in range(n):
        a += rs.gauss(0, turn); st = rs.uniform(.62, .74); x += cos(a) * st; y += sin(a) * st; s = -s; px, py = x - sin(a) * .1 * s, y + cos(a) * .1 * s
        if abs(px) < 22 and -32 < py < 22 and not (abs(px) < 13.5 and abs(py) < 5.6) and math.hypot(abs(px) - 8.6, py + 14.2) > 1.5: foot(px, py, a + rs.gauss(.06 * -s, .06), s, rs.uniform(.05, .10))
for q in ((-3, -27, 2.5, 22), (3, -26, .9, 26), (3.2, -19, .5, 9), (4.4, -12, -1.2, 20), (-3, -20, 2.2, 10), (-3.4, -11.5, 3.7, 12), (-7, -11, -1.5, 24), (6.9, -10, -1.6, 22), (2.8, -30, .3, 18), (-9.6, -17, 1.1, 8), (9.7, -17, 1.9, 9), (-2.9, 9, 1.9, 15), (3, 10, .8, 14), (6, 19, 3.3, 14), (-11, -28, .25, 14), (2.6, -13, .9, 8), (-2.6, -16, 2.75, 9), (-2.4, -24, 1.75, 16), (2.5, -23, 1.45, 18)): trail(*q)
hole = (np.abs(X) < 12.6) & (np.abs(Y) < 4.6); hole &= ~np.any([np.abs(X - c) < r + .5 for c, r, h in DOORS], 0); hole |= (np.abs(X) < 2.6) & (Z < -.045); grid('ground', np.stack([X, Y, Z], -1), keep=~hole)

# ---------------------------------------------------------------- 재질
class S_:
    """셰이더 노드를 식처럼 쓴다"""
    T = None
    def __init__(s, k): s.k = k
    @staticmethod
    def math(op, *a, clamp=False):
        n = S_.T.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; [S_.put(n.inputs[i], v) for i, v in enumerate(a)]; return S_(n.outputs[0])
    @staticmethod
    def put(i, v):
        if isinstance(v, S_): S_.T.links.new(v.k, i)
        elif v is not None: i.default_value = v
    def __add__(s, o): return S_.math('ADD', s, o)
    __radd__ = __add__
    def __mul__(s, o): return S_.math('MULTIPLY', s, o)
    __rmul__ = __mul__
    def __sub__(s, o): return S_.math('SUBTRACT', s, o)
    def __rsub__(s, o): return S_.math('SUBTRACT', o, s)
def N(t, **k):
    n = S_.T.nodes.new('ShaderNode' + t); [setattr(n, a, b) for a, b in k.items()]; return n
def ss(a, b, v):
    n = N('MapRange', interpolation_type='SMOOTHSTEP'); S_.put(n.inputs[0], v); n.inputs[1].default_value = a; n.inputs[2].default_value = b
    if a > b: n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = b, a, 1, 0
    return S_(n.outputs[0])
def pos(sx=1, sy=1, sz=1):
    m = N('Mapping'); S_.T.links.new(N('NewGeometry').outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (sx, sy, sz); return S_(m.outputs[0])
def noise(v, sc, d=4., r=.55): n = N('TexNoise'); S_.put(n.inputs['Vector'], v); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; return S_(n.outputs[0])
def cell(v, sc, out='Color', feat='F1'): n = N('TexVoronoi', feature=feat); S_.put(n.inputs['Vector'], v); n.inputs['Scale'].default_value = sc; o = S_(n.outputs[out]); return sep(o)[0] if out == 'Color' else o
def sep(v): n = N('SeparateXYZ'); S_.put(n.inputs[0], v); return [S_(o) for o in n.outputs]
def mix(f, a, b, mode='MIX'):
    n = N('Mix', data_type='RGBA', blend_type=mode); S_.put(n.inputs[0], f); [S_.put(n.inputs[i], (*v, 1) if isinstance(v, tuple) else v) for i, v in ((6, a), (7, b))]; return S_(n.outputs[2])
def scale(c, f): n = N('VectorMath', operation='SCALE'); S_.put(n.inputs[0], c); S_.put(n.inputs['Scale'], f); return S_(n.outputs[0])
def attr(k, out=0): return S_(N('Attribute', attribute_name=k).outputs[out])
def bump(h, dist=1., st=1.): n = N('Bump'); S_.put(n.inputs['Height'], h); n.inputs['Distance'].default_value = dist; S_.put(n.inputs['Strength'], st); return S_(n.outputs[0])
def material(name, fn):
    m = bpy.data.materials.new(name); m.use_nodes = True; S_.T = m.node_tree; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for k, v in fn().items(): S_.put(b.inputs[k], (*v, 1) if isinstance(v, tuple) and len(v) == 3 and 'Radius' not in k else v)
    return m
SNOWC = (.80, .84, .90)
def m_stone():
    p = pos(); x, y, z = sep(p); nz = sep(S_(N('NewGeometry').outputs['Normal']))[2]; big, mid = noise(p, .55, 3), noise(p, 3.2, 6, .6); g = cell(p, 210); g2 = cell(p, 95); fine_ = noise(p, 60, 5, .7)
    base = scale(mix(.5, attr('tint'), (.9, .9, .9)), 1.); c = mix(1., base, mix(ss(.35, .65, big), (.25, .222, .192), (.36, .345, .325)), 'MULTIPLY'); c = scale(c, (.45 + 1.1 * mid) * (.72 + .56 * noise(p, 1.3, 3)))
    c = mix(ss(.16, .10, g) * .65, c, (.045, .042, .042)); c = mix(ss(.80, .90, g) * .5, c, (.60, .57, .53)); c = mix(ss(.86, .92, g2) * .25, c, (.42, .30, .23))
    st = noise(pos(3.2, 3.2, .16), 1., 5, .6); side = ss(.5, .2, nz); c = scale(c, 1 - side * ss(.50, .72, st) * .62); c = mix(side * ss(.62, .75, noise(p, 1.7, 6, .7)) * .5, c, (.10, .105, .075)); c = scale(c, 1 - .45 * side * ss(.9, .0, z + .6 * mid))
    # 바닥: 젖은 돌, 얇은 물, 밟힌 눈
    gr = ss(.16, .13, z) * ss(.45, .8, nz); sd = attr('sd', 2); wet = ss(.40, .56, noise(p, .75, 4)); pud = ss(.555, .60, noise(p, .62, 3, .5) + ss(.012, -.014, z) * .10) * gr * ss(-.034, -.022, z); c = mix(gr, c, scale(c, .80 - .42 * wet)); c = mix(pud * .6, c, (.018, .016, .014))
    cov = ss(.007, -.003, sd + .05 * (noise(p, 9, 8, .72) - .5) + .035 * (fine_ - .5)) * gr; dust = gr * ss(.60, .66, noise(p, 3.6, 9, .80) + .22 * (fine_ - .5) + .10 * (g - .5)) * (1 - pud) * .85; up = ss(.55, .85, nz + .55 * (noise(p, 7, 6, .7) - .5)) * (1 - gr) * ss(.2, .5, z); jn = ss(-.022, -.036, z) * gr * (.35 + .6 * mid); sn = S_.math('MAXIMUM', S_.math('MAXIMUM', S_.math('MAXIMUM', cov, dust), up), jn)
    c = mix(sn, c, mix(gr * .40, SNOWC, (.45, .45, .46))); r = mix(gr, .82 + 0 * z, .62 - .30 * wet); r = sep(r)[0] * (1 - pud) + .035 * pud; r = r * (1 - sn) + .7 * sn
    h = noise(p, 13, 8, .62) * .011 + noise(p, 48, 4, .6) * .0035 + g * .0006 - ss(.62, .72, noise(p, 24, 3)) * .003 + sn * .006 + sn * fine_ * .006
    return {'Base Color': c, 'Roughness': r, 'Normal': bump(h, 1., 1 - pud * .97), 'Specular IOR Level': .5}
def m_snow(dirt=True):
    p = pos(); f = noise(p, 85, 6, .75); g = cell(p, 420); m = noise(p, 14, 5, .6); c = scale(S_mix := mix(m, (.78, .82, .88), (.86, .89, .94)), .92 + .12 * f); r = {}
    if dirt: d = attr('dirt', 2); k = d * ss(.36, .66, noise(p, 3.5, 7, .72)); c = mix(k * .42, c, (.27, .255, .24)); r = {'Roughness': .72 - .28 * k}
    else: r = {'Roughness': .7}
    return {'Base Color': c, 'Normal': bump(f * .008 + g * .0022 + m * .012, 1., .9), 'Subsurface Weight': .35, 'Subsurface Radius': (.5, .75, 1.), 'Subsurface Scale': .03, 'Specular IOR Level': .35, **r}
def m_wood():
    p = pos(); n = noise(p, 2.4, 5); w = noise(p, 30, 6, .7); c = scale(attr('tint'), (.24 + .62 * n) * (.6 + .7 * noise(pos(38, 38, 2.2), 1., 5, .7))); wear = ss(.64, .74, noise(p, 11, 8, .72)); c = mix(wear * .45, c, (.16, .125, .09)); nz = sep(S_(N('NewGeometry').outputs['Normal']))[2]; up = ss(.6, .9, nz + .5 * (noise(p, 8, 5) - .5)) * ss(4., 3., sep(p)[2]); c = mix(up, c, SNOWC); return {'Base Color': c, 'Roughness': .42 + .35 * w, 'Normal': bump(w * .0035 + n * .004 - wear * .0012, 1.)}
def m_tile():
    p = pos(); n = noise(p, 3.5, 6, .65); c = scale(attr('tint'), .35 + 1.0 * n); nz = sep(S_(N('NewGeometry').outputs['Normal']))[2]; fr = ss(.55, .95, nz + .9 * (noise(p, 5, 7, .7) - .5)); c = mix(fr * .85, c, SNOWC); return {'Base Color': c, 'Roughness': .55 + .3 * n, 'Normal': bump(noise(p, 40, 5, .6) * .004 + fr * .006, 1.)}
def m_metal(): p = pos(); n = noise(p, 18, 6, .7); return {'Base Color': scale(attr('tint'), .55 + .8 * n), 'Metallic': 1., 'Roughness': .28 + .4 * n, 'Normal': bump(n * .002, 1.)}
def m_iron():
    p = pos(); n = noise(p, 6, 8, .7); ru = ss(.52, .72, noise(p, 9, 8, .75)); nz = sep(S_(N('NewGeometry').outputs['Normal']))[2]; fr = ss(.7, 1., nz + .5 * (noise(p, 14, 6) - .5)); return {'Base Color': mix(fr, mix(ru, (.045, .042, .040), (.13, .060, .030)), SNOWC), 'Metallic': .75 * (1 - ru) * (1 - fr), 'Roughness': .38 + .4 * ru + .15 * n, 'Normal': bump(n * .006 + noise(p, 70, 4) * .0016, 1.)}
def m_cloth(): return {'Base Color': attr('tint'), 'Roughness': .9}
def m_win():
    p = pos(); x, y, z = sep(p); v = noise(pos(.55, .55, .1), 1., 1); f = noise(pos(40, 40, 7), 1., 5, .7); blot = noise(p, 1.6, 4); e = (.25 + 1.5 * ss(.28, .72, v)) * (.62 + .5 * blot) * (.86 + .28 * f); return {'Base Color': (.5, .42, .3), 'Emission Color': (1., .43, .12), 'Emission Strength': e * .42, 'Roughness': .9}
def m_lan():
    p = pos(); x, y, z = sep(p); f = noise(pos(160, 160, 22), 1., 4, .6); fold = noise(pos(26, 26, 1.2), 1., 3); face = S_.math('POWER', 1 - S_(N('LayerWeight').outputs['Facing']), 1.1); return {'Base Color': scale(attr('tint'), .5), 'Emission Color': mix(face * .10, S_.math('POWER', 1., 1.) and mix(1., attr('tint'), (1., .55, .55), 'MULTIPLY'), (1., .36, .08)), 'Emission Strength': (.10 + .46 * face) * (.72 + .5 * fold) * (.85 + .3 * f), 'Roughness': .55, 'Normal': bump(fold * .01 + f * .001, 1.)}
def m_needle(): r = S_(N('ObjectInfo').outputs['Random']); return {'Base Color': mix(r, (.012, .030, .018), (.030, .052, .024)), 'Roughness': .5, 'Specular IOR Level': .35}
def m_bark(): p = pos(1, 1, .25); n = noise(p, 24, 8, .7); return {'Base Color': mix(n, (.025, .017, .012), (.12, .085, .06)), 'Roughness': .95, 'Normal': bump(n * .03, 1.)}
def m_plaster(): return {'Base Color': attr('tint'), 'Roughness': .7}
def m_beacon(): return {'Emission Color': (1., .06, .04), 'Emission Strength': 14.}
MT = {k: material(k, f) for k, f in dict(stone=m_stone, ground=m_snow, snow=lambda: m_snow(False), wood=m_wood, tile=m_tile, metal=m_metal, iron=m_iron, cloth=m_cloth, win=m_win, lan=m_lan, needle=m_needle, bark=m_bark, plaster=m_plaster, beacon=m_beacon).items()}

# ---------------------------------------------------------------- 메시
def build(k, parts, link=True, extra=None):
    o = 0; T = []
    for q in parts: T.append(q[3] + o); o += len(q[0])
    P, t, T = np.concatenate([q[0] for q in parts]), np.concatenate([q[2] for q in parts]), np.concatenate(T); m = bpy.data.meshes.new(k); m.vertices.add(len(P)); m.vertices.foreach_set('co', P.astype(np.float32).ravel()); m.loops.add(T.size); m.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); m.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); m.update(); a = m.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([t, np.ones((len(t), 1))], 1).astype(np.float32).ravel())
    if extra: nm, v = extra(P); a = m.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
    m.materials.append(MT.get(k, MT['stone'])); b = bpy.data.objects.new(k, m)
    if link: sc.collection.objects.link(b)
    return b
def ex_sd(P): return 'sd', np.where(P[:, 2] < .16, P[:, 2] - fine(P[:, 0], P[:, 1]), 1.)
def ex_dirt(P): x, y = P[:, 0], P[:, 1]; ax = np.abs(x); return 'dirt', np.clip(sm(4.2, 2.6, ax) + sm(9.6, 8.2, ax) * sm(11.2, 9.2, np.abs(y)) * (np.abs(y) < 11.5), 0, 1) * (P[:, 2] < 1)
for k, v in G.items(): b = build(k, v, extra={'stone': ex_sd, 'ground': ex_dirt}.get(k)); print('OBJ', k, len(b.data.vertices)); (k == 'lan' and (setattr(b, 'visible_shadow', False), setattr(b, 'visible_diffuse', False)))

# ---------------------------------------------------------------- 바늘잎 나무
rn = np.random.default_rng(5)
def strip(C, D, L, w, dirs):                              # 바늘잎: 밑동 C에서 dirs로 L만큼, 가는 삼각형
    side = np.cross(dirs, rn.normal(size=dirs.shape)); side /= np.linalg.norm(side, axis=1)[:, None]; P = np.stack([C - side * w, C + side * w, C + dirs * L[:, None]], 1).reshape(-1, 3); return P, np.arange(len(P)).reshape(-1, 3)
def spray(seed):
    """1m 가지 하나: 곁가지, 바늘잎, 위에 얹힌 눈"""
    segs = []; f = lambda t: np.stack([t, .04 * np.sin(t * 3 + seed), -.16 * t ** 2], -1); t = np.linspace(0, 1, 12); segs.append(f(t))
    for i in range(26):
        t0 = .10 + .87 * i / 26; s = 1 if i % 2 else -1; L = (.36 * (1 - t0) ** .8 + .07) * rn.uniform(.75, 1.15); a = s * rn.uniform(.75, 1.0); q = np.linspace(0, L, 7); segs.append(f(np.array([t0])) + np.stack([q * cos(a), q * sin(a), -.10 * q - .45 * q ** 2 + rn.normal(0, .008) * q / L], -1))
    nP, nT, sP, sT, bP, bT = [], [], [], [], [], []; o = so = bo = 0
    for j, S in enumerate(segs):
        l = np.linalg.norm(np.diff(S, axis=0), axis=1).sum(); n = int(l * 900); u = rn.uniform(0, 1, n) * (len(S) - 1); i = np.minimum(u.astype(int), len(S) - 2); C = S[i] + (S[i + 1] - S[i]) * (u - i)[:, None]; D = S[i + 1] - S[i]; D /= np.linalg.norm(D, axis=1)[:, None]; r = rn.normal(size=(n, 3)); r -= (r * D).sum(1)[:, None] * D; r /= np.linalg.norm(r, axis=1)[:, None]; d = D * rn.uniform(.5, .9, n)[:, None] + r; d /= np.linalg.norm(d, axis=1)[:, None]; P, T = strip(C, D, rn.uniform(.018, .030, n), .0014, d); nP.append(P); nT.append(T + o); o += len(P)
        w0 = .007 if j == 0 else .003; m = len(S); an = np.arange(4) / 4 * TAU; P = (S[:, None] + np.stack([0 * an, np.cos(an), np.sin(an)], -1)[None] * w0).reshape(-1, 3); F = quads(4, m, True); bP.append(P); bT.append(np.concatenate([F[:, :3], F[:, (0, 2, 3)]]) + bo); bo += len(P)
        # 눈: 울퉁불퉁한 납작한 띠
        nn = max(8, int(l / .009)); q = np.linspace(.04, 1, nn) * (len(S) - 1); i = np.minimum(q.astype(int), len(S) - 2); C = S[i] + (S[i + 1] - S[i]) * (q - i)[:, None]; D = S[-1] - S[0]; D /= np.linalg.norm(D); sd = np.cross(A(0, 0, 1), D); sd /= np.linalg.norm(sd); ph = rn.uniform(0, 99); W = np.maximum(0, .95 + 1.0 * vn(np.arange(nn) * .16 + ph, 0 * q + j) + .35 * vn(np.arange(nn) * .5 + ph, 0 * q)) * (.021 if j else .026) * np.sin(np.linspace(.15, pi, nn)) ** .5; an = np.linspace(0, TAU, 9)[:-1]; wb = 1 + .35 * vn(np.arange(nn)[:, None] * .7 + ph, an[None] * 1.5); P = (C[:, None] + sd[None, None] * (np.cos(an)[None] * W[:, None] * wb)[..., None] + A(0, 0, 1)[None, None] * (np.maximum(np.sin(an), -.25)[None] * W[:, None] * .75 * wb + .006)[..., None]).reshape(-1, 3); F = quads(8, nn, True); sP.append(P); sT.append(np.concatenate([F[:, :3], F[:, (0, 2, 3)]]) + so); so += len(P)
    me_ = bpy.data.meshes.new('spray'); P = np.concatenate(nP + bP + sP); T = np.concatenate([np.concatenate(nT), np.concatenate(bT) + o, np.concatenate(sT) + o + bo]); mi = np.concatenate([np.zeros(sum(map(len, nT)), int), np.ones(sum(map(len, bT)), int), np.full(sum(map(len, sT)), 2)]); me_.vertices.add(len(P)); me_.vertices.foreach_set('co', P.astype(np.float32).ravel()); me_.loops.add(T.size); me_.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me_.polygons.add(len(T)); me_.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); [me_.materials.append(MT[k]) for k in ('needle', 'bark', 'snow')]; me_.polygons.foreach_set('material_index', mi.astype(np.int32)); me_.polygons.foreach_set('use_smooth', mi > 1); me_.update(); return me_
SP = [spray(i) for i in range(4)]; print('SPRAY', len(SP[0].polygons))
from mathutils import Matrix, Euler
def tree_col(v, h, dense):
    col = bpy.data.collections.new(f'tree{v}'); m = bpy.data.meshes.new('tr'); n = 10; zz = np.linspace(0, h, 24); P = [((.021 * h * (1 - z / h) ** .9 + .008) * cos(i / n * TAU), (.021 * h * (1 - z / h) ** .9 + .008) * sin(i / n * TAU), z) for z in zz for i in range(n)]; m.from_pydata(P, [], quads(n, 24, True).tolist()); m.materials.append(MT['bark']); col.objects.link(bpy.data.objects.new('tr', m)); z = .07 * h; k = 0
    while z < h * .985:
        t = z / h; Lb = (.235 * h * (1 - t) ** .80 + .10) ; nb = max(4, int((9 if dense else 8) * (1 - t) ** .4 + 1)); a0 = rn.uniform(0, TAU)
        for i in range(nb):
            az = a0 + i / nb * TAU + rn.normal(0, .15); L = Lb * rn.uniform(.55, 1.12); dr = -.24 + .75 * t + rn.normal(0, .07); scl = .66 if dense else 1.05; step = .27 * scl; q = .12 if L > .5 else 0.; cA = Matrix.Translation((0, 0, z + rn.normal(0, .05))) @ Matrix.Rotation(az, 4, 'Z')
            while True:                                   # 큰 가지를 따라 잔가지를 엇갈려 단다
                last = q + scl * .8 >= L; s_ = min(scl, max(.22, L - q)) if last else scl * rn.uniform(.75, 1.05) * min(1, .45 + (L - q) / max(L, .1)); p_ = Vector((q, 0, q * dr - .055 * q * q))
                for sg in ((0,) if last else (-1, 1)): o = bpy.data.objects.new('s', SP[rn.integers(4)]); o.matrix_local = cA @ Matrix.Translation(p_) @ Euler((rn.normal(0, .25), -math.atan(dr - .11 * q) + rn.normal(0, .06), sg * rn.uniform(.55, .85))).to_matrix().to_4x4() @ Matrix.Scale(s_, 4); col.objects.link(o); k += 1
                if last: break
                q += step
        z += (.20 if dense else .34) * rn.uniform(.8, 1.2) * (1.05 - .45 * t)
    print('TREE', v, h, k); return col
NEAR = [tree_col(v, 8., True) for v in range(3)]; FAR = [tree_col(v + 3, 8., False) for v in range(2)]
for i, (x, y, z, h, r, v) in enumerate(TREE): o = bpy.data.objects.new('T', None); o.instance_type = 'COLLECTION'; o.instance_collection = NEAR[v] if i < 31 else FAR[v % 2]; o.location = (x, y, z); o.rotation_euler = (0, 0, r); o.scale = (h / 8,) * 3; sc.collection.objects.link(o)

# ---------------------------------------------------------------- 빛, 하늘, 그리기
for l in LAMP: d = bpy.data.lights.new('l', 'POINT'); d.energy = l['w'] * .85; d.color = (1., .56, .25); d.shadow_soft_size = l['r']; b = bpy.data.objects.new('l', d); b.location = l['p']; sc.collection.objects.link(b); b.visible_glossy = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N_ = w.node_tree; bg = next(n for n in N_.nodes if n.type == 'BACKGROUND'); e = N_.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.abspath('src/dusk.hdr')); N_.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(OPT.get('sky', .46))
sc.render.engine = 'CYCLES'; C = sc.cycles; pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
for d in pf.devices: d.use = d.type == 'OPTIX'
C.device = 'GPU'; C.max_bounces = 5; C.diffuse_bounces = 3; C.glossy_bounces = 3; C.sample_clamp_indirect = 4; C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.denoising_use_gpu = True; C.samples = int(OPT.get('spp', 64)); C.use_adaptive_sampling = True; C.adaptive_threshold = .02; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(OPT.get('ev', 1.5)); sc.render.use_persistent_data = True
if 'shot' in OPT:
    sc.render.resolution_x, sc.render.resolution_y = map(int, OPT.get('res', '960x540').split('x')); cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 500
    for q in OPT['shot'].split('/'): nm, v = q.split(':'); v = [float(i) for i in v.split(',')]; cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); cd.lens = v[6]; sc.render.filepath = os.path.abspath(f'test/{nm}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True); print('SHOT', nm, round(time.time() - t0, 1), flush=True)

# ---------------------------------------------------------------- 걷기용: 360도 장면과 입체
def nodes():
    L = []; f = lambda x, y: L.append((round(x, 2), round(y, 2)))
    for j in range(9):
        y = -27.2 + j * 2.45
        for i in range(-2, 3 + (j % 2)): f((i - .5 * (j % 2)) * 2.6, y)
    for y in (-5.2, -2.6, 0, 2.6, 5.2): f(0, y); f(-7.4, y); f(7.4, y)
    for y in (-7.4,): f(-7.4, y - .4); f(7.4, y - .4)
    for j in range(5):
        y = 7.7 + j * 2.5
        for i in range(-2, 3 + (j % 2)): f((i - .5 * (j % 2)) * 2.6, y)
    ob = [(s * 3.9, y) for s in (-1, 1) for y in (-9.4, -16.6, -23.8, 11.5)]
    out = []
    for x, y in L:
        for a, b in ob:
            d = math.hypot(x - a, y - b)
            if d < .9: x, y = (a + (x - a) / max(d, .01) * .9, b + (y - b) / max(d, .01) * .9) if d > .05 else (a - .9 * math.copysign(1, a), b)
        out.append((round(x, 2), round(y, 2)))
    return out
def read_depth(oiio, p):
    f = oiio.ImageInput.open(p); k = 0
    while f.seek_subimage(k, 0):
        q = f.spec(); c = [i for i, n in enumerate(q.channelnames) if 'Depth' in n or q.getattribute('name') and 'Depth' in q.getattribute('name')]
        if c: d = np.array(f.read_image(k, 0, c[0], c[0] + 1, 'float')).reshape(q.height, q.width); f.close(); return d
        k += 1
    raise RuntimeError('깊이 없음')
ND = nodes(); eye = lambda x, y: max(float(fine(x, y)), 0. if abs(x) < 3 or abs(y) < 9.6 and abs(x) < 9.2 else -9) + 1.62
if 'export' in OPT:
    import struct
    keepk = [k for k in G if k not in ('ground',)]; Ps, Ts = [], []; o = 0
    for k in keepk:
        for P, _, _, T in G[k]:
            if k == 'stone' and P[:, 2].max() < .09: continue
            Ps.append(P); Ts.append(T + o); o += len(P)
    ax_, ay_ = axis((-75, -26, 2.), (-26, -9, .25), (-9, 9, .10), (9, 26, .25), (26, 96, 2.)), axis((-60, -36, 1.8), (-36, 22, .12), (22, 26, .25), (26, 125, 2.4)); XX, YY = np.meshgrid(ax_, ay_); ii = np.clip(np.searchsorted(gx, XX), 0, len(gx) - 1); jj = np.clip(np.searchsorted(gy, YY), 0, len(gy) - 1); ZZ = Z[jj, ii]; fl = (np.abs(XX) < 3.6) & (YY > -33) & (YY < 21) | (np.abs(np.abs(XX) - 7.4) < 1.8) & (np.abs(YY) < 9.5) | (np.abs(XX) < 6) & (np.abs(np.abs(YY) - 9.2) < .95); ZZ = np.where(fl, np.maximum(ZZ, .0), ZZ); F = quads(len(ax_), len(ay_)); Ps.append(np.stack([XX, YY, ZZ], -1).reshape(-1, 3)); Ts.append(np.concatenate([F[:, :3], F[:, (0, 2, 3)]]) + o)
    P = np.concatenate(Ps); T = np.concatenate(Ts); lo = P.min(0); sc_ = float((P.max(0) - lo).max()); near_ = (np.abs(P[:, 0]) < 32) & (P[:, 1] > -45) & (P[:, 1] < 32) & (P[:, 2] < 30); f_ = near_[T].all(1); bufs = []; heads = []
    for m_ in (f_, ~f_):                                  # 가까운 것과 먼 것을 나눠 정밀도를 지킨다
        t = T[m_]; u, inv = np.unique(t, return_inverse=True); q = P[u]; lo = q.min(0); s1 = float((q.max(0) - lo).max()); Q = np.round((q - lo) / s1 * 65535).astype(np.uint16); I = inv.reshape(-1).astype(np.uint32); heads.append(dict(n=len(q), i=len(I), lo=lo.tolist(), s=s1)); bufs += [Q.tobytes() + b'\0' * (-Q.nbytes % 4), I.tobytes()]
    gh = np.arange(-25, 25.01, .25); gv = np.arange(-36, 25.01, .25); A_, B_ = np.meshgrid(gh, gv); hh = np.maximum(snow0(A_, B_), np.where((np.abs(A_) < 9.2) & (np.abs(B_) < 9.6) | (np.abs(A_) < 3), 0., -9)); head = dict(parts=heads, nodes=[[x, y, round(eye(x, y), 3)] for x, y in ND], trees=TREE, ground=dict(x0=-25, y0=-36, d=.25, nx=len(gh), ny=len(gv)), lamps=[[round(v, 2) for v in l['p']] for l in LAMP], doors=DOORS); j = json.dumps(head).encode(); j += b' ' * (-len(j) % 4); raw = struct.pack('<I', len(j)) + j + np.round(hh * 1000).astype(np.int16).tobytes(); raw += b'\0' * (-len(raw) % 4) + b''.join(bufs); open('data/space.bin', 'wb').write(gzip.compress(raw, 6)); print('SPACE', heads, len(ND), os.path.getsize('data/space.bin'))
if 'pano' in OPT:
    import OpenImageIO as oiio
    W_ = int(OPT.get('w', 4096)); sc.render.resolution_x, sc.render.resolution_y = W_, W_ // 2; cd = bpy.data.cameras.new('p'); cam = bpy.data.objects.new('p', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'PANO'; (setattr(cd, 'panorama_type', 'EQUIRECTANGULAR') if hasattr(cd, 'panorama_type') else setattr(cd.cycles, 'panorama_type', 'EQUIRECTANGULAR')); cd.clip_end = 1000; cd.clip_start = .02; bpy.context.view_layer.use_pass_z = True; od = OPT.get('out', 'src/pano'); os.makedirs(od, exist_ok=True); im = sc.render.image_settings
    sc.render.film_transparent = True
    if 'sky' in OPT['pano']:
        for q in list(sc.objects): q.hide_render = q is not cam
        sc.render.film_transparent = False; OPT['pano'] = '0'; ND = [(0, 0)]; OPT['redo'] = '1'; od = 'src/pano/sky'; os.makedirs(od, exist_ok=True); C.samples = 4; C.use_denoising = False
    ids = range(len(ND)) if OPT['pano'] == 'all' else [int(i) for i in OPT['pano'].split(',')]
    for i in ids:
        if os.path.exists(f'{od}/{i}.npy') and OPT.get('redo') != '1': continue
        t0 = time.time(); x, y = ND[i]; cam.location = (x, y, eye(x, y)); cam.rotation_euler = (pi / 2, 0, 0); bpy.ops.render.render(); rr = bpy.data.images['Render Result']
        im.media_type = 'IMAGE' if hasattr(im, 'media_type') else None; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '8'; im.compression = 10; rr.save_render(os.path.abspath(f'{od}/{i}.png'))
        if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; tmp = os.path.abspath(f'{od}/tmp_{i}.exr'); rr.save_render(tmp); d = read_depth(oiio, tmp); os.remove(tmp); np.save(f'{od}/{i}.npy', d[::2, ::2].astype(np.float32)); print('PANO', i, (x, y), round(time.time() - t0, 1), float(np.median(d)), flush=True)
