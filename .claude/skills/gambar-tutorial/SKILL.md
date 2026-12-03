---
name: gambar-tutorial
description: Buat gambar tutorial carousel potret (cover, langkah bernombor dengan screenshot app, slaid penutup) dalam gaya house @tutorich — latar blur, font Luckiest Guy, tajuk putih + kata kunci dalam warna app, caption bernombor, ikon klik. Guna skill ini setiap kali pengguna minta "edit gambar seperti rujukan", "buat gambar cara semak/daftar/mohon ...", carousel langkah demi langkah, infografik tutorial app atau portal, atau beri folder 'rujukan' dan 'bahan' (Google Drive atau lokal) untuk dijadikan slaid Instagram/Facebook/TikTok — walaupun mereka tak sebut "carousel" atau "skill".
---

# Gambar tutorial (carousel potret)

Skill ini menghasilkan set slaid PNG 1080×1350 yang menerangkan cara guna sesuatu app atau portal, langkah demi langkah. Gaya dan nilai lalai di bawah datang daripada semakan pengguna pada projek "Cara Semak SARA". Jadi ikut nilai ini melainkan pengguna minta lain.

## Aliran kerja

1. **Dapatkan fail.** Kalau pengguna beri pautan folder Google Drive awam, muat turun ke folder baru dalam scratchpad:
   `pip install -q gdown && gdown --folder <url>`
   Biasanya ada dua subfolder: `rujukan` (contoh gaya yang diingini) dan `bahan` (gambar latar + screenshot + ikon).
2. **Lihat SEMUA gambar** dengan alat Read sebelum mula. Rujukan menentukan susun atur; bahan menentukan isi. Catat saiz setiap gambar, kerana koordinat dalam spec adalah dalam piksel asal.
3. **Tentukan warna app** (lihat bahagian "Warna ikut app" di bawah) dan masukkan ke `style.accent`.
4. **Tulis spec JSON** (format di bawah) dalam folder yang sama dengan bahan. Satu langkah = satu screenshot.
5. **Render:** `python3 -I <skill>/scripts/render.py spec.json`. Ia juga hasilkan `_semua.png` (contact sheet) untuk semakan pantas.
6. **Semak sendiri sebelum hantar.** Baca `_semua.png`, kemudian crop dekat pada butang yang ada ikon klik. Ikon (termasuk garis "klik") tidak boleh menutup perkataan pada butang. Kalau tertutup, anjak `click` ke kanan atau ke bawah.
7. **Hantar sebagai mockup dulu.** Guna SendUserFile (display: render), terangkan ringkas apa yang dibuat, dan tanya keputusan yang memang milik pengguna (contoh: warna). Pengguna lazimnya mahu "mockup dulu" dan beberapa pusingan pembetulan sebelum "render".
8. **Selepas setiap pusingan,** tawarkan senarai cadangan bernombor yang pendek, supaya pengguna boleh balas "buat 2, 4".
9. **Render akhir:** zip semua slaid, kemudian hantar PNG + zip. Kalau ada repo, commit ke branch kerja.

## Gaya house (nilai lalai)

| Elemen | Nilai |
|---|---|
| Saiz | Potret 1080×1350 |
| Latar | Gambar ilustrasi dari bahan, diisi penuh, Gaussian blur 13 ("softenblur 13/100") |
| Font | Luckiest Guy (`assets/LuckiestGuy.ttf`), semua huruf besar |
| Tajuk | Putih dengan stroke hitam tebal (~10% saiz font); hanya kata kunci (cth. nama app) dalam **warna app**. Saiz 92 px |
| Subtajuk cover | Cth. "3 LANGKAH MUDAH", putih + stroke hitam, ~40 px |
| Logo | Logo app dipotong dari screenshot, latar halaman dijadikan putih, dalam kotak putih bucu bulat di atas tajuk |
| Kad screenshot | Tinggi 680 px, atas pada y=285, bucu bulat + bayang lembut |
| Caption | **Warna app** + stroke putih tebal, 41 px, diletakkan di bawah kad, didahului bulatan nombor dalam warna app (1, 2, 3) |
| Highlight | Kotak bucu bulat warna app di sekeliling medan input / baris jawapan yang penting |
| Ikon klik | `assets/click_icon.png`, 58 px, senget 18°, hujung jari di tepi label butang — jangan tutup teks |
| Data peribadi | Jangan tunjuk data sebenar; isi medan dengan contoh bertopeng (cth. `9001XXXXXXXX`) |
| SWIPE → | Di bucu kanan bawah setiap slaid kecuali yang terakhir |
| Penutup | "SIMPAN &" putih / "KONGSI!" warna app + "UNTUK RUJUKAN NANTI" |
| Watermark | Tiada (pengguna buang @tutorich). Hanya tambah kalau diminta, guna `"watermark": "@handle"`, dalam font sans tebal kerana Luckiest Guy tiada huruf kecil |

## Warna ikut app

Semua elemen berwarna — kata kunci tajuk, caption, bulatan nombor, kotak highlight dan "KONGSI!" — menggunakan satu warna aksen: **warna jenama app atau portal dalam screenshot**. SARA dahulu berwarna merah hanya kerana app SARA merah. App lain mesti guna warnanya sendiri, contohnya biru untuk app biru dan hijau untuk app hijau. `render.py` sengaja tiada warna lalai, dan akan berhenti kalau `style.accent` tidak diisi.

Cara memilih:
1. Jalankan `python3 -I <skill>/scripts/app_colors.py bahan/ss*.jpg` untuk senarai warna tepu yang paling banyak.
2. Pilih warna **logo atau butang utama app**, bukan warna yang muncul secara kebetulan. Contohnya, dalam screenshot SARA warna paling banyak ialah kuning, tetapi kuning datang dari banner MyKasih dan butang chatbot. Navy pula terlalu gelap untuk teks di atas stroke hitam. Jadi pilihannya merah logo `[216, 29, 46]`. Sahkan dengan sampel piksel terus pada logo atau butang.
3. Kalau jenama ada dua warna, pilih yang paling terang dan jelas di atas latar blur. Teks berwarna gelap di atas stroke hitam sukar dibaca.
4. Kalau warna app terlalu cerah (contohnya kuning muda), stroke putih pada caption akan hilang. Beritahu pengguna dan cadangkan stroke hitam untuk caption.
5. Nyatakan warna yang dipilih, dan sebabnya, semasa menghantar mockup supaya pengguna boleh betulkan.

## Format spec

```json
{
  "out": "output",
  "background": {"image": "bahan/latar.png", "focus_x": 0.57},
  "style": {"blur": 13, "accent": [216, 29, 46], "title_size": 92, "caption_size": 41},
  "numbered": true,
  "swipe": true,
  "watermark": null,
  "cover": {
    "y": 600,
    "lines": [[["CARA SEMAK", "white"]], [["SARA", "accent"]]],
    "subtitle": "3 LANGKAH MUDAH",
    "logo": {"image": "bahan/ss1.jpg", "crop": [280, 248, 790, 385], "bg": [238, 233, 214]}
  },
  "steps": [
    {"name": "isi_mykad", "image": "bahan/ss2.jpg", "crop": [0, 225, 1080, 1595],
     "caption": "ISI NO MYKAD",
     "highlight": [[34, 992, 1045, 1091]],
     "click": [760, 1500],
     "type_text": [{"xy": [62, 1041], "text": "9001XXXXXXXX", "size": 44}]}
  ],
  "closing": {"lines": [[["SIMPAN &", "white"]], [["KONGSI!", "accent"]]], "subtitle": "UNTUK RUJUKAN NANTI"}
}
```

- Setiap baris tajuk ialah senarai `[teks, warna]`, jadi satu baris boleh ada beberapa warna. Warna boleh jadi `"white"`, `"accent"` atau `[r,g,b]`.
- `focus_x` / `focus_y` (0–1) memilih bahagian gambar latar landskap yang dikekalkan. Pilih nilai yang mengekalkan subjek utama dalam bingkai, seperti dalam rujukan.
- `crop`, `highlight`, `click` dan `type_text.xy` semuanya dalam **piksel asal screenshot**. Bila gambar dipaparkan dalam saiz kecil, darabkan koordinat paparan dengan faktor skala yang dinyatakan oleh alat Read.
- Pilih `crop` daripada logo/kepala halaman hingga sedikit di bawah elemen penting (butang/jadual). Buang bar bahasa, bar status dan footer supaya kad tidak terlalu panjang.
- `y` pada cover/closing adalah pilihan. Tanpanya, blok teks diletakkan di tengah.

Contoh lengkap yang sudah diluluskan pengguna ada di `examples/sara.json`.

## Kenapa nilai ini

- Saiz tajuk dan caption telah dilaras pengguna (tajuk 128 → 77 → 92, caption 58 → 41). Teks yang terlalu besar menenggelamkan screenshot, yang sebenarnya isi utama.
- Ikon klik yang menutup label butang membuatkan arahan tidak jelas. Sebab itu jari diletak di tepi, dan ikon disengetkan supaya nampak semula jadi.
- Nombor langkah, highlight dan SWIPE membantu penonton carousel mengikut langkah tanpa membaca keterangan.
