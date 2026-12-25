# "Kor Halka" yüzük modeli — Blender arka plan betiği
# Çalıştırma:  Blender -b --factory-startup -P build_kor_halka.py
# Model mm biriminde kurulur, kaydetmeden/dışa aktarmadan önce metreye (0.001) ölçeklenir.
import bpy, bmesh, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
# Tengwar Annatar Italic (Johan Winge; Glaemscribe için yeniden eşlenmiş "GlaemUnicode" sürümü)
FONT = os.path.join(HERE, "fonts", "tengwar-annatar-glaemunicode-italic.ttf")
# önceki font: os.path.join(HERE, "fonts", "DancingScript-SemiBold.ttf")  (SIL OFL 1.1)
# önceki yazı: "Közde dövüldü, gölgede saklandı" (REPEAT = 2)
# Latin: "Ash nazg durbatulûk, ash nazg gimbatul, ash nazg thrakatulûk agh burzum-ishi krimpatul."
# Glaemscribe (blackspeech-tengwar-general_use + tengwar_guni_annatar) çevirisi:
with open(os.path.join(HERE, "tengwar_yazit.txt"), encoding="utf-8") as _f:
    PHRASE = _f.read().strip()
XREF = "\ue010"     # yıldız hizası için gövde yüksekliği referansı (Tengwar: númen; Latin font için "o")
INSIDE = True       # yazıt halkanın iç yüzünde de olsun
REPEAT = 1          # yazı halkada kaç kez tekrarlansın

R_IN = 9.5      # iç yarıçap (iç çap 19 mm)
HALF_W = 3.0    # genişlik 6 mm
T_OUT = 1.60    # dış kubbe yüksekliği
T_IN = 0.30     # iç (konfor) kavis yüksekliği
N_OUT, N_IN = 2.3, 3.2   # süperelips üsleri: dış oval, iç daha düz
PROF = 48       # profil noktası
SEG = 192       # çevre segmenti

# ---------- sahneyi temizle ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
RC = R_IN + T_IN   # profil merkezi yarıçapı

def profile_pt(t):
    """t ∈ [0, 2π): köşesiz kapalı oval profil (r, z)."""
    c, s = math.cos(t), math.sin(t)
    n, b = (N_OUT, T_OUT) if s >= 0 else (N_IN, T_IN)
    z = HALF_W * math.copysign(abs(c) ** (2 / n), c)
    r = RC + b * math.copysign(abs(s) ** (2 / n), s)
    return r, z

# ---------- 1) halka: oval profil, döndürme ----------
prof = [profile_pt(2 * math.pi * j / PROF) for j in range(PROF)]
bm = bmesh.new()
rings = []
for i in range(SEG):
    a = 2 * math.pi * i / SEG
    rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
n = len(prof)
for i in range(SEG):
    A, B = rings[i], rings[(i + 1) % SEG]
    for j in range(n):
        bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("KorHalka")
bm.to_mesh(me); bm.free()
for p in me.polygons:
    p.use_smooth = True
ring = bpy.data.objects.new("KorHalka", me)
scene.collection.objects.link(ring)

# dış yüzeyin yarıçapı (analitik, yoğun örnek)
samples = sorted(profile_pt(math.pi * k / 2000) [::-1] for k in range(1, 2000))  # (z, r), dış yarı
def r_surf(z):
    for (z0, r0), (z1, r1) in zip(samples, samples[1:]):
        if z0 <= z <= z1:
            return r0 + (z - z0) / (z1 - z0) * (r1 - r0) if z1 > z0 else r0
    return samples[0][1] if z < samples[0][0] else samples[-1][1]
R_TOP = r_surf(0.0)
print("iç çap:", round(2 * min(r for r, z in prof), 3), "mm | dış çap:", round(2 * R_TOP, 3),
      "mm | kalınlık:", round(R_TOP - R_IN, 3), "mm")

# ---------- 2) yazı: REPEAT kez, ek yerlerinde yıldız süsü ----------
font = bpy.data.fonts.load(FONT)
SIZE_MAX = 4.6      # en büyük yazı boyutu (mm); boyut çevreyi dolduracak şekilde hesaplanır
GAP = 8.0           # her ek yerindeki boşluk (yıldız süsü için, mm)
SIZE = SIZE_MAX
SPACE_WORD = 1.8    # kelime aralığı (harf aralığı 1.0 → el yazısı bitişik kalır)
E = 0.12            # ±0.12 mm kalınlık
EMBED = 0.14        # taban halkaya gömülü, üst ~0.10 mm kabartma

def text_mesh(body, extrude=0.0):
    cu = bpy.data.curves.new("tmp", "FONT")
    cu.body = body; cu.font = font; cu.size = SIZE; cu.space_word = SPACE_WORD
    cu.align_x = "LEFT"; cu.extrude = extrude; cu.resolution_u = 3
    ob = bpy.data.objects.new("tmp", cu); scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return m

def bounds(m, axis):
    vs = [v.co[axis] for v in m.vertices]
    return min(vs), max(vs)

def self_union(obj):
    """bitişik harflerin üst üste binen kısımlarını tek gövdede birleştir (web'de titremesin)"""
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(obj.data); bm.free()
    em = bpy.data.meshes.new("bos"); eo = bpy.data.objects.new("bos", em)
    scene.collection.objects.link(eo)
    bo = obj.modifiers.new("Birlesim", "BOOLEAN")
    bo.operation = "UNION"; bo.solver = "EXACT"; bo.use_self = True; bo.object = eo
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="Birlesim")
    bpy.data.objects.remove(eo); bpy.data.meshes.remove(em)

def star_mesh(h):
    """dört köşeli yıldız (✦), yüksekliği h, ±E kalınlık"""
    bm = bmesh.new()
    pts = []
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4
        rr = h / 2 if k % 2 == 0 else h * 0.13
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    top = [bm.verts.new((x, y, E)) for x, y in pts]
    bot = [bm.verts.new((x, y, -E)) for x, y in pts]
    ct, cb = bm.verts.new((0, 0, E)), bm.verts.new((0, 0, -E))
    for k in range(8):
        k2 = (k + 1) % 8
        bm.faces.new((ct, top[k], top[k2])); bm.faces.new((cb, bot[k2], bot[k]))
        bm.faces.new((top[k], bot[k], bot[k2], top[k2]))
    m = bpy.data.meshes.new("Yildiz"); bm.to_mesh(m); bm.free()
    return m

def bend(m, x_center, z_offset, phi_center):
    """düz (x, y, derinlik) mesh'i halka yüzeyine sar: x → yay uzunluğu, y → z"""
    for v in m.vertices:
        x, y, d = v.co
        z = y + z_offset
        phi = phi_center + (x - x_center) / R_TOP
        r = r_surf(z) + d + (E - EMBED)
        v.co = Vector((r * math.cos(phi), r * math.sin(phi), z))
    m.update()

# boyutu çevreye sığdır: genişlik boyutla doğrusal ölçeklenir
CIRC = 2 * math.pi * R_TOP
_m = text_mesh(PHRASE); _a, _b = bounds(_m, 0); bpy.data.meshes.remove(_m)
SIZE = min(SIZE_MAX, SIZE * (CIRC / REPEAT - GAP) / (_b - _a))
def r_inner(z):
    """iç yüzeyin yarıçapı"""
    return RC - T_IN * max(0.0, 1 - abs(z / HALF_W) ** N_IN) ** (1 / N_IN)

def bend_inside(m, x_center, y_offset, phi_center, scale=1.0):
    """iç yüzeye sar: içeriden bakınca düz okunur, kabartma merkeze doğrudur"""
    for v in m.vertices:
        x, y, d = v.co
        z = (y + y_offset) * scale
        phi = phi_center - (x - x_center) * scale / R_IN
        r = r_inner(z) - (d + E - EMBED)
        v.co = Vector((r * math.cos(phi), r * math.sin(phi), z))
    m.update()

tme = text_mesh(PHRASE, extrude=E)
tobj = bpy.data.objects.new("KorYazi", tme); scene.collection.objects.link(tobj)
self_union(tobj); tme = tobj.data
xa, xb = bounds(tme, 0); ya, yb = bounds(tme, 1)
xc, yc = (xa + xb) / 2, (ya + yb) / 2
gap = (CIRC - REPEAT * (xb - xa)) / REPEAT
print("yazı yüksekliği:", round(yb - ya, 2), "mm"); print("yazı boyutu:", round(SIZE, 3), "mm | cümle uzunluğu:", round(xb - xa, 2), "mm | her ek yerindeki boşluk:", round(gap, 2), "mm")

# x-yüksekliğinin ortası (yıldızı küçük harflerle aynı hizaya koymak için)
om = text_mesh(XREF); oa, ob_ = bounds(om, 1); bpy.data.meshes.remove(om)
z_star = (oa + ob_) / 2 - yc

parts = []
step = 2 * math.pi / REPEAT
flat = tme.copy()
bend(tme, xc, -yc, math.pi / 2)              # 1. tekrar: önde ortalı
for k in range(1, REPEAT):
    mk = flat.copy(); bend(mk, xc, -yc, math.pi / 2 + k * step)
    ok = bpy.data.objects.new("KorYazi%d" % (k + 1), mk); scene.collection.objects.link(ok); parts.append(ok)
if INSIDE:                                   # iç yüz: ortası arkada (önden bakınca görünen duvar)
    k_in = (2 * math.pi * R_IN - GAP) / (xb - xa)
    mi = flat.copy(); bend_inside(mi, xc, -yc, 3 * math.pi / 2, k_in)
    oi = bpy.data.objects.new("KorYaziIc", mi); scene.collection.objects.link(oi); parts.append(oi)
    for dx, h in ((-2.4, 0.75), (0.0, 1.6), (2.4, 0.75)):
        sm = star_mesh(h); bend_inside(sm, -dx, z_star, math.pi / 2, k_in)
        so = bpy.data.objects.new("YildizIc", sm); scene.collection.objects.link(so); parts.append(so)
    print("iç yazı ölçeği:", round(k_in, 3), "| iç yazı yüksekliği:", round((yb - ya) * k_in, 2), "mm")
bpy.data.meshes.remove(flat)
for phi in [math.pi / 2 + step / 2 + k * step for k in range(REPEAT)]:   # ek yerlerinde süs: küçük-büyük-küçük yıldız
    for dx, h in ((-2.4, 0.75), (0.0, 1.6), (2.4, 0.75)):
        sm = star_mesh(h)
        bend(sm, -dx, z_star, phi)
        so = bpy.data.objects.new("Yildiz", sm); scene.collection.objects.link(so); parts.append(so)

bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
tobj.select_set(True); bpy.context.view_layer.objects.active = tobj
bpy.ops.object.join()
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))   # paylaşılan köşeler → küçük glb


# ---------- 3) malzemeler ----------
def principled(name):
    m = bpy.data.materials.new(name)
    if hasattr(m, "use_nodes") and not m.node_tree:
        m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]

gold, g = principled("Altin")
g.inputs["Base Color"].default_value = (1.0, 0.71, 0.29, 1)   # sıcak altın
g.inputs["Metallic"].default_value = 1.0
g.inputs["Roughness"].default_value = 0.25

ember, e = principled("Kor")
e.inputs["Base Color"].default_value = (0.20, 0.012, 0.0, 1)
e.inputs["Metallic"].default_value = 0.0
e.inputs["Roughness"].default_value = 0.4
e.inputs["Emission Color"].default_value = (1.0, 0.075, 0.004, 1)
e.inputs["Emission Strength"].default_value = 1.6

ring.data.materials.append(gold)
tobj.data.materials.append(ember)

# tek nesne: halka + yazı (iki malzeme), orijin merkezde
bpy.ops.object.select_all(action="DESELECT")
tobj.select_set(True); ring.select_set(True)
bpy.context.view_layer.objects.active = ring
bpy.ops.object.join()
ring.name = "KorHalka"
print("vertex:", len(ring.data.vertices), "| üçgen:", sum(len(p.vertices) - 2 for p in ring.data.polygons))

# ---------- 4) önizleme render ----------
world = bpy.data.worlds.new("Dunya"); scene.world = world
if hasattr(world, "use_nodes") and not world.node_tree:
    world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.03, 0.028, 1)

def area(name, loc, size, energy, color):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc
    scene.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = ring
    return o
area("Anahtar", (40, 60, 70), 40, 2.5e5, (1.0, 0.92, 0.82))
area("Dolgu", (-70, 30, 20), 50, 8.0e4, (0.85, 0.9, 1.0))
area("Kontur", (0, -60, 40), 30, 1.5e5, (1.0, 0.8, 0.6))
area("Ust", (0, 10, 90), 60, 1.2e5, (1.0, 0.95, 0.9))

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -12))
floor = bpy.context.active_object; floor.name = "Zemin"
fm, f = principled("Zemin")
f.inputs["Base Color"].default_value = (0.02, 0.018, 0.017, 1)
f.inputs["Roughness"].default_value = 0.35
floor.data.materials.append(fm)

cam_d = bpy.data.cameras.new("Kamera"); cam_d.lens = 90; cam_d.clip_start = 1; cam_d.clip_end = 2000
cam = bpy.data.objects.new("Kamera", cam_d); cam.location = (12, 72, 30)
scene.collection.objects.link(cam); scene.camera = cam
tc = cam.constraints.new("TRACK_TO"); tc.target = ring

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"; prefs.refresh_devices()
for d in prefs.devices: d.use = True
scene.cycles.device = "GPU"
scene.cycles.samples = 160
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1400, 1000
scene.view_settings.view_transform = "AgX"
scene.render.filepath = os.path.join(HERE, "kor_halka_onizleme.png")
if not os.environ.get("SKIP_RENDER"):
    bpy.ops.render.render(write_still=True)

# ---------- 5) mm → m, kaydet, web için glb ----------
bpy.data.objects.remove(floor)
S = 0.001
for o in scene.objects:
    if o is ring:
        continue
    o.location *= S
    if o.type == "LIGHT":
        o.data.size *= S
        o.data.energy *= S * S          # ters kare: aynı aydınlatma
    elif o.type == "CAMERA":
        o.data.clip_start *= S; o.data.clip_end *= S
bpy.ops.object.select_all(action="DESELECT")
ring.select_set(True); bpy.context.view_layer.objects.active = ring
ring.scale = (S, S, S)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kor_halka.blend"))

out = os.path.join(HERE, "kor_halka.glb")
bpy.ops.export_scene.gltf(
    filepath=out, export_format="GLB", use_selection=True, export_apply=True,
    export_yup=True, export_normals=True, export_texcoords=False,
    export_materials="EXPORT", export_cameras=False, export_lights=False,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=7,
    export_draco_position_quantization=13,
    export_draco_normal_quantization=8,
)
print("GLB:", out, round(os.path.getsize(out) / 1024, 1), "KB")
