# The Lord of the Rings: konsept site

Kaydırdıkça ilerleyen 3D bir hikâye: Tek Yüzük başlıktaki O'nun yerine gelir, ardından elf, cüce ve insan yüzükleri kendi dünyalarının önünde belirir. Claude Code ve Blender ile öğrenme amacıyla yapılıyor. **Durum: taslak.**

## Çalıştırma

ES modülleri dosyadan açılamadığı için yerel sunucu gerekir:

    python3 -m http.server 8765 --bind 127.0.0.1

- `http://127.0.0.1:8765/taslak.html`: güncel taslak
- `http://127.0.0.1:8765/`: yirmi yüzüğün deneme vitrini
- `http://127.0.0.1:8765/taslak_1.html`: ilk (vazgeçilen) düzen

Three.js ve yazı tipleri internetten yüklenir.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `taslak.html` | Sayfa; akış ve süreler içindeki `Z` çizelgesinde |
| `sesler.js` | Bölüm sesleri (tarayıcıda üretilir) |
| `yuzukler.js` | Yüzük metinleri ve taş gölgelendiricisi |
| `*.glb` / `*.blend` | Yüzük modelleri ve kaynakları |
| `build_*.py` | Yüzükleri kuran Blender betikleri |
| `arkaplan/` | Elf vadisi, mağara, Númenor ve kazan cüce betikleri ile çıktıları |

Yeniden üretmek için: `Blender -b --factory-startup -P build_dwarf.py -- 3` ya da `-P arkaplan/elf.py -- gen=2560 ornek=64`.
`build_kor_halka.py`, depoda olmayan `fonts/tengwar-annatar-glaemunicode-italic.ttf` dosyasını ister ([Glaemscribe](https://github.com/BenTalagan/glaemscribe) deposunda, `fonts/build/ttfs`).

## Notlar

Resmî olmayan, ticari amacı bulunmayan bir hayran projesidir. Tolkien Estate, Middle-earth Enterprises ve Amazon ile bağlantısı yoktur. Yazıt: Tengwar Annatar (Johan Winge), çeviri Glaemscribe (Benjamin Babut). Yazı tipleri: IM Fell Double Pica SC, Alegreya Sans, Dancing Script (SIL OFL).
