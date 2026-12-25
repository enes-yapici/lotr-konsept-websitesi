# Kazan cüce: kök > ust (belden eğilir) > kol (omuzdan döner, kazmayı tutar). Yüzü +X'e bakar, boyu 1 birim.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from ortak import *
sc = bosalt(); random.seed(3)
def m(ad, r, p=.8, me=0): return malzeme(ad, r, p, me, pus=False)
M = [m("Kumas", (.16, .055, .030)), m("Deri", (.075, .038, .018), .6), m("Demir", (.32, .32, .34), .38, 1), m("Sakal", (.40, .13, .035), .9), m("Ten", (.52, .27, .17), .6), m("Sap", (.17, .085, .035)), m("Pirinc", (.75, .48, .16), .35, 1)]
def kure(bm, x, y, z, rx, ry, rz, i, g=0, s=2):
    vs = bmesh.ops.create_icosphere(bm, subdivisions=s, radius=1, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((rx, ry, rz, 1)))["verts"]
    for v in vs:
        if g: v.co += V((random.uniform(-g, g), random.uniform(-g, g), random.uniform(-g, g)))
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def boru(bm, p, q, r, t, i, n=12):
    p, q = V(p), V(q); d = q - p; vs = bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=t, depth=d.length, matrix=Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())["verts"]
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def parca(ad, bm, orijin, ebeveyn=None):
    bmesh.ops.translate(bm, vec=-V(orijin), verts=bm.verts); o = bm_ag(ad, bm, M, sc.collection); o.location = V(orijin) - (V(ebeveyn[1]) if ebeveyn else V()); o.parent = ebeveyn[0] if ebeveyn else None
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=rad(42)); return o
bm = bmesh.new()                                              # bacaklar
for s, x in ((-1, .07), (1, -.07)):
    boru(bm, (x * .3, s * .10, .40), (x, s * .125, .17), .105, .085, 0); boru(bm, (x, s * .125, .02), (x, s * .125, .20), .10, .095, 1); kure(bm, x + .06, s * .13, .055, .145, .085, .065, 1); boru(bm, (x, s * .125, .185), (x, s * .125, .215), .108, .108, 6)
kok = parca("bacak", bm, (0, 0, 0))
bm = bmesh.new(); B = (0, 0, .38)                             # gövde ve baş
kure(bm, 0, 0, .50, .205, .235, .20, 0); kure(bm, .01, 0, .60, .19, .245, .14, 0); boru(bm, (0, 0, .28), (0, 0, .44), .225, .20, 0, 16); boru(bm, (0, 0, .405), (0, 0, .455), .218, .216, 1, 18); kutu(bm, .212, 0, .400, .03, .085, .06, 6)
for s in (-1, 1): kure(bm, 0, s * .215, .655, .10, .085, .075, 2)
kure(bm, .03, 0, .79, .112, .108, .12, 4); kure(bm, .145, 0, .785, .034, .028, .030, 4); kure(bm, .085, 0, .765, .075, .10, .07, 3, .004)
for i in range(16):                                           # örgülü sakal
    a = (i - 7.5) / 7.5; boru(bm, (.10 - .05 * abs(a), a * .095, .765), (.20 - .06 * abs(a), a * .070, .47 + .10 * abs(a)), .030, .010, 3, 6)
for s in (-1, 1): boru(bm, (.15, s * .03, .745), (.165, s * .085, .60), .022, .010, 3, 6); kure(bm, .115, s * .040, .825, .035, .030, .013, 3, 0, 1)
kure(bm, .01, 0, .845, .132, .130, .115, 2); boru(bm, (.01, 0, .815), (.01, 0, .845), .143, .141, 6, 20); boru(bm, (.01, 0, .94), (.01, 0, 1.0), .035, .004, 6, 8); kutu(bm, .145, 0, .765, .016, .026, .085, 2)
ust = parca("ust", bm, B, (kok, (0, 0, 0)))
bm = bmesh.new(); K = (.02, 0, .645)                          # iki kol + kazma (kazma öne uzanır)
E1, E2 = (.30, -.020, .60), (.44, .025, .62)
for s, e in ((-1, E1), (1, E2)):
    o = (.02, s * .225, .640); d = (.17, s * .185, .53); boru(bm, o, d, .070, .058, 0); kure(bm, *d, .060, .060, .060, 0); boru(bm, d, e, .054, .040, 4); kure(bm, *e, .050, .046, .046, 4); t = V(d).lerp(V(e), .55); boru(bm, t, V(d).lerp(V(e), .85), .054, .048, 1)
boru(bm, (.16, -.05, .585), (.86, .13, .665), .021, .019, 5, 8); c = V((.84, .125, .662)); kure(bm, *c, .040, .034, .045, 2)
for s in (-1, 1):
    P = [c + V((-.055 * (t ** 2) * 1.6, 0, s * .27 * t)) for t in (0, .35, .7, 1)]
    for (p, r), (q, t) in zip(list(zip(P, (.036, .030, .020, .003)))[:-1], list(zip(P, (.036, .030, .020, .003)))[1:]): boru(bm, p, q, r, t, 2, 8)
kol = parca("kol", bm, K, (ust, B))
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cuce_kazici.glb"); bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True, export_texcoords=False, export_draco_mesh_compression_enable=True, export_draco_position_quantization=12)
print("CUCE GLB", round(os.path.getsize(out) / 1024, 1), "KB", sum(len(o.data.polygons) for o in sc.objects))
ust.rotation_euler[1] = rad(16); kol.rotation_euler[1] = rad(-28)
for p, e, r in (((3, -3, 3), 260, (1, .55, .25)), ((-3, -2, 3), 160, (.4, .6, 1))):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = 1.5; l.color = r; o = bpy.data.objects.new("l", l); o.location = p; o.rotation_euler = (V((0, 0, .5)) - V(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
kamera(sc, (.9, -3.4, .9), (.22, 0, .5), 60); cizim(sc, arg("cikti", "/tmp") + "/cuce.png", 700, 600, 32, True)
