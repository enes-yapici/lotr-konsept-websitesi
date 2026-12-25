# Khazad-dûm: iki yanda dağ duvarı, ortada derin salonlar
# Üç katman: kat=arka (dolu) · kat=sol · kat=sag (saydam).  Blender -b --factory-startup -P arkaplan/khazad.py -- kat=arka gen=2560 ornek=96
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from ortak import *
sc = bosalt(); random.seed(8); rs = np.random.RandomState(8); KOL = sc.collection; KAT = arg("kat", "arka")
Pus.renk = (.026, .080, .18); Pus.olcek = 330; Pus.bas = 45; Pus.guc = 1.0
kaya = malzeme("Kaya", (.030, .029, .030), desen=(.16, (.10, .092, .085), .55), kabart=1.0); tas = malzeme("Tas", (.055, .052, .050), desen=(.30, (.13, .12, .11), .6), kabart=.35); acik = malzeme("Acik", (.10, .095, .088), desen=(.5, (.17, .155, .14), .6), kabart=.2)
yosun = malzeme("Yosun", (.018, .036, .008), desen=(.5, (.05, .075, .016), .5), kabart=.8); isik = malzeme("Isik", (1, .4, .1), isik=(1, .36, .07), isik_guc=9, pus=False); los = malzeme("Los", (1, .4, .1), isik=(1, .30, .05), isik_guc=2.6, pus=False); koyu = malzeme("Koyu", (.006, .006, .007))
su = malzeme("Su", (.55, .70, .90), .5, isik=(.35, .55, .85), isik_guc=.35, desen=(1.2, (.85, .93, 1), .4))
MATS = [tas, acik, isik, los, koyu, kaya, yosun]
def nokta(x, y, z, guc, renk=(1, .42, .12), r=.6):
    l = bpy.data.lights.new("n", "POINT"); l.energy = guc; l.color = renk; l.shadow_soft_size = r; o = bpy.data.objects.new("n", l); o.location = (x, y, z); KOL.objects.link(o)
def alan(yer, hedef, guc, boy, renk):
    l = bpy.data.lights.new("a", "AREA"); l.energy = guc; l.size = boy; l.color = renk; o = bpy.data.objects.new("a", l); o.location = yer; o.rotation_euler = (V(hedef) - V(yer)).to_track_quat("-Z", "Y").to_euler(); KOL.objects.link(o)

def duvar(s, ad, x0, y0, y1, gur, faz, z0=-60, z1=95):
    """parmak gibi kırıklı dağ duvarı; s = -1 sol, 1 sağ. Kazı sekileri içerir."""
    a, b = np.meshgrid(np.linspace(y0, y1, 260), np.linspace(z0, z1, 330), indexing="ij")
    o = gur * (fbm(a / 26 + faz, b / 34, 5, 3, True) - .45) * 1.5 + gur * .35 * (fbm(a / 6, b / 7 + faz, 4, 9, True) - .4) + gur * .16 * np.floor(4 * fbm(a / 9, b / 5 + faz, 3, 19)) + .010 * np.maximum(b - 14, 0) ** 1.75
    for z, w in SEKI: o = o + (7.5 * ys(z - 1.2, z - .1, b) * ys(z + 10.5, z + 7.5, b) * -1 + 2.0 * ys(z - 4.5, z - 1.0, b) * ys(z + .2, z - .1, b)) * (.8 + .3 * fbm(a / 11, b * 0 + z, 2, 5))
    X = s * (x0 - o); arazi(ad, X, a, b, kaya); return lambda y, z: s * (x0 - np.interp(z, np.linspace(z0, z1, 330), o[int(np.clip((y - y0) / (y1 - y0) * 259, 0, 259))]))

def pencere(bm, x, y, z, w=.8, h=1.5, m=2, eks="y", yon=-1): kemer(bm, x, y, z, w, h, m, eks, yon, True)
def kule(w, h, kat, seed):
    """cüce kulesi: dışa taşan basamaklı kuşaklar, geometrik oymalar, sıcak pencereler"""
    R = random.Random(seed); bm = bmesh.new(); z = 0
    for k in range(kat):
        kh = h / kat * R.uniform(.8, 1.2); ww = w * (1 - .05 * k) * (1.12 if k % 2 else 1); kutu(bm, 0, 0, z, ww, ww, kh, 0)
        for j, e in enumerate((.35, .8, 1.3)): kutu(bm, 0, 0, z + kh - 1.7 + j * .55, ww + e * 2, ww + e * 2, .5, 1)
        n = max(2, int(ww / 2.6))
        for eks, yon in (("y", -1), ("x", 1), ("x", -1)):
            for i in range(n):
                p = (i + .5) / n * ww - ww / 2
                for r in range(max(1, int(kh / 4))):
                    if R.random() < .52:
                        zz = z + 1.1 + r * 4; m = 2 if R.random() < .6 else 3
                        if eks == "y": pencere(bm, p, -ww / 2 - .04, zz, .85, 1.7, m); kutu(bm, p, -ww / 2 - .1, zz - .35, 1.4, .4, .25, 1)
                        else: pencere(bm, yon * (ww / 2 + .04), p, zz, .85, 1.7, m, "x", yon)
            if eks == "y":
                for i in range(n + 1): kutu(bm, i / n * ww - ww / 2, -ww / 2 - .12, z, .42, .5, kh - 1.7, 1)
        z += kh
    kutu(bm, 0, 0, z, w * .7, w * .7, 1.6, 1); silindir(bm, 0, 0, z + 1.6, w * .52, w * .2, 3.5, 4, 0, Matrix.Rotation(rad(45), 4, "Z")); return bm_ag("kule", bm, MATS)
def sutun(h, w):
    bm = bmesh.new(); kutu(bm, 0, 0, 0, w * 1.7, w * 1.7, 2.4, 1); kutu(bm, 0, 0, 2.4, w * 1.35, w * 1.35, 1.6, 0); silindir(bm, 0, 0, 4, w * .62, w * .52, h - 14, 8, 0)
    for j in range(5): kutu(bm, 0, 0, h - 10 + j * 2, w * (.85 + .28 * j), w * (.85 + .28 * j), 2.05, j % 2)
    for z in (h * .3, h * .55): silindir(bm, 0, 0, z, w * .72, w * .72, 1.5, 8, 1)
    return bm_ag("sutun", bm, MATS)
def kopru(x0, x1, y, z, n, gen=4):
    bm = bmesh.new(); L = (x1 - x0) / n; R = L * .42; kutu(bm, (x0 + x1) / 2, y, z, x1 - x0, gen, 1.1, 1)
    for s in (-1, 1): kutu(bm, (x0 + x1) / 2, y + s * gen / 2, z + 1.1, x1 - x0, .4, .9, 0)
    for i in range(n + 1):
        kutu(bm, x0 + i * L, y, z - 60, 1.8, gen, 60, 0); kutu(bm, x0 + i * L, y - gen / 2, z + 1.1, .7, .7, 1.7, 1); silindir(bm, x0 + i * L, y - gen / 2, z + 2.8, .26, .16, .55, 6, 2)
    for i in range(n):
        X = x0 + i * L; P = [(X + L / 2 - R * math.cos(math.pi * k / 10), z - R + R * math.sin(math.pi * k / 10)) for k in range(11)]
        for (a, b), (c, e) in zip(P, P[1:]): bm.faces.new([bm.verts.new((u, y - gen / 2 - .02, w)) for u, w in ((a, b), (c, e), (c, z), (a, z))]).material_index = 0
    bm_ag("kopru", bm, MATS, KOL)
def selale(x, y, z0, z1, w):
    a, b = np.meshgrid(np.linspace(-1, 1, 26), np.linspace(0, 1, 90), indexing="ij"); g = w * (.55 + .7 * (1 - b)); X = x + a * g + .5 * fbm(a * 5, b * 9, 3, 2); Y = y + 1.4 * fbm(a * 4, b * 22, 4, 7) - 2.2 * (1 - b) ** 2
    o = arazi("selale", X, Y, z0 + (z1 - z0) * b, su); alan((x, y - 9, z0 + 6), (x, y, z0 + 10), 2600, 9, (.55, .75, 1))

SEKI = [(-9.5, 0), (4.5, 0)] if KAT != "arka" else []
if KAT == "arka":
    for s, f in ((-1, 0), (1, 40)):
        SEKI = []; duvar(s, "yan", 62, -10, 175, 15, f)
    # tavan ve sarkıtlar
    a, b = np.meshgrid(np.linspace(-110, 110, 220), np.linspace(-10, 220, 200), indexing="ij"); arazi("tavan", a, b, 60 - 17 * fbm(a / 24, b / 24, 5, 4, True) - 9 * np.abs(a / 60) ** 2, kaya)
    bm = bmesh.new()
    for _ in range(240):
        x, y = rs.uniform(-60, 60), rs.uniform(18, 170); silindir(bm, x, y, 56 - rs.uniform(9, 24), .05, rs.uniform(.6, 2.6), rs.uniform(12, 24), 7, 5)
    bm_ag("sarkit", bm, MATS, KOL)
    a, b = np.meshgrid(np.linspace(-110, 110, 200), np.linspace(-20, 220, 200), indexing="ij"); arazi("zemin", a, b, -44 + 20 * ys(14, 60, np.abs(a - 5)) + 13 * fbm(a / 15, b / 15, 5, 14, True), kaya)
    for x, y, w, h, k, sd in ((-30, 74, 11, 58, 6, 1), (-48, 56, 14, 52, 5, 2), (31, 82, 12, 62, 6, 3), (50, 60, 15, 50, 5, 4), (-17, 118, 9, 60, 6, 5), (19, 126, 10, 66, 7, 6), (1, 158, 12, 58, 6, 7), (-38, 128, 12, 70, 7, 8), (43, 132, 13, 72, 7, 9), (-60, 92, 13, 66, 6, 10), (61, 100, 13, 66, 6, 11)):
        yerlestir("kule", kule(w, h, k, sd), x, y, -34, rs.uniform(-.12, .12), 1, KOL)
        for _ in range(3): nokta(x + rs.uniform(-w, w) * .7, y - w * .9, -30 + rs.uniform(5, h * .8), 260)
    for x, y in ((-33, 52), (35, 56), (-12, 104), (14, 110), (-27, 128), (30, 134)): yerlestir("sutun", sutun(92, 5.2), x, y, -38, 0, 1, KOL)
    kopru(-46, 46, 66, -9, 7); kopru(-42, 44, 104, 3, 7, 3.5); kopru(-36, 36, 142, 14, 6, 3)
    selale(-22, 78, -36, 46, 2.4); selale(26, 92, -36, 50, 2.8)
    arka_ = malzeme("Uzak", (0, 0, 0), isik=(.05, .16, .42), isik_guc=1.0, pus=False); ag("uzak", [(-160, 215, -60), (160, 215, -60), (160, 215, 90), (-160, 215, 90)], [(0, 1, 2, 3)], arka_)
    # büyük kapı ve merdiven
    bm = bmesh.new()
    for i in range(16): kutu(bm, 0, 40 + i * 1.3, -30 + i * .8, 20 - i * .3, 1.4, .9, 1)
    for s in (-1, 1): kutu(bm, s * 9, 62, -17, 4, 4, 17, 0); kutu(bm, s * 9, 62, 0, 5.4, 5.4, 1.6, 1); silindir(bm, s * 9, 58.5, -16, 1.1, 1.6, 1.8, 8, 4); silindir(bm, s * 9, 58.5, -14.2, 1.1, .1, 2.8, 8, 2); nokta(s * 9, 57, -12.5, 1700)
    kutu(bm, 0, 62, -1.5, 23, 5, 3.6, 0); kutu(bm, 0, 61.6, 2.1, 25, 6, 1, 1); bm_ag("kapi", bm, MATS, KOL)
    for i in range(6): alan((rs.uniform(-30, 30), 60 + i * 24, 45), (0, 80 + i * 22, -20), 9000 + 4500 * i, 22, (.30, .55, 1))
    alan((0, 205, 12), (0, 100, 0), 160000, 60, (.28, .52, 1)); alan((-6, 20, 52), (2, 90, -20), 26000, 26, (.42, .66, 1))
else:
    s = -1 if KAT == "sol" else 1; f = duvar(s, "on", 27.5, 2, 34, 8.5, 5 if s < 0 else 77, -40, 40)
    print("SEKILER", KAT, [[round(float(v), 2) for v in (f(y, z + .6), y, z)] for z, _ in SEKI for y in (12, 18, 24)])
    bm = bmesh.new()
    for z, _ in SEKI:                                         # iskele, fener ve taş yığınları
        for y in (9.5, 21, 28):
            x = float(f(y, z + .6)) - s * 1.2; kutu(bm, x - s * 1.6, y, z, .28, .28, 4.4, 0); kutu(bm, x - s * 1.6, y, z + 4.3, .9, .9, .18, 1); silindir(bm, x - s * 1.6, y, z + 3.2, .30, .36, .85, 6, 2); nokta(x - s * 2.6, y - .7, z + 3.4, 620)
        for _ in range(70):
            y = rs.uniform(6, 30); x = float(f(y, z + .6)); q = rs.uniform(.15, .75); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=q, matrix=Matrix.Translation((x - s * rs.uniform(-1.4, 1.6), y, z + q * .4)) @ Matrix.Diagonal((1, 1.2, .7, 1)))
    for v in bm.faces:
        if v.material_index == 0 and v.calc_area() < .35: v.material_index = 5
    # mithril damarları
    mith = malzeme("Mithril", (.75, .85, 1), .2, 1, isik=(.45, .7, 1), isik_guc=1.5); bm_ag("ayrinti", bm, MATS, KOL)
    alan((-s * 22, -4, 26), (s * 24, 16, -2), 5200, 14, (.36, .58, 1)); alan((-s * 6, 46, 6), (s * 24, 16, 0), 5200, 12, (.30, .52, 1))
w = bpy.data.worlds.new("W"); sc.world = w
if not w.node_tree: w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.020, .045, .10, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
kamera(sc, (0, -34, 1), (0, 60, 0), 27)
if KAT != "arka":                                            # canlı cücelerin ayak noktaları: ekranda x, y ve boy
    import json; bpy.context.view_layer.update(); L = []
    for z, _ in SEKI:
        for y in (13.6, 17.4, 24.6):
            ic = float(f(y, z + 1.6)); x = ic - s * 2.5; u, v = ekranda(sc, (x, y, z + .1)); L.append([u, v, round(ekranda(sc, (x, y, z + 3.7))[1] - v, 4), round(abs(ekranda(sc, (ic, y, z + 1.8))[0] - u), 4)])
    json.dump(L, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuceler_%s.json" % KAT), "w")); print("CUCE", KAT, L)
    if arg("yalniz", ""): sys.exit()
gen = int(arg("gen", 1280))
cizim(sc, os.path.join(arg("cikti", os.path.dirname(os.path.abspath(__file__))), arg("ad", "khazad_%s.webp" % KAT)), gen, gen * 9 // 16, int(arg("ornek", 40)), saydam=KAT != "arka", bak="AgX - Medium High Contrast", poz=float(arg("poz", .3)))
