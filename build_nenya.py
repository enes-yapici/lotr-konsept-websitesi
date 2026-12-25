# "Nenya" yüzük modeli — Blender arka plan betiği
# Çalıştırma:  Blender -b --factory-startup -P build_nenya.py
# mm biriminde kurulur, kaydetmeden önce metreye ölçeklenir. Parmak ekseni Y, taş yukarıda (Z).
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)

R_CORE = 9.35     # tel demetinin merkez yarıçapı (iç çap ~17 mm)
N_TEL = 6         # tel sayısı
TEL_R = 0.40      # tel yarıçapı
BURGU = 1.5       # demetin halka boyunca dönüş sayısı
Z_H = 12.2        # çerçeve yüksekliği
H_IN, H_OUT = 4.1, 5.7    # çerçeve iç/dış yarıçapı
N_CIZGI = 52      # çerçevedeki ışınsal çubuk sayısı

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bm = bmesh.new()   # bütün metal parçalar

def catmull(P, n):
    P = [Vector(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]

def tube(pts, rad, sides=8, closed=False):
    """yol boyunca boru; rad(t) t∈[0,1]"""
    n = len(pts); rings = []; N = None
    for i, p in enumerate(pts):
        T = ((pts[(i + 1) % n] - pts[i - 1]) if closed else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])).normalized()
        N = T.orthogonal().normalized() if N is None else (N - T * N.dot(T)).normalized()
        B = T.cross(N); r = rad(i / (n - 1))
        rings.append([bm.verts.new(p + r * (math.cos(a) * N + math.sin(a) * B))
                      for a in (2 * math.pi * s / sides for s in range(sides))])
    for i in range(n if closed else n - 1):
        A, C = rings[i], rings[(i + 1) % n]
        for s in range(sides):
            bm.faces.new((A[s], A[(s + 1) % sides], C[(s + 1) % sides], C[s]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])

def bead(p, r):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))

def circle(r, z, n=96):
    return [Vector((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]

# ---------- 1) halka: dolanan teller, omuzlardan sonra açılıp çerçeveyi taşır ----------
PHI0 = math.radians(44)
def tel_pt(i, phi):
    psi = 2 * math.pi * i / N_TEL + BURGU * (phi - math.pi)
    r = R_CORE + 0.42 * math.cos(psi); y = 0.78 * math.sin(psi)
    return Vector((r * math.sin(phi), y, r * math.cos(phi)))

def acilma(i, side):
    """demet ucundan çerçevenin altına giden kontrol noktaları"""
    phi = PHI0 if side > 0 else 2 * math.pi - PHI0
    e = tel_pt(i, phi)
    sira = sorted(range(N_TEL), key=lambda k: tel_pt(k, phi).y).index(i)
    u = sira / (N_TEL - 1) * 2 - 1                 # -1..1, teller çaprazlaşmasın
    a = u * math.radians(66)
    k = 0.35 * (1 if sira % 2 else -1)
    return e, [Vector((side * (4.5 + k * .5), u * 1.25, 8.75)),
               Vector((side * (3.55 + k * .4) , u * 1.9, 10.2)),
               Vector((side * 4.0 * math.cos(a * .8), 4.0 * math.sin(a * .8), 11.35)),
               Vector((side * 4.95 * math.cos(a), 4.95 * math.sin(a), Z_H - 0.12))]

for i in range(N_TEL):
    n = 26
    orta = [tel_pt(i, PHI0 + (2 * math.pi - 2 * PHI0) * k / n) for k in range(n + 1)]
    _, sag = acilma(i, 1); _, sol = acilma(i, -1)
    yol = catmull(sag[::-1] + orta + sol, 5)
    tube(yol, lambda t: TEL_R * (0.62 + 0.38 * min(1, min(t, 1 - t) / 0.12)))

# omuz boncukları
for side in (1, -1):
    for k in range(17):
        phi = math.radians(47 + 1.75 * k + random.uniform(-.6, .6))
        y = random.uniform(-1, 1) * (1.0 - 0.035 * k)
        r = R_CORE + 0.80 - 0.22 * abs(y)
        bead(Vector((side * r * math.sin(phi), y, r * math.cos(phi))), random.uniform(.17, .29))

# ---------- 2) çerçeve: iki kenar, taban, ışınsal çubuklar, boncuklar ----------
S = 96
prof = [(H_IN, .0), (H_OUT, .0), (H_OUT, .22), (H_IN, .22)]
rs = [[bm.verts.new((r * math.cos(2 * math.pi * k / S), r * math.sin(2 * math.pi * k / S), Z_H + z)) for r, z in prof] for k in range(S)]
for k in range(S):
    A, C = rs[k], rs[(k + 1) % S]
    for j in range(4):
        bm.faces.new((A[j], C[j], C[(j + 1) % 4], A[(j + 1) % 4]))
tube(circle(H_OUT, Z_H + .2), lambda t: .27, 8, True)
tube(circle(H_IN, Z_H + .16), lambda t: .19, 8, True)
for k in range(N_CIZGI):
    a = 2 * math.pi * k / N_CIZGI
    M = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(((H_IN + H_OUT) / 2, 0, Z_H + .36)) @ Matrix.Diagonal((1.12, .27, .44, 1))
    v = bmesh.ops.create_cube(bm, size=1, matrix=M)["verts"]
    ed = list({e for x in v for e in x.link_edges})
    bmesh.ops.bevel(bm, geom=ed, offset=.06, segments=1, affect="EDGES")
for merkez, adet in ((25, 9), (150, 7), (208, 9), (322, 8), (85, 4), (268, 4)):   # iç kenarda düzensiz kümeler
    for _ in range(adet):
        a = math.radians(merkez + random.uniform(-17, 17)); r = H_IN + random.uniform(-.28, .42)
        bead(Vector((r * math.cos(a), r * math.sin(a), Z_H + .42)), random.uniform(.17, .27))
for merkez in (12, 58, 118, 172, 232, 295):                                     # dış kenarda organik çıkıntılar
    for d, q in ((-4.5, .2), (0, .3), (4.5, .2)):
        a = math.radians(merkez + d); bead(Vector(((H_OUT + .2) * math.cos(a), (H_OUT + .2) * math.sin(a), Z_H + .2)), q)

# ---------- 3) taş yuvası: çerçeveden taşa kıvrılan kollar + tırnaklar ----------
for k in range(6):
    a = math.radians(30 + 60 * k); u = Vector((math.cos(a), math.sin(a), 0)); z = Vector((0, 0, 1))
    tube(catmull([u * 4.1 + z * (Z_H + .05), u * 3.5 + z * (Z_H - .75), u * 2.95 + z * (Z_H - .55), u * 3.2 + z * (Z_H + .5),
                  u * 3.0 + z * (Z_H + 1.35), u * 2.35 + z * (Z_H + 1.75)], 6), lambda t: .27 - .07 * t)
    bead(u * 2.35 + z * (Z_H + 1.75), .24)
tube(circle(2.3, Z_H - 1.15, 64), lambda t: .2, 8, True)      # alt halka
for k in range(6):
    a = math.radians(30 + 60 * k); u = Vector((math.cos(a), math.sin(a), 0)); z = Vector((0, 0, 1))
    tube(catmull([u * 2.3 + z * (Z_H - 1.15), u * 2.95 + z * (Z_H - 1.0), u * 3.4 + z * (Z_H - .72)], 4), lambda t: .2)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Nenya"); bm.to_mesh(me); bm.free()
ring = bpy.data.objects.new("Nenya", me); scene.collection.objects.link(ring)

# ---------- 4) ham elmas: düzensiz yüzeyli dışbükey kristal ----------
bs = bmesh.new()
for k in range(64):
    zz = 1 - 2 * (k + .5) / 64; q = math.sqrt(1 - zz * zz); a = k * 2.39996
    j = random.uniform(.90, 1.05)
    bs.verts.new((2.95 * q * math.cos(a) * j, 2.95 * q * math.sin(a) * j, Z_H + .75 + 1.95 * zz * j))
h = bmesh.ops.convex_hull(bs, input=bs.verts)
bmesh.ops.delete(bs, geom=[v for v in bs.verts if not v.link_faces], context="VERTS")
bmesh.ops.dissolve_limit(bs, angle_limit=math.radians(9), verts=bs.verts, edges=bs.edges)
bmesh.ops.recalc_face_normals(bs, faces=bs.faces)
sm = bpy.data.meshes.new("Elmas"); bs.to_mesh(sm); bs.free()
tas = bpy.data.objects.new("Elmas", sm); scene.collection.objects.link(tas)

# ---------- 5) malzemeler ----------
def mat(name, **kw):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m
me.materials.append(mat("Mithril", Base_Color=(.84, .87, .91, 1), Metallic=1.0, Roughness=.2))
sm.materials.append(mat("Elmas", Base_Color=(.93, .97, 1, 1), Roughness=.0, IOR=2.2, Transmission_Weight=1.0,
                        Emission_Color=(.75, .88, 1, 1), Emission_Strength=.03))
bpy.ops.object.select_all(action="DESELECT"); ring.select_set(True); bpy.context.view_layer.objects.active = ring
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
rmin = min(math.hypot(v.co.x, v.co.z) for v in me.vertices)
print("iç çap:", round(2 * rmin, 2), "mm | yükseklik:", round(max(v.co.z for v in sm.vertices), 2),
      "| üçgen:", sum(len(p.vertices) - 2 for o in (me, sm) for p in o.polygons))

# ---------- 6) önizleme ----------
w = bpy.data.worlds.new("Dunya"); scene.world = w
if not w.node_tree: w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.03, .035, .045, 1)
odak = bpy.data.objects.new("Odak", None); odak.location = (0, 0, 3); scene.collection.objects.link(odak)
def track(o): c = o.constraints.new("TRACK_TO"); c.target = odak
for n_, loc, size, en, col in (("Anahtar", (45, -60, 70), 35, 1.8e5, (1, .97, .92)), ("Dolgu", (-75, -30, 25), 45, 9e4, (.8, .9, 1)),
                               ("Kontur", (10, 70, 45), 30, 1.6e5, (.85, .93, 1)), ("Ust", (0, -5, 95), 40, 9e4, (1, 1, 1))):
    l = bpy.data.lights.new(n_, "AREA"); l.size = size; l.energy = en; l.color = col
    o = bpy.data.objects.new(n_, l); o.location = loc; scene.collection.objects.link(o); track(o)
cd = bpy.data.cameras.new("Kamera"); cd.lens = 90; cd.clip_start = 1; cd.clip_end = 2000
cam = bpy.data.objects.new("Kamera", cd); scene.collection.objects.link(cam); scene.camera = cam; track(cam)
scene.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.refresh_devices()
for d in pr.devices: d.use = True
scene.cycles.device = "GPU"; scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1200, 1000
views = [("", (38, -62, 38))]
if os.environ.get("KONTROL_DIR"): views += [("yan", (0, -84, 6)), ("ust", (0, -14, 84))]
if not os.environ.get("SKIP_RENDER"):
    for ad, loc in views[::-1]:
        cam.location = loc
        scene.render.filepath = os.path.join(os.environ["KONTROL_DIR"], "nenya_%s.png" % ad) if ad else os.path.join(HERE, "nenya_onizleme.png")
        bpy.ops.render.render(write_still=True)
cam.location = views[0][1]

# ---------- 7) mm → m, kaydet, glb ----------
K = .001
for o in scene.objects:
    if o in (ring, tas): o.data.transform(Matrix.Scale(K, 4)); continue
    o.location *= K
    if o.type == "LIGHT": o.data.size *= K; o.data.energy *= K * K
    elif o.type == "CAMERA": o.data.clip_start *= K; o.data.clip_end *= K
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "nenya.blend"))
bpy.ops.object.select_all(action="DESELECT"); ring.select_set(True); tas.select_set(True)
out = os.path.join(HERE, "nenya.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_normals=True, export_texcoords=False, export_cameras=False, export_lights=False,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
    export_draco_position_quantization=13, export_draco_normal_quantization=8)
print("GLB:", round(os.path.getsize(out) / 1024, 1), "KB")
