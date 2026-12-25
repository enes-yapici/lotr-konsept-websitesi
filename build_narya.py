# "Narya" yüzük modeli — Blender arka plan betiği
# Çalıştırma:  Blender -b --factory-startup -P build_narya.py
# mm biriminde kurulur, kaydetmeden önce metreye ölçeklenir. Parmak ekseni Y, taş yukarıda (Z).
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
R = 8.6            # iç yarıçap (iç çap 17.2 mm)
N_TIRTIK = 46      # yakadaki ışınsal tırtık
N_PENCE = 6        # taşı tutan pençe
N_TANE = 30        # her omuzdaki altın tanecik
random.seed(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0     # .blend1 yedeği oluşturma
scene = bpy.context.scene

def ham(tab, x):
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a); t = t * t * (3 - 2 * t) * .4 + t * .6
            return p + (q - p) * t
    return tab[-1][1]
def interp(tab, x):
    """tablo değerleri arasında kırıksız geçiş: ±14° ağırlıklı ortalama"""
    w = [(k, 1 - abs(k) / 15) for k in range(-14, 15, 2)]
    ic = lambda q: 360 - q if q > 180 else abs(q)
    return sum(c * ham(tab, ic(x + k)) for k, c in w) / sum(c for _, c in w)
KALIN = [(0, 2.6), (24, 4.7), (40, 3.6), (60, 2.6), (90, 1.95), (180, 1.6)]
GENIS = [(0, 11.0), (24, 11.0), (40, 9.6), (60, 7.5), (90, 5.2), (180, 4.2)]

def obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); scene.collection.objects.link(o); return o

def active(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o

# ---------- 1) gövde: incelen halka + çanak, tek yumuşak parça ----------
bm = bmesh.new(); SEG, K = 160, 28; rs = []
for i in range(SEG):
    d = 360 * i / SEG; dd = min(d, 360 - d); p = math.radians(d)
    t = interp(KALIN, dd); w = interp(GENIS, dd) / 2
    if dd < 40: t = min(t, 12.3 / math.cos(p) - R)
    ring = []
    for k in range(K):
        a = 2 * math.pi * k / K; c, s = math.cos(a), math.sin(a)
        y = w * math.copysign(abs(c) ** .8, c)
        r = R + .25 * t + (.75 * t * s ** .9 if s >= 0 else -.25 * t * abs(s) ** .35)
        ring.append(bm.verts.new((r * math.sin(p), y, r * math.cos(p))))
    rs.append(ring)
for i in range(SEG):
    A, C = rs[i], rs[(i + 1) % SEG]
    for k in range(K): bm.faces.new((A[k], A[(k + 1) % K], C[(k + 1) % K], C[k]))
govde = obj("Narya", bm)

def revolve(bm, prof, n=96, M=Matrix()):
    R_ = [[bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))) for r, z in prof] for i in range(n)]
    for i in range(n):
        A, C = R_[i], R_[(i + 1) % n]
        for k in range(len(prof) - 1): bm.faces.new((A[k], C[k], C[k + 1], A[k + 1]))
    bm.faces.new([q[0] for q in R_][::-1]); bm.faces.new([q[-1] for q in R_])
bm = bmesh.new()
revolve(bm, [(5.0, 9.6), (5.5, 10.6), (5.9, 11.6), (6.15, 12.4), (6.15, 12.8), (5.95, 12.95), (.5, 12.95)])
canak = obj("Canak", bm)
active(govde); b = govde.modifiers.new("b", "BOOLEAN"); b.operation = "UNION"; b.solver = "EXACT"; b.object = canak
bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(canak)
r = govde.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = .16; bpy.ops.object.modifier_apply(modifier="r")
s = govde.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = 22; bpy.ops.object.modifier_apply(modifier="s")
r = govde.modifiers.new("r2", "REMESH"); r.mode = "VOXEL"; r.voxel_size = .25; bpy.ops.object.modifier_apply(modifier="r2")
def yumusat(n):
    m = govde.modifiers.new("y", "SMOOTH"); m.factor = .5; m.iterations = n; bpy.ops.object.modifier_apply(modifier="y")
def delik():                                       # parmak deliğini yuvarlat, kenarda yumuşak geçiş
    for v in govde.data.vertices:
        q = math.hypot(v.co.x, v.co.z)
        if q > R + .8: continue
        yari = interp(GENIS, math.degrees(abs(math.atan2(v.co.x, v.co.z)))) / 2
        k = max(0.0, min(1.0, (yari - .1 - abs(v.co.y)) / .9)); k = k * k * (3 - 2 * k)
        k *= max(0.0, min(1.0, (R + .8 - q) / .45))
        h = max(R, q + (R - q) * k); v.co.x *= h / q; v.co.z *= h / q
yumusat(45); delik(); yumusat(6); delik()
for p in govde.data.polygons: p.use_smooth = True

# ---------- 2) tırtıklı yaka, pençeler, omuz tanecikleri ----------
bm = bmesh.new()
revolve(bm, [(4.6, 12.0), (5.8, 12.0), (6.15, 12.25), (6.2, 12.55), (6.05, 12.85), (5.3, 12.95)], 96)   # tırtıkların oturduğu bilezik
for k in range(N_TIRTIK):
    a = 2 * math.pi * k / N_TIRTIK
    Mx = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((5.82, 0, 13.0)) @ Matrix.Rotation(math.radians(14), 4, "Y") @ Matrix.Diagonal((1.3, .46, .75, 1))
    v = bmesh.ops.create_cube(bm, size=1, matrix=Mx)["verts"]
    bmesh.ops.bevel(bm, geom=list({e for x in v for e in x.link_edges}), offset=.13, segments=2, profile=.5, affect="EDGES")

def catmull(P, n):
    P = [Vector(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]
for k in range(N_PENCE):                           # dipte geniş, uca doğru sivrilen pençe
    a = 2 * math.pi * (k + .5) / N_PENCE; u = Vector((math.cos(a), math.sin(a), 0)); yan = Vector((-math.sin(a), math.cos(a), 0))
    yol = catmull([u * r + Vector((0, 0, z)) for r, z in ((5.75, 12.8), (5.72, 13.9), (5.38, 14.9), (4.75, 15.85))], 5)
    H = []
    for i, p in enumerate(yol):
        t = i / (len(yol) - 1); d = (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized(); n = d.cross(yan)
        gw, gt = .72 * (1 - t) ** .75 + .04, .34 * (1 - t) ** .6 + .04
        H.append([bm.verts.new(p + yan * gw * math.cos(q) + n * gt * math.sin(q)) for q in (2 * math.pi * j / 10 for j in range(10))])
    for A, C in zip(H, H[1:]):
        for j in range(10): bm.faces.new((A[j], A[(j + 1) % 10], C[(j + 1) % 10], C[j]))
    bm.faces.new(H[0][::-1]); bm.faces.new(H[-1])

agac = BVHTree.FromPolygons([v.co for v in govde.data.vertices], [p.vertices for p in govde.data.polygons])
for side in (1, -1):
    yer = []
    for _ in range(4000):
        if len(yer) >= N_TANE: break
        d = 30 + 42 * random.random() ** 1.35                      # başlığa yakın daha sık
        y = random.uniform(-.43, .43) * interp(GENIS, d)
        p = math.radians(d); u = Vector((side * math.sin(p), 0, math.cos(p)))
        hit, nor, _i, _d = agac.ray_cast(u * 30 + Vector((0, y, 0)), -u)
        if hit is None or math.hypot(hit.x, hit.y) < 6.6 and hit.z > 11.6: continue
        if any((hit - q).length < .98 for q in yer): continue
        yer.append(hit)
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(.33, .43), matrix=Matrix.Translation(hit + nor * .12))
sus = obj("Sus", bm)
active(sus); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))

# ---------- 3) taş ----------
def tas(name, halkalar, M=Matrix()):
    bm = bmesh.new()
    for n, rr, z, o in halkalar:
        for k in range(n):
            a = 2 * math.pi * (k + o) / n; bm.verts.new(M @ Vector((rr * math.cos(a), rr * math.sin(a), z)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
    return obj(name, bm)
yakut = tas("Yakut", [(8, 3.2, 12.2, 0), (16, 5.0, 13.0, 0), (8, 5.05, 14.4, 0), (8, 3.95, 16.3, .5), (4, 2.35, 17.4, .3)])

# ---------- 4) malzemeler ----------
def mat(name, **kw):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m
altin = mat("Altin", Base_Color=(1.0, .66, .27, 1), Metallic=1.0, Roughness=.2)
govde.data.materials.clear(); govde.data.materials.append(altin)   # boolean boş yuva bırakıyor
for p in govde.data.polygons: p.material_index = 0
sus.data.materials.append(altin)
yakut.data.materials.append(mat("Yakut", Base_Color=(.42, .004, .008, 1), Roughness=.0, IOR=1.77, Transmission_Weight=1.0,
                                Emission_Color=(1, .01, .01, 1), Emission_Strength=.03))
bpy.ops.object.select_all(action="DESELECT"); sus.select_set(True); govde.select_set(True)
bpy.context.view_layer.objects.active = govde; bpy.ops.object.join(); govde.name = "Narya"
parca = [govde, yakut]
print("iç çap:", round(2 * min(math.hypot(v.co.x, v.co.z) for v in govde.data.vertices), 2),
      "mm | üçgen:", sum(len(p.vertices) - 2 for o in parca for p in o.data.polygons))

# ---------- 5) önizleme ----------
w = bpy.data.worlds.new("Dunya"); scene.world = w
if not w.node_tree: w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.035, .03, .028, 1)
odak = bpy.data.objects.new("Odak", None); odak.location = (0, 0, 3.5); scene.collection.objects.link(odak)
def track(o): c = o.constraints.new("TRACK_TO"); c.target = odak
for n_, loc, size, en, col in (("Anahtar", (45, -60, 70), 35, 1.8e5, (1, .93, .84)), ("Dolgu", (-75, -30, 25), 45, 9e4, (.85, .92, 1)),
                               ("Kontur", (10, 70, 45), 30, 1.6e5, (1, .85, .68)), ("Ust", (0, -5, 95), 40, 9e4, (1, 1, 1))):
    l = bpy.data.lights.new(n_, "AREA"); l.size = size; l.energy = en; l.color = col
    o = bpy.data.objects.new(n_, l); o.location = loc; scene.collection.objects.link(o); track(o)
cd = bpy.data.cameras.new("Kamera"); cd.lens = 90; cd.clip_start = 1; cd.clip_end = 2000
cam = bpy.data.objects.new("Kamera", cd); scene.collection.objects.link(cam); scene.camera = cam; track(cam)
scene.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.refresh_devices()
for d in pr.devices: d.use = True
scene.cycles.device = "GPU"; scene.cycles.samples = 80; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1200, 1000
views = [("", (55, -61, 49))]
if os.environ.get("KONTROL_DIR"): views += [("yan", (0, -84, 6)), ("ust", (30, -14, 76))]
if not os.environ.get("SKIP_RENDER"):
    for ad, loc in views[::-1]:
        cam.location = loc
        scene.render.filepath = os.path.join(os.environ["KONTROL_DIR"], "narya_%s.png" % ad) if ad else os.path.join(HERE, "narya_onizleme.png")
        bpy.ops.render.render(write_still=True)
cam.location = views[0][1]

# ---------- 6) mm → m, kaydet, glb ----------
S = .001
for o in scene.objects:
    if o in parca: o.data.transform(Matrix.Scale(S, 4)); continue
    o.location *= S
    if o.type == "LIGHT": o.data.size *= S; o.data.energy *= S * S
    elif o.type == "CAMERA": o.data.clip_start *= S; o.data.clip_end *= S
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "narya.blend"))
bpy.ops.object.select_all(action="DESELECT")
for o in parca: o.select_set(True)
out = os.path.join(HERE, "narya.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_normals=True, export_texcoords=False, export_cameras=False, export_lights=False,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
    export_draco_position_quantization=14, export_draco_normal_quantization=12)
print("GLB:", round(os.path.getsize(out) / 1024, 1), "KB")
