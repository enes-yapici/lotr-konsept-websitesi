# "Vilya" yüzük modeli — Blender arka plan betiği
# Çalıştırma:  Blender -b --factory-startup -P build_vilya.py
# mm biriminde kurulur, kaydetmeden önce metreye ölçeklenir. Parmak ekseni Y, taş yukarıda (Z).
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
R = 8.6            # iç yarıçap (iç çap 17.2 mm)
N_BONCUK = 54      # her sıradaki boncuk
N_DIS = 26         # testere dişi sayısı
PHI_E = 88         # yan elmasın açısı (derece)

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
KALIN = [(0, 2.4), (24, 4.6), (40, 3.3), (60, 2.2), (90, 1.75), (180, 1.45)]
GENIS = [(0, 9.0), (24, 8.6), (40, 7.2), (60, 5.5), (82, 3.9), (100, 2.9), (180, 2.7)]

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
govde = obj("Vilya", bm)

def revolve(bm, prof, n=96, M=Matrix()):
    R_ = [[bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))) for r, z in prof] for i in range(n)]
    for i in range(n):
        A, C = R_[i], R_[(i + 1) % n]
        for k in range(len(prof) - 1): bm.faces.new((A[k], C[k], C[k + 1], A[k + 1]))
    bm.faces.new([q[0] for q in R_][::-1]); bm.faces.new([q[-1] for q in R_])
bm = bmesh.new()
revolve(bm, [(4.4, 9.3), (5.0, 10.2), (5.5, 11.1), (5.85, 12.0), (6.05, 12.6), (5.9, 12.95), (.5, 12.95)])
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

# ---------- 2) boncuk sıraları, testere dişleri, yan bilezikler ----------
bm = bmesh.new()
for rr, z, q, o in ((6.12, 12.78, .37, 0), (5.62, 13.2, .33, .5)):
    for k in range(N_BONCUK):
        a = 2 * math.pi * (k + o) / N_BONCUK
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q, matrix=Matrix.Translation((rr * math.cos(a), rr * math.sin(a), z)))
for f in bm.faces: f.smooth = True
for k in range(N_DIS):
    a = 2 * math.pi * k / N_DIS; h = math.pi / N_DIS * .96
    def P(rr, aa, z): return bm.verts.new((rr * math.cos(aa), rr * math.sin(aa), z))
    uz = 14.35 if k % 2 else 14.05
    d_ = [P(5.5, a - h, 12.9), P(5.5, a + h, 12.9), P(5.3, a + h * .62, 13.45), P(4.86, a, uz), P(5.3, a - h * .62, 13.45)]
    i_ = [P(5.12, a - h, 12.9), P(5.12, a + h, 12.9), P(5.0, a + h * .62, 13.45), P(4.72, a, uz - .02), P(5.0, a - h * .62, 13.45)]
    bm.faces.new(d_); bm.faces.new(i_[::-1])
    for j in range(5): bm.faces.new((d_[j], i_[j], i_[(j + 1) % 5], d_[(j + 1) % 5]))
n0 = len(bm.faces)                                # boncukların oturduğu düz bilezik
revolve(bm, [(4.6, 12.0), (5.7, 12.0), (6.05, 12.25), (6.12, 12.55), (6.0, 12.85), (5.3, 12.95)], 96)
bm.faces.ensure_lookup_table()
for f in bm.faces[n0:]: f.smooth = len(f.verts) == 4
r_y = max(math.hypot(v.co.x, v.co.z) for v in govde.data.vertices   # yan taşı gerçek yüzeye oturt
          if abs(v.co.y) < .4 and abs(math.degrees(math.atan2(v.co.x, v.co.z)) - PHI_E) < 3)
def yan(side):   # yerel Z = dışa doğru
    p = math.radians(PHI_E); u = Vector((side * math.sin(p), 0, math.cos(p)))
    return Matrix.Translation(u * r_y) @ u.to_track_quat("Z", "Y").to_matrix().to_4x4()
for side in (1, -1):
    n0 = len(bm.faces)
    revolve(bm, [(1.75, -.9), (1.88, -.3), (1.88, .25), (1.72, .5), (1.45, .56), (1.25, .42), (1.2, .1), (.1, .05)], 40, yan(side))
    bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.smooth = True
sus = obj("Sus", bm)

# ---------- 3) taşlar ----------
def tas(name, halkalar, M=Matrix()):
    bm = bmesh.new()
    for n, rr, z, o in halkalar:
        for k in range(n):
            a = 2 * math.pi * (k + o) / n; bm.verts.new(M @ Vector((rr * math.cos(a), rr * math.sin(a), z)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts, edges=bm.edges)
    return obj(name, bm)
safir = tas("Safir", [(10, 3.0, 12.2, 0), (20, 5.05, 13.0, 0), (10, 4.8, 14.5, 0), (10, 3.7, 15.8, .5), (5, 2.5, 16.5, .25)])
elmas = [tas("Elmas", [(8, .4, .1, 0), (16, 1.27, .42, 0), (8, 1.05, .72, .5), (8, .66, .9, 0)], yan(s)) for s in (1, -1)]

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
safir.data.materials.append(mat("Safir", Base_Color=(.012, .07, .72, 1), Roughness=.0, IOR=1.77, Transmission_Weight=1.0,
                                Emission_Color=(.0, .06, 1, 1), Emission_Strength=.03))
em = mat("Elmas", Base_Color=(.95, .97, 1, 1), Roughness=.0, IOR=2.2, Transmission_Weight=1.0)
for e in elmas: e.data.materials.append(em)
bpy.ops.object.select_all(action="DESELECT"); sus.select_set(True); govde.select_set(True)
bpy.context.view_layer.objects.active = govde; bpy.ops.object.join(); govde.name = "Vilya"
parca = [govde, safir] + elmas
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
views = [("", (52, -57, 46))]
if os.environ.get("KONTROL_DIR"): views += [("yan", (0, -84, 6)), ("ust", (30, -14, 76))]
if not os.environ.get("SKIP_RENDER"):
    for ad, loc in views[::-1]:
        cam.location = loc
        scene.render.filepath = os.path.join(os.environ["KONTROL_DIR"], "vilya_%s.png" % ad) if ad else os.path.join(HERE, "vilya_onizleme.png")
        bpy.ops.render.render(write_still=True)
cam.location = views[0][1]

# ---------- 6) mm → m, kaydet, glb ----------
S = .001
for o in scene.objects:
    if o in parca: o.data.transform(Matrix.Scale(S, 4)); continue
    o.location *= S
    if o.type == "LIGHT": o.data.size *= S; o.data.energy *= S * S
    elif o.type == "CAMERA": o.data.clip_start *= S; o.data.clip_end *= S
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "vilya.blend"))
bpy.ops.object.select_all(action="DESELECT")
for o in parca: o.select_set(True)
out = os.path.join(HERE, "vilya.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
    export_normals=True, export_texcoords=False, export_cameras=False, export_lights=False,
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
    export_draco_position_quantization=14, export_draco_normal_quantization=12)
print("GLB:", round(os.path.getsize(out) / 1024, 1), "KB")
