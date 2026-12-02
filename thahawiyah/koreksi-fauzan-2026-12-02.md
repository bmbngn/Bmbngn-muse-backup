# Log Koreksi Fauzan–Albani — Buku 2 (murjiah-khawarij-iman)

**Tanggal:** 2 Desember 2026.
**Pemicu:** Laporan verifikasi `verifikasi-video-fauzan-albani.md` (2 Des 2026) — klaim mutlak Bab 6 ("Fauzan TIDAK pernah menyebut Albani pribadi sebagai Murji'") GUGUR; yang benar adalah dua fase: Fauzan menolak label personal pada April 2007, tetapi menegaskan penisbatan irja' pada ~2022.
**Rumusan yang berlaku sesudah koreksi:** "Fauzan menolak label itu pada 2007, dan menegaskannya pada ~2022."
**Hasil akhir:** PDF baru 190 hlm A4 (sebelumnya 184), 3.620.734 byte, `wc -w` 91.638 kata (sebelumnya 87.908; +3.730 kata). Naskah gabungan 2.495 baris (sebelumnya 2.411). Catatan kaki 304 label, [^21]..[^324] (sebelumnya 287 label, [^21]..[^307]).
**Backup PDF lama:** `~/workspace/thahawiyah/hidden_files/buku-murjiah-khawarij-iman-pre-koreksi-fauzan.pdf` (184 hlm, 3.444.948 byte).
**Line-height dipertahankan 1,75** (font/margin tidak diubah). Kenaikan 6 hlm (+3,3%) berasal dari tambahan isi, bukan perubahan format.

---

## 1. Pilihan titik edit (Langkah 1 — pipeline)

**Dipilih: edit file part, lalu re-merge.** Alasan: `merge-buku2.py` menomori ulang SEMUA catatan kaki secara global ([^21]..[^324]) dan membangun ulang Lampiran A/B dari kode; mengedit naskah gabungan langsung akan tertimpa oleh merge berikutnya dan merusak penomoran.

**Jebakan yang ditemukan dan ditangani:** klaim mutlak Penutup TIDAK hanya ada di `part-00`, melainkan **diinjeksikan oleh merge script itu sendiri** — fix #4 (`new6`, kalimat 6 Penutup §1) dan fix #5 (`p00_defs["54"]`, catatan kaki Penutup) di `merge-buku2.py` berisi teks "tuduhan personal itu tidak dilontarkan oleh Syaikh Shalih al-Fauzan…". Mengedit `part-00` saja tidak cukup; kedua fix itu ikut diubah ke rumusan dua fase, dan komentarnya diperbarui. Siapa pun yang menjalankan merge berikutnya tanpa perubahan ini akan mengembalikan klaim yang salah ke Penutup.

**File yang diubah:**
- `buku2/part-05-albani.md` — Bab 6 (K1–K5, D4, D6–D10, D14, §6.6 baru + catatan kaki baru [^107]–[^122] lokal).
- `buku2/part-04-ulama-terdahulu.md` — Bab 7 (E1, E2 + catatan kaki baru [^44] lokal).
- `buku2/build/merge-buku2.py` — fix #4/#5 (K6) dan Lampiran B (G1).
- `kerja/riset-albani.md` — K8 (§1.1(e)) + tiga tempat lain di file yang sama yang mengulang klaim mutlak yang sama (§0, butir ringkasan §0, Penilaian 4, baris U1).
- `part-00` TIDAK diubah (isinya hanya placeholder "[perlu dicek terhadap Bab 6]" yang diganti merge script).
- Bab 1–5, Lampiran A, dan Bab 4 baris 1265/1273 TIDAK diubah (hanya merujuk silang ke Bab 6; ikut benar otomatis — diverifikasi masih ada dan utuh).

---

## 2. Daftar perubahan per bab (nomor baris = naskah gabungan baru)

### Bab 6 — Tuduhan Irja' terhadap Madrasah al-Albani (H1 baris 1632)

| Butir | Lokasi | Perubahan |
|---|---|---|
| K1 | Pembuka Bab 6, ~baris 1640 | "tidak tepat" dibatasi pada 2007; ucapan ~2022 ("mazhab beliau adalah irja', dan irja' tersebar karena beliau") disajikan berdampingan; kalimat "Kami tidak mengatakan…" tidak lagi dikutip sebagai kutipan verbatim di badan teks. |
| K3 | ~baris 1642 | Daftar penuduh personal dilengkapi Fauzan sendiri (~2022) dengan kualifikasi redaksi (tidak memakai kata benda "murji'", melainkan "mazhab beliau adalah irja'"). |
| K4a | §6.1 "Vonis pertama", sub-paragraf baru setelah paragraf takfiri/Haddadi (~baris 1658) | "Vonis personal yang keempat — dan yang paling belakangan: Fauzan sendiri, ~2022" — isi klip + penolakan atas pembelaan Ibn 'Utsaimin + kualifikasi redaksi + rujuk §6.6. |
| K4b | §6.1 Kronologi, ~baris 1672 | Kronologi diperpanjang melewati 1421 H: panggilan 11/11/1438 H (2017, dilaporkan) dan tanya-jawab ~2022, dengan status verifikasi masing-masing. |
| D4 | §6.1 penutup "Vonis kedua" | "inilah yang membedakan Fauzan dari para penuduh personal" → "yang membedakan Fauzan **pada 2007** dari para penuduh personal". |
| D6 | §6.4 "Dua sisi Ibn Baz" | "Ini paralel dengan posisi Fauzan." → "paralel dengan posisi Fauzan **pada 2007**". |
| D7 | §6.4 "Yang membela: Ibn 'Utsaimin" | Kutipan Ibn 'Utsaimin [^260] (lama) kini diikuti catatan kaki baru: dalam klip ~2022 Fauzan secara eksplisit menolak pembelaan ini ("Ibn 'Utsaimin tidak tahu tentang perkara ini"). |
| D8 | §6.4 "Fauzan dan Lajnah" | "vonis personalnya membela al-Albani" → "vonis personalnya **pada 2007** membela al-Albani … sebelum ia sendiri menegaskan penisbatan irja' itu pada ~2022 (lihat §6.6)". |
| D9 | §6.5.A, butir baru "Ketujuh" | Fakta baru: penisbatan irja' personal oleh Fauzan sendiri pada ~2022 + kualifikasi redaksinya. Empat hal "tidak diperselisihkan" tidak diubah. |
| D10 | §6.5.B Penilaian kedua | Vonis "bermazhab Murjiah tidak terbukti" tetap berdiri; ditambah kualifikasi bahwa penisbatan irja' personal pernah dilontarkan Fauzan ~2022. |
| K5a | §6.5.B Penilaian keempat | Ditulis ulang dengan batas waktu: "pada 2007 … pembela paling tegas …; pada ~2022 ia sendiri yang menegaskan penisbatan…". |
| K5b | Kesimpulan bab 6, baris 1834 | Ditulis ulang penuh dengan rumusan dua fase; kalimat "tidak dilontarkan oleh Syaikh Shalih al-Fauzan" dihapus. |
| D14 | Catatan kaki [^42] (lama) | Ditambah tanggal fase belakangan: 11/11/1438 H / 3 Agu 2017 (dilaporkan); rekaman diduga Dzulqa'dah 1443 H, klip diunggah ~Juli 2022 (inferensi). |
| K2 | Catatan kaki [^197] (def, ~baris 2369) | Kutipan "Kami tidak mengatakan…" menit 10:22 diganti "فلا نحكم عليه بأنه مرجئ" menit ~9:13–9:39 (9:45 blogspot, 9:53 al-amen); redaksi "la naqul…" dicatat hanya sebagai kutipan berelipsis forum alukah; menit 10:22 dinyatakan belum terverifikasi. |
| **Baru** | **§6.6 "Dua fase Fauzan — dan apa yang dikatakan sesudahnya", baris 1776** | Sub-bagian baru, tiga anak-bagian: §6.6.A (kedua fase berdampingan + status bukti), §6.6.B (murid/pendukung Fauzan, C1), §6.6.C (jawaban murid-murid Albani, C2). Lihat §3 di bawah. |
| K7 | Audit | Dipastikan tetap tidak ada: al-fatawa.com 1114373 (0 hit), reel IG DcwuK0zhRLT (0 hit), kutipan "الألباني مرجئ كذاب" sebagai bagian tanya-jawab 2022 (0 hit; hanya disebut dalam catatan kaki [^199] sebagai baris terpisah yang BUKAN bagian tanya-jawab dan tidak dikutip sebagai bagiannya). |

**Yang BERTAHAN dan sengaja tidak diubah:** [^198] (terverifikasi); pengutukan rumusan "amal syarat kamal" ([^207]–[^212]); "Vonis ketiga" (kedua fatwa Lajnah); baris 1656 (artikel anonim yang menyebut Fauzan sendiri sebagai Murji' — tuduhan *terhadap* Fauzan); §6.2–§6.3 seluruhnya; empat hal "tidak diperselisihkan" (§6.5.A).

### Bab 7 — Ulama Terdahulu sebagai Tolok Ukur (H1 baris 1838)

| Butir | Lokasi | Perubahan |
|---|---|---|
| E2 | §7.2, kalimat penutup tentang Ahmad (~baris 1885) + catatan kaki baru [^303] (def) | Prinsip "kerasnya bantahan atas suatu rumusan tidak sama dengan jatuhnya vonis Murjiah atas orangnya" tetap; catatan kaki merujuk Bab 6 §6.6 bahwa Bab 6 kini mencatat satu pengecualian faktual (Fauzan ~2022). |
| E1 | §7.3 "Ketiga, tuduhan terhadap al-Albani", baris 1965 | Ditambah satu kalimat kualifikasi: yang gagal adalah vonis *mazhab*, bukan klaim bahwa tidak pernah ada penisbatan personal — Bab 6 mencatat penisbatan Fauzan ~2022. |

### Penutup (H1 baris 1997)

| Butir | Lokasi | Perubahan |
|---|---|---|
| K6 | Butir 6, ~baris 2009 (teks diinjeksikan merge script fix #4) | Rumusan dua fase: tuduhan *bermazhab Murjiah* tidak terbukti menurut tulisan Albani, tetapi penisbatan irja' personal pernah dilontarkan Fauzan ~2022 setelah menolaknya 2007. |
| K6 | Catatan kaki [^322] (def; teks diinjeksikan merge script fix #5, dari part-00 [^54]) | Mengikuti K5 + K2: "menolak secara eksplisit … pada 2007, tetapi pada ~2022 ia menegaskan penisbatan irja' kepada Albani". |

### Lampiran B — Daftar Pustaka (H1 baris 2104)

| Butir | Lokasi | Perubahan |
|---|---|---|
| G1 | "Sumber primer Bab 6", baris 2134–2135 | Dua entri baru: klip YouTube xqEjJ07dfr0 (tanya-jawab ~2022, transkrip di deskripsi; status: audio belum didengarkan langsung) dan panggilan 11/11/1438 H (reel FB 1444371350672133; status: dilaporkan, transkrip penuh belum terverifikasi). |
| G1+ | "Sumber sekunder Bab 6", baris 2151–2153 | Tiga entri baru: rekaman al-Jarbu'/as-Samari (NFf1ItNCBbs), buku Filakawi (archive.org abo_hosain6), video al-Ghunayman (5KKqyTW8AkM) — masing-masing dengan penanda status. |

### Riset pendukung — `kerja/riset-albani.md` (K8)

- §1.1(e): klaim "tidak ditemukan pernyataan Fauzan…" diganti dengan rumusan yang mengakui klip 2022 dan menjelaskan kegagalan lingkup pencarian (sumber teks/transkrip dan korpus ilmiah vs video pendek di kanal kritikus وعي).
- §0 (ringkasan eksekutif): kalimat mutlak diberi batas waktu + catatan koreksi Desember 2026.
- Butir ringkasan §0, "Implikasi untuk penulisan bab", Penilaian 4, dan baris U1 (§7): keempatnya mengulang klaim mutlak yang sama; semuanya diberi batas waktu 2007 + rujukan ke §1.1(e) yang dikoreksi.

---

## 3. Riset susulan yang dimasukkan (§6.6, ringkas)

**C1 — Murid/pendukung Fauzan sesudah 2022 (§6.6.B):**
- (i) Al-Jarbu' + as-Samari membela fatwa 2022 melawan Maher al-Qahtani (rekaman kanal Yusuf Faris, NFf1ItNCBbs, ~Juli 2022) — hanya keberadaan/peran yang dikutip, isi tanpa transkrip; al-Jarbu' memperkeras sampai kata benda "Murji'ah" (judul-judul audio atas namanya) tetapi bukan murid Fauzan dalam arti ketat; as-Samari sendiri dituduh Murji'ah oleh pihak lain.
- (ii) Ar-Rays (murid Fauzan) membela Albani dalam buku *al-Imam al-Albani wa mawqifuhu min al-irja'* (ed. 3, 15/10/1442 H/Mei 2021) — mendahului 2022, bukan tanggapan atasnya; ia sendiri pernah dituduh irja' dan merujuk di hadapan Fauzan 9/4/1434 H.
- (iii) Ruhaili membela Albani 2013 (forum ajurry, 29 Juli 2013) — kata persisnya tidak ditemukan; yang tertranskrip adalah Muhyi ad-Din: "فوالله حاشى الشيخ الألباني من الإرجاء".
- (iv) Suhaimi membela Albani Feb 2014 ("ومن ألصق به الإرجاء فقد أعظم الفرية وقد كذَب وافترى") — bukan murid Fauzan, sebelum 2022.
- (v) Al-Bukhari membela Albani di video "تبرئة الإمام الألباني من بدعة الإرجاء" (PF7tjOVrKvM, ~Nov 2026) — deskripsi tidak menyebut Fauzan/2022, tidak terverifikasi apakah ia menanggapinya.
- (vi) Al-'Ushaimi: TIDAK DITEMUKAN berkomentar sama sekali.
- (vii) TIDAK DITEMUKAN satu pun ulama/murid yang membahas ketegangan 2007 vs 2022 secara eksplisit — hanya warganet di kolom komentar.
- (viii) Konteks: Maher al-Qahtani (menantu Albani, lawan yang dibantah al-Jarbu'/as-Samari) membedakan "menyetujui Murji'ah dalam satu masalah" vs "adalah Murji'" (tulisan 2011); posisi tertulis Fauzan 2005 dalam *al-As'ilah al-'Iraqiyyah* hlm. 29–30 adalah pembelaan — tetapi keaslian kitab itu diperselisihkan (dituduh dipalsukan al-Halabi, lihat C2(iv)).

**C2 — Jawaban murid-murid Albani (§6.6.C):**
- (i) Al-Halabi: TIDAK DITEMUKAN tanggapan khusus atas panggilan 2017; karya pembelaannya semua mendahului 2017 (*at-Ta'rif wa at-Tanbi'ah* cet. 2, 1422 H/2001; *ad-Durar al-Mutala'li'ah* 1423 H/2002; *al-As'ilah al-'Iraqiyyah* 1426 H/2005 + artikel 20/4/1426 H); ia sendiri difatwa irja' oleh Lajnah 21517 — bukan pembela netral.
- (ii) Maher al-Qahtani: SATU-SATUNYA yang terbukti menanggapi fatwa 2022 — tetapi hanya lewat bukti pihak kedua (rekaman balasan al-Jarbu'/as-Samari yang mencelanya); kata-kata Maher sendiri tentang fatwa 2022 TIDAK DITEMUKAN; posisi terverifikasinya: rekaman 14 Sya'ban 1432 H/15 Juli 2011 ("نعم والله الشيخ ليس بمرجيء", dengan kualifikasi "wafaqa al-Murji'ah" yang kemudian dicabutnya); Fauzan memperingatkan terhadap Maher 26/11/1443 H (Juni 2022) dan menafikan penisbatan Maher atas dirinya (1442 H).
- (iii) Mashhur Hasan Salman: TIDAK DITEMUKAN tanggapan langsung atas klip 2022; video N1UjMOMN2m4 (~Juli 2022) pembelaan umum tanpa bukti menyebut Fauzan; pembelaan umumnya yang terverifikasi: pelajaran 27 Nov 2025/6 Jumada II 1447 H (meshhoor.com/fatwa/f1303) — Fauzan tidak disebut.
- (iv) Salim al-Hilali: TIDAK DITEMUKAN tanggapan atas klip 2022; pembelaannya 2009 menjawab fatwa Salman al-'Audah, bukan Fauzan; 2007 ia menyangkal "taraju'" Fauzan dan menyatakan *al-As'ilah al-'Iraqiyyah* "افتراها الحلبي من عنده، ولم يقلها الشيخ الفوزان" (artikel 21/4/1428 H; ditegaskan pula ar-Rajihi).
- (v) Abu Ishaq al-Huwayni: TIDAK DITEMUKAN tanggapan atas 2017 maupun 2022; hanya pembelaan umum dalam ceramah lama "Tahta kulli mihnah busyra [2]" dan proyek buku *ath-Thamar ad-Dani fi adh-Dhabb 'an al-Albani* (manuskrip, tak pernah terbit); statusnya sebagai murid Albani diperselisihkan.
- (vi) TIDAK DITEMUKAN kitab murid berjudul *at-Tabri'ah* — yang ada kaset kompilasi "Tabri'at kibar al-'ulama' lil-Albani min tuhmat al-irja'" (Ibn Baz, Ibn 'Utsaimin, Fauzan-2007).
- (vii) Buku pembelaan 2022 *Daf' tuhmat al-irja' 'an al-Imam al-Albani* karya 'Ali b. Husayn al-Filakawi (archive.org abo_hosain6, ~192 hlm.) — ia BUKAN murid Albani; tidak ada bukti buku itu jawaban atas klip Fauzan 2022.
- (viii) Sisi sebaliknya: 'Abdullah al-Ghunayman justru menyetujui Fauzan (video 14/1/1445 H/~Agu 2023, 5KKqyTW8AkM) — bukan murid Albani.

**Tidak ada koreksi atas laporan verifikasi yang diperlukan (C3):** tanggal/redaksi laporan dipakai apa adanya. Satu penyesuaian kecil: tanggal video al-Ghunayman ditulis "14/1/1445 H (~Agustus 2023)" — 14 Muharram 1445 H = 1 Agustus 2023, konsisten dengan "~Agu 2023" dari riset susulan.

---

## 4. Verifikasi yang dilakukan

1. **Merge:** `merge-buku2.py` lolos semua assert — heading Pendahuluan + Bab 1–7 + Penutup + Lampiran A/B ada; subheading 1.1/2.4/3.4/4.3/5.2/6.1–6.5/7.2 ada; kesimpulan bab 1–7 ada; **304 catatan kaki, kontinu [^21]..[^324], masing-masing 1 definisi, tiap label dirujuk ≥1 kali**; tidak ada "[perlu dicek", "[^P-", atau heading menempel. (Catatan: assert subheading tidak mencakup "## 6.6" yang baru — diverifikasi manual: ada di baris 1776 beserta §6.6.A/B/C.)
2. **PDF:** `pdfinfo` — 190 hlm, A4 (594.96 x 841.92 pts), 3.620.734 byte, dibuat 2 Des 2026 13:31 UTC. Line-height 1,75, font/margin tidak diubah.
3. **Isi:** `wc -w` 91.638 kata; naskah 2.495 baris; 11 H1 (judul + Pendahuluan + Bab 1–7 + Penutup + Lampiran A/B) terverifikasi.
4. **Klaim mutlak sisa:** grep "tidak pernah" (21 hit) diperiksa satu per satu — semuanya adalah (a) isi Bab 1–5 yang tidak terkait, (b) kutipan langsung ucapan orang lain (mis. Fauzan: "Salaf tidak pernah berkata…"), atau (c) rumusan koreksi itu sendiri ("Jadi yang benar bukanlah 'Fauzan tidak pernah menuduh'…"). Tidak ada lagi klaim mutlak yang bertentangan dengan koreksi.
5. **K7:** grep `1114373|DcwuK0zhRLT|مرجئ كذاب|kadzdzab` pada naskah baru = 0 hit.
6. **Spot-check 3 sumber baru (dibuka langsung):**
   - (a) YouTube NFf1ItNCBbs — deskripsi cocok dengan C1(i): judul "الرد على ماهر القحطاني في تشغيباته على فتوى الفوزان في الألباني أن مذهبه الإرجاء وبسببه انتشر الإرجاء", Syaikh al-Jarbu' + as-Samari, kanal Yusuf Faris, al-Jarbu' mantan ketua Jurusan Akidah Univ. Islam Madinah, Maher disebut menantu Albani. ✓
   - (b) archive.org/details/abo_hosain6 — judul "دفع تهمة الإرجاء عن الإمام الألباني ~ علي بن حسين الفيلكاوي" terkonfirmasi. ✓
   - (c) YouTube 5KKqyTW8AkM — deskripsi cocok dengan C2(viii): "رد الشيخ عبدالله الغنيمان على أقوال الألباني الإرجائيه وموافقته للشيخ صالح الفوزان في وصف الألباني أنه مرجئ وانتشر الإرجاء بسببه", tanggal 14/1/1445. ✓
   - Klip utama xqEjJ07dfr0: **gagal dibuka langsung 2x** (`browser.open` mengembalikan error `user_url_changed`) — transkripnya dipakai berdasarkan laporan verifikasi (terkoroborasi tiga sumber: deskripsi video, ringkasan reel Facebook, cermin MP3 0:36). Bukan spot-check langsung.
7. **PDF text:** `pdftotext` atas PDF baru mengonfirmasi §6.6, kesimpulan dua fase, dan butir Penutup terkoreksi ikut ter-render.

---

## 5. Yang masih belum pasti

- **Audio klip ~2022 belum pernah didengarkan langsung** oleh siapa pun dalam proyek ini — identitas suara (benarkah Fauzan) dan keutuhan rekaman belum terkonfirmasi; verifikasi berbasis teks/transkrip. Langkah lanjutan: dengarkan di browser live.
- **Tanggal rekaman 2022 adalah inferensi** (Dzulqa'dah 1443 H dari sebuah repost; unggah ~19 Juli 2022 dari indeks pencarian, bukan metadata resmi). Pertanyaan pertama panggilan itu hilang (klip dimulai di tengah percakapan).
- **Transkrip panggilan 2017 belum penuh** — hanya ringkasan atas reel Facebook; belum terverifikasi apakah Fauzan di sana menyebut al-Albani secara pribadi atau hanya kaset-kasetnya.
- **Isi rekaman al-Jarbu'/as-Samari tanpa transkrip** — hanya keberadaan dan peran rekaman yang dikutip; judul-judul audio al-Jarbu' yang memperkeras dikutip dari judul, bukan dari transkrip isi.
- **Beberapa rujukan riset susulan tanpa tautan yang diperoleh:** pembelaan Ruhaili 2013 (forum ajurry, 29 Juli 2013), ucapan Suhaimi Feb 2014, rujukan ar-Rays di hadapan Fauzan 9/4/1434 H, peringatan Fauzan terhadap Maher 26/11/1443 H — semuanya ditandai "dilaporkan" di catatan kaki, bukan sebagai fakta terverifikasi.
- **Menit 10:22 dan redaksi "la naqul…"** tetap belum terverifikasi langsung (file islamway lesson 60688 tidak berhasil dibuka); catatan kaki [^197] kini menyatakan hal ini secara eksplisit.
- **Front-matter Introduction** (disebut dalam MEMORY.md sebagai tempat yang juga menyatakan klaim C05 1h tanpa caveat) tidak disentuh — di luar cakupan koreksi ini.
