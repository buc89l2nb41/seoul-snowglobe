"""4분 영상용 프레임 렌더러. 이미 있는 프레임은 건너뛰므로 중단해도 이어서 할 수 있다.
blender -b scene.blend -P anim.py -- 출력폴더 너비 높이 샘플수 샷(0-7,쉼표) [프레임(쉼표) 또는 all]"""
import bpy, sys, os, time
import numpy as np
from math import sin, cos, pi, radians
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
OUT, W, H, SPP = A[0], int(A[1]), int(A[2]), int(A[3]); SH = [int(i) for i in A[4].split(',')]
STEP, LEN = 3, 741                       # 24fps 기준 3프레임마다 한 장, 샷 하나는 741프레임
KEYS = LEN // STEP + 1                   # 샷마다 248장
FR = range(KEYS) if len(A) < 6 or A[5] == 'all' else [int(i) for i in A[5].split(',')]
sc = bpy.context.scene; cam = sc.camera; cd = cam.data; C = sc.cycles
V = lambda *a: Vector(a)
mix = lambda a, b, t: a + (b - a) * t
def soft(t): return .82 * t + .18 * (t * t * (3 - 2 * t))
def orbit(a, r, z): return V(sin(radians(a)) * r, -cos(radians(a)) * r, z)
# (위치, 바라보는 곳, 렌즈, 조리개, 초점 위치)
def shot(i, t):
    u = soft(t); G = V(0, -.14, 1.05)
    if i == 0: return mix(V(-2.3, -12.6, 3.9), V(-.75, -7.4, 2.55), u), mix(V(.35, 0, 1.2), V(.05, 0, 1.05), u), 85, .36, G
    if i == 1: return orbit(mix(-30, 24, u), 6.6, 2.0), V(0, 0, 1.06), 85, .5, V(0, 0, 1.05) + orbit(mix(-30, 24, u), .14, 0)
    if i == 2: p = mix(V(-.38, 0, 1.17), V(.34, 0, 1.30), u); return mix(V(-1.5, -4.1, 2.25), V(.75, -4.1, 2.05), u), p, 135, 1.2, p + V(0, -.12, 0)
    if i == 3: p = mix(V(-.16, -.38, .74), V(.10, -.38, .72), u); return mix(V(-.85, -4.2, 1.35), V(.55, -3.9, 1.30), u), p, 135, 1.2, V(.0, -.36, .7)
    if i == 4: return mix(V(3.6, -7.2, 1.35), V(1.2, -7.9, 1.75), u), mix(V(1.25, -.2, .85), V(.25, 0, 1.0), u), 80, .34, mix(V(1.7, -.95, .5), G, min(1, max(0, (t - .22) / .33)) ** 1.0)
    if i == 5: p = mix(V(.05, .1, .92), V(.30, .35, 1.30), u); return mix(V(-1.4, -4.6, 1.75), V(-.3, -4.3, 2.35), u), p, 120, 1.0, mix(V(.1, -.05, 1.), V(.34, .42, 1.2), u)
    if i == 6: return mix(V(-.32, -3.6, 1.30), V(-.03, -.66, .735), u), mix(V(.0, .1, 1.0), V(.02, .1, .86), u), mix(50, 28, u), mix(.9, 3.2, u), V(0, -.05, .85)
    return mix(orbit(14, 5.2, 1.7), orbit(-9, 12.8, 3.7), u), mix(V(0, 0, 1.05), V(.2, 0, 1.3), u), 85, mix(.55, .36, u), G
# 눈: 한 송이 = 연속한 40개 정점
fo = bpy.data.objects['flakes']; me = fo.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co)
P = co.reshape(-1, 40, 3); ctr = P.mean(1); loc = P - ctr[:, None]; GC = .44; K = len(ctr); rg = np.random.default_rng(3)
rad = np.hypot(ctr[:, 0], ctr[:, 1]).clip(0, .86); ang = np.arctan2(ctr[:, 1], ctr[:, 0]); bot = .06; top = GC + np.sqrt(.93 ** 2 - rad ** 2); ph = ((ctr[:, 2] - bot) / (top - bot)).clip(0, 1)
fall = rg.uniform(.020, .045, K); spin = rg.uniform(.012, .05, K); w1, w2 = rg.uniform(.25, .7, K), rg.uniform(0, 6.28, K); tumble = rg.uniform(-.9, .9, K)
bulb = next((nd for nd in bpy.data.materials['bulb'].node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
def snow(t):
    f = (ph - fall * t / (top - bot)) % 1.; z = bot + (top - bot) * f; a = ang + spin * t + .05 * np.sin(w1 * t + w2); r = rad * (1 + .03 * np.sin(w1 * 1.3 * t + w2 * 2))
    s = np.clip(np.minimum(f, 1 - f) / .05, 0, 1); q = tumble * t; c, d = np.cos(q), np.sin(q); L = loc.copy(); L[:, :, 0] = loc[:, :, 0] * c[:, None] - loc[:, :, 2] * d[:, None]; L[:, :, 2] = loc[:, :, 0] * d[:, None] + loc[:, :, 2] * c[:, None]
    X = L * s[:, None, None] + np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)[:, None]; me.vertices.foreach_set('co', X.astype(np.float32).ravel()); me.update()
    bulb.inputs['Emission Strength'].default_value = 26 * (1 + .10 * sin(t * 1.1) + .05 * sin(t * 2.3))
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_border = False; r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
for d in pf.devices: d.use = d.type == 'OPTIX'
C.device = 'GPU'; C.samples = SPP; C.adaptive_threshold = .03; C.seed = 0; C.use_animated_seed = False; C.denoiser = 'OPTIX' if 'optix' in A else 'OPENIMAGEDENOISE'
try: C.denoising_use_gpu = True
except Exception: pass
C.max_bounces = 10; C.transmission_bounces = 9; C.diffuse_bounces = 3; C.glossy_bounces = 4; cd.clip_start = .004
os.makedirs(OUT, exist_ok=True); T0 = time.time(); done = 0
for s in SH:
    for k in FR:
        fp = os.path.join(OUT, f's{s}_{k:03d}.jpg')
        if os.path.exists(fp) and os.path.getsize(fp) > 2000: continue
        t = k * STEP / (LEN - 1); l, tg, cd.lens, cd.dof.aperture_fstop, fc = shot(s, min(1., t)); cam.location = l; q = (tg - l).to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler(); cd.dof.focus_distance = max(.05, (fc - l).dot((tg - l).normalized()))
        snow(s * 30. + k * STEP / 24.); r.filepath = fp + '.part.jpg'; t1 = time.time(); bpy.ops.render.render(write_still=True); os.replace(fp + '.part.jpg', fp); done += 1
        if len(FR) < 20 or done % 20 == 0: print('FRAME', s, k, round(time.time() - t1, 2), 'avg', round((time.time() - T0) / done, 2), flush=True)
print('ALLDONE', done, round(time.time() - T0), flush=True)
