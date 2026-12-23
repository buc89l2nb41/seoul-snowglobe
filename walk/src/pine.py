"""눈 쌓인 솔가지 한 장을 투명 배경으로 렌더링. blender -b -P src/pine.py"""
import bpy, os, math, random
from mathutils import Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); random.seed(3); R = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; V, F, MI = [], [], []
def tube(a, b, r, r2, m, n=5):
    d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); o = len(V)
    for p, q in ((a, r), (b, r2)): V.extend([tuple(p + (u * math.cos(i / n * 6.283) + w * math.sin(i / n * 6.283)) * q) for i in range(n)])
    F.extend([(o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i) for i in range(n)]); MI.extend([m] * n)
def twig(a, d, L, lvl):
    n = max(4, int(L / .05)); p = a; side = Vector((-d.y, d.x, 0))
    for i in range(n):
        t = i / n; q = p + (d + Vector((0, -.10 * t, 0)) + Vector((R(-.05, .05), R(-.05, .05), R(-.08, .08)))) * L / n; tube(p, q, .008 * (1.3 - t) * (3 - lvl) * .6, .008 * (1.2 - t) * (3 - lvl) * .6, 0)
        for _ in range(26 if lvl else 14):
            s = random.choice((-1, 1)); e = (d * R(.35, .9) + side * s * R(.4, 1.) + Vector((0, 0, R(-.7, .7)))).normalized(); l = R(.055, .10); o = p.lerp(q, R(0, 1)); tube(o, o + e * l, .0022, .0009, 1 + (random.random() < .35), 3)
        if random.random() < (.62 if lvl else .8):         # 가지 위 눈덩이
            for _ in range(4): c = p.lerp(q, R(0, 1)) + Vector((R(-.022, .022), R(-.022, .022), .05)); rr = R(.007, .019) * (1.1 - .4 * t); blob(c, rr)
        if lvl == 0 and i % 4 == 2 and i < n - 1:
            for s in (-1, 1): twig(q, (d * .62 + side * s * R(.65, .9)).normalized(), L * .46 * (1 - t) ** .75 + .07, 1)
        p = q
def blob(c, r):
    o = len(V); n = 8
    for j in range(5):
        for i in range(n): t, a = j / 4 * math.pi, i / n * 6.283; k = r * R(.8, 1.2); V.append((c.x + math.sin(t) * math.cos(a) * k * 1.3, c.y + math.sin(t) * math.sin(a) * k, c.z + math.cos(t) * k * .7))
    F.extend([(o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i) for j in range(4) for i in range(n)]); MI.extend([3] * n * 4)
twig(Vector((-1, 0, 0)), Vector((1, 0, 0)), 1.96, 0)
m = bpy.data.meshes.new('b'); m.from_pydata(V, [], F)
for c in ((.055, .035, .022), (.018, .062, .034), (.035, .095, .045), (.86, .89, .93)): q = bpy.data.materials.new('m'); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8; m.materials.append(q)
m.polygons.foreach_set('material_index', MI); m.polygons.foreach_set('use_smooth', [x == 3 for x in MI]); m.update(); sc.collection.objects.link(bpy.data.objects.new('b', m))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); out = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.
cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 2.05; o = bpy.data.objects.new('c', cd); o.location = (0, 0, 5); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 1024, 512; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = os.path.abspath('test/pine.png'); bpy.ops.render.render(write_still=True)
