# Cüce yüzükleri (dwarf_1 … dwarf_7) — Blender arka plan betiği
# Hepsi:      Blender -b --factory-startup -P build_dwarf.py
# Seçerek:    Blender -b --factory-startup -P build_dwarf.py -- 2 5
# mm biriminde kurulur, kaydetmeden önce metreye ölçeklenir. Parmak ekseni Y, taş yukarıda (Z).
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
R = 9.3                       # iç yarıçap (iç çap 18.6 mm)
V, rad = Vector, math.radians

# ---------- parça araçları ----------
def interp(tab, x):
    x = 360 - x if x > 180 else abs(x)
    if callable(tab): return tab(x)
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a); t = t * t * (3 - 2 * t); return p + (q - p) * t
    return tab[-1][1]

def aci(phi, r=0, y=0):
    """halka üstünde yerel eksen: x teğet, y parmak ekseni, z dışa doğru (phi derece, 0 = tepe)"""
    return Matrix.Rotation(rad(phi), 4, "Y") @ Matrix.Translation((0, y, r))

def hull(bm, pts, M=Matrix()):
    vs = [bm.verts.new(M @ V(p)) for p in pts]
    h = bmesh.ops.convex_hull(bm, input=vs)
    olu = {g for k in ("geom_interior", "geom_unused") for g in h[k] if isinstance(g, bmesh.types.BMVert)}
    if olu: bmesh.ops.delete(bm, geom=list(olu), context="VERTS")

def kutu(bm, dx, dy, dz, M=Matrix(), c=.12):
    """kenarları kırık kutu"""
    a, b, d = dx / 2, dy / 2, dz / 2; c = min(c, a * .8, b * .8, d * .8)
    hull(bm, [(x * (a - (k != 0) * c), y * (b - (k != 1) * c), z * (d - (k != 2) * c))
              for x in (1, -1) for y in (1, -1) for z in (1, -1) for k in range(3)], M)

def kiris(bm, p, q, w, h=None, c=.1):
    p, q = V(p), V(q); d = q - p
    kutu(bm, d.length + w * .6, w, h or w, Matrix.Translation((p + q) / 2) @ d.to_track_quat("X", "Z").to_matrix().to_4x4(), c)

def bant(bm, genis, kalin, c=.35, seg=144):
    """kenarları kırık halka; genislik ve kalınlık açıya göre değişir"""
    H = []
    for i in range(seg):
        d = 360 * i / seg; w, t = interp(genis, d) / 2, interp(kalin, d); M = aci(d)
        H.append([bm.verts.new(M @ V((0, y, r))) for y, r in ((-w, R + c * .6), (-w + c * .6, R), (w - c * .6, R), (w, R + c * .6),
                 (w, R + t - c), (w - c, R + t), (-w + c, R + t), (-w, R + t - c))])
    for i in range(seg):
        A, C = H[i], H[(i + 1) % seg]
        for k in range(8): bm.faces.new((A[k], A[(k + 1) % 8], C[(k + 1) % 8], C[k]))

def halka(n, rx, ry, z, o=0, j=0):
    """taş için nokta halkası; j = düzensizlik"""
    return [(rx * math.cos(a) * (1 + random.uniform(-j, j)), ry * math.sin(a) * (1 + random.uniform(-j, j)), z + random.uniform(-j, j) * 2)
            for a in (2 * math.pi * (k + o) / n for k in range(n))]

def zumrut_kesim(w, h, z0, z1, z2, z3):
    """dikdörtgen basamak kesim: alt, kuşak, omuz, tabla"""
    P = []
    for s, z in ((.6, z0), (1, z1), (.86, z2), (.55, z3)):
        a, b = w / 2 * s, h / 2 * s; c = min(w, h) * .16 * s
        P += [(x * (a - i * c), y * (b - (1 - i) * c), z) for x in (1, -1) for y in (1, -1) for i in (0, 1)]
    return P

def siluet(sil, son):
    """yandan görünüşü (x, z) çizgisiyle verilen halkanın kalınlık işlevi; çizgi bitince 'son' tablosu geçerli"""
    def K(d):
        ux, uz = math.sin(rad(d)), math.cos(rad(d))
        for (a, b), (c, e) in zip(sil, sil[1:]):
            det = (c - a) * uz - (e - b) * ux
            if abs(det) < 1e-9: continue
            t = (b * ux - a * uz) / det; r = (a + t * (c - a)) * ux + (b + t * (e - b)) * uz
            if -1e-6 <= t <= 1 + 1e-6 and r > 0: return r - R
        return interp(son, max(d, son[0][0]))
    return K

def sirtli_halka(bm, W, E, Z, seg=216):
    """ortasında sırt, iki yanında eğimli yüzey olan halka; yuzey(aci, yan, k) döndürür (k: 0 = kenar, 1 = sırt)"""
    H = []
    for i in range(seg):
        d = 360 * i / seg; w = interp(W, d) / 2; M = aci(d)
        H.append([bm.verts.new(M @ V((0, y, r))) for y, r in ((-w + .25, R), (w - .25, R), (w, R + .25), (w, R + interp(E, d)), (0, R + interp(Z, d)), (-w, R + interp(E, d)), (-w, R + .25))])
    for i in range(seg):
        A, C = H[i], H[(i + 1) % seg]
        for k in range(7): bm.faces.new((A[k], A[(k + 1) % 7], C[(k + 1) % 7], C[k]))
    return lambda d, f, k: aci(d, R + interp(E, d) * (1 - k) + interp(Z, d) * k, f * interp(W, d) / 2 * (1 - k)).translation

def egim_normali(yuzey, s, f, m):
    n = (yuzey(s * (m + 1), f, .5) - yuzey(s * (m - 1), f, .5)).cross(yuzey(s * m, f, 1) - yuzey(s * m, f, 0)).normalized()
    return n if n.dot(aci(s * m, 1).translation) > 0 else -n

# ---------- yedi yüzük: her biri (metal bm, taş listesi) döndürür ----------
def dwarf_1(bm):      # altın dağlar arasında üç piramit zümrüt; yanları düz, üstü burgu dilimli kalın halka
    G = [(0, 9.4), (60, 8.8), (110, 7.8), (180, 7.2)]
    K = siluet([(0, 11.0), (10.3, 11.0), (11.5, 6.5), (11.7, -1.0)], [(94.9, 2.44), (180, 2.3)])
    bant(bm, G, K, .3, 216)
    T = []
    for x in (-6.2, 0, 6.2):                                # yan yana üç dağ
        M = Matrix.Translation((x, 0, 0))
        T.append(("Zumrut", [(i, y, z) for i in (2.9, -2.9) for y in (3.95, -3.95) for z in (12.1, 12.8)] + [(0, 0, 17.2)], M))   # köşeleri ortada birleşen dört yüzlü piramit
        kutu(bm, 6.1, 8.0, 2.0, M @ Matrix.Translation((0, 0, 11.3)), .1)
        for s in (1, -1):
            hull(bm, [(i, s * y, z) for y in (3.95, 4.7) for i, z in ((-3.12, 10.2), (3.12, 10.2), (-3.12, 12.5), (3.12, 12.5), (-.18, 15.2), (.18, 15.2))], M)
            for j, h in enumerate((.75, .52, .3)):        # iç içe dağ çizgileri, içe doğru alçalır
                dz = .55 + .95 * j
                for i in (1, -1):                           # tepede ve vadide gönyeli birleşir
                    hull(bm, [(i * e, s * y, z - dz) for y, c in ((4.5, 0), (4.6 + h, 0), (4.7 + h, .1))
                              for e, z in ((3.1, 12.7 - c), (3.1, 12.15 + c), (0, 15.45 - c), (0, 14.9 + c))], M)
        for i in (1, -1): kutu(bm, .4, 7.9, 1.5, M @ Matrix.Translation((i * 3.1, 0, 12.0)), .14)      # vadiler
    for i in range(48):                                     # üst ve alt yüzde burgu dilimleri
        d = 46 + i * (268 / 47)
        for f in (1, -1):
            dd = min(d, 360 - d); y = f * interp(G, d) / 2
            p, q = aci(d - 4.5, R + .62, y).translation, aci(d + 4.5, R + interp(K, d + 4.5) - .35, y).translation
            kiris(bm, p, q, .92, 1.0, .26)
    for s in (1, -1):
        for a, z0, z1 in ((3.2, -2.2, 6.4), (2.2, -1.2, 5.4), (1.2, -.2, 4.4)):              # yanlarda iç içe dikdörtgen oyma
            X = lambda z: s * (11.63 - max(0, z + 1) * .027)
            k = [(X(z0), -a, z0), (X(z1), -a, z1), (X(z1), a, z1), (X(z0), a, z0)]
            for p, q in zip(k, k[1:] + k[:1]): kiris(bm, p, q, .3, .34, .08)
        for j in range(13):                                  # başlığın kenarında boncuk dizisi
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.32, matrix=Matrix.Translation((s * 10.95, -3.9 + j * .65, 8.6)))
    return T

def dwarf_2(bm):      # dikdörtgen kırma kesim yakut, yanlarda ikişer küçük taş
    G, K = [(0, 7.6), (90, 7.0), (180, 6.4)], [(0, 2.0), (90, 1.9), (180, 1.8)]
    bant(bm, G, K)
    kutu(bm, 8.4, 7.4, 3.0, Matrix.Translation((0, 0, 11.4)), .3)
    T = [("YakutKoyu", [(x * 3.9, y * 3.4, 12.7) for x in (1, -1) for y in (1, -1)] + [(x * 3.9, y * 3.4, 13.6) for x in (1, -1) for y in (1, -1)]
          + [(1.3, 0, 16.0), (-1.3, 0, 16.0)] + [(x * 2.6, y * 2.1, 12.2) for x in (1, -1) for y in (1, -1)], Matrix())]
    kose = [(4.3, 3.8), (-4.3, 3.8), (-4.3, -3.8), (4.3, -3.8)]
    for (a, b), (c, d) in zip(kose, kose[1:] + kose[:1]):
        kiris(bm, (a, b, 13.7), (c, d, 13.7), .62); kiris(bm, (a, b, 12.2), (c, d, 12.2), .55); kiris(bm, (a, b, 11.0), (a, b, 14.3), .8)
    for s in (1, -1):
        M = Matrix.Translation((s * 6.35, 0, 11.7)) @ Matrix.Rotation(rad(s * 24), 4, "Y")
        kutu(bm, 3.0, 7.2, 2.4, M @ Matrix.Translation((0, 0, -.9)), .25)
        for y in (1.75, -1.75):
            T.append(("YakutKoyu", zumrut_kesim(2.1, 2.7, -.1, .8, 1.35, 1.7), M @ Matrix.Translation((0, y, 0))))
        for y in (3.45, 0, -3.45): kutu(bm, 3.0, .5, 1.5, M @ Matrix.Translation((0, y, .65)), .14)
        for x in (1.35, -1.35): kutu(bm, .4, 7.2, 1.2, M @ Matrix.Translation((x, 0, .5)), .12)
        for d in range(38, 116, 7):                      # yan yüzde üçgen örgü
            for f in (1, -1):
                y = f * interp(G, d) / 2
                a, b, c = (aci(s * q, r, y).translation for q, r in ((d, R + .4), (d + 3.5, R + 1.6), (d + 7, R + .4)))
                kiris(bm, a, b, .22, .3, .06); kiris(bm, b, c, .22, .3, .06)
        for d in (60, 84, 108):
            kutu(bm, .35, 6.0, .4, aci(s * d, R + interp(K, d)), .1)
    return T

def dwarf_3(bm):      # eşkenar dörtgen piramit çerçeve, ortada yuvarlak dumanlı taş, pırlanta yaylar, tüy çizgili omuzlar
    AX, AY, Z0, EG, RT = 10.2, 8.8, 11.4, 6.6, 5.0          # çerçeve yarı boyları, kenar yüksekliği, eğim, taş yuvası
    yuzey = sirtli_halka(bm, [(0, 11.6), (38, 11.6), (62, 8.8), (92, 5.4), (180, 3.4)], [(0, 1.4), (50, 1.5), (95, 1.3), (180, 1.3)],
                         [(0, 2.4), (30, 3.0), (55, 3.4), (85, 2.2), (180, 1.6)])
    zf = lambda x, y: Z0 + EG * (1 - abs(x) / AX - abs(y) / AY)
    n, m, T_ = 120, 6, []
    for alt in (0, 1.25):                                   # üst ve alt yüz
        G = []
        for i in range(n):
            a = 2 * math.pi * i / n; c, q = math.cos(a), math.sin(a); dis = 1 / (abs(c) / AX + abs(q) / AY)
            G.append([bm.verts.new((r * c, r * q, zf(r * c, r * q) - alt)) for r in (RT + (dis - RT) * k / m for k in range(m + 1))])
        T_.append(G)
    for i in range(n):
        j = (i + 1) % n; U, L = T_
        for k in range(m):
            bm.faces.new((U[i][k], U[i][k + 1], U[j][k + 1], U[j][k])); bm.faces.new((L[i][k], L[j][k], L[j][k + 1], L[i][k + 1]))
        for k in (0, m): bm.faces.new((U[i][k], U[j][k], L[j][k], L[i][k]))
    kose = [(AX, 0), (0, AY), (-AX, 0), (0, -AY)]
    hull(bm, [(x * .9, y * .9, 10.6) for x, y in kose] + [(x * .82, y * .82, 9.0 if y == 0 else 9.9) for x, y in kose] + [(0, 0, 11.2)])
    for (a, b), (c, e) in zip(kose, kose[1:] + kose[:1]):   # keskin dış kenar
        kiris(bm, (a, b, Z0 - .2), (c, e, Z0 - .2), .42, .55, .1)
    for k, (x, y) in enumerate(kose):                       # sırtlar ve taşa uzanan dört uç
        u = V((x, y, 0)).normalized(); w = V((-u.y, u.x, 0)); z1 = zf(*(u * RT).xy)
        kiris(bm, u * RT + V((0, 0, z1 + .02)), V((x, y, Z0)) * .985, .34, .34, .08)
        hull(bm, [u * 5.6 + w * i * 1.25 + V((0, 0, zf(*(u * 5.6 + w * i * 1.25).xy) - .5)) for i in (1, -1)] + [u * 5.5 + V((0, 0, z1 + .15)), u * 5.4 + V((0, 0, z1 - 1.2)),
                  u * 3.75 + V((0, 0, 14.65)), u * 3.85 + V((0, 0, 14.0)), u * 4.7 + w * .55 + V((0, 0, 14.0)), u * 4.7 - w * .55 + V((0, 0, 14.0))])
    T = []
    def pirlanta(p, r): T.append(("Pirlanta", halka(6, r, r, 0) + halka(6, r * .6, r * .6, r * .7, .5) + [(0, 0, -r * .6)], Matrix.Translation(p)))
    for q in range(4):                                      # taşın çevresinde dört yay
        for k in range(9):
            a = rad(90 * q + 21 + 48 * k / 8); x, y = 5.42 * math.cos(a), 5.42 * math.sin(a); pirlanta((x, y, zf(x, y) + .12), .33)
    for s in (1, -1):
        for f in (1, -1):
            for d in range(8, 37, 4): pirlanta(yuzey(s * d, f, .04) + V((0, 0, .12)), .36)       # halkanın üst kenarı
            for no, (d0, d1) in enumerate(((38, 50), (49, 60), (60, 70), (71, 80))):              # kıvrımlar
                p, q = yuzey(s * d0, f, .02), yuzey(s * d1, f, .98); nn = egim_normali(yuzey, s, f, (d0 + d1) / 2)
                u = (q - p).normalized(); y = u.cross(nn).normalized(); L = (q - p).length; w, h = 1.15 - .1 * no, .95 - .12 * no
                hull(bm, [o + y * i * w - nn * .5 for o in (p, q) for i in (1, -1)] + [o + y * i * w for o in (p, q) for i in (1, -1)] + [p + nn * h, q + nn * h * .8])
                for k in range(7):                          # tüy damarları
                    c0 = p + u * L * (.06 + .12 * k) + nn * h * .97
                    for i in (1, -1): kiris(bm, c0, p + u * min(L, L * (.06 + .12 * k) + .75) + y * i * w * .96 + nn * .05, .13, .2, .04)
    T.append(("Dumanli", halka(16, 3.0, 3.0, 11.5) + halka(16, 4.9, 4.9, 12.7) + halka(16, 4.8, 4.8, 13.3) + halka(8, 3.0, 3.0, 14.55, .5) + [(0, 0, 15.5)], Matrix()))
    return T

def dwarf_4(bm):      # kaya gibi yüksek mavi taş; beşgen başlı pençeler, oymalı köşeli omuzlar
    G = [(0, 7.0), (60, 6.6), (110, 5.2), (180, 4.4)]
    sil = [(0, 10.7), (10.4, 10.7), (12.4, 4.0), (12.6, -2.5), (10.2, -8.0)]      # omuzun yandan görünüşü (x, z)
    K = siluet(sil, [(127, 3.66), (180, 1.9)])
    bant(bm, G, K, .3, 216)
    kutu(bm, 22.0, 14.2, 1.1, Matrix.Translation((0, 0, 11.0)), .3)               # taşın oturduğu ince tabla
    random.seed(9)
    T = [("SafirKoyu", halka(9, 12.4, 7.9, 11.3, .3, .03) + halka(8, 12.0, 7.5, 14.6, 0, .05) + halka(7, 9.4, 6.0, 19.2, .35, .06)
          + [(-3.2, -1.6, 22.2), (1.2, 1.4, 23.4), (3.6, -.6, 23.0), (5.4, 1.8, 21.4), (-5.4, 1.6, 21.0)], Matrix())]
    def pence(o, v, n, en=1.0):
        """beşgen, ortası piramit gibi yükselen başlık: o = alt orta nokta, v = taş boyunca yukarı, n = dışa"""
        v, n = V(v).normalized(), V(n); n = (n - v * n.dot(v)).normalized(); u = v.cross(n); o = V(o)
        dis = [(-1.45, 0), (1.45, 0), (2.7, 2.1), (2.0, 3.0), (0, 4.5), (-2.0, 3.0), (-2.7, 2.1)]
        hull(bm, [o + u * a * en + v * b + n * c for a, b in dis for c in (-.7, .35)] + [o + u * .35 * q * en + v * 2.2 + n * 1.45 for q in (-1, 1)])
    for s in (1, -1):
        # ön / arka pençe: tabladan çıkan düz ayak + başlık
        hull(bm, [(x, s * y, z) for x in (1.4, -1.4) for y, z in ((6.6, 9.9), (8.5, 9.9), (8.9, 11.4), (8.75, 14.2), (7.3, 14.2))])
        for x in (.75, -.75): kutu(bm, .28, .4, 2.6, Matrix.Translation((x, s * 8.8, 12.4)), .08)
        pence((0, s * 8.15, 13.7), (0, -s * .30, .95), (0, s, 0))
        # yan pençe: halkadan ayrı yükselen dış kol + başlık (kolla omuz arasında üçgen boşluk kalır)
        hull(bm, [(s * x, y, z) for x, z, w in ((11.4, -2.4, 2.2), (12.65, -2.4, 2.2), (12.9, 11.0, 1.6), (13.9, 11.0, 1.6), (12.2, 13.9, 1.45), (13.4, 13.9, 1.45)) for y in (w, -w)])
        pence((s * 12.6, 0, 13.5), (-s * .47, 0, .88), (s, 0, 0))
        # yan yüzlerde iç içe açılı oymalar
        for f in (1, -1):
            for b, d0 in enumerate(range(20, 118, 13)):
                for j in range(4):
                    a0 = d0 + j * 2.6 + (5 if b % 2 else 0); a1 = a0 + (-5 if b % 2 else 5)
                    if a1 < 14: continue
                    ust = R + min(K(a1), K(a0)) - .45
                    p, q = (aci(s * d, r, f * interp(G, d) / 2).translation for d, r in ((a0, R + .55), (a1, ust)))
                    if (p - q).length > .8: kiris(bm, p, q, .3, .34, .08)
    for d in range(4, 357, 4):                                                      # iç kenarda ince tırtık
        for f in (1, -1): kutu(bm, .42, .4, .42, aci(d, R + .28, f * (interp(G, d) / 2 - .02)), .1)
    return T

def dwarf_5(bm):      # yıldız biçiminde iç içe iki kare çerçeve, ortada yuvarlak ametist
    G, K = [(0, 8.4), (45, 7.6), (90, 5.6), (180, 4.4)], [(0, 1.6), (45, 1.9), (90, 1.9), (180, 1.6)]
    bant(bm, G, K, .5)
    ust = [(4.6, 4.6, 14.0), (-4.6, 4.6, 14.0), (-4.6, -4.6, 14.0), (4.6, -4.6, 14.0)]
    alt = [(6.6, 0, 12.0), (0, 6.6, 12.0), (-6.6, 0, 12.0), (0, -6.6, 12.0)]
    kutu(bm, 8.2, 7.6, 1.6, Matrix.Translation((0, 0, 11.2)), .5)
    for k in range(4):
        kiris(bm, ust[k], ust[(k + 1) % 4], .7, .8, .14); kiris(bm, alt[k], alt[(k + 1) % 4], .6, .7, .12)
        kiris(bm, ust[k], alt[k], .5); kiris(bm, ust[k], alt[(k + 1) % 4], .5)
        kiris(bm, alt[k], V(alt[k]) * .55 + V((0, 0, 4.6)), .5)
    for k in range(4):                                    # üst kareden taşa inen eğik yüzler
        a, b = V(ust[k]), V(ust[(k + 1) % 4]); m = (a + b) / 2
        hull(bm, [a * .96, b * .96, V((m.x * .66, m.y * .66, 12.6)), V((a.x * .58, a.y * .58, 12.6)), V((b.x * .58, b.y * .58, 12.6)), V((m.x * .9, m.y * .9, 12.2)), a * .93 - V((0, 0, .4)), b * .93 - V((0, 0, .4))])
    n = 32
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        kiris(bm, (3.35 * math.cos(a), 3.35 * math.sin(a), 13.4), (3.35 * math.cos(b), 3.35 * math.sin(b), 13.4), .5, 1.6, .1)
    T = [("Ametist", halka(8, 1.8, 1.8, 12.2) + halka(16, 3.15, 3.15, 13.9) + halka(8, 2.75, 2.75, 14.8, .5) + halka(8, 1.75, 1.75, 15.4), Matrix())]
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.42, matrix=Matrix.Translation((3.1 * math.cos(a), 3.1 * math.sin(a), 14.45)))
    for s in (1, -1):                                      # omuzlarda açık üçgenler
        u = aci(s * 66, R + 1.9).translation
        for y in (1, -1):
            o = aci(s * 44, R + 2.0, y * 3.7).translation
            kiris(bm, (s * 6.6, 0, 12.0), o, .5); kiris(bm, o, u, .5); kiris(bm, o, (s * 4.6, y * 4.6, 14.0), .45)
        kiris(bm, (s * 6.6, 0, 12.0), u, .55)
        for d in (82, 104, 126):
            a, b, c = (aci(s * (d + q), R + interp(K, d), y).translation for q, y in ((-8, 0), (8, 1.7), (8, -1.7)))
            for p, q in ((a, b), (b, c), (c, a)): kiris(bm, p, q, .3, .4, .08)
    return T

def dwarf_6(bm):      # ucu parmak eksenine bakan altıgen piramit taş; sırtlı omuzlarda eğik çubuklar ve üçgen paneller
    W = [(0, 10.6), (35, 10.6), (62, 8.6), (95, 5.6), (180, 4.2)]        # genişlik
    E = [(0, 1.5), (45, 1.5), (90, 1.3), (180, 1.3)]                     # kenar kalınlığı
    Z = [(0, 3.4), (22, 4.5), (50, 4.6), (74, 3.0), (100, 1.9), (180, 1.7)]   # orta sırtın kalınlığı
    yuzey = sirtli_halka(bm, W, E, Z)
    def serit(p, q, n, w, h):
        """yüzeye yapışık düz çubuk; n = yüzey normali"""
        u = (q - p).normalized(); s = u.cross(n).normalized(); c = .14
        hull(bm, [o + s * a * (w / 2 - i * c) + n * z for o in (p, q) for a in (1, -1) for i, z in ((0, -.7), (0, h - c), (1, h))])
    for s in (1, -1):
        for f in (1, -1):
            for no, (d0, d1, w) in enumerate(((36, 27, 1.35), (45, 55, 1.25), (69, 63, 1.0), (77, 87, .8))):      # d0 = kenardaki, d1 = sırttaki açı
                p, q = yuzey(s * d0, f, 0), yuzey(s * d1, f, 1)
                n = egim_normali(yuzey, s, f, (d0 + d1) / 2)
                serit(p, q, n, w, .5)
                if no == 0:                                              # zikzak oyma
                    u = (q - p).normalized(); y = u.cross(n).normalized(); L = (q - p).length; K = 9
                    z = [p + u * (.35 + (L - .9) * k / K) + y * (.36 if k % 2 else -.36) + n * .52 for k in range(K + 1)]
                    for a, b in zip(z, z[1:]): kiris(bm, a, b, .17, .2, .05)
    A6 = [(0, 6.1), (4.75, 2.75), (4.75, -2.75), (0, -6.1), (-4.75, -2.75), (-4.75, 2.75)]
    olc = lambda k, z: [(x * k, y * k, z) for x, y in A6]
    hull(bm, olc(.80, 9.7) + olc(1.0, 11.2) + olc(1.02, 12.9))
    kutu(bm, 11.0, 8.6, 2.0, Matrix.Translation((0, 0, 11.2)), .4)
    for f in (1, -1):                                                    # V çerçeveler: iki basamak
        for s in (1, -1):
            kiris(bm, (s * 5.1, f * 2.95, 12.7), (0, f * 6.75, 12.7), .85, 1.5, .16)
            kiris(bm, (s * 4.75, f * 2.75, 13.7), (0, f * 6.2, 13.7), .6, 1.2, .14)
    for s in (1, -1): kiris(bm, (s * 4.75, -2.7, 13.1), (s * 4.75, 2.7, 13.1), .5, 1.2, .12)
    return [("Peridot", olc(.62, 11.8) + olc(.95, 13.3) + olc(.95, 13.9) + [(.12, 0, 17.3), (-.12, 0, 17.3)], Matrix())]

def dwarf_7(bm):      # yuvarlak turkuaz taş, mazgal gibi tırtıklı halka
    G, K = [(0, 7.4), (60, 6.6), (110, 6.0), (180, 5.4)], [(0, 1.8), (60, 2.1), (110, 1.9), (180, 1.7)]
    bant(bm, G, K, .3)
    for i, d in enumerate(range(44, 317, 8)):
        w, t = interp(G, d) / 2, interp(K, d); b = 1.0 if i % 2 else .62
        for s in (1, -1):
            hull(bm, [(-.95, -.7, 0), (.95, -.7, 0), (-.95, .7, 0), (.95, .7, 0), (-.5, -.4, .75 * b + .35), (.5, -.4, .75 * b + .35), (-.5, .45, .75 * b + .35), (.5, .45, .75 * b + .35)], aci(d, R + t - .25, s * (w - .7)))
            hull(bm, [(-.8, 0, -.55), (.8, 0, -.55), (-.8, 0, .55), (.8, 0, .55), (0, s * .6 * b, 0)], aci(d, R + t * .55, s * w))
        if d < 130 or d > 230:
            hull(bm, [(-1.0, 0, 0), (1.0, 0, 0), (0, 1.3, 0), (0, -1.3, 0), (0, 0, .7)], aci(d, R + t - .05))
    hull(bm, halka(8, 4.4, 4.2, 10.3, .5) + halka(8, 3.7, 3.7, 13.0, .5))
    T = [("Turkuaz", halka(8, 1.6, 1.6, 12.2) + halka(16, 3.3, 3.3, 13.6) + halka(16, 2.95, 2.95, 14.5, .5) + halka(8, 1.95, 1.95, 15.3), Matrix())]
    for k in range(4):                                     # taşın üstüne katlanan üçgen kapaklar
        M = Matrix.Rotation(rad(90 * k), 4, "Z"); u = 1.35 if k % 2 else 1.0
        hull(bm, [(-2.0 * u, 4.6, 11.0), (2.0 * u, 4.6, 11.0), (-1.5 * u, 4.3, 13.6), (1.5 * u, 4.3, 13.6), (0, 2.5, 15.3), (0, 3.4, 15.6), (-1.1, 3.2, 13.3), (1.1, 3.2, 13.3), (0, 5.2, 12.6)], M)
    for s in (1, -1):
        hull(bm, [aci(s * d, r, y).translation for d, r, y in ((22, R + 1, 3.4), (22, R + 1, -3.4), (30, R + 3.6, 1.6), (30, R + 3.6, -1.6), (46, R + 1, 3.0), (46, R + 1, -3.0), (42, R + 3.0, 0))])
    return T

# ---------- malzeme, sahne, dışa aktarma ----------
RENK = {"Dumanli": (.46, .70, .52, 1), "Zumrut": (.004, .20, .12, 1), "YakutKoyu": (.5, .012, .006, 1), "Turuncu": (.9, .19, .012, 1), "SafirKoyu": (.006, .15, .62, 1),
        "Ametist": (.25, .02, .5, 1), "Peridot": (.36, .33, .02, 1), "Turkuaz": (.01, .24, .55, 1)}
def mat(name, **kw):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k.replace("_", " ")].default_value = v
    return m
def nesne(name, bm, sc):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

METAL = {"Pirlanta": dict(Base_Color=(.93, .96, 1, 1), Metallic=.25, Roughness=.12, Emission_Color=(.85, .93, 1, 1), Emission_Strength=.22),
         "GumusKoyu": dict(Base_Color=(.07, .068, .065, 1), Metallic=1.0, Roughness=.5), "AltinSoluk": dict(Base_Color=(.95, .70, .36, 1), Metallic=1.0, Roughness=.28)}
def kur(no, seri="dwarf", ciz=None, metal=None, dik=False):
    """bir yüzüğü kurar, render alır, .blend ve .glb yazar; dik = halka ekseni Z (taç)"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene; ad = "%s_%d" % (seri, no); random.seed(no)
    bm = bmesh.new(); taslar = (ciz or globals()[ad])(bm)
    govde = nesne("%s%d" % (seri.capitalize(), no), bm, sc)
    metal = dict(metal or dict(ad="AltinEski", Base_Color=(1.0, .62, .23, 1), Metallic=1.0, Roughness=.27)); govde.data.materials.append(mat(metal.pop("ad"), **metal))
    bpy.ops.object.select_all(action="DESELECT"); govde.select_set(True); bpy.context.view_layer.objects.active = govde
    bpy.ops.object.shade_smooth_by_angle(angle=rad(28))
    parca, mt = [govde], {}
    ek = [t for t in taslar if t[0] in METAL]; taslar = [t for t in taslar if t[0] not in METAL]
    for tur in dict.fromkeys(t[0] for t in ek):            # ikinci metaller ve küçük pırlantalar: tür başına tek parça
        b = bmesh.new()
        for _, P, M in (t for t in ek if t[0] == tur):
            if M is None: b.free(); b = P                  # hazır örgü
            else: hull(b, P, M)
        o = nesne("Pirlantalar" if tur == "Pirlanta" else tur, b, sc); parca.append(o); o.data.materials.append(mat(tur, **METAL[tur]))
        if tur != "Pirlanta":
            bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=rad(28))
    for i, (tur, P, M) in enumerate(taslar):
        b = bmesh.new(); hull(b, P, M)
        bmesh.ops.dissolve_limit(b, angle_limit=rad(2), verts=b.verts, edges=b.edges)
        o = nesne("Tas%d" % (i + 1), b, sc); parca.append(o)
        mt.setdefault(tur, None) or mt.update({tur: mat(tur, Base_Color=RENK[tur], Roughness=0.0, IOR=1.7, Transmission_Weight=1.0, Emission_Color=RENK[tur], Emission_Strength=.05)})
        o.data.materials.append(mt[tur])
    ic = min(math.hypot(v.co.x, v.co.y if dik else v.co.z) for o in parca for v in o.data.vertices)
    # önizleme
    w = bpy.data.worlds.new("Dunya"); sc.world = w
    if not w.node_tree: w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (.035, .03, .028, 1)
    odak = bpy.data.objects.new("Odak", None); odak.location = (0, 0, 6.5 if ad == "dwarf_4" else 3.6); sc.collection.objects.link(odak)
    def track(o): c = o.constraints.new("TRACK_TO"); c.target = odak
    for n_, loc, size, en, col in (("Anahtar", (45, -60, 70), 35, 1.8e5, (1, .93, .84)), ("Dolgu", (-75, -30, 25), 45, 9e4, (.85, .92, 1)),
                                   ("Kontur", (10, 70, 45), 30, 1.6e5, (1, .85, .68)), ("Ust", (0, -5, 95), 40, 9e4, (1, 1, 1))):
        l = bpy.data.lights.new(n_, "AREA"); l.size = size; l.energy = en; l.color = col
        o = bpy.data.objects.new(n_, l); o.location = loc; sc.collection.objects.link(o); track(o)
    cd = bpy.data.cameras.new("Kamera"); cd.lens = 90; cd.clip_start = 1; cd.clip_end = 2000
    cam = bpy.data.objects.new("Kamera", cd); cam.location = V((40, -60, 62)) * (1.24 if ad == "dwarf_4" else 1); sc.collection.objects.link(cam); sc.camera = cam; track(cam)
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.refresh_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = "GPU"; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1000, 850
    if not os.environ.get("SKIP_RENDER"):
        sc.render.filepath = os.path.join(HERE, ad + "_onizleme.png"); bpy.ops.render.render(write_still=True)
    if os.environ.get("KONTROL_DIR"):                      # yandan kontrol görüntüsü
        eski = cam.location.copy(); cam.location = (0, -125, 14)
        sc.render.filepath = os.path.join(os.environ["KONTROL_DIR"], ad + "_yan.png"); bpy.ops.render.render(write_still=True); cam.location = eski
    # mm → m, kaydet, glb
    K = .001
    for o in sc.objects:
        if o in parca: o.data.transform(Matrix.Scale(K, 4)); continue
        o.location *= K
        if o.type == "LIGHT": o.data.size *= K; o.data.energy *= K * K
        elif o.type == "CAMERA": o.data.clip_start *= K; o.data.clip_end *= K
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, ad + ".blend"))
    bpy.ops.object.select_all(action="DESELECT")
    for o in parca: o.select_set(True)
    out = os.path.join(HERE, ad + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
        export_normals=True, export_texcoords=False, export_cameras=False, export_lights=False,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
        export_draco_position_quantization=14, export_draco_normal_quantization=10)
    print("SONUC", ad, "| iç çap", round(2 * ic, 2), "mm | taş", len(taslar), "| üçgen", sum(len(p.vertices) - 2 for o in parca for p in o.data.polygons),
          "| GLB", round(os.path.getsize(out) / 1024, 1), "KB")

if __name__ == "__main__":
    for no in ([int(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else range(1, 8)):
        kur(no)
