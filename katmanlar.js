// Çok katmanlı parallax: her sahne uzak / orta / ön görsellerden oluşur, kamera kayınca yakındakiler daha çok oynar.
// Ölçü: ekran yüksekliği 1 birim, orta nokta (0, 0). Görseller 16:9 ve arkaplan/katman/ içinde (arkaplan/kes.js üretir).
import * as THREE from "three";

export const TAM = "varying vec2 v; void main() { v = position.xy * 0.5; gl_Position = vec4(position.xy, 1.0, 1.0); }";
export const GURULTU = `float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
  float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { s += a * n(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }`;
// renkler ton eşlemesinden (ACES) görseldeki gibi çıksın diye tersine çevrilir
const TERS = `vec3 tersAces(vec3 c) { c = min(mat3(0.643038, 0.059269, 0.005962, 0.311187, 0.931436, 0.063929, 0.045775, 0.009295, 0.930118) * c, vec3(0.975)); c = max(c, vec3(0.0));
  vec3 a = 0.983729 * c - 1.0, b = 0.4329510 * c - 0.0245786, d = 0.238081 * c + 0.000090537; vec3 x = (-b - sqrt(max(b * b - 4.0 * a * d, 0.0))) / (2.0 * a);
  return max(mat3(1.764741, -0.147028, -0.036337, -0.675778, 1.160252, -0.162436, -0.088963, -0.013224, 1.198774) * x, vec3(0.0)) * 0.6 / 0.85; }`;
// keskin büyütme (Catmull-Rom)
const KESKIN = `vec4 ornek(vec2 u) { vec2 s = u * boyut, c = floor(s - 0.5) + 0.5, f = s - c, w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f), w12 = w1 + w2;
  vec2 a = (c - 1.0) / boyut, b = (c + w2 / w12) / boyut, d = (c + 2.0) / boyut;
  vec4 r = texture2D(doku, vec2(b.x, a.y)) * w12.x * w0.y + texture2D(doku, vec2(a.x, b.y)) * w0.x * w12.y + texture2D(doku, b) * w12.x * w12.y + texture2D(doku, vec2(d.x, b.y)) * w3.x * w12.y + texture2D(doku, vec2(b.x, d.y)) * w12.x * w3.y;
  return max(r / (w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y), vec4(0.0)); }`, DUZ = "vec4 ornek(vec2 u) { return texture2D(doku, u); }";

const tamEkran = (m, sira) => { const k = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); k.frustumCulled = false; k.renderOrder = sira; k.visible = false; return k; };

/* Tek katman. kaydir: örneklemeden önce w'yi oynatan GLSL, boya: rengi (r) değiştiren GLSL, derinlik: u'ya göre 0..1 yakınlık (tek görselin içinde de derinlik olsun) */
function katman(dosya, { sira, on = false, keskin = true, ekle = false, kaydir = "", boya = "", derinlik = "0.0" }) {
  const doku = new THREE.Texture(), getir = (kalan) => new THREE.ImageLoader().load("arkaplan/katman/" + dosya + ".webp", (g) => { doku.image = g; doku.needsUpdate = true; q.boyut.value.set(g.width, g.height); }, undefined, () => (kalan ? setTimeout(getir, 700 * (4 - kalan), kalan - 1) : console.error("Görsel yüklenemedi", dosya))); getir(3);
  doku.colorSpace = THREE.SRGBColorSpace; doku.minFilter = THREE.LinearFilter; doku.generateMipmaps = false; doku.wrapS = doku.wrapT = THREE.MirroredRepeatWrapping;
  const q = { doku: { value: doku }, boyut: { value: new THREE.Vector2(1344, 756) }, o: { value: 0 }, oran: { value: 1 }, t: { value: 0 }, yer: { value: new THREE.Vector3(0, 0, 1) }, kam: { value: new THREE.Vector2() }, ac: { value: 0 }, kenar: { value: 0 }, sis: { value: new THREE.Vector4(0, 0, 0, 0) }, vurus: { value: 0 } };
  const m = tamEkran(new THREE.ShaderMaterial({ transparent: on, blending: ekle ? THREE.AdditiveBlending : THREE.CustomBlending, depthTest: false, depthWrite: false, uniforms: q, vertexShader: TAM,
    fragmentShader: `varying vec2 v; uniform sampler2D doku; uniform vec2 boyut, kam; uniform float o, oran, t, ac, kenar, vurus; uniform vec3 yer; uniform vec4 sis; ${GURULTU} ${TERS} ${keskin ? KESKIN : DUZ}
      vec4 al(vec2 u) { u += kam * (${derinlik}); vec2 w = u; ${kaydir} vec4 c = ornek(w); vec3 r = c.rgb; ${boya} return vec4(r, c.a); }
      void main() { vec2 p = vec2(v.x * oran, v.y); float yon = p.x < 0.0 ? -1.0 : 1.0, g = yer.z * 1.77778, y = (p.y - yer.y) / yer.z + 0.5; vec4 c;
        if (kenar > 0.5) { float k = smoothstep(-0.05, 0.05, p.x); c = mix(al(vec2((p.x + oran * 0.5 + ac - yer.x) / g, y)), al(vec2(1.0 - (oran * 0.5 - p.x + ac + yer.x) / g, y)), k); ${on ? "c.a *= smoothstep(0.14, 0.47, abs(p.x) / oran + smoothstep(-0.22, -0.40, p.y) * 0.4);" : ""} }     // dar ekran: iki yan ortaya çekilir
        else if (ac < -0.001) c = mix(al(vec2((p.x - yer.x + ac) / g + 0.5, y)), al(vec2((p.x - yer.x - ac) / g + 0.5, y)), smoothstep(-0.14, 0.14, p.x));      // yanlar içeri, ortada yumuşak geçiş
        else { float x = (p.x - yer.x - yon * ac) / g + 0.5; c = al(vec2(x, y)); if (ac > 0.001 && (x - 0.5) * yon < 0.0) c.a = 0.0; }
        c.rgb = mix(c.rgb, sis.rgb, sis.a * smoothstep(0.35, -0.5, p.y) * 0.5 + sis.a * 0.5); gl_FragColor = vec4(tersAces(clamp(c.rgb, 0.0, 0.97)), c.a * o); }` }), sira);
  return m;
}

const SICAK = "smoothstep(0.10, 0.35, r.r - r.b)";        // görseldeki ateş ve fenerler

export function sahneleriKur(sahne) {
  const K = {
    ates: { uzak: katman("ates-uzak", { sira: -20, derinlik: "smoothstep(0.62, 0.0, u.y) * 0.8",
        kaydir: "float du = smoothstep(0.47, 0.66, u.y) * smoothstep(0.30, 0.55, u.x) * smoothstep(0.88, 0.70, u.x); w += du * 0.020 * (vec2(fbm(vec2(u.x * 7.0, u.y * 6.0 - t * 0.16)), fbm(vec2(u.x * 7.0 + 9.0, u.y * 6.0 - t * 0.16))) - 0.47);",
        boya: `float s = ${SICAK}; r *= 1.0 + s * (0.55 * n(u * vec2(46.0, 40.0) + vec2(0.0, t * 0.7)) + 0.12 * sin(t * 2.1) - 0.10); r += vec3(0.30, 0.055, 0.008) * exp(-length((u - vec2(0.655, 0.52)) * vec2(1.78, 1.0)) * 6.5) * (0.75 + 0.25 * sin(t * 1.7) * n(vec2(t * 2.0, 1.0)));` }),
      orta: katman("ates-orta", { sira: -16, boya: `float s = ${SICAK}; r *= 1.0 + s * (0.9 * n(u * vec2(38.0, 30.0) + t * 0.5) - 0.15);` }),
      on: katman("ates-on", { sira: 20, on: true, keskin: false, boya: "r += vec3(0.030, 0.006, 0.001) * smoothstep(0.55, 0.0, u.y) * (0.6 + 0.4 * n(vec2(t * 3.0, 0.0)));" }) },
    elf: { uzak: katman("elf-uzak", { sira: -20, derinlik: "max(max(smoothstep(0.46, 0.05, u.x), smoothstep(0.56, 0.86, u.x)) * smoothstep(0.95, 0.60, u.y - abs(u.x - 0.5) * 0.5), smoothstep(0.42, 0.0, u.y) * 0.9)",
        kaydir: `float su = 0.0; for (int i = 0; i < 5; i++) { vec4 k = i == 0 ? vec4(0.094, 0.140, 0.37, 0.72) : i == 1 ? vec4(0.280, 0.322, 0.25, 0.555) : i == 2 ? vec4(0.868, 0.918, 0.36, 0.77) : i == 3 ? vec4(0.730, 0.815, -0.1, 0.21) : vec4(0.551, 0.572, 0.38, 0.545); su += smoothstep(k.x, k.x + 0.008, u.x) * smoothstep(k.y, k.y - 0.008, u.x) * smoothstep(k.z, k.z + 0.03, u.y) * smoothstep(k.w, k.w - 0.02, u.y); } w.y += su * 0.004 * (n(vec2(u.x * 160.0, u.y * 24.0 + t * 3.4)) - 0.5);`,
        boya: `float ak = su * smoothstep(0.24, 0.52, min(r.r, min(r.g, r.b))); r *= 1.0 + ak * 0.75 * (n(vec2(u.x * 300.0, u.y * 26.0 + t * 4.4)) + 0.5 * n(vec2(u.x * 620.0, u.y * 70.0 + t * 7.0)) - 0.75);
          vec2 k2 = (u - vec2(0.47, 0.24)) * vec2(4.2, 5.2); r = mix(r, vec3(0.74, 0.76, 0.74), 0.75 * exp(-dot(k2, k2)) * smoothstep(0.25, 0.75, fbm(u * vec2(7.0, 9.0) + vec2(t * 0.045, -t * 0.03))));
          r += vec3(1.0, 0.80, 0.48) * 0.22 * smoothstep(0.40, 0.80, fbm(vec2((u.x + u.y * 0.55) * 6.0 - t * 0.025, 1.5))) * smoothstep(0.10, 0.95, u.y) * smoothstep(1.0, 0.3, u.x);` }),
      orta: katman("elf-orta", { sira: -16, kaydir: "w.x += 0.0011 * sin(t * 1.1 + u.x * 40.0) * smoothstep(0.20, 0.60, u.y) * step(0.02, abs(u.x - 0.235) - 0.055);", boya: "r *= vec3(0.92, 0.90, 0.88);" }),
      on: katman("elf-on", { sira: 20, on: true, keskin: false, kaydir: "float yk = smoothstep(0.0, 0.38, min(u.x, 1.0 - u.x)); w += vec2(sin(t * 0.7 + u.y * 5.0) + 0.5 * sin(t * 1.9 + u.x * 22.0), 0.6 * sin(t * 0.9 + u.x * 9.0)) * 0.0065 * yk;", boya: "r *= 0.62;" }) },
    cuce: { uzak: katman("cuce-uzak", { sira: -20, derinlik: "clamp(length((u - vec2(0.5, 0.36)) * vec2(1.7, 1.25)), 0.0, 1.0)",
        boya: `float s = ${SICAK}; r *= 1.0 + s * (0.35 * sin(t * 6.3 + u.x * 40.0) * n(vec2(t * 4.0, u.x * 20.0)) + 0.35);
          vec2 b = u - vec2(0.555 - (1.0 - u.y) * 0.02, 0.0); r += vec3(0.42, 0.55, 0.70) * 0.42 * smoothstep(0.13, 0.0, abs(b.x)) * smoothstep(0.22, 0.95, u.y) * fbm(vec2(b.x * 26.0, u.y * 2.0 - t * 0.05)) ;` }),
      orta: katman("cuce-orta", { sira: -16, boya: `float s = ${SICAK}; r *= 1.0 + s * (0.30 * n(vec2(t * 5.0, floor(u.x * 3.0) * 7.0 + floor(u.y * 2.0))) - 0.02) + vurus * 0.10 * s; r += vec3(1.0, 0.75, 0.32) * 0.5 * smoothstep(0.05, 0.16, r.r - r.b) * smoothstep(0.86, 1.0, n(u * vec2(160.0, 90.0) + t * 0.6)) * step(abs(u.x - 0.5), 0.5);` }),
      on: katman("cuce-on", { sira: 20, on: true, keskin: false, boya: "r *= 0.85;" }) },
    insan: { uzak: katman("insan-uzak", { sira: -20, derinlik: "max(smoothstep(0.55, 0.0, u.y) * 0.8, smoothstep(0.62, 0.0, u.x) * smoothstep(0.95, 0.5, u.y) * 0.5)",
        kaydir: "float de = smoothstep(0.235, 0.18, u.y), gk = smoothstep(0.62, 0.80, u.x) * smoothstep(0.50, 0.70, u.y); w += de * vec2(0.0016 * sin(u.y * 330.0 + t * 1.6), 0.0012 * sin(u.x * 50.0 + u.y * 240.0 - t * 1.2)); w += gk * 0.010 * (vec2(fbm(u * 5.0 + vec2(t * 0.03, 0.0)), fbm(u * 5.0 + 4.0 + vec2(t * 0.03, 0.0))) - 0.47);",
        boya: "r += de * vec3(1.0, 0.80, 0.48) * smoothstep(0.66, 1.0, n(vec2(u.x * 260.0 + t * 0.35, u.y * 620.0 - t * 1.1))) * smoothstep(0.35, 0.8, n(u * vec2(9.0, 26.0) + t * 0.05)) * smoothstep(0.35, 0.95, u.x) * 0.55;" }),
      orta: katman("insan-orta", { sira: -16, kaydir: "float gm = smoothstep(0.695, 0.72, u.x) * smoothstep(0.045, 0.10, u.y), de = smoothstep(0.115, 0.075, u.y) * (1.0 - gm); w += gm * vec2(sin(t * 0.55 + floor(u.x * 1.13) * 2.0) * 0.010 * (u.y - 0.08), 0.0022 * sin(t * 0.8)); w += de * vec2(0.0014 * sin(u.y * 420.0 + t * 1.9), 0.0010 * sin(u.x * 70.0 + u.y * 300.0 - t * 1.4));",
        boya: "vec2 k = (u - vec2(0.1262, 0.432)) * vec2(1.78, 1.0); r += vec3(1.0, 0.42, 0.10) * exp(-length(k) * 70.0) * (0.7 + 0.5 * n(vec2(t * 7.0, 3.0))); r *= vec3(0.74, 0.64, 0.52);" }),
      on: katman("insan-on", { sira: 20, on: true, keskin: false, kaydir: "float ku = smoothstep(0.655, 0.70, u.x) * smoothstep(0.90, 0.84, u.x) * smoothstep(0.76, 0.80, u.y) * (1.0 - u.y) * 5.0; w += ku * vec2(0.012 * sin(t * 1.3 + u.y * 16.0), 0.014 * sin(t * 1.7 + u.x * 26.0));", boya: "r *= 0.72;" }) } };
  // gerçek alev fotoğrafı: üç kopya sırayla yükselip söner, araya gürültüyle bükülür
  const alev = (sira, on) => { const m = katman("ates-alev", { sira, on, ekle: true, keskin: false }), q = m.material; q.fragmentShader = `varying vec2 v; uniform sampler2D doku; uniform float o, oran, t; uniform vec3 yer; ${GURULTU} ${TERS}
      void main() { vec2 p = vec2(v.x * oran, v.y), u = vec2((p.x - yer.x) / (yer.z * 1.77778), (p.y - yer.y) / yer.z) + 0.5; vec3 r = vec3(0.0); if (u.y > 1.0 || u.y < 0.0) discard;
        vec2 b = vec2(fbm(vec2(u.x * 7.0, u.y * 4.0 - t * 1.25)), fbm(vec2(u.x * 7.0 + 20.0, u.y * 4.0 - t * 1.5))) - 0.47;
        for (int i = 0; i < 3; i++) { float z = t * 0.62 + float(i) / 3.0, f = fract(z), k = floor(z), g = 0.5 - 0.5 * cos(f * 6.28318); vec2 w = u + b * vec2(0.075, 0.13) * smoothstep(0.0, 0.35, u.y); if (mod(k + float(i), 2.0) > 0.5) w.x = 1.0 - w.x;
          w.x += (h(vec2(k, float(i))) - 0.5) * 0.12; w.y = w.y * (1.12 - f * 0.22) + 0.15 - f * 0.17; r += texture2D(doku, clamp(w, vec2(-1.0, 0.012), vec2(2.0, 0.99))).rgb * g; }
        gl_FragColor = vec4(tersAces(clamp(r * 0.80, 0.0, 0.97)) * o, 1.0); }`; return m; };
  K.ates.alevArka = alev(-14, false); K.ates.alevOn = alev(18, true);

  // katmanların arasında süzülen sis
  const sis = (sira, on) => tamEkran(new THREE.ShaderMaterial({ transparent: on, blending: THREE.CustomBlending, depthTest: false, depthWrite: false, uniforms: { t: { value: 0 }, oran: { value: 1 }, o: { value: 0 }, renk: { value: new THREE.Color() }, yer: { value: new THREE.Vector2() }, orta: { value: -0.2 } }, vertexShader: TAM,
    fragmentShader: `varying vec2 v; uniform float t, oran, o, orta; uniform vec3 renk; uniform vec2 yer; ${GURULTU} void main() { vec2 p = vec2(v.x * oran, v.y) - yer; float f = fbm(vec2(p.x * 1.5 + t * 0.03, p.y * 3.4) + fbm(p * 1.8 - t * 0.025) * 0.9); gl_FragColor = vec4(renk, o * smoothstep(0.30, 0.78, f) * smoothstep(0.30, 0.0, abs(p.y - orta))); }` }), sira);
  const sisler = [sis(-18, false), sis(12, true)];
  // sahneler arası perde: duman, sis, ışık
  const perde = tamEkran(new THREE.ShaderMaterial({ blending: THREE.CustomBlending, depthTest: false, depthWrite: false, uniforms: { t: { value: 0 }, oran: { value: 1 }, o: { value: 0 }, renk: { value: new THREE.Color() } }, vertexShader: TAM,
    fragmentShader: `varying vec2 v; uniform float t, oran, o; uniform vec3 renk; ${GURULTU} void main() { vec2 p = vec2(v.x * oran, v.y); float f = fbm(p * 2.2 + vec2(t * 0.12, -t * 0.05) + fbm(p * 1.6 - t * 0.06) * 1.6); gl_FragColor = vec4(renk * (0.42 + 1.0 * f) * (1.0 + 0.35 * smoothstep(0.9, 0.0, length(p - vec2(0.35, 0.2)))), clamp(o * 2.1 - 1.05 + f * 1.05 * step(0.001, o), 0.0, 1.0) * smoothstep(0.0, 0.12, o)); }` }), -10);
  sahne.add(...Object.values(K).flatMap((s) => Object.values(s)), ...sisler, perde);
  return { K, sisler, perde };
}
