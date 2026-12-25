// Gemini görsellerini saydam parallax katmanlarına çevirir (macenta / beyaz zemini siler, webp yazar).
// Kullanım: node arkaplan/kes.js            Kaynak: arkaplan/gemini/  Çıktı: arkaplan/katman/
// Daha büyük görseller aynı adla konursa ayrıca bir ayar gerekmez.
const { spawn } = require("child_process"), fs = require("fs"), os = require("os"), path = require("path");
const KAYNAK = path.join(__dirname, "gemini"), CIKTI = path.join(__dirname, "katman"), PORT = 9422, bekle = (ms) => new Promise((r) => setTimeout(r, ms));
const IS = [["ates-uzak"], ["elf-uzak"], ["cuce-uzak"], ["insan-uzak"], ["ates-alev"], ["ates-orta", "macenta"], ["elf-orta", "macenta", 0, "yaprak"], ["cuce-orta", "macenta"], ["insan-orta", "macenta", 0, "duman"],
  ["ates-on", "beyaz", 2.2], ["elf-on", "beyaz", 1.1], ["cuce-on", "beyaz", 1.4], ["insan-on", "beyaz", 1.2], ["cuce-kazici", "kazici"]];

// --- tarayıcıda çalışır ---
async function islem(veri, tip, bulanik, renk) {
  const g = new Image(); g.src = veri; await g.decode(); let W = g.width, H = g.height; const K = W / 1344;
  const tuval = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; }, c = tuval(W, H), x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(g, 0, 0);
  const yaz = (c, q = 0.86) => c.toDataURL("image/webp", q); if (!tip) return yaz(c, 0.84);
  const d = x.getImageData(0, 0, W, H), p = d.data, N = W * H, A = new Float32Array(N), F = new Float32Array(N * 3), k1 = (v) => Math.min(1, Math.max(0, v));
  if (tip === "macenta") for (let i = 0; i < N; i++) { const r = p[i * 4] / 255, y = p[i * 4 + 1] / 255, b = p[i * 4 + 2] / 255, m = Math.min(r, b) - y; let a = k1((1 - m - 0.10) / 0.72); if (a < 0.03) a = 0;
    let f = a > 0 ? [k1((r - (1 - a)) / a), k1(y / a), k1((b - (1 - a)) / a)] : [0, 0, 0]; const tas = Math.max(0, Math.min(f[0], f[2]) - f[1]); f[0] -= tas; f[2] -= tas;
    const X = (i % W) / K, Y = Math.floor(i / W) / K; if (a < 0.95 && renk !== "yaprak") f[1] = Math.min(f[1], Math.max(f[0], f[2]));        // ince halatlarda yeşile kaçmasın
    if (renk === "yaprak") { const tasMi = (X > 243 && X < 392 && Y > 380 && Y < 622) || (X > 170 && X < 242 && Y > 466 && Y < 572), k = k1((f[0] - f[1] - (tasMi ? 0.15 : 0.05)) / 0.12), s = Math.max(0, f[2] - f[1] * 0.38) * k; f[2] -= s; f[1] = Math.max(f[1], Math.min(f[0] * 0.80, f[1] + s * 0.75)); }        // yapraklara sızan pembeyi altına çevir
    if (renk === "yaprak" && X > 170 && X < 392 && Y > 380 && Y < 622 && f[2] > f[0] * 0.5) { f[0] = Math.min(f[0], f[1] * 1.16); f[2] = Math.min(f[2], f[1] * 0.92); }        // taş kemer
    if (renk === "duman" && Y < 664 && !(X > 150 && X < 195 && Y < 455) && f[2] > f[0] * 0.55) { f[0] = Math.min(f[0], f[1] * 1.16); f[2] = Math.min(f[2], f[1] * 0.96); }
    if (renk === "duman" && a < 0.97 && i < N * 0.56) { const o = f[1] * 0.6 + f[0] * 0.25 + 0.10; f = [o * 1.05, o, o * 0.94]; } A[i] = a; F.set(f, i * 3); }
  else { const arka = new Uint8Array(N), par = (i) => (p[i * 4] * 0.3 + p[i * 4 + 1] * 0.59 + p[i * 4 + 2] * 0.11) / 255; for (let i = 0; i < N; i++) arka[i] = par(i) > 0.90 ? 1 : 0;
    const R = Math.round(2 * K); for (let y = 0; y < H; y++) for (let q = 0; q < W; q++) { const i = y * W + q; let yakin = 0; for (let dy = -R; dy <= R && !yakin; dy++) for (let dx = -R; dx <= R; dx++) { const yy = y + dy, xx = q + dx; if (yy >= 0 && yy < H && xx >= 0 && xx < W && arka[yy * W + xx]) { yakin = 1; break; } }
      let a = yakin ? k1((1 - par(i)) / 0.80 * 1.05 - 0.03) : 1; if (a < 0.10) a = 0; A[i] = a; for (let j = 0; j < 3; j++) F[i * 3 + j] = a > 0 ? k1((p[i * 4 + j] / 255 - (1 - a)) / a) : 0; } }
  // saydam yerlere komşu rengi taşı (kenarda hale kalmasın)
  let dolu = A.map((a) => (a > 0.6 ? 1 : 0)); for (let t = 0; t < 6; t++) { const y2 = dolu.slice(); for (let i = W + 1; i < N - W - 1; i++) if (!dolu[i]) { let n = 0, s = [0, 0, 0]; for (const o of [-1, 1, -W, W, -W - 1, -W + 1, W - 1, W + 1]) if (dolu[i + o]) { n++; for (let j = 0; j < 3; j++) s[j] += F[(i + o) * 3 + j]; } if (n) { for (let j = 0; j < 3; j++) F[i * 3 + j] = s[j] / n; y2[i] = 1; } } dolu = y2; }
  for (let i = 0; i < N; i++) { for (let j = 0; j < 3; j++) p[i * 4 + j] = Math.round(F[i * 3 + j] * 255); p[i * 4 + 3] = Math.round(A[i] * 255); } x.putImageData(d, 0, 0);
  if (tip === "kazici") {         // dört pozu ayak ortasına göre eşit karelere diz
    const P = [[56, 316, 192], [325, 608, 490], [655, 942, 788], [950, 1308, 1075]], o = 0.62, kw = 400, kh = 570, s = tuval(kw * 4 * o * K, kh * o * K), y = s.getContext("2d"); y.imageSmoothingQuality = "high";
    P.forEach(([a, b, ayak], i) => y.drawImage(c, a * K, 78 * K, (b - a) * K, kh * K, (i * kw + 165 + a - ayak) * o * K, 0, (b - a) * o * K, kh * o * K)); return yaz(s, 0.9); }
  if (bulanik) { const s = tuval(W, H), y = s.getContext("2d"), pay = 12 * K; y.filter = `blur(${bulanik * K}px)`; y.drawImage(c, -pay, -pay, W + pay * 2, H + pay * 2); return yaz(s, 0.82); }   // öndekiler odak dışı
  return yaz(c);
}

(async () => {
  const profil = fs.mkdtempSync(path.join(os.tmpdir(), "kes-")), ch = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + profil, "about:blank"], { stdio: "ignore" });
  try { let t; for (let i = 0; i < 40 && !t; i++) { try { t = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); } catch { await bekle(250); } }
    const ws = new WebSocket(t.find((t) => t.type === "page").webSocketDebuggerUrl), soz = {}; let id = 0; ws.onmessage = (e) => { const m = JSON.parse(e.data); soz[m.id]?.(m.result); };
    const gonder = (method, params = {}) => new Promise((r) => { const i = ++id; soz[i] = r; ws.send(JSON.stringify({ id: i, method, params })); }); await new Promise((r) => (ws.onopen = r));
    await Promise.all(IS.map(async ([ad, tip, bul, renk]) => { const dosya = fs.readdirSync(KAYNAK).find((f) => /\.(png|jpe?g|webp)$/i.test(f) && path.parse(f).name === ad); if (!dosya) return console.log("YOK", ad);
      const mime = /png$/i.test(dosya) ? "png" : /webp$/i.test(dosya) ? "webp" : "jpeg", v = `data:image/${mime};base64,` + fs.readFileSync(path.join(KAYNAK, dosya)).toString("base64");
      const r = await gonder("Runtime.evaluate", { expression: `(${islem})(${JSON.stringify(v)}, ${JSON.stringify(tip ?? "")}, ${bul ?? 0}, ${JSON.stringify(renk ?? "")})`, awaitPromise: true, returnByValue: true }); if (!r?.result?.value) return console.log("HATA", ad, JSON.stringify(r).slice(0, 300));
      const b = Buffer.from(r.result.value.split(",")[1], "base64"); fs.writeFileSync(path.join(CIKTI, ad + ".webp"), b); console.log(ad, Math.round(b.length / 1024) + " KB"); })); ws.close();
  } finally { ch.kill(); await bekle(300); fs.rmSync(profil, { recursive: true, force: true }); }
})();
