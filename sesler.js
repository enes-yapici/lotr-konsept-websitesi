// Bölüm sesleri: hepsi tarayıcıda üretilir, ses dosyası yoktur.
// Kullanım: const s = sesKur(); s.duzey({ ates, ocak, sehir }); s.cekic(guc); s.tas();
export function sesKur() {
  const c = new AudioContext(), R = Math.random, ana = c.createGain(), sikis = c.createDynamicsCompressor();
  ana.gain.value = 0; ana.gain.setTargetAtTime(0.9, c.currentTime, 0.4); ana.connect(sikis).connect(c.destination);
  const gurultu = (sn, kahve) => { const b = c.createBuffer(1, sn * c.sampleRate, c.sampleRate), d = b.getChannelData(0); let o = 0;
    for (let i = 0; i < d.length; i++) { const w = R() * 2 - 1; if (kahve) { o = (o + 0.02 * w) / 1.02; d[i] = o * 3.5; } else d[i] = w; } return b; };
  const BEYAZ = gurultu(3), KAHVE = gurultu(6, true);
  const yanki = (sn, us) => { const b = c.createBuffer(2, sn * c.sampleRate, c.sampleRate); for (let k = 0; k < 2; k++) { const d = b.getChannelData(k); for (let i = 0; i < d.length; i++) d[i] = (R() * 2 - 1) * (1 - i / d.length) ** us; } const n = c.createConvolver(); n.buffer = b; return n; };
  const kanal = (sn, us, islak) => { const g = c.createGain(), y = yanki(sn, us), w = c.createGain(); g.gain.value = 0; w.gain.value = islak; g.connect(ana); g.connect(y).connect(w).connect(ana); return g; };
  const ates = kanal(1.2, 3, 0.12), ocak = kanal(3.4, 2.4, 0.55), orman = kanal(3.0, 2.2, 0.45), sehir = kanal(1.8, 2.6, 0.35);
  const suz = (tur, f, q = 1) => { const n = c.createBiquadFilter(); n.type = tur; n.frequency.value = f; n.Q.value = q; return n; };
  const dongu = (buf, hiz, zincir, hacim, hedef) => { const s = c.createBufferSource(); s.buffer = buf; s.loop = true; s.playbackRate.value = hiz; const g = c.createGain(); g.gain.value = hacim; let n = s; for (const z of zincir) n = n.connect(z); n.connect(g).connect(hedef); s.start(0, R() * 2); return g; };
  const patla = (hedef, f, q, sure, hacim, tur = "bandpass", t = c.currentTime) => { const s = c.createBufferSource(), g = c.createGain(), p = c.createStereoPanner(); s.buffer = BEYAZ; p.pan.value = R() * 1.4 - 0.7;
    g.gain.setValueAtTime(hacim, t); g.gain.exponentialRampToValueAtTime(0.0001, t + sure); s.connect(suz(tur, f, q)).connect(g).connect(p).connect(hedef); s.start(t, R() * 2); s.stop(t + sure + 0.02); };
  const tin = (hedef, oranlar, f, sure, hacim, pan = 0) => { const t = c.currentTime, p = c.createStereoPanner(); p.pan.value = pan; p.connect(hedef);
    oranlar.forEach((o, i) => { const s = c.createOscillator(), g = c.createGain(); s.frequency.value = f * o; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(hacim / (1 + i * 0.7), t + 0.002); g.gain.exponentialRampToValueAtTime(0.0001, t + sure / (1 + i * 0.55)); s.connect(g).connect(p); s.start(t); s.stop(t + sure + 0.05); }); };

  // alev: derin uğultu + hışırtı
  const ugultu = dongu(KAHVE, 0.8, [suz("lowpass", 320)], 1.5, ates), hisirti = dongu(BEYAZ, 0.6, [suz("bandpass", 900, 0.5)], 0.07, ates);
  // ocak: mağara uğultusu
  dongu(KAHVE, 0.35, [suz("lowpass", 160)], 0.9, ocak);
  dongu(BEYAZ, 0.45, [suz("lowpass", 700), suz("highpass", 180)], 0.05, ocak);                         // şelale
  // liman: dalga + uzak uğultu + konuşma mırıltısı (testere dalgası → ünlü benzeri süzgeçler)
  const dalga = dongu(BEYAZ, 0.5, [suz("lowpass", 900), suz("highpass", 120)], 0.05, sehir);
  dongu(KAHVE, 1.1, [suz("bandpass", 420, 0.6)], 0.5, sehir);
  const sesler = Array.from({ length: 9 }, (_, i) => { const o = c.createOscillator(), g = c.createGain(), p = c.createStereoPanner(), a = suz("bandpass", 550, 5), b = suz("bandpass", 1300, 7); o.type = "sawtooth"; o.frequency.value = 95 + i * 19; g.gain.value = 0; p.pan.value = i / 4 - 1;
    o.connect(a).connect(g); o.connect(b).connect(g); g.connect(p).connect(sehir); o.start(); return { o, g, a, b, f: 95 + i * 19, sonra: 0 }; });

  // vadi: şelale + kuş + arp
  dongu(BEYAZ, 0.55, [suz("lowpass", 1500), suz("highpass", 140)], 0.085, orman); dongu(KAHVE, 0.9, [suz("lowpass", 420)], 0.35, orman);
  const kus = () => { const t = c.currentTime, p = c.createStereoPanner(), f = 2600 + R() * 1700, n = 2 + R() * 5 | 0; p.pan.value = R() * 1.8 - 0.9; p.connect(orman); for (let i = 0; i < n; i++) { const a = t + i * (0.10 + R() * 0.07), o = c.createOscillator(), g = c.createGain(); o.frequency.setValueAtTime(f * (0.9 + R() * 0.3), a); o.frequency.exponentialRampToValueAtTime(f * (0.8 + R() * 0.6), a + 0.08); g.gain.setValueAtTime(0.0001, a); g.gain.linearRampToValueAtTime(0.035 + R() * 0.03, a + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, a + 0.09); o.connect(g).connect(p); o.start(a); o.stop(a + 0.1); } };
  const DIZI = [293.7, 349.2, 392, 440, 523.3, 587.3, 698.5, 784], arp = (f, t, h) => [1, 2, 3.01].forEach((k, i) => { const o = c.createOscillator(), g = c.createGain(); o.type = i ? "sine" : "triangle"; o.frequency.value = f * k; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(h / (1 + i * 2.2), t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + 2.4 / (1 + i)); o.connect(g).connect(orman); o.start(t); o.stop(t + 2.5); });

  const d = { orman: 0, ates: 0, ocak: 0, sehir: 0 }; let can = 0, nal = 0, marti = 0, kusS = 0, arpS = 0, arpI = 3;
  const saat = setInterval(() => {
    if (c.state !== "running") return; const t = c.currentTime;
    if (d.ates > 0.02) { ugultu.gain.setTargetAtTime(1.1 + R() * 0.9, t, 0.25); hisirti.gain.setTargetAtTime(0.04 + R() * 0.07, t, 0.15);
      for (let i = R() * 3 | 0; i > 0; i--) patla(ates, 900 + R() * 4200, 2 + R() * 5, 0.008 + R() * 0.04, 0.15 + R() * R() * 1.1, "bandpass", t + R() * 0.12); }
    if (d.orman > 0.02) {
      if (t > kusS) { kus(); kusS = t + 0.8 + R() * 3.2; }
      if (t > arpS) { const n = 3 + R() * 4 | 0; for (let i = 0; i < n; i++) { arpI = Math.max(0, Math.min(7, arpI + (R() * 5 | 0) - 2)); arp(DIZI[arpI], t + i * 0.34, 0.075); } arpS = t + n * 0.34 + 1.4 + R() * 2.2; }
    }
    if (d.sehir > 0.02) {
      for (const s of sesler) if (t > s.sonra) { const u = 0.09 + R() * 0.16, sus = R() < 0.16; s.g.gain.setTargetAtTime(sus ? 0 : 0.10 + R() * 0.12, t, 0.03); s.g.gain.setTargetAtTime(0.012, t + u * 0.7, 0.04);
        s.o.frequency.setTargetAtTime(s.f * (0.88 + R() * 0.3), t, 0.05); s.a.frequency.setTargetAtTime(320 + R() * 480, t, 0.04); s.b.frequency.setTargetAtTime(900 + R() * 1100, t, 0.04); s.sonra = t + (sus ? 0.4 + R() * 1.4 : u); }
      dalga.gain.setTargetAtTime(0.045 + 0.055 * (0.5 + 0.5 * Math.sin(t * 0.75)) ** 2, t, 0.3);
      if (t > marti) { if (marti) { const p = c.createStereoPanner(), z = suz("bandpass", 2300, 2.2); p.pan.value = R() * 1.6 - 0.8; z.connect(p).connect(sehir); for (let i = 0, k = 2 + R() * 4 | 0; i < k; i++) { const a = t + i * (0.24 + R() * 0.05), o = c.createOscillator(), g = c.createGain(); o.type = "sawtooth"; o.frequency.setValueAtTime(980 + R() * 160, a); o.frequency.linearRampToValueAtTime(1750 + R() * 250, a + 0.07); o.frequency.exponentialRampToValueAtTime(820, a + 0.24); g.gain.setValueAtTime(0.0001, a); g.gain.linearRampToValueAtTime(0.16, a + 0.05); g.gain.exponentialRampToValueAtTime(0.0001, a + 0.25); o.connect(g).connect(z); o.start(a); o.stop(a + 0.27); } } marti = t + 2.5 + R() * 5; }
      if (t > can) { if (can) tin(sehir, [0.5, 1, 1.19, 1.5, 2, 2.74], 294, 5, 0.16, -0.4); can = t + 7 + R() * 5; }
      if (t > nal) { if (nal) for (let i = 0; i < 6; i++) patla(sehir, 700 + (i % 2) * 260, 5, 0.05, 0.75, "bandpass", t + i * 0.19 + (i % 2) * 0.05); nal = t + 4 + R() * 6; }
    }
  }, 120);
  return {
    c,
    duzey(y) { Object.assign(d, y); for (const [g, v] of [[ates, y.ates * 0.8], [orman, y.orman * 0.9], [ocak, y.ocak * 0.9], [sehir, y.sehir * 0.85]]) g.gain.setTargetAtTime(v, c.currentTime, 0.12); },
    cekic(guc = 1) { if (d.ocak < 0.02) return; const f = 820 + R() * 90, p = R() * 1.2 - 0.6; tin(ocak, [1, 1.51, 2.76, 4.07, 5.4, 8.9], f, 1.1, 0.24 * guc, p); patla(ocak, 3200, 0.8, 0.03, 0.8 * guc); },
    kazma(pan, guc) { if (d.ocak < 0.02) return; const t = c.currentTime, f = 1500 + R() * 900; tin(ocak, [1, 1.47, 2.31, 3.9], f, 0.16 + R() * 0.12, 0.10 * guc, pan); patla(ocak, 1900 + R() * 900, 1.2, 0.035, 0.55 * guc); patla(ocak, 420, 1.4, 0.09, 0.7 * guc, "lowpass"); if (R() < 0.45) patla(ocak, 900 + R() * 900, 3, 0.06, 0.16, "bandpass", t + 0.12 + R() * 0.2); },
    parla() { const t = c.currentTime; for (const [f, h] of [[41, 0.55], [55, 0.40], [82.5, 0.22], [110.6, 0.12]]) { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = f; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(h, t + 0.35); g.gain.exponentialRampToValueAtTime(0.0001, t + 5); o.connect(g).connect(ates); o.start(t); o.stop(t + 5.1); } patla(ates, 500, 0.6, 1.6, 1.3, "lowpass"); },      // sonda yazıtın alev alışı
    tas() { if (d.ocak < 0.02) return; const t = c.currentTime; patla(ocak, 260, 1.2, 0.22, 2.2, "lowpass"); for (let i = 0; i < 5; i++) patla(ocak, 500 + R() * 1200, 3, 0.05, 0.35 * R(), "bandpass", t + 0.08 + R() * 0.5); },
    sessiz(e) { ana.gain.setTargetAtTime(e ? 0 : 0.9, c.currentTime, 0.15); }, kapat() { clearInterval(saat); c.close(); }
  };
}
