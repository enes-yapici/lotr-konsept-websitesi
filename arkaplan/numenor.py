# Númenor: liman kenti, dev heykel, ateş kulesi, karlı dağ
# Blender -b --factory-startup -P arkaplan/numenor.py -- gen=2560 ornek=96
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from ortak import *
sc = bosalt(); random.seed(4); rs = np.random.RandomState(4); KOL = sc.collection
Pus.renk = (.42, .56, .74); Pus.olcek = 1700; Pus.bas = 150; Pus.guc = .62

tas = malzeme("Tas", (.40, .30, .19), desen=(.12, (.62, .50, .34), .5), kabart=.15); acik = malzeme("Acik", (.66, .55, .40), desen=(.08, (.48, .38, .25), .6))
koyu = malzeme("Bosluk", (.035, .030, .030)); cati = malzeme("Cati", (.42, .27, .18), desen=(.3, (.55, .40, .28), .6)); mavi = malzeme("Mavi", (.10, .22, .42), .5)
agac = malzeme("Agac", (.035, .060, .022), desen=(.4, (.075, .10, .035), .5)); ahsap = malzeme("Ahsap", (.13, .07, .035)); yelken = malzeme("Yelken", (.75, .66, .50)); altin = malzeme("Altin", (.9, .6, .2), .3, 1)
alev = malzeme("Alev", (1, .4, .05), isik=(1, .36, .05), isik_guc=22, pus=False)

# ---------- koy ve yamaçlar ----------
def yukseklik(x, y):
    kiyi = 88 - .16 * y + 26 * (fbm(y / 90 + 3, np.sign(x) * 5 + y * 0, 3, 2) - .5) * 2 + 10 * (fbm(x / 25, y / 25, 3, 9) - .5)
    d = np.maximum(np.abs(x + 8) - np.maximum(kiyi, 0), (y - 265) * .9 + 22 * (fbm(x / 60, y / 60, 3, 5) - .5))
    h = 78 * (1 - np.exp(-np.maximum(d, 0) / 75)) * (.75 + .6 * fbm(x / 110, y / 110, 4, 21)) + 135 * ys(70, 330, d) * fbm(x / 130, y / 130, 5, 31, True) + 34 * ys(0, 40, d) * fbm(x / 34, y / 34, 4, 41, True)
    b = 8.5; q = h / b; h2 = (np.floor(q) + ys(.50, 1.0, q - np.floor(q))) * b                       # setler
    return np.where(d > 0, h * .35 + h2 * .65 + 1.2, -4), d
xs, yy = np.meshgrid(np.linspace(-460, 460, 620), np.linspace(-125, 640, 520), indexing="ij"); Z, D = yukseklik(xs, yy)
kaya = malzeme("Kaya", (.27, .20, .14), desen=(.05, (.52, .43, .32), .5), kabart=.6); n, l = kaya.node_tree.nodes, kaya.node_tree.links; b = n["Principled BSDF"]; eski = b.inputs["Base Color"].links[0].from_socket   # düz yerler yeşil
g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], s.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs[1].default_value = .72; r.inputs[2].default_value = .93; l.new(s.outputs[2], r.inputs[0])
k = n.new("ShaderNodeMix"); k.data_type = "RGBA"; l.new(r.outputs[0], k.inputs[0]); l.new(eski, k.inputs[6]); k.inputs[7].default_value = (.055, .075, .022, 1); l.new(k.outputs[2], b.inputs["Base Color"])
arazi("Yamac", xs, yy, Z, kaya)
def zem(x, y): h, d = yukseklik(np.array([float(x)]), np.array([float(y)])); return float(h[0]), float(d[0])

# ---------- bina kalıpları ----------
def ev(w, d, h, kat, ust, kol_=False):
    bm = bmesh.new(); kutu(bm, 0, 0, -8, w, d, h + 8, 0); kutu(bm, 0, 0, h, w + .7, d + .7, .5, 1)
    kh = h / kat
    for k in range(kat):
        for yon, uz, s in (("y", w, -1), ("y", w, 1), ("x", d, 1), ("x", d, -1)):
            a = max(2, int(uz / 1.9))
            for i in range(a):
                p = (i + .5) / a * uz - uz / 2
                if yon == "y": kemer(bm, p, s * (d / 2 + .03), k * kh + kh * .22, uz / a * .46, kh * .58, 2, "y", s)
                else: kemer(bm, s * (w / 2 + .03), p, k * kh + kh * .22, uz / a * .46, kh * .58, 2, "x", s)
        if k: kutu(bm, 0, 0, k * kh - .1, w + .35, d + .35, .28, 1)
    if ust == "kubbe":
        silindir(bm, 0, 0, h + .5, min(w, d) * .36, min(w, d) * .36, 1.4, 16, 1); v = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=min(w, d) * .36, matrix=Matrix.Translation((0, 0, h + 1.9)))["verts"]
        for f in {f for q in v for f in q.link_faces}: f.material_index = 4
    elif ust == "cati":
        v = [bm.verts.new(p) for p in ((-w / 2 - .4, -d / 2 - .4, h + .5), (w / 2 + .4, -d / 2 - .4, h + .5), (w / 2 + .4, d / 2 + .4, h + .5), (-w / 2 - .4, d / 2 + .4, h + .5), (-w / 2 + 1, 0, h + 2.4), (w / 2 - 1, 0, h + 2.4))]
        for q in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)): bm.faces.new([v[i] for i in q]).material_index = 3
    elif ust == "teras": kutu(bm, w * .16, d * .1, h + .5, w * .5, d * .55, 2.6, 0); kutu(bm, w * .16, d * .1, h + 3.1, w * .54, d * .6, .3, 1)
    if kol_:
        for i in range(int(w / 1.7) + 1): silindir(bm, -w / 2 + i * w / int(w / 1.7), -d / 2 - 1.5, 0, .28, .24, h * .7, 8, 1)
        kutu(bm, 0, -d / 2 - 1, h * .7, w + .8, 2.2, .6, 1)
    return bm_ag("ev", bm, [tas, acik, koyu, cati, mavi])
KALIP = [ev(7, 6, 5, 1, "teras"), ev(9, 7, 8, 2, "cati"), ev(6, 6, 9, 3, "teras"), ev(12, 8, 7, 2, "cati", True), ev(8, 8, 8, 2, "kubbe"), ev(14, 8, 9, 2, "teras"), ev(5, 5, 14, 4, "cati"), ev(16, 9, 6, 1, "teras", True)]
dolu = {}; adet = 0
for _ in range(19000):
    x, y = rs.uniform(-330, 330), rs.uniform(-95, 420); h, d = zem(x, y)
    if d < 1.5 or h > 150 or rs.rand() > math.exp(-d / 85) * .95 * (.35 + 1.1 * fbm(np.array([x / 55]), np.array([y / 55]), 3, 61)[0]) or (abs(x + 52) < 40 and 150 < y < 235): continue
    c = (int(x // 10.5), int(y // 10.5))
    if c in dolu: continue
    dolu[c] = 1; adet += 1; hx = (zem(x + 5, y)[0] - zem(x - 5, y)[0]); hy = (zem(x, y + 5)[0] - zem(x, y - 5)[0]); don = math.atan2(hy, hx) - math.pi / 2 if abs(hx) + abs(hy) > 1 else rs.uniform(0, 6)
    yerlestir("b", KALIP[rs.randint(len(KALIP))], x, y, h - .6, don + rs.uniform(-.15, .15), float(rs.uniform(.85, 1.35)), KOL)

# ---------- ağaçlar ----------
bm = bmesh.new(); silindir(bm, 0, 0, 0, 1.0, .9, 5, 8); silindir(bm, 0, 0, 4.9, .95, .05, 5, 8); servi = bm_ag("servi", bm, [agac])
bm = bmesh.new()
for i in range(7): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(1.4, 2.4), matrix=Matrix.Translation((random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(1.6, 3.6))))
cali = bm_ag("cali", bm, [agac])
for _ in range(15000):
    x, y = rs.uniform(-400, 400), rs.uniform(-110, 500); h, d = zem(x, y)
    if d < 4 or (int(x // 10.5), int(y // 10.5)) in dolu and rs.rand() < .8 or fbm(np.array([x / 45]), np.array([y / 45]), 3, 77)[0] < .36: continue
    yerlestir("a", servi if rs.rand() < .45 else cali, x, y, h - .5, rs.uniform(0, 6), float(rs.uniform(.8, 1.9)), KOL)

# ---------- su kemeri / köprü ----------
def kopru(x0, y0, x1, y1, z, n, gen=6):
    L = math.hypot(x1 - x0, y1 - y0) / n; bm = bmesh.new(); R = L * .40
    for i in range(n):
        X = i * L; kutu(bm, X, 0, -z, L * .2, gen, z + 4, 0); kutu(bm, X, 0, -z * .5, L * .26, gen + .8, 1, 1)
        P = [(X + L / 2 - R * math.cos(math.pi * k / 12), -R * .9 + R * math.sin(math.pi * k / 12)) for k in range(13)]
        for (a, b_), (c, e) in zip(P, P[1:]):
            q = [[bm.verts.new((u, s * gen / 2, w)) for u, w in ((a, b_), (c, e), (c, 4), (a, 4))] for s in (-1, 1)]
            bm.faces.new(q[0]); bm.faces.new(q[1][::-1]); bm.faces.new((q[0][0], q[1][0], q[1][1], q[0][1]))
    kutu(bm, L * n / 2, 0, 4, L * n + 4, gen + 1.4, 1.6, 1); o = bm_ag("kopru", bm, [tas, acik], KOL); o.location = (x0, y0, z); o.rotation_euler[2] = math.atan2(y1 - y0, x1 - x0)
kopru(-250, 150, -72, 205, 52, 7); kopru(-20, 268, 150, 236, 40, 8); kopru(-260, 40, -96, 62, 30, 7)
# rıhtım duvarı
bm = bmesh.new()
for i in range(26):
    y = -90 + i * 11
    for s in (-1, 1):
        x = -8
        while abs(x + 8) < 200 and zem(x, y)[1] < 0: x += s * 2
        kutu(bm, x + s * 3, y, -4, 9, 11.4, 8.2, 0); kutu(bm, x + s * 2.5, y, 4.2, 10, 11.4, .6, 1); kemer(bm, x - s * 1.55, y, -1, 6, 4.4, 2, "x", -s)
bm_ag("rihtim", bm, [tas, acik, koyu], KOL)

# ---------- dev heykel: pelerinli kral ----------
bm = bmesh.new(); N = 90
def kat(prof, kiv, cx=0, cy=0, faz=0):
    H = []
    for z, rx, ry, kv in prof:
        H.append([bm.verts.new((cx + rx * math.cos(a) * (1 + kv * math.sin(kiv * a + faz + z * .03)), cy + ry * math.sin(a) * (1 + kv * math.sin(kiv * a + faz + z * .03)), z)) for a in (2 * math.pi * i / N for i in range(N))])
    for A, C in zip(H, H[1:]):
        for i in range(N): bm.faces.new((A[i], A[(i + 1) % N], C[(i + 1) % N], C[i]))
    bm.faces.new(H[0][::-1]); bm.faces.new(H[-1])
kat([(0, 15, 12, .10), (18, 12.5, 10, .09), (36, 10.5, 8, .06), (48, 8.6, 6.4, .03), (56, 9.6, 6.4, .02), (64, 11.0, 6.2, .01), (68, 8.5, 5.2, 0), (71, 3.6, 3.4, 0), (74, 3.2, 3.2, 0)], 11)
kat([(-2, 24, 13, .09), (22, 20, 11, .08), (44, 16, 9, .05), (60, 14, 7.5, .02), (69, 9.5, 5.5, 0), (72, 5, 4.2, 0)], 13, 0, 5.5, 1)     # pelerin
def kure(x, y, z, rx, ry, rz): bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((rx, ry, rz, 1)))
def kol(P):
    for (p, r), (q, t) in zip(P, P[1:]):
        p, q = V(p), V(q); d = q - p; bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=t, depth=d.length, matrix=Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()); kure(*q, t, t, t)
kure(0, -.6, 79, 4.3, 4.8, 5.8); kure(0, 1.6, 78.5, 5.2, 4.6, 6.6); kure(0, -5.0, 78.5, .9, 1.4, 1.6); kure(0, -3.4, 73.8, 2.8, 2.6, 3.4)      # baş, saç, burun, sakal
bmesh.ops.create_cone(bm, segments=24, radius1=5.2, radius2=5.6, depth=2.2, cap_ends=True, matrix=Matrix.Translation((0, .4, 82.6)))
kol([((9, 0, 65), 4.2), ((20, -5, 66), 3.4), ((31, -9, 73), 2.2), ((35, -10, 76), 1.7)])                                              # uzanan kol
for i, a in enumerate((-.5, -.18, .14, .46)): kol([((35, -10, 76), .8), ((38.6 + .2 * i, -10.5 + a * 2, 78 + a * 5), .55)])
kol([((14, -2, 65), 4.6), ((20, -3, 52), 3.4), ((23, -2, 40), 1.6)]); kol([((24, -6, 67), 3.2), ((26, -5, 57), 1.2)])                    # sarkan yen
kol([((-9, 0, 65), 4.2), ((-12, -5, 55), 3.4), ((-2, -10.5, 50), 2.3)]); kure(0, -11, 50, 2.4, 2.2, 2.6)                                  # kabzadaki kol
kutu(bm, 0, -12.2, 5, 2.0, 1.2, 42); kutu(bm, 0, -12.2, 46.5, 9.5, 1.5, 1.6); kutu(bm, 0, -12.2, 48, 1.3, 1.3, 8); kure(0, -12.2, 57, 1.5, 1.5, 1.5)
heykel = bm_ag("heykel", bm, [malzeme("HeykelTas", (.52, .42, .29), desen=(.09, (.34, .27, .18), .7), kabart=.35)], KOL); heykel.location = (-52, 178, 26); heykel.scale = (1.28,) * 3; heykel.rotation_euler[2] = .12
bpy.context.view_layer.objects.active = heykel; heykel.select_set(True); r = heykel.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = .42; s = heykel.modifiers.new("s", "SMOOTH"); s.iterations = 3
bm = bmesh.new(); silindir(bm, 0, 0, -30, 46, 32, 32, 14); silindir(bm, 0, 0, 0, 34, 31, 4, 24, 1); o = bm_ag("kaide", bm, [kaya, acik], KOL); o.location = (-52, 178, 22)

# ---------- ateş kulesi (solda önde) ----------
bm = bmesh.new(); kademe = [(0, 11, 9.8, 14), (14, 8.6, 7.9, 30), (44, 7.6, 7.2, 14), (58, 5.6, 5.2, 12)]
for z, r1, r2, h in kademe:
    silindir(bm, 0, 0, z, r1, r2, h, 8, 0); silindir(bm, 0, 0, z + h - .8, r2 + 1.5, r2 + 1.9, 1.3, 8, 1)
    for i in range(8):
        a = rad(45 * i + 22.5); M = Matrix.Rotation(a, 4, "Z"); r = (r1 + r2) / 2 * math.cos(rad(22.5)); w = r * .5
        n0 = len(bm.faces); f = kemer(bm, 0, 0, h * .14, w, h * .68, 2, "y", -1, True); bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, z)) @ M @ Matrix.Translation((0, -r - .12, 0)), verts=list(f.verts))
        M2 = Matrix.Rotation(rad(45 * i), 4, "Z"); kutu(bm, 0, -r1 - .1, z, 1.1, 1.9, h * .92, 1, M2); silindir(bm, 0, -r1 - .4, z + h * .9, .7, .02, h * .16 + 2, 4, 1, M2)
silindir(bm, 0, 0, 70, 6.2, 7.4, 2.4, 16, 1); silindir(bm, 0, 0, 72, 5.4, 6.4, 1.8, 16, 2)
kule = bm_ag("kule", bm, [tas, acik, koyu], KOL); KX, KY = -66, -46; kule.location = (KX, KY, 6); kule.rotation_euler[2] = .2
bm = bmesh.new()
for i in range(16): silindir(bm, random.uniform(-3, 3), random.uniform(-3, 3), 0, random.uniform(1.2, 2.2), 0, random.uniform(3, 8.5), 7)
bm.free()                                     # alev sitede canlı yanar
x, y = np.meshgrid(np.linspace(-34, 34, 90), np.linspace(-34, 34, 90), indexing="ij"); q = np.hypot(x, y)
arazi("ada", x + KX, y + KY, -3 + 13 * ys(33, 13, q) * (.75 + .5 * fbm(x / 9, y / 9, 4, 3, True)), kaya)
for _ in range(110):
    a, r = rs.uniform(0, 6.28), rs.uniform(12, 25); yerlestir("a", cali, KX + r * math.cos(a), KY + r * math.sin(a), -3 + 12 * float(ys(33, 13, np.array(r))), a, float(rs.uniform(.5, 1.1)), KOL)

# ---------- gemiler ----------
def gemi():
    bm = bmesh.new(); H = []
    for t in np.linspace(0, 1, 13):
        w = 1.9 * math.sin(math.pi * min(1, t * .92 + .06)) ** .6; z = .8 + 2.8 * abs(2 * t - 1) ** 2.6; H.append([bm.verts.new((t * 17 - 8.5, s * w * k, zz)) for s, k, zz in ((-1, 1, z + .9), (-1, .8, .1), (0, 0, -.8), (1, .8, .1), (1, 1, z + .9))])
    for A, C in zip(H, H[1:]):
        for i in range(4): bm.faces.new((A[i], A[i + 1], C[i + 1], C[i]))
        bm.faces.new((A[4], A[0], C[0], C[4]))
    for x, h in ((-3, 11), (3, 13)):
        silindir(bm, x, 0, 0, .17, .1, h, 6); kutu(bm, x, 0, h * .84, .2, 8.4, .2)
        for i in range(9): silindir(bm, x, -3.8 + i * .95, h * .84 - .8, .38, .45, .9, 6, 1)
    return bm_ag("gemi", bm, [ahsap, yelken])
G = gemi()
for x, y, d, s in ((18, -12, .5, .9), (50, -70, 2.6, 1.25), (-14, 40, .2, 1), (34, 60, 1.2, 1), (-30, 92, 2.8, .9), (6, 120, .4, .9), (56, 30, .1, 1), (28, 150, 2, .8), (-24, 0, 3.4, 1), (70, -20, .9, 1.1)): yerlestir("gemi", G, x, y, .4, d, s, KOL)

# ---------- karlı dağ ----------
x, y = np.meshgrid(np.linspace(-900, 900, 420), np.linspace(-520, 520, 260), indexing="ij"); q = np.hypot(x, y * 1.25)
z = 620 * np.maximum(0, 1 - q / 640) ** 1.25 * (.72 + .55 * fbm(x / 170, y / 170, 6, 8, True)) + 120 * fbm(x / 210, y / 210, 5, 12, True) * ys(900, 500, q)
Pus.olcek = 2300; kar = malzeme("Kar", (.92, .95, 1.0), .7, kabart=.4); n, l = kar.node_tree.nodes, kar.node_tree.links; b = n["Principled BSDF"]; g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], s.inputs[0])
r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .50; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = (.20, .21, .25, 1); r.color_ramp.elements[1].color = (.94, .96, 1, 1); l.new(s.outputs[2], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
arazi("Dag", x + 330, y + 1500, z - 10, kar)

# ---------- deniz, gök, güneş ----------
su = malzeme("Su", (.012, .045, .065), .06); n, l = su.node_tree.nodes, su.node_tree.links; t = n.new("ShaderNodeTexNoise"); g = n.new("ShaderNodeNewGeometry"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35, 1.1, 1); l.new(g.outputs["Position"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"]); t.inputs["Scale"].default_value = .55; t.inputs["Detail"].default_value = 6
k = n.new("ShaderNodeBump"); k.inputs["Strength"].default_value = .32; k.inputs["Distance"].default_value = .5; l.new(t.outputs[0], k.inputs["Height"]); l.new(k.outputs[0], n["Principled BSDF"].inputs["Normal"])
ag("Su", [(-3000, -400, 0), (3000, -400, 0), (3000, 5000, 0), (-3000, 5000, 0)], [(0, 1, 2, 3)], su)
w = bpy.data.worlds.new("Gok"); sc.world = w
if not w.node_tree: w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links; tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); l.new(s.outputs[2], r.inputs[0])
e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.80, .83, .84, 1); e[1].position = .55; e[1].color = (.13, .28, .58, 1); q = e.new(.14); q.color = (.46, .64, .85, 1)
mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 7); l.new(tc.outputs["Generated"], mp.inputs[0]); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.1; t.inputs["Detail"].default_value = 9; t.inputs["Roughness"].default_value = .6; l.new(mp.outputs[0], t.inputs["Vector"])
c = n.new("ShaderNodeMapRange"); c.inputs[1].default_value = .50; c.inputs[2].default_value = .72; c.inputs[4].default_value = .8; l.new(t.outputs[0], c.inputs[0]); k = n.new("ShaderNodeMix"); k.data_type = "RGBA"; l.new(c.outputs[0], k.inputs[0]); l.new(r.outputs[0], k.inputs[6]); k.inputs[7].default_value = (1, .95, .88, 1); l.new(k.outputs[2], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = .85
gu = bpy.data.lights.new("Gunes", "SUN"); gu.energy = 5.2; gu.color = (1, .74, .46); gu.angle = .012; o = bpy.data.objects.new("Gunes", gu); o.rotation_euler = V((.80, .52, -.36)).to_track_quat("-Z", "Y").to_euler(); KOL.objects.link(o)

kamera(sc, (6, -168, 40), (2, 100, 50), 27); gen = int(arg("gen", 1280))
bpy.context.view_layer.update(); print("KULE ALEVI", ekranda(sc, (KX, KY, 81)), "| bina", adet, "| ufuk", ekranda(sc, (0, 4000, 0)))
cizim(sc, os.path.join(arg("cikti", os.path.dirname(os.path.abspath(__file__))), arg("ad", "numenor.webp")), gen, gen * 9 // 16, int(arg("ornek", 40)), bak="AgX - Medium High Contrast", poz=-.12)
