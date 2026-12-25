# İnsan yüzükleri (man_1 … man_9) — Blender arka plan betiği; ortak araçlar build_dwarf.py içinde
# Hepsi:      Blender -b --factory-startup -P build_man.py
# Seçerek:    Blender -b --factory-startup -P build_man.py -- 3 8
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import build_dwarf as D
from build_dwarf import R, V, rad, Matrix, bmesh, interp, aci, hull, kutu, kiris, bant, halka, zumrut_kesim
from mathutils import noise

def nokta(d, y, r): return aci(d, r, y).translation
def boncuk(bm, p, r, s=2): bmesh.ops.create_icosphere(bm, subdivisions=s, radius=r, matrix=Matrix.Translation(p))
def yeni(bm, n0): bm.verts.ensure_lookup_table(); return bm.verts[n0:]
def bant_y(bm, w, t, y, c=.3):
    n0 = len(bm.verts); bant(bm, [(0, w), (180, w)], [(0, t), (180, t)], c)
    for v in yeni(bm, n0): v.co.y += y
def cekic(bm, n0, g=.12, f=.7):
    """dövülmüş, hafif düzensiz dış yüzey"""
    for v in yeni(bm, n0):
        q = math.hypot(v.co.x, v.co.z)
        if q > R + .5: k = 1 + g * noise.noise(v.co * f) / q; v.co.x *= k; v.co.z *= k
def boru(bm, P, r, sides=8, kapali=False):
    n = len(P); H = []; N = None
    for i, p in enumerate(P):
        T = ((P[(i + 1) % n] - P[i - 1]) if kapali else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized()
        N = T.orthogonal().normalized() if N is None else (N - T * N.dot(T)).normalized(); B = T.cross(N)
        q = r(i / (n - 1)) if callable(r) else r
        H.append([bm.verts.new(p + q * (math.cos(a) * N + math.sin(a) * B)) for a in (2 * math.pi * s / sides for s in range(sides))])
    for i in range(n if kapali else n - 1):
        A, C = H[i], H[(i + 1) % n]
        for s in range(sides): bm.faces.new((A[s], A[(s + 1) % sides], C[(s + 1) % sides], C[s]))
    if not kapali: bm.faces.new(H[0][::-1]); bm.faces.new(H[-1])
def dilim(bm, d0, d1, w, r0, r1, y=0, c=.15):
    """halkanın iki açı arasında kalan yay parçası"""
    n = max(2, int(abs(d1 - d0) / 3)); H = []
    for i in range(n + 1):
        M = aci(d0 + (d1 - d0) * i / n); a = w / 2
        H.append([bm.verts.new(M @ V((0, y + q, r))) for q, r in ((-a, r0), (a, r0), (a, r1 - c), (a - c, r1), (-a + c, r1), (-a, r1 - c))])
    for A, C in zip(H, H[1:]):
        for k in range(6): bm.faces.new((A[k], A[(k + 1) % 6], C[(k + 1) % 6], C[k]))
    bm.faces.new(H[0][::-1]); bm.faces.new(H[-1])
def elips(rx, ry, z, n=48): return [V((rx * math.cos(a), ry * math.sin(a), z)) for a in (2 * math.pi * k / n for k in range(n))]
def yuva(bm, dis, ic, n=48):
    """içi açık taş yuvası: dis / ic = [(rx, ry, z), ...] alttan üste"""
    P = dis + ic[::-1]; H = [[bm.verts.new(p) for p in elips(rx, ry, z, n)] for rx, ry, z in P]
    for A, C in zip(H, H[1:] + H[:1]):
        for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], C[(k + 1) % n], C[k]))

def man_1(bm):       # yaprak taş, dal gibi sarılan kollar
    n0 = len(bm.verts); bant(bm, [(0, 7.4), (60, 7.0), (180, 6.2)], [(0, 1.8), (180, 1.6)], .5); cekic(bm, n0, .22)
    ust = lambda d, y: nokta(d, y, R + 1.75)
    for s in (1, -1):                                       # taşın iki yanından geçen dallar
        boru(bm, [ust(d, s * (2.0 * math.exp(-((d - 2 * s) / 14) ** 2) + .5) + (d * .035)) for d in range(-52, 53, 3)], lambda t: .16 + .5 * math.sin(math.pi * t), 8)
        for y0, d0, L in ((1.5, 30, 34), (-1.6, 34, 30), (.1, 48, 26)):      # göz biçimli oyma dallar
            for k in (1, -1):
                boru(bm, [ust(s * (d0 + L * t), y0 + k * .55 * math.sin(math.pi * t) + .5 * t) for t in (i / 12 for i in range(13))], lambda t: .06 + .15 * math.sin(math.pi * t), 6)
    M = Matrix.Rotation(rad(12), 4, "Z")
    yap = lambda k, z: [(x * k, y * k, z) for x, y in ((3.3, 0), (2.0, 1.15), (0, 1.6), (-2.0, 1.15), (-3.3, 0), (-2.0, -1.15), (0, -1.6), (2.0, -1.15))]
    return [("AcikYesil", yap(.6, 10.6) + yap(1, 11.3) + yap(.55, 12.1), M)]

def man_2(bm):       # üst üste üç ince halka
    for y in (2.25, 0, -2.25):
        n0 = len(bm.verts); bant_y(bm, 1.75, 1.6 if y else 1.75, y, .35); cekic(bm, n0, .12, 1.1)
    for s in (1, -1):
        dilim(bm, s * 17, s * 23, 6.6, R + .3, R + 2.1)
        dilim(bm, s * 26, s * 28.5, 6.4, R + .3, R + 1.85)
        for y in (2.25, 0, -2.25): boncuk(bm, nokta(s * 33, y, R + 1.65), .28)
    yuva(bm, [(2.6, 2.6, 9.9), (3.3, 3.3, 11.2), (3.45, 3.45, 12.9)], [(2.4, 2.4, 10.1), (2.9, 2.9, 11.6), (3.0, 3.0, 12.9)])
    return [("KoyuKirmizi", halka(8, 1.9, 1.9, 10.9) + halka(12, 2.95, 2.95, 12.4) + halka(6, 1.8, 1.8, 13.7, .5), Matrix())]

def man_3(bm):       # iri oval yuva, çaprazlanan iki kol
    for s in (1, -1):
        P = []
        for i in range(91):
            t = i / 90; d = 24 + 312 * t; a = 1.7 + 2.7 * abs(math.cos(math.pi * t)) ** 2
            tm = 1.15 * (math.exp(-((t - .25) / .06) ** 2) + math.exp(-((t - .75) / .06) ** 2)) if s > 0 else 0
            P.append(nokta(d, s * a * math.cos(2 * math.pi * t), R + .95 + tm))
        P = [V((3.3, P[0].y * .95, 10.5))] + P + [V((-3.3, P[-1].y * .95, 10.5))]      # uçlar yuvanın içine girer
        boru(bm, P, lambda t: .92 - .12 * math.sin(math.pi * t), 12)
    yuva(bm, [(4.6, 6.2, 9.6), (5.6, 7.6, 10.6), (5.6, 7.6, 11.2), (5.35, 7.35, 11.45), (5.75, 7.75, 11.8), (5.75, 7.75, 13.2)],
         [(4.2, 5.8, 9.6), (5.0, 7.0, 10.6), (5.1, 7.1, 11.8), (5.25, 7.25, 13.2)])
    hull(bm, elips(4.9, 6.7, 9.75, 32) + elips(5.05, 7.0, 10.35, 32))
    boru(bm, elips(5.5, 7.5, 13.2, 64), .32, 8, True)
    for s in (1, -1):
        for y in (.85, -.85): kiris(bm, (s * 5.2, y, 12.0), (s * 3.0, y, 12.0), .32, .32, .08); boncuk(bm, V((s * 4.2, y, 12.05)), .34)
    return [("KoyuKirmizi", halka(16, 2.5, 5.6, 10.5) + halka(20, 3.45, 6.75, 11.9) + halka(16, 3.0, 5.9, 13.0, .5) + halka(8, 1.4, 3.6, 13.7), Matrix())]

def man_4(bm):       # yan yana üç lacivert dikdörtgen
    n0 = len(bm.verts); bant(bm, [(0, 6.8), (180, 6.0)], [(0, 1.7), (180, 1.6)], .35); cekic(bm, n0, .18, .9); T = []
    for d in (-36, 0, 36):
        M = aci(d)
        for s in (1, -1): kutu(bm, 6.5, 1.25, 1.9, M @ Matrix.Translation((0, s * 2.85, R + 1.55)), .2)
        T.append(("Lacivert", [(x * a, y * b, z) for x in (1, -1) for y in (1, -1) for a, b, z in ((2.9, 2.2, R + 1.0), (3.05, 2.2, R + 2.2), (2.6, 1.8, R + 2.65))], M))
    for d in (-55, -18, 18, 55):
        for e in (-1.7, 1.7): dilim(bm, d + e - 1.3, d + e + 1.3, 6.95, R + .4, R + 2.5, c=.2)
    return T

def man_5(bm):       # ince halka, V tepeli eşkenar dörtgen
    G = [(0, 2.9), (180, 2.5)]; n0 = len(bm.verts); bant(bm, G, [(0, 1.45), (180, 1.4)], .4); cekic(bm, n0, .08)
    for s in (1, -1): boru(bm, [nokta(d, s * .75, R + 1.4) for d in range(24, 337, 4)], .22, 6)
    E = lambda k, z: [(4.7 * k, 0, z), (0, 4.3 * k, z), (-4.7 * k, 0, z), (0, -4.3 * k, z)]
    hull(bm, E(.92, 9.75) + E(1, 10.6) + E(1, 11.2))
    for k, z in ((.97, 11.35), (.74, 11.6)):
        P = E(k, z)
        for a, b in zip(P, P[1:] + P[:1]): kiris(bm, a, b, .42, .5, .1)
    hull(bm, E(.6, 10.8) + E(.5, 11.85))
    for s in (1, -1):                                       # tepeyi halkaya bağlayan çizgiler
        for f in (1, -1): kiris(bm, (s * 4.4, f * .35, 11.25), nokta(s * 38, f * .9, R + 1.4), .4, .45, .1)
    B = lambda k, z: [(1.35 * k, 0, z), (0, 2.25 * k, z), (-1.35 * k, 0, z), (0, -2.25 * k, z)]
    return [("Kiremit", B(.6, 11.3) + B(1, 12.1) + B(.4, 12.75), Matrix())]

def man_6(bm):       # oval yeşil taş, koyu yan panelde altın alev
    bant(bm, [(0, 7.6), (180, 7.0)], [(0, 1.2), (180, 1.1)], .2)
    for y in (3.25, -3.25): n0 = len(bm.verts); bant_y(bm, 1.05, 2.0, y, .3); cekic(bm, n0, .14, 1.0)
    dilim(bm, -30, 30, 6.8, R + .5, R + 2.05, c=.2)
    for s in (1, -1): hull(bm, [nokta(s * d, y, r) for d, y, r in ((29, 2.8, R + .9), (29, -2.8, R + .9), (29, 2.8, R + 2.0), (29, -2.8, R + 2.0), (42, 0, R + .9), (41, 0, R + 1.8))])
    yuva(bm, [(4.1, 2.75, 10.4), (4.2, 2.85, 12.0)], [(3.5, 2.2, 10.4), (3.75, 2.4, 12.0)])
    koyu, altin = bmesh.new(), bmesh.new()
    dilim(koyu, 33, 327, 5.5, R + .6, R + 1.4, c=.1)
    for s in (1, -1):
        for y0, d0, L, g in ((.0, 46, 54, .22), (1.5, 48, 42, -.5), (-1.5, 48, 42, .5), (.75, 60, 36, .32), (-.75, 60, 36, -.32)):
            boru(altin, [nokta(s * (d0 + L * t), y0 * (1 - .3 * t) + g * math.sin(2 * math.pi * t) * (1 - t * .5), R + 1.45) for t in (i / 18 for i in range(19))], lambda t: .30 * (1 - t) ** .6 + .05, 6)
    return [("AcikYesil", halka(12, 2.3, 1.4, 10.9) + halka(16, 3.6, 2.3, 11.9) + halka(8, 2.2, 1.3, 12.7, .5), Matrix()), ("GumusKoyu", koyu, None), ("AltinSoluk", altin, None)]

def man_7(bm):       # tek berrak yuvarlak taş, sivri uçlu omuz panelleri
    G = [(0, 3.4), (30, 4.6), (90, 4.6), (180, 4.0)]; n0 = len(bm.verts); bant(bm, G, [(0, 1.4), (180, 1.4)], .4); cekic(bm, n0, .08)
    for s in (1, -1):
        dilim(bm, s * 38, s * 88, 3.9, R + .8, R + 1.6, c=.2)
        hull(bm, [nokta(s * d, y, r) for d, y, r in ((37, 1.95, R + .8), (37, -1.95, R + .8), (39, 1.75, R + 1.6), (39, -1.75, R + 1.6), (25, 0, R + .8), (26, 0, R + 1.5))])
        for f in (1, -1):
            boru(bm, [nokta(s * 23, 0, R + 1.45)] + [nokta(s * d, f * y, R + 1.65) for d, y in ((28, 1.2), (34, 1.95), (42, 2.15), (60, 2.2), (92, 2.15))], .2, 6)
    yuva(bm, [(1.9, 1.9, 9.6), (2.4, 2.4, 10.9), (3.5, 3.5, 12.6), (3.6, 3.6, 13.7)], [(1.5, 1.5, 9.7), (2.0, 2.0, 11.2), (3.1, 3.1, 12.8), (3.2, 3.2, 13.7)], 32)
    boru(bm, elips(3.5, 3.5, 12.6, 48), .22, 6, True)
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8; u = V((math.cos(a), math.sin(a), 0)); z = V((0, 0, 1))
        boru(bm, [u * 2.3 + z * 10.6, u * 3.55 + z * 12.6, u * 3.6 + z * 13.8, u * 2.85 + z * 14.35], lambda t: .3 - .1 * t, 6); boncuk(bm, u * 2.85 + z * 14.35, .24)
    return [("Elmas", halka(8, .5, .5, 10.6) + halka(16, 3.15, 3.15, 13.4) + halka(16, 3.1, 3.1, 13.8) + halka(8, 1.8, 1.8, 14.9, .5), Matrix())]

def man_8(bm):       # taç: ekseni dik durur
    C = lambda a, h, r: V((r * math.cos(rad(a)), r * math.sin(rad(a)), h))
    H = [[bm.verts.new(C(a * 2.5, h, r)) for r, h in ((R, -5.0), (R + 1.5, -5.0), (R + 1.75, -4.7), (R + 1.3, -4.2), (R + 1.3, -2.9), (R + 1.6, -2.5), (R + 1.4, -2.1), (R, -2.1))] for a in range(144)]
    for i in range(144):
        A, B = H[i], H[(i + 1) % 144]
        for k in range(8): bm.faces.new((A[k], A[(k + 1) % 8], B[(k + 1) % 8], B[k]))
    for k in range(36):                                     # bant süsleri: boncuk ve küçük çubuk sırayla
        a = k * 10
        if k % 3 == 0: boncuk(bm, C(a, -3.55, R + 1.35), .5)
        else: hull(bm, [C(a + e, -3.55 + h, R + 1.65 - (abs(e) > 3) * .5) for e, h in ((-3.6, 0), (3.6, 0), (0, .55), (0, -.55))] + [C(a, -3.55, R + 1.1)])
    for k in range(12):
        a = k * 30; tepe = 5.6 if k % 2 == 0 else 3.6; dr = .9 if k % 2 == 0 else .5
        for s in (1, -1):                                   # iki U kolu tepede birleşir
            boru(bm, [C(a + s * 15 * (1 - t) ** 1.9, -2.3 + (tepe + 2.3) * t ** 1.25, R + .85 + dr * t) for t in (i / 14 for i in range(15))], lambda t: .46 - .12 * t, 8)
        boncuk(bm, C(a + 15, -2.0, R + 1.1), .55)
        p = lambda e, h: C(a + e, tepe + h, R + .85 + dr)
        for e, h, q in ((0, .25, .55), (0, 1.45, .5), (4.6, .75, .47), (-4.6, .75, .47), (0, 2.1, .28)): boncuk(bm, p(e, h), q)
    return []

def man_9(bm):       # altın yuvada kare lacivert taş, noktalı örgü
    bant(bm, [(0, 7.2), (180, 7.0)], [(0, 1.0), (180, 1.0)], .2)
    for y in (3.05, -3.05): n0 = len(bm.verts); bant_y(bm, 1.2, 2.2, y, .25); cekic(bm, n0, .16, 1.2)
    koyu, altin = bmesh.new(), bmesh.new(); dilim(koyu, 22, 338, 5.0, R + .5, R + 1.25, c=.05)
    for i, d in enumerate(range(28, 334, 4)):               # çapraz dizili küçük noktalar
        for j in range(4 if i % 2 else 3):
            y = (j - (1.5 if i % 2 else 1)) * 1.12
            hull(bm, [(-.36, 0, 0), (.36, 0, 0), (0, .36, 0), (0, -.36, 0), (0, 0, .42)], aci(d, R + 1.2, y))
    kutu(bm, 7.6, 7.9, 2.6, Matrix.Translation((0, 0, 10.6)), .25)
    for s in (1, -1): kutu(bm, .9, 8.3, 3.0, Matrix.Translation((s * 3.9, 0, 10.7)), .2); kutu(bm, 3.0, .7, 2.0, Matrix.Translation((0, s * 3.95, 11.0)), .15)
    kutu(altin, 6.8, 7.2, 1.5, Matrix.Translation((0, 0, 12.0)), .2)
    for s in (1, -1): kutu(altin, .65, 6.6, 1.6, Matrix.Translation((s * 2.9, 0, 13.0)), .14); kutu(altin, 6.4, .65, 1.6, Matrix.Translation((0, s * 3.05, 13.0)), .14)
    return [("Lacivert", zumrut_kesim(5.1, 5.4, 12.5, 13.6, 14.3, 14.8), Matrix()), ("GumusKoyu", koyu, None), ("AltinSoluk", altin, None)]

D.RENK.update(AcikYesil=(.22, .6, .03, 1), KoyuKirmizi=(.34, .004, .008, 1), Lacivert=(.008, .025, .30, 1), Kiremit=(.62, .06, .015, 1), Elmas=(.95, .97, 1, 1))
if __name__ == "__main__":
    for no in ([int(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else range(1, 10)):
        D.kur(no, "man", globals()["man_%d" % no], dict(ad="GumusEski", Base_Color=(.66, .65, .62, 1), Metallic=1.0, Roughness=.26), dik=no == 8)
