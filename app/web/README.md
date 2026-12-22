# app/web/ — Arayüz

**Aşama:** 1 (iki mod) · 2 (harita) · 4 (erişilebilirlik kontrolü)

Tek web uygulaması, iki görünüm:

| Klasör | Adres | Kim kullanır | Kural |
|---|---|---|---|
| `basit/` | `/basit/` | Cihazın kendi ekranı (7" dokunmatik, 720×1280 dikey) | 6 büyük kutucuk, her karta **en fazla 3 dokunuş**, büyük yazı, yüksek kontrast |
| `tam/` | `/` | Wi-Fi'ye bağlanan telefon | "Ne oldu?" araması ve kartlar hazır; harita, asistan sohbeti, Hayattayım sonraki aşamalarda |

## Nasıl denenir

- **Basit mod:** Chrome'da `/basit/` aç → Geliştirici araçları (⌥⌘I) → cihaz araç çubuğu → özel boyut 720×1280.
  Klavye kısayolları: `G` güç, `W` Wi-Fi, `K` konum, `H` ana sayfa. `Shift` ile basmak = 3 sn basılı tutma.
- **Telefondan:** Mac ile telefonu aynı ağa al (Mac'in etkin noktası ya da aynı Wi-Fi) → Mac'in IP'sini bul
  (`ipconfig getifaddr en0`) → telefonda `http://<ip>` aç.

## Basit mod kart ekranı

- Bölüm rengi `body` sınıfından gelir: `ilk`, `hay`, `tam` (CSS değişkenleri `--k`, `--kk`, `--ky`).
- Her ekran 720×1280'e kaydırmadan sığar: metin uzunsa `sigdir()` önce yazıyı biraz küçültür, sonra çizimi alçaltır.
- "Sonraki" düğmesinde sıradaki adımın adı yazar; ilerleme çubuğu bölümlere göre öbeklenir.
- Kaynaklar tek satırdır, dokununca tamamı açılır. TASLAK uyarısı ve "Kontrol eden" her zaman görünür.

## Tam mod (telefon)

- Tek dosya: `tam/index.html`. Ana sayfa (arama + üç bölüm), liste ve kart ekranı; adresler dosyanın içinde yazılı.
- Kart basit moddaki gibi adım adımdır. Altta her zaman 112, önceki ve sıradaki adımın adı durur.
- Uzun metinde `sigdir()` önce yazıyı ve çizimi küçültür; yine sığmazsa ekran kaydırılır ve aşağı ok çıkar.
- Kısa ekranda (≤ 650 px) bölüm düğmeleri gizlenir, ilerleme çubuğu kalır.
- Kaynaklar ve kontrol eden "i" düğmesindedir; TASLAK uyarısı ve teşhis notu her adımda görünür.
- Kart gövdesini bölme kuralı (`ekranlariKur`, `slug`, `fiilAyir`) iki modda da vardır: birini değiştirirseniz diğerini de değiştirin.

## Yapılacaklar

### Aşama 1
- [x] Basit mod iskeleti: 6 kutucuk, durum çubuğu, sahte tuş kısayolları, kablo çekildi uyarısı
- [x] Kutucuklardan kart listelerine ve karta geçiş (≤ 3 dokunuş)
- [x] Kart görünümü: uyarı kutusu, adımlar, "Kendine uygulanır / Başkasına uygulanır" etiketi (ana sayfada İlk yardım: Kendime | Başkasına), kaynak, kontrol eden
- [x] Tam mod: arama kutusu → `/api/arama` sonuçları, listeler ve adım adım kart
- [ ] Telefonla bağlantı testi (etkin nokta üzerinden `http://<ip>`)

### Aşama 2
- [ ] MapLibre GL JS + PMTiles harita (kütüphaneleri **yerel** dosya olarak koy, CDN yok: cihaz internetsiz!)
- [ ] Acil noktalar katmanı ve "En yakın hastane" listesi + "Yol tarifi"
- [ ] Asistan sohbet ekranı

### Aşama 3
- [ ] İlaç, bitki/mantar sayfaları, Hayattayım formu
- [ ] Wi-Fi herkese açık modda Hayattayım'ı öne çıkar
- [ ] Atıf sayfası (OSM, Wikipedia, Commons, TİTCK…)

### Aşama 4
- [ ] Erişilebilirlik: kontrast, yazı boyutu, dokunma alanı ≥ 48 px, "3 dokunuş" sayımı

## Kurallar
- **Dış kaynak yok.** Font, ikon, JS kütüphanesi: hepsi bu klasörde dosya olarak dursun. CDN bağlantısı internetsiz cihazda çalışmaz.
- Her kart sayfasının altında: "Bu cihaz tıbbi teşhis koymaz" ve "112'ye ulaşabiliyorsan önce ara".
- Harita görünen her yerde: "© OpenStreetMap katkıcıları".
