"""렌더 프레임(8fps)을 광학 흐름으로 24fps로 보간하고 장면을 이어 영상으로 만든다.
python assemble.py 프레임폴더 출력.mp4  /  python assemble.py 프레임폴더 출력.mp4 샷 시작 끝  (일부 시험)"""
import cv2, sys, numpy as np, os, av
from concurrent.futures import ThreadPoolExecutor
D, OUT = sys.argv[1], sys.argv[2]; STEP, LEN, XF, TOTAL = 3, 741, 24, 5760
part = [int(i) for i in sys.argv[3:6]]
rd = lambda s, k: cv2.imread(f'{D}/s{s}_{k:03d}.jpg')
H, W = rd(part[0] if part else 0, part[1] if part else 0).shape[:2]; gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def flow(a, b):
    f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setFinestScale(0); f.setPatchStride(3); return f.calc(cv2.cvtColor(a, 6), cv2.cvtColor(b, 6), None)
def pair(s, k):
    a, b = rd(s, k), rd(s, k + 1); f, g = flow(a, b), flow(b, a); o = [a]
    for i in range(1, STEP):
        t = i / STEP; A = cv2.remap(a, gx - f[..., 0] * t, gy - f[..., 1] * t, 1, borderMode=2).astype(np.float32); B = cv2.remap(b, gx - g[..., 0] * (1 - t), gy - g[..., 1] * (1 - t), 1, borderMode=2).astype(np.float32); o.append((A * (1 - t) + B * t).astype(np.uint8))
    return o
def at(s, x):
    """24fps 기준 x번째(소수 가능) 프레임"""
    k = int(x // STEP); t = x / STEP - k; a = rd(s, k)
    if t < 1e-6: return a
    b = rd(s, k + 1); f, g = flow(a, b), flow(b, a)
    A = cv2.remap(a, gx - f[..., 0] * t, gy - f[..., 1] * t, 1, borderMode=2); B = cv2.remap(b, gx - g[..., 0] * (1 - t), gy - g[..., 1] * (1 - t), 1, borderMode=2); return cv2.addWeighted(A, 1 - t, B, t, 0)
def glass(i):
    """샷 6: 렌즈가 유리벽에 걸친 프레임(217~218)을 건너뛰고 바깥 648 -> 안쪽 657을 겹쳐 넘긴다"""
    A = lambda: at(6, 628 + (i - 628) - (i - 628) ** 2 / 80); B = lambda: at(6, 657 + (i - 644) ** 2 / 52 if i < 670 else i)
    if i <= 644: return A()
    if i >= 668: return B()
    w = (i - 644) / 24; w = w * w * (3 - 2 * w); return cv2.addWeighted(A(), 1 - w, B(), w, 0)
def frames(s, k0, k1):
    with ThreadPoolExecutor(6) as ex:
        for c in range(k0, k1, 24):
            for o in ex.map(lambda k: pair(s, k), range(c, min(c + 24, k1))): yield from o
    yield rd(s, k1)
y, x = np.mgrid[0:H, 0:W]; VG = (1 - .40 * ((x / W - .5) ** 2 + (y / H - .5) ** 2))[..., None].astype(np.float32); rg = np.random.default_rng(1)
GR = [cv2.GaussianBlur(rg.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7)[..., None] * 2.6 for _ in range(12)]
class Vid:
    """x264 영상 파일 하나"""
    def __init__(s, fn, crf):
        s.c = av.open(fn, 'w', options={'movflags': '+faststart'}); s.s = s.c.add_stream('libx264', rate=24); s.s.width, s.s.height, s.s.pix_fmt = W, H, 'yuv420p'; s.s.options = {'crf': str(crf), 'preset': 'slow', 'g': '48'}
        s.s.codec_context.color_primaries = s.s.codec_context.color_trc = s.s.codec_context.colorspace = 1; s.s.codec_context.color_range = 1
    def write(s, im): s.c.mux(s.s.encode(av.VideoFrame.from_ndarray(im, format='bgr24').reformat(format='yuv420p', dst_colorspace='ITU709', dst_color_range='MPEG')))
    def close(s): s.c.mux(s.s.encode()); s.c.close()
vw = Vid(OUT, 17); web = None; WEB = os.path.splitext(OUT)[0] + '_web'                # 원본 + 웹용 30초 조각 8개
n = 0
def put(im):
    global n, web
    if n >= TOTAL: return
    im = im.astype(np.float32); fade = 1. if part else min(1, n / 36, (TOTAL - 1 - n) / 60); im = im * VG * fade
    if n % 720 == 0:
        if web: web.close()
        web = Vid(f'{WEB}{n // 720}.mp4', 22)
    web.write(np.clip(im + .5, 0, 255).astype(np.uint8)); vw.write(np.clip(im + GR[(n * 5) % 12] * .6 * min(1, fade * 2), 0, 255).astype(np.uint8)); n += 1
if part:
    for im in frames(*part): put(im)
else:
    tail = []
    for s in range(8):
        new = []
        for i, im in enumerate(frames(s, 0, LEN // STEP)):
            if s == 6 and 628 < i < 670: im = glass(i)
            if s and i < XF: w = (i + 1) / (XF + 1); im = cv2.addWeighted(tail[i], 1 - w, im, w, 0)
            if s < 7 and i >= LEN - XF: new.append(im)
            else: put(im)
        tail = new; print('shot', s, n, flush=True)
vw.close(); web.close(); print('FRAMES', n, 'SECONDS', n / 24, 'MB', round(os.path.getsize(OUT) / 1e6, 1))
