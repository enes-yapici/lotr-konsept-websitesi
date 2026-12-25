# Arka plan sahnelerinin ortak araçları (Blender)
import bpy, bmesh, math, os, random, sys
import numpy as np
from mathutils import Vector as V, Matrix
rad = math.radians

def bosalt():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0
    return bpy.context.scene

# ---------- gürültü ----------
def _h(ix, iy, s):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def deger(x, y, s=0):
    ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix, y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(ix, iy, s), _h(ix + 1, iy, s), _h(ix, iy + 1, s), _h(ix + 1, iy + 1, s)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy
def fbm(x, y, okt=5, s=0, sirt=False):
    t, g, top = 0, .5, 0
    for i in range(okt):
        n = deger(x, y, s + i * 17); n = (1 - np.abs(2 * n - 1)) ** 1.6 if sirt else n
        t = t + g * n; top += g; g *= .5; x, y = x * 2.03 + 13.1, y * 2.03 + 7.7
    return t / top
ys = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ---------- ağ ----------
def ag(ad, vs, fs, mat=None, puruzsuz=False, kol=None):
    me = bpy.data.meshes.new(ad); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
    if puruzsuz: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(ad, me); (kol or bpy.context.scene.collection).objects.link(o); return o
def arazi(ad, X, Y, Z, mat, kol=None):
    n, m = X.shape; vs = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n * m).reshape(n, m)
    fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return ag(ad, vs.tolist(), fs.tolist(), mat, True, kol)
def bm_ag(ad, bm, mats, kol=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if kol is None: return me
    o = bpy.data.objects.new(ad, me); kol.objects.link(o); return o
def kutu(bm, x, y, z, dx, dy, dz, m=0, M=None):
    v = bmesh.ops.create_cube(bm, size=1, matrix=(M or Matrix()) @ Matrix.Translation((x, y, z + dz / 2)) @ Matrix.Diagonal((dx, dy, dz, 1)))["verts"]
    for f in {f for q in v for f in q.link_faces}: f.material_index = m
def silindir(bm, x, y, z, r1, r2, h, n=12, m=0, M=None):
    v = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=max(r2, .001), depth=h, matrix=(M or Matrix()) @ Matrix.Translation((x, y, z + h / 2)))["verts"]
    for f in {f for q in v for f in q.link_faces}: f.material_index = m
def kemer(bm, x, y, z, w, h, m=1, eks="y", yon=-1, sivri=False):
    """duvarın önünde duran koyu kemer yüzeyi (pencere / kapı)"""
    r = w / 2; P = [(-r, 0), (r, 0)] + [((r * math.cos(a), h - r + r * math.sin(a) * (1.5 if sivri else 1))) for a in (math.pi * i / 8 for i in range(9))]
    vs = [bm.verts.new((x + p, y, z + q) if eks == "y" else (x, y + p, z + q)) for p, q in P]
    f = bm.faces.new(vs if (yon < 0) == (eks == "y") else vs[::-1]); f.material_index = m; return f
def yerlestir(ad, me, x, y, z, don=0, olcek=1, kol=None):
    o = bpy.data.objects.new(ad, me); o.location = (x, y, z); o.rotation_euler[2] = don; o.scale = olcek if isinstance(olcek, tuple) else (olcek,) * 3
    kol.objects.link(o); return o

# ---------- malzeme: uzaklıkla pusa karışır ----------
class Pus: renk = (.5, .6, .7); olcek = 900; bas = 0; guc = 1
def malzeme(ad, renk, puruz=.85, metal=0, isik=None, isik_guc=0, desen=None, kabart=0, pus=True):
    """desen: (ölçek, ikinci renk, karışım) gürültülü renk; kabart: yüzey pürüzü"""
    m = bpy.data.materials.new(ad)
    if not m.node_tree: m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; cik = n["Material Output"]
    b.inputs["Base Color"].default_value = (*renk, 1); b.inputs["Roughness"].default_value = puruz; b.inputs["Metallic"].default_value = metal
    if isik: b.inputs["Emission Color"].default_value = (*isik, 1); b.inputs["Emission Strength"].default_value = isik_guc
    if desen or kabart:
        g = n.new("ShaderNodeNewGeometry"); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = desen[0] if desen else 1; t.inputs["Detail"].default_value = 8; l.new(g.outputs["Position"], t.inputs["Vector"])
        if desen:
            r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .5 - desen[2] / 2; r.color_ramp.elements[1].position = .5 + desen[2] / 2
            r.color_ramp.elements[0].color = (*renk, 1); r.color_ramp.elements[1].color = (*desen[1], 1); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
        if kabart: k = n.new("ShaderNodeBump"); k.inputs["Strength"].default_value = kabart; k.inputs["Distance"].default_value = 1; l.new(t.outputs[0], k.inputs["Height"]); l.new(k.outputs[0], b.inputs["Normal"])
    if pus: pusla(m, b.outputs[0])
    return m
def pusla(m, cikis):
    n, l = m.node_tree.nodes, m.node_tree.links; c = n.new("ShaderNodeCameraData"); a = n.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = Pus.bas; l.new(c.outputs["View Distance"], a.inputs[0])
    d = n.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = -Pus.olcek; l.new(a.outputs[0], d.inputs[0]); e = n.new("ShaderNodeMath"); e.operation = "EXPONENT"; l.new(d.outputs[0], e.inputs[0])
    f = n.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1; f.use_clamp = True; l.new(e.outputs[0], f.inputs[1])
    s = n.new("ShaderNodeMixShader"); em = n.new("ShaderNodeEmission"); em.inputs[0].default_value = (*Pus.renk, 1); em.inputs[1].default_value = Pus.guc
    l.new(f.outputs[0], s.inputs[0]); l.new(cikis, s.inputs[1]); l.new(em.outputs[0], s.inputs[2]); l.new(s.outputs[0], n["Material Output"].inputs[0])

def kamera(sc, yer, hedef, mm=28):
    c = bpy.data.cameras.new("K"); c.lens = mm; c.clip_end = 8000; o = bpy.data.objects.new("K", c); o.location = yer; o.rotation_euler = (V(hedef) - V(yer)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o; return o
def cizim(sc, dosya, gen, yuk, ornek=64, saydam=False, gorunum="AgX", poz=0, bak="None"):
    sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.refresh_devices()
    for d in pr.devices: d.use = d.type == "METAL"
    sc.cycles.device = "GPU"; sc.cycles.samples = ornek; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.film_transparent = saydam
    sc.render.resolution_x, sc.render.resolution_y = gen, yuk; sc.view_settings.view_transform = gorunum; sc.view_settings.exposure = poz
    try: sc.view_settings.look = bak
    except TypeError: pass
    i = sc.render.image_settings; i.file_format = "WEBP" if dosya.endswith("webp") else "PNG"; i.color_mode = "RGBA" if saydam else "RGB"; i.quality = 88
    sc.render.filepath = dosya; bpy.ops.render.render(write_still=True)
def ekranda(sc, p):
    from bpy_extras.object_utils import world_to_camera_view as w
    q = w(sc, sc.camera, V(p)); return round(q.x, 4), round(q.y, 4)
def arg(ad, vars): return next((a.split("=")[1] for a in sys.argv if a.startswith(ad + "=")), vars)
