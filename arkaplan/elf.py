# Elf vadisi: şelaleli boğaz, kafes kemerli revak, ahşap köşkler, ince köprü, sonbahar ağaçları
# Blender -b --factory-startup -P arkaplan/elf.py -- gen=2560 ornek=64
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from ortak import *
sc = bosalt(); random.seed(12); rs = np.random.RandomState(12); KOL = sc.collection
Pus.renk = (.40, .53, .58); Pus.olcek = 260; Pus.bas = 85; Pus.guc = .66
ahsap = malzeme("Ahsap", (.46, .31, .15), .6, desen=(.5, (.62, .46, .25), .6)); acik = malzeme("Acik", (.74, .60, .38), .55, desen=(.7, (.60, .45, .26), .5)); cati = malzeme("Cati", (.20, .165, .115), .8, desen=(.9, (.33, .27, .18), .7), kabart=.5)
tas = malzeme("Tas", (.22, .19, .145), desen=(.35, (.38, .33, .25), .6), kabart=.5); koyu = malzeme("Bosluk", (.045, .030, .018)); isik = malzeme("Isik", (1, .6, .25), isik=(1, .52, .16), isik_guc=3.2)
cam_ = malzeme("Cam", (.018, .042, .024), .9, desen=(.8, (.035, .065, .030), .6)); kizil = malzeme("Kizil", (.34, .11, .018), .9, desen=(.9, (.52, .21, .03), .6)); sari = malzeme("Sari", (.50, .27, .035), .9, desen=(.9, (.62, .40, .07), .6)); yesil = malzeme("Yesil", (.075, .105, .025), .9, desen=(.9, (.15, .16, .04), .6)); govde_ = malzeme("Govde", (.07, .045, .028))
su = malzeme("Su", (.78, .86, .90), .45, isik=(.62, .76, .84), isik_guc=.32, desen=(.9, (.96, .98, 1), .5), kabart=.3)
MATS = [ahsap, acik, cati, tas, koyu, isik]

# ---------- vadi ----------
DUZ = [(-52, 66, 19, 21), (-13, 47, 3.5, 17), (9, 78, 9, 15), (22, 98, 13, 8), (-46, 34, -2.5, 6)]      # x, y, z, yarıçap: köşklerin düzlükleri
def H(x, y):
    eks = 27 + 7 * np.sin(y / 38) + 8 * (fbm(y / 40, y * 0 + 2, 3, 4) - .5); gen = 9 + 5 * fbm(y / 22, y * 0 + 9, 3, 6); d = np.abs(x - eks) - gen; sol = x < eks
    p = fbm(x / 17, y / 17, 5, 3, True); q = fbm(x / 48, y / 48, 5, 8, True)
    hs = -30 + 27 * ys(0, 13, d) * (.75 + .5 * p) + 20 * ys(14, 60, d) * (.6 + .7 * q) + 62 * ys(48, 130, d) * q + 5 * p * ys(4, 30, d)
    hr = -30 + 62 * ys(-1, 11, d) * (.62 + .62 * p) + 62 * ys(8, 60, d) * (.5 + .8 * q)
    h = np.where(sol, hs, hr); ark = ys(122, 172, y + 58 * (fbm(x / 26, y / 60, 4, 2, True) - .5)); h = np.maximum(h, -30 + ark * (92 + 60 * q) - 36 * ark * np.exp(-((x - 33) / 13) ** 2))
    for X, Y, Z, r in DUZ: k = ys(r * 1.45, r * .75, np.hypot(x - X, y - Y)); h = h * (1 - k) + Z * k
    acik_ = ys(25, 12, y + 5 * (p - .5)) * ys(20, 12, x); h = h * (1 - acik_) + np.minimum(h, -28.8 + 6.5 * p * ys(-20, -75, x) + 7 * np.maximum(p - .45, 0)) * acik_          # ön taraf açık
    onde = np.exp(-((y - 27) / 13) ** 2) * ys(-70, -62, x) * ys(-4, -11, x); return h * (1 - onde) + np.minimum(h, -23 + 5 * p) * onde           # revakın altı oyuk
kaya = malzeme("Kaya", (.045, .038, .028), desen=(.42, (.165, .135, .095), .5), kabart=1.0); n, l = kaya.node_tree.nodes, kaya.node_tree.links; b = n["Principled BSDF"]; eski = b.inputs["Base Color"].links[0].from_socket
g = n.new("ShaderNodeNewGeometry"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], s.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs[1].default_value = .55; r.inputs[2].default_value = .85; l.new(s.outputs[2], r.inputs[0])
k = n.new("ShaderNodeMix"); k.data_type = "RGBA"; l.new(r.outputs[0], k.inputs[0]); l.new(eski, k.inputs[6]); k.inputs[7].default_value = (.040, .052, .013, 1); l.new(k.outputs[2], b.inputs["Base Color"])
x, y = np.meshgrid(np.linspace(-190, 210, 620), np.linspace(-34, 250, 520), indexing="ij"); arazi("vadi", x, y, H(x, y), kaya)
zem = lambda X, Y: float(H(np.array([float(X)]), np.array([float(Y)]))[0])

# ---------- ince ahşap işi ----------
def cubuk(bm, P, r, m=1, n=6):
    P = [V(p) for p in P]; R = []; N = None
    for i, p in enumerate(P):
        T = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); N = T.orthogonal().normalized() if N is None else (N - T * N.dot(T)).normalized(); B = T.cross(N)
        R.append([bm.verts.new(p + r * (math.cos(a) * N + math.sin(a) * B)) for a in (2 * math.pi * k / n for k in range(n))])
    for A, C in zip(R, R[1:]):
        for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], C[(k + 1) % n], C[k])).material_index = m
def sivri(w, h, x0=0, z0=0, n=9):
    """sivri kemer eğrisi (x, z)"""
    sol = [(x0 - w / 2 + w / 2 * (1 - math.cos(t)) , z0 + h * math.sin(t) ** .85) for t in (math.pi / 2 * i / n for i in range(n + 1))]; return sol + [(2 * x0 - a, c) for a, c in sol[::-1][1:]]
def kafes(bm, w, h, y, x0=0, z0=0, r=.13):
    """kemer içi kıvrımlı kafes"""
    P = sivri(w, h, x0, z0); cubuk(bm, [(a, y, c) for a, c in P], r * 1.7); cubuk(bm, [(x0 + (a - x0) * .80, y, z0 + (c - z0) * .80) for a, c in P], r)
    for s in (-1, 1):
        cubuk(bm, [(x0 + s * w * (.40 - .36 * t + .10 * math.sin(math.pi * t)), y, z0 + h * (.55 + .42 * t - .12 * math.sin(math.pi * t))) for t in (i / 8 for i in range(9))], r)
        for q in (.25, .5, .75):
            i = int(q * 9); a, c = P[i] if s < 0 else P[-1 - i]; e, f = x0 + (a - x0) * .80, z0 + (c - z0) * .80; o = ((a + e) / 2, (c + f) / 2); cubuk(bm, [(o[0] + w * .055 * math.cos(t), y, o[1] + w * .055 * math.sin(t)) for t in (math.pi * 2 * j / 8 for j in range(9))], r * .7, 1, 5)
def revak(n, L, d, h):
    bm = bmesh.new()
    for i in range(n + 1):
        for s in (-1, 1): silindir(bm, i * L, s * d / 2, 0, .30, .20, h, 8, 1); silindir(bm, i * L, s * d / 2, 0, .5, .4, .7, 8, 1); silindir(bm, i * L, s * d / 2, h + L * .52, .16, .02, 2.0, 6, 1)
        cubuk(bm, [(i * L, a, h + c) for a, c in sivri(d, L * .44)], .2)
    for i in range(n):
        for s in (-1, 1): kafes(bm, L, L * .52, s * d / 2, (i + .5) * L, h)
        for q in (.25, .5, .75): cubuk(bm, [((i + q) * L, a, h + L * .50 * math.sin(math.pi * q) ** .85 + c * .5) for a, c in sivri(d, L * .3)], .12)
        cubuk(bm, [((i + t) * L, 0, h + L * .44 + L * .16 * math.sin(math.pi * t)) for t in (j / 8 for j in range(9))], .16)
        for s in (-1, 1):
            cubuk(bm, [(i * L, s * d / 2, 1.1), ((i + 1) * L, s * d / 2, 1.1)], .10)
            for j in range(9): cubuk(bm, [((i + j / 9) * L, s * d / 2, 0), ((i + (j + 1) / 9) * L, s * d / 2, 1.1)], .05, 1, 4)
    kutu(bm, n * L / 2, 0, -1.1, n * L + 2.4, d + 1.8, 1.1, 3); kutu(bm, n * L / 2, 0, -.25, n * L + 3, d + 2.4, .3, 1)
    for i in range(n + 1):                                   # taş ayaklar ve alt kemerler
        silindir(bm, i * L, 0, -30, 2.0, 1.45, 24, 10, 3); silindir(bm, i * L, 0, -6, 1.5, 2.9, 5, 10, 3)
    return bm_ag("revak", bm, MATS)
def kosk(w, d, h, kat=1, balkon=True):
    """ahşap köşk: sivri kemerli açık cepheler, kavisli dik çatı, oymalı alınlık (cephe -Y)"""
    bm = bmesh.new(); kutu(bm, 0, 0, -14, w + 1, d + 1, 14, 3); kutu(bm, 0, 0, -.2, w + 2.6, d + 2.6, .5, 1); kutu(bm, 0, 0, .3, w - 1.4, d - 1.4, h * kat, 4)
    for k in range(kat):
        z = k * h + .3
        for eks, uz, o in (("y", w, d / 2), ("x", d, w / 2)):
            m = max(3, int(uz / 2.5)); L = uz / m
            for s in (-1, 1):
                for i in range(m + 1): p = i * L - uz / 2; q = (p, s * o) if eks == "y" else (s * o, p); silindir(bm, *q, z, .2, .15, h, 8, 1)
                for i in range(m):
                    p = (i + .5) * L - uz / 2; P = sivri(L * .92, h * .40, p, z + h * .56); cubuk(bm, [(a, s * o, c) if eks == "y" else (s * o, a, c) for a, c in P], .11, 1, 5)
                    if rs.rand() < .42: f = kemer(bm, p if eks == "y" else s * (o - .66), s * (o - .66) if eks == "y" else p, z + .4, L * .6, h * .74, 5, eks, s, True)
                    cubuk(bm, [(p - L / 2, s * (o + .9), z + 1), (p + L / 2, s * (o + .9), z + 1)] if eks == "y" else [(s * (o + .9), p - L / 2, z + 1), (s * (o + .9), p + L / 2, z + 1)], .08, 1, 5)
                    for j in range(4): u = p - L / 2 + L * j / 4; cubuk(bm, [(u, s * (o + .9), z), (u, s * (o + .9), z + 1)] if eks == "y" else [(s * (o + .9), u, z), (s * (o + .9), u, z + 1)], .05, 1, 4)
        kutu(bm, 0, 0, z + h - .3, w + 1.4, d + 1.4, .35, 1)
    z = kat * h + .3; W, T = w / 2 + 2.2, w * .74; prof = [(W * (1 - t), z - .9 + T * (t ** 1.45 * .72 + t * .28)) for t in (i / 10 for i in range(11))]
    for s in (-1, 1):                                        # kavisli çatı yüzeyi
        for (a, b_), (c, e) in zip(prof, prof[1:]):
            for q in (0, .32):
                v = [bm.verts.new((s * u, yy, zz + q)) for u, zz, yy in ((a, b_, -d / 2 - 2.4), (c, e, -d / 2 - 2.4), (c, e, d / 2 + 2.4), (a, b_, d / 2 + 2.4))]; bm.faces.new(v).material_index = 2
        for y in np.linspace(-d / 2 - 2.4, d / 2 + 2.4, int(d / 1.3)): cubuk(bm, [(s * a, y, b_ + .36) for a, b_ in prof], .07, 2, 4)
    for y in (-d / 2 - 2.4, d / 2 + 2.4):
        cubuk(bm, [(-a, y, b_ + .1) for a, b_ in prof] + [(a, y, b_ + .1) for a, b_ in prof[::-1]], .26, 1); kafes(bm, w * .78, T * .60, y * .985, 0, z - .2, .12)
        for s in (-1, 1): cubuk(bm, [(s * w * .39, y * .985, z - .2), (s * w * .30, y * .985, z + T * .30), (0, y * .985, z + T * .80)], .12)
        cubuk(bm, [(-W + .6, y, z - .5), (W - .6, y, z - .5)], .18); silindir(bm, 0, y, z - .9 + T, .22, .02, 2.6, 6, 1)
    cubuk(bm, [(0, -d / 2 - 2.4, z - .7 + T), (0, d / 2 + 2.4, z - .7 + T)], .24, 1); return bm_ag("kosk", bm, MATS)
def kule(r, h, kat):
    bm = bmesh.new(); silindir(bm, 0, 0, -14, r * 1.25, r * 1.1, 14 + h * .28, 8, 3); z = h * .28
    for k in range(kat):
        q = r * (1 - .13 * k); kh = h * .72 / kat; silindir(bm, 0, 0, z, q * .72, q * .72, kh, 8, 4); silindir(bm, 0, 0, z + kh - .5, q + .7, q + .95, .55, 8, 1); silindir(bm, 0, 0, z - .1, q + .6, q + .6, .3, 8, 1)
        for i in range(8):
            a = rad(45 * i); M = Matrix.Rotation(a, 4, "Z"); silindir(bm, q * math.cos(a), q * math.sin(a), z, .2, .15, kh, 6, 1); w = 2 * q * math.sin(rad(22.5)); n0 = len(bm.verts); bm.verts.ensure_lookup_table()
            cubuk(bm, [(c, -q * math.cos(rad(22.5)), e) for c, e in sivri(w, kh * .36, 0, z + kh * .56)], .12, 1, 5); bm.verts.ensure_lookup_table(); bmesh.ops.transform(bm, matrix=Matrix.Rotation(a + rad(22.5), 4, "Z"), verts=bm.verts[n0:])
        z += kh
    q = r * (1 - .13 * kat) + .8; prev = None
    for i in range(9): t = i / 8; e = q * (1 - t) ** .7 * (1 + .25 * math.sin(math.pi * t)); (silindir(bm, 0, 0, prev[1], prev[0], e, r * 2.6 / 8, 8, 2) if prev else None); prev = (max(e, .05), z + t * r * 2.6)
    silindir(bm, 0, 0, z + r * 2.5, .14, .01, 3.4, 6, 1); return bm_ag("kule", bm, MATS)

yerlestir("revak", revak(6, 7.6, 6.2, 5.6), -60, 27, 2.2, .02, 1, KOL)
yerlestir("k1", kosk(17, 21, 5.6, 1), -52, 65, 19, .42, 1, KOL); yerlestir("k2", kosk(12, 15, 5.2, 2), -10, 45, 3.4, .30, 1, KOL); yerlestir("k3", kosk(15, 24, 5.4, 1), 9, 78, 9, -.52, 1, KOL); yerlestir("k4", kosk(8, 9, 4.4, 1), -31, 52, 7.5, .1, .9, KOL)
yerlestir("kule", kule(3.3, 25, 3), 21, 97, 12, .2, 1, KOL); yerlestir("kule2", kule(2.4, 17, 2), -66, 78, 24, 0, 1, KOL); yerlestir("kule3", kule(1.9, 13, 2), -20, 40, 3.5, .3, 1, KOL)
# ---------- ince köprü ----------
bm = bmesh.new(); A, C = V((6, 40, -1.5)), V((50, 47, 2.5)); N = 26
egri = [A.lerp(C, i / N) + V((0, 0, 4.6 * math.sin(math.pi * i / N))) for i in range(N + 1)]; yan = (C - A).cross(V((0, 0, 1))).normalized() * 1.7
alt_ = [max(-26, p.z - .9 - 21 * abs(2 * i / N - 1) ** 3.2) for i, p in enumerate(egri)]
for i in range(N):
    p, q = egri[i], egri[i + 1]; a, b_ = [bm.verts.new(v) for v in (p + yan, q + yan, V((*(q + yan).xy, alt_[i + 1])), V((*(p + yan).xy, alt_[i])))], [bm.verts.new(v) for v in (p - yan, q - yan, V((*(q - yan).xy, alt_[i + 1])), V((*(p - yan).xy, alt_[i])))]
    bm.faces.new(a); bm.faces.new(b_[::-1]); bm.faces.new((a[0], b_[0], b_[1], a[1])); bm.faces.new((a[3], a[2], b_[2], b_[3]))
for f in bm.faces: f.material_index = 3
for s in (-1, 1):
    cubuk(bm, [p + yan * s * .95 + V((0, 0, 1.0)) for p in egri], .10, 1)
    for i in range(N): cubuk(bm, [egri[i] + yan * s * .95, egri[i + 1] + yan * s * .95 + V((0, 0, 1.0))], .05, 1, 4)
bm_ag("kopru", bm, MATS, KOL)

# ---------- şelaleler ----------
def selale(ad, x, y, z0, z1, w, ileri=3, kir=0):
    a, b = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(0, 1, 140), indexing="ij"); g = w * (.62 + .55 * (1 - b)); X = x + a * g + .8 * (fbm(b * 7, a * 2, 3, 2) - .5) * w * .5
    Y = y + 1.8 * fbm(a * 6, b * 24, 4, 7) - ileri * (1 - b) ** 1.6 - (np.floor(b * 5 + fbm(a * 3, b * 0, 2, 3)) * -kir if kir else 0); arazi(ad, X, Y, z0 + (z1 - z0) * b, su)
    for _ in range(26): bmesh  # (köpük aşağıda pusla verilir)
    print("SELALE", ad, [ekranda(sc, p) for p in ((x - w, y - ileri, z0), (x + w, y, z1))])
kamera(sc, (-6, -58, 12), (-3, 50, 4.5), 29); bpy.context.view_layer.update()
selale("ana", 34, 141, -30, 74, 7.5, 9); selale("ana2", 46, 146, -10, 82, 2.6, 5); selale("ana3", 22, 144, -12, 70, 2.0, 5)
for i, (x, w) in enumerate(((-55.8, 2.4), (-41, 3.0), (-33.4, 2.6), (-18.5, 2.2))): selale("r%d" % i, x, 33, -31, 1 + i % 2, w, 16)
selale("yan", 4, 38, -30, -7, 1.6, 5); selale("sol", -36, 88, 6, 40, 1.7, 4)
ag("dere", [(-120, -40, -28.5), (120, -40, -28.5), (120, 160, -28.5), (-120, 160, -28.5)], [(0, 1, 2, 3)], malzeme("Dere", (.10, .17, .18), .12, kabart=.4, desen=(.5, (.35, .45, .47), .5)))

# ---------- ağaçlar ----------
def cam(h):
    bm = bmesh.new(); silindir(bm, 0, 0, 0, .28, .1, h * .5, 6, 1)
    for i in range(8): t = i / 8; silindir(bm, random.uniform(-.1, .1), random.uniform(-.1, .1), h * (.12 + .82 * t), h * .20 * (1 - t) ** .85 + .12, h * .05 * (1 - t), h * .17, 9, 0)
    for v in bm.verts: v.co += V((random.uniform(-.12, .12), random.uniform(-.12, .12), random.uniform(-.15, .1)))
    return bm_ag("cam", bm, [cam_, govde_])
def yaprakli(m):
    bm = bmesh.new(); silindir(bm, 0, 0, 0, .32, .18, 3.4, 6, 1)
    for _ in range(80): a, q, z = random.uniform(0, 6.28), 2.5 * random.random() ** .5, random.uniform(-1, 1); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(.35, .8), matrix=Matrix.Translation((q * math.cos(a) * math.sqrt(1 - z * z * .8), q * math.sin(a) * math.sqrt(1 - z * z * .8), 4.6 + z * 2.0)))
    for v in bm.verts:
        if v.co.z > 2.4: v.co += V((random.uniform(-.2, .2),) * 3)
    return bm_ag("yaprakli", bm, [m, govde_])
CAM = [cam(h) for h in (9, 11, 13)]; YAP = [yaprakli(m) for m in (kizil, sari, sari, yesil, yesil)]; say = 0
for _ in range(20000):
    x, y = rs.uniform(-150, 150), rs.uniform(-22, 190); h = zem(x, y); eg = abs(zem(x + 1.5, y) - h) + abs(zem(x, y + 1.5) - h)
    if h < -24 or eg > 6.5 or any(math.hypot(x - X, y - Y) < r * .92 for X, Y, Z, r in DUZ) or (-66 < x < -8 and 14 < y < 33) or (abs(x - 34) < 15 and y > 120) or fbm(np.array([x / 16]), np.array([y / 16]), 3, 88)[0] < .34: continue
    if y < 26 and x < 30 and (h > -21 or y < -5): continue                                           # manzarayı kapatmasın
    say += 1; m = CAM[rs.randint(3)] if rs.rand() < (.40 if y < 70 else .62) else YAP[rs.randint(5)]; yerlestir("a", m, x, y, h - .5, rs.uniform(0, 6), float(rs.uniform(.55, 1.05)), KOL)
for x, y, m, o in ((-24, 44, 1, 1.5), (-64, 48, 0, 1.3), (-2, 58, 1, 1.2), (24, 86, 0, 1.0), (-38, 44, 3, 1.1), (50, 52, 0, 1.2), (54, 44, 1, 1.0)): yerlestir("a", YAP[m], x, y, zem(x, y) - .3, x, o, KOL)

# ---------- ışık ----------
w = bpy.data.worlds.new("Gok"); sc.world = w
if not w.node_tree: w.use_nodes = True
n, l = w.node_tree.nodes, w.node_tree.links; tc = n.new("ShaderNodeTexCoord"); s = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], s.inputs[0]); r = n.new("ShaderNodeValToRGB"); l.new(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.52, .63, .66, 1); e[1].position = .6; e[1].color = (.70, .78, .82, 1); l.new(r.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = .75
g = bpy.data.lights.new("Gunes", "SUN"); g.energy = 5.5; g.color = (1, .78, .48); g.angle = .03; o = bpy.data.objects.new("Gunes", g); o.rotation_euler = V((.62, .55, -.62)).to_track_quat("-Z", "Y").to_euler(); KOL.objects.link(o)
gen = int(arg("gen", 1280)); print("AGAC", say); cizim(sc, os.path.join(arg("cikti", os.path.dirname(os.path.abspath(__file__))), arg("ad", "elf.webp")), gen, gen * 9 // 16, int(arg("ornek", 40)), bak="AgX - Medium High Contrast", poz=float(arg("poz", -.15)))
