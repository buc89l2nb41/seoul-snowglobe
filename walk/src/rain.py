"""비 오는 광장: real.py(눈 광장)에서 눈을 걷어 내고 젖은 돌바닥, 물웅덩이, 비구름으로 바꾼다. real.py는 고치지 않는다.
blender -b -P src/rain.py -- shot=... | pano=... export=1 | wet=1     바닥의 비침은 걷는 화면에서 실시간으로 그리므로 360도 장면에는 넣지 않는다(shot에만 넣는다)"""
import os, sys
RH = os.path.dirname(os.path.abspath(__file__)); s = open(RH + '/real.py', encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1 and (n == 0 or s.count(a) == n), (s.count(a), a[:80]); s = s.replace(a, b)
def cut(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# ---- 형태: 평평한 돌바닥, 나무 자리는 돌 밖으로
rep("__file__ = HERE + '/plaza.py'; exec(", r'''a = src.index('def snow(x, y):'); b = src.index('def axis(*seg)'); src = src[:a] + """def slabbed(x, y, e=0.):
    ax, ay = np.abs(x), np.abs(y); return (ax < 2.9 - e) & (y > -33 + e) & (y < 21 - e) | (np.abs(ax - 7.4) < 1.65 - e) & (ay < 9.5 - e) | (ax > 2.8) & (ax < 5.85) & (np.abs(ay - 9.2) < .9 - e)
def snow(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); bed = np.maximum(sm(10.02, 10.10, np.abs(x)), np.maximum(sm(-35.5, -35.7, y), sm(21.6, 21.7, y)))
    pave = .008 * fbm(x * .5, y * .5, 1, 2) - .004; soil = .045 + .07 * sm(10.1, 13, np.abs(x)) + .035 * fbm(x * .5, y * .5, 2) + .012 * vn(x * 3.3, y * 3.3, 8)
    return hill(x, y) * (y < 1e9) * np.maximum(bed, 0) + pave * (1 - bed) + soil * bed
""" + src[b:]
for p, q in (('x = x0 + R(-.25, .25)', 'x = x0'), ('w = R(.55, 1.25);', 'w = R(.55, 1.25); w = x1 - x if x1 - x - w < .5 else w;'), ('d = R(.55, .95);', 'd = R(.55, .95); d = y1 - y if y1 - y - d < .45 else d;'), ('(9.5, -21.5, 4.2)', '(11.6, -21.5, 4.6)'), ('(-9.5, 14, 6.5)', '(-11.7, 14, 6.5)'), ('(10.5, 13.5, 7)', '(11.9, 13.5, 7)'), ('(-10.2, -20.5, 3.8)', '(-11.6, -20.5, 4.2)')): assert p in src, p; src = src.replace(p, q)
__file__ = HERE + '/plaza.py'; exec(''')
cut('def fine(x, y):', 'gx = axis(', 'fine = lambda x, y: np.where(slabbed(np.asarray(x), np.asarray(y), .04), -.2, snow0(x, y))\n')
cut('for q in ((-3, -27', 'hole = (np.abs(X)', '')
rep("hole |= (np.abs(X) < 2.6) & (Z < -.045);", "hole |= Z < -.19;"); rep("grid('ground', np.stack([X, Y, Z], -1), keep=~hole)", """grid('ground', np.stack([X, Y, Z], -1), keep=~hole)
for s in (-1, 1):                                         # 화단 경계석
    for a_, b_ in ((-35.6, -5.2), (5.2, 21.6)):
        y = a_
        while y < b_ - .1: L_ = min(random.uniform(.9, 1.5), b_ - y); box('stone', s * 10.1, y + L_ / 2, -.05, .20, L_ - .012, .19 + random.uniform(-.006, .006), [q * .85 for q in stint()], 0, .018); y += L_
G.pop('snow', None)""")
# ---- 웅덩이 자리: Blender와 걷는 화면이 같이 쓴다
rep('SNOWC = (.80, .84, .90)', '''SNOWC = (.80, .84, .90)
MX, MY = np.meshgrid(-12 + (np.arange(960) + .5) * .025, -34 + (np.arange(2240) + .5) * .025)
def pfield(x, y): ax = np.abs(x); return .62 * fbm(x * .42 + 3, y * .30, 61, 3) + .30 * fbm(x * 1.3, y * 1.1, 65, 3) + .16 * np.exp(-((ax - 3.05) / .5) ** 2) + .10 * np.exp(-((ax - 9.7) / .4) ** 2)
def rained(x, y): e = .5 * vn(x * 1.3, y * .7, 71) + .2 * vn(x * 5, y * 5, 72); return np.where(np.abs(x) < 13, sm(4.1, 5.3, np.abs(y) + e * .8), 1.)
PF = np.stack([np.clip(pfield(MX, MY) * .5 + .5, 0, 1), rained(MX, MY), 0 * MX, 0 * MX + 1], -1).astype(np.float32); PI_ = bpy.data.images.new('pud', 960, 2240, float_buffer=True, is_data=True); PI_.pixels.foreach_set(PF.ravel()); PI_.update()
def mask():
    m = N('Mapping'); S_.T.links.new(N('NewGeometry').outputs['Position'], m.inputs[0]); m.inputs['Scale'].default_value = (1 / 24, 1 / 56, 1); m.inputs['Location'].default_value = (.5, 34 / 56, 0); t = N('TexImage', extension='EXTEND', interpolation='Cubic'); t.image = PI_; S_.T.links.new(m.outputs[0], t.inputs[0]); q = sep(S_(t.outputs[0])); return q[0], q[1]
def aov(p, r, w): c = N('CombineXYZ'); [S_.put(c.inputs[i], v) for i, v in enumerate((p, r, w))]; a = N('OutputAOV'); a.aov_name = 'wet'; S_.T.links.new(c.outputs[0], a.inputs['Color'])
SPEC = 1. if 'shot' in OPT else 0.''')
rep("MT = {k: material(k, f)", '''def m_stone():
    p = pos(); x, y, z = sep(p); nz = sep(S_(N('NewGeometry').outputs['Normal']))[2]; big, mid = noise(p, .55, 3), noise(p, 3.2, 6, .6); g = cell(p, 210); g2 = cell(p, 95); fine_ = noise(p, 60, 5, .7); pf, rn_ = mask()
    c = mix(1., mix(.5, attr('tint'), (.9, .9, .9)), mix(ss(.35, .65, big), (.25, .222, .192), (.36, .345, .325)), 'MULTIPLY'); c = scale(c, (.45 + 1.1 * mid) * (.72 + .56 * noise(p, 1.3, 3)))
    c = mix(ss(.16, .10, g) * .65, c, (.045, .042, .042)); c = mix(ss(.80, .90, g) * .5, c, (.60, .57, .53)); c = mix(ss(.86, .92, g2) * .25, c, (.42, .30, .23))
    gr = ss(.16, .13, z) * ss(.45, .8, nz); side = ss(.5, .2, nz); out = ss(5.02, 5.10, S_.math('ABSOLUTE', y)); st = noise(pos(3.2, 3.2, .16), 1., 5, .6)
    run = side * out * S_.math('MAXIMUM', .38 + .62 * ss(.42, .56, st), ss(3.0, 5.6, z + 1.6 * mid)); run = S_.math('MAXIMUM', run, side * out * ss(1.1, .15, z + .7 * mid)); top = (1 - gr) * ss(.5, .8, nz) * ss(.05, .12, z) * out
    damp = S_.math('MAXIMUM', run, top); c = scale(c, 1 - .62 * damp); c = mix(side * ss(.58, .75, noise(p, 1.7, 6, .7)) * .55, c, (.055, .075, .035)); jn = ss(-.022, -.036, z) * gr; c = mix(jn * .7, c, (.045, .055, .028))
    pud = ss(.522, .550, pf + ss(.010, -.022, z) * .055 + .045 * (mid - .5) + .02 * (fine_ - .5)) * gr * rn_; wet = gr * rn_; c = scale(c, 1 - wet * (.60 + .10 * pud)); c = mix(pud * .35, c, (.020, .020, .017))
    r = .82 - .10 * gr - .52 * damp; rw = .06 + .16 * fine_ + .16 * mid; r = r * (1 - wet) + (rw * (1 - pud) + .02 * pud) * wet; h = noise(p, 13, 8, .62) * .011 + noise(p, 48, 4, .6) * .0035 + g * .0006 - ss(.62, .72, noise(p, 24, 3)) * .003; aov(pud, r, wet)
    return {'Base Color': c, 'Roughness': r, 'Normal': bump(h, 1., 1 - .55 * wet - pud * .43), 'Specular IOR Level': .5 * (1 - gr * (1 - SPEC))}
def m_ground():
    p = pos(); x, y, z = sep(p); pf, rn_ = mask(); mid = noise(p, 3.2, 6, .6); fine_ = noise(p, 60, 5, .7); g = cell(p, 210); w = N('Combine' + 'XYZ'); S_.put(w.inputs[0], x + .16 * (noise(p, 2.1, 3) - .5)); S_.put(w.inputs[1], (y + .16 * (noise(pos(1, 1, 1), 2.6, 3) - .5)) * 1.22); w = S_(w.outputs[0])
    e = cell(w, 1.18, 'Distance', 'DISTANCE_TO_EDGE'); id_ = cell(w, 1.18); id2 = noise(scale(cell2 := S_(vor(w, 1.18)), 7.), 3., 0); e = e + .012 * (mid - .5) + .008 * (fine_ - .5); jt = ss(.030, .012, e); dome = ss(.0, .09, e)
    c = mix(id_, (.175, .160, .140), (.330, .318, .298)); c = scale(c, (.45 + 1.1 * mid) * (.70 + .6 * id2)); c = mix(ss(.16, .10, g) * .65, c, (.045, .042, .042)); c = mix(ss(.80, .90, g) * .45, c, (.58, .55, .51)); c = mix(jt, c, mix(noise(p, 1.1, 4), (.030, .026, .019), (.040, .058, .024)))
    pv = ss(10.04, 9.98, S_.math('ABSOLUTE', x)) * ss(21.65, 21.55, y) * ss(-35.6, -35.5, y); pud = ss(.522, .550, pf + jt * .055 + .05 * (id2 - .5) + .045 * (mid - .5) + .02 * (fine_ - .5)) * pv * rn_; wet = pv * rn_
    c = scale(c, 1 - wet * (.60 + .10 * pud)); c = mix(pud * .35, c, (.020, .020, .017)); soil = mix(noise(p, 2.3, 7, .7), (.018, .013, .008), (.040, .044, .018)); c = mix(pv, soil, c)
    rw = .06 + .16 * fine_ + .16 * mid + .25 * jt; r = .72 * (1 - wet) + (rw * (1 - pud) + .02 * pud) * wet; r = r * pv + .6 * (1 - pv); h = pv * (dome * .014 - jt * .010 + (id_ - .5) * .008 + noise(p, 11, 8, .62) * .012 + noise(p, 48, 4, .6) * .0035) + (1 - pv) * noise(p, 9, 9, .75) * .05; aov(pud, r, wet)
    return {'Base Color': c, 'Roughness': r, 'Normal': bump(h, 1., 1 - .45 * wet - pud * .53), 'Specular IOR Level': .5 * (1 - pv * (1 - SPEC))}
def vor(v, sc): n = N('TexVoronoi', feature='F1'); S_.put(n.inputs['Vector'], v); n.inputs['Scale'].default_value = sc; return n.outputs['Color']
def m_wood():
    p = pos(); n = noise(p, 2.4, 5); w = noise(p, 30, 6, .7); c = scale(attr('tint'), (.20 + .52 * n) * (.6 + .7 * noise(pos(38, 38, 2.2), 1., 5, .7))); wear = ss(.64, .74, noise(p, 11, 8, .72)); c = mix(wear * .40, c, (.12, .095, .07)); return {'Base Color': c, 'Roughness': .20 + .30 * w, 'Normal': bump(w * .0025 + n * .004 - wear * .0012, 1.)}
def m_tile(): p = pos(); n = noise(p, 3.5, 6, .65); c = scale(attr('tint'), .22 + .62 * n); c = mix(ss(.62, .78, noise(p, 1.3, 7, .7)) * .35, c, (.030, .040, .020)); return {'Base Color': c, 'Roughness': .16 + .26 * n, 'Normal': bump(noise(p, 40, 5, .6) * .003, 1.)}
def m_iron(): p = pos(); n = noise(p, 6, 8, .7); ru = ss(.52, .72, noise(p, 9, 8, .75)); return {'Base Color': mix(ru, (.040, .037, .035), (.10, .046, .024)), 'Metallic': .7 * (1 - ru), 'Roughness': .20 + .25 * ru + .10 * n, 'Normal': bump(n * .005 + noise(p, 70, 4) * .0012, 1.)}
def m_needle(): r = S_(N('ObjectInfo').outputs['Random']); return {'Base Color': mix(r, (.022, .055, .026), (.050, .092, .034)), 'Roughness': .32, 'Specular IOR Level': .5}
def m_grass(): r = S_(N('ObjectInfo').outputs['Random']); z = sep(S_(N('TexCoord').outputs['Object']))[2]; return {'Base Color': scale(mix(r, (.030, .055, .014), (.075, .080, .026)), .45 + 6. * z), 'Roughness': .35}
MT = {'grass': material('grass', m_grass)}
_v = bpy.context.view_layer.aovs.add(); _v.name = 'wet'; _v.type = 'COLOR'
MT |= {k: material(k, f)'''); rep('ground=m_snow,', 'ground=m_ground,')
# ---- 나무의 눈을 없애고 풀밭을 심는다
rep("P = np.concatenate(nP + bP + sP); T = np.concatenate([np.concatenate(nT), np.concatenate(bT) + o, np.concatenate(sT) + o + bo]); mi = np.concatenate([np.zeros(sum(map(len, nT)), int), np.ones(sum(map(len, bT)), int), np.full(sum(map(len, sT)), 2)])", "P = np.concatenate(nP + bP); T = np.concatenate([np.concatenate(nT), np.concatenate(bT) + o]); mi = np.concatenate([np.zeros(sum(map(len, nT)), int), np.ones(sum(map(len, bT)), int)])")
rep('# ---------------------------------------------------------------- 빛, 하늘, 그리기', '''def tuft():
    n = 260; m = bpy.data.meshes.new('g'); a, r = rn.uniform(0, TAU, n), .26 * np.sqrt(rn.uniform(0, 1, n)); C_ = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * r], -1); h = rn.uniform(.03, .085, n); b = rn.uniform(0, TAU, n); l = np.stack([np.cos(b), np.sin(b), 0 * b], -1); q = np.stack([-l[:, 1], l[:, 0], 0 * b], -1) * .0022; u = np.array([0, 0, 1.]); mi = C_ + u * h[:, None] * .6 + l * h[:, None] * .22; tp = C_ + u * h[:, None] * .82 + l * h[:, None] * .75
    P = np.stack([C_ - q, C_ + q, mi - q * .8, mi + q * .8, tp], 1).reshape(-1, 3); F = [f for i in range(n) for f in ((i * 5, i * 5 + 1, i * 5 + 3, i * 5 + 2), (i * 5 + 2, i * 5 + 3, i * 5 + 4))]; m.from_pydata(P.tolist(), [], F); m.materials.append(MT['grass']); return m
TF = [tuft() for _ in range(5)]; k = 0
for x in np.arange(10.35, 23, .33):
    for s_ in (-1, 1):
        for y in np.arange(-36, 22, .33):
            px, py = s_ * x + rn.normal(0, .1), y + rn.normal(0, .1)
            if abs(py) < 5.7 and abs(px) < 13.6 or abs(px) < 10.36 or fbm(px * .45, py * .45, 81) < -.22: continue
            o = bpy.data.objects.new('g', TF[rn.integers(5)]); o.location = (px, py, float(snow0(px, py)) - .004); o.rotation_euler = (0, 0, rn.uniform(0, TAU)); o.scale = (1.15,) * 2 + (rn.uniform(.7, 1.4),); sc.collection.objects.link(o); k += 1
print('GRASS', k)
# ---------------------------------------------------------------- 빛, 하늘, 그리기''')
rep('src/dusk.hdr', 'src/rain.hdr'); rep("OPT.get('sky', .46)", "OPT.get('sky', .95)"); rep('data/space.bin', 'data/rain/space.bin', 0); rep('src/pano', 'src/panor', 0)
# ---- 바닥 지도: 위에서 내려다본 굴곡(노멀), 웅덩이, 거칠기 (1cm)
rep("if 'pano' in OPT:", """if 'wet' in OPT:
    import OpenImageIO as oiio, cv2_ as _ if False else None
if 'pano' in OPT:"""); s = s.replace("""    import OpenImageIO as oiio, cv2_ as _ if False else None
""", """    import OpenImageIO as oiio
    os.makedirs('src/panor', exist_ok=True); sc.render.resolution_x, sc.render.resolution_y = 2048, 4778; cd = bpy.data.cameras.new('t'); cam = bpy.data.objects.new('t', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.type = 'ORTHO'; cd.ortho_scale = 56; cam.location = (0, -6, 10); cd.clip_start = 9.86; cd.clip_end = 12; bpy.context.view_layer.use_pass_normal = True; C.samples = 16; C.use_denoising = False
    bpy.ops.render.render(); im = sc.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; tmp = os.path.abspath('src/panor/wet.exr'); bpy.data.images['Render Result'].save_render(tmp); f = oiio.ImageInput.open(tmp); k = 0; got = {}
    while f.seek_subimage(k, 0):
        q = f.spec(); nm = str(q.getattribute('name')) + ' ' + ' '.join(q.channelnames); print('SUB', nm)
        for key in ('Normal', 'wet'):
            if key in nm and key not in got: got[key] = np.array(f.read_image(k, 0, 0, 3, 'float')).reshape(q.height, q.width, 3)
        k += 1
    f.close(); np.savez('src/panor/wet.npz', n=got['Normal'].astype(np.float16), w=got['wet'].astype(np.float16)); print('WET', {k: v.mean((0, 1)).tolist() for k, v in got.items()})
""")
__file__ = RH + '/real.py'; exec(compile(s, 'rain-real.py', 'exec'))
