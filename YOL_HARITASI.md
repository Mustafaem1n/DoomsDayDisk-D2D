# Prepper Disk TR — Yol Haritası

> Aralık 2026 – Mayıs 2027 · iki kişilik bitirme projesi
> Kaynaklar: [Proje planı (Taslak 2)](https://claude.ai/artifact/QrJz29caT8bXhHtMG9Sngi) ve [Donanımsız geliştirme sunumu](https://claude.ai/artifact/HPDyGziwPPfTFgMYcotUZT)
> Son güncelleme: 2 Aralık 2026

---

## 1. Tek cümlede

İnternetsiz çalışan, çantaya sığan Türkçe bilgi cihazını **önce bilgisayarda, Docker içinde "sanal cihaz" olarak** yapıyoruz. Bütçe gelince aynı yazılımı Raspberry Pi 5'e taşıyoruz. Kod iki ortamda da aynı kalır. Değişen tek şey sahte GPS, güç ve tuş servislerinin yerine gerçeklerinin gelmesidir.

## 2. Temel ilkeler

1. **Önce yazılım.** Cihazın kullanıcıya sunduğu her şey (harita, rehberler, asistan, telefon bağlantısı) donanım olmadan yapılıp gösterilebilir.
2. **Donanım bir "sürücü katmanı"dır.** GPS, güç ve tuşlar tek bir arayüzün arkasında durur. Her birinin `sahte` ve `gerçek` sürümü olur. Ortam değişkeniyle seçilir (`HW_MODE=sim | pi`).
3. **Her aşama çalışan bir şeyle biter.** Aşama sonunda gösterilebilir bir çıktı ve ölçülebilir bir kabul kriteri olur.
4. **Hayati içerikte uydurma yok.** İlk yardım, ilaç, mantar ve bitki konularında asistan kendi cümlesini kurmaz, yalnızca kontrol edilmiş kartı açar.
5. **Çekirdek sürüm Mart sonunda biter.** Nisan test ve ekstralar, Mayıs rapor ve sunum içindir.

## 3. Çalışma ortamı

- Geliştirme bilgisayarı **Apple Silicon (arm64)**. Raspberry Pi 5 de arm64 olduğu için Docker imajları emülasyon olmadan aynı mimaride çalışır. Bu, "aynı yazılım iki yerde çalışır" iddiasını güçlendirir.
- **Docker şu an kurulu değil.** İlk iş Docker Desktop (veya Colima / OrbStack) kurmak.
- Diskte yaklaşık **15–40 GB** boş yer gerekir (harita, Wikipedia, dil modelleri).
- Docker kutusu `--cpus=4 --memory=8g` ile Pi 5 sınırlarına yaklaştırılır. Bu yalnızca bir yaklaşımdır: Mac'in çekirdekleri Pi'ninkinden hızlıdır. **Asistan hızı ve enerji ölçümleri gerçek kartta tekrarlanmalı.**

## 4. İki belgenin ayrıştığı yerler (karar gerekiyor)

| Konu | Proje planı (Taslak 2) | Donanımsız sunum | Önerim |
|---|---|---|---|
| Güç | Dahili pil **yok**. USB-C PD adaptör veya powerbank | "Sahte pil servisi", parça listesinde "piller" | Plana uy: pil yok. Sahte servisin adı **güç servisi** olsun (giriş gerilimi, kaynak türü, kablo çekilme olayı). Sunumdaki "pil" ifadeleri düzeltilmeli |
| Takvim | Kasım–Aralık'ta Pi 5 + SSD + ekranla masa üstü prototip | Bütçe gelene kadar donanım yok | Aşağıdaki takvim donanımsız başlar. Donanım aşamaları bütçeye bağlı |
| Wi-Fi ve giriş sayfası | hostapd + dnsmasq ile kendiliğinden açılan sayfa | Bilgisayarın mobil etkin noktası | macOS etkin noktası DNS yönlendirmesine izin vermez. Kendiliğinden açılan sayfa (captive portal) bu şekilde **tam test edilemez**. Bkz. Risk R3 |
| Bütçe | Ekip belirleyecek, fiyat yok | Tahmini 250–450 $ | Parça listesi Ocak'ta güncel fiyatlarla çıkarılsın |
| Cihazın adı | "Prepper Disk" ABD'de satılan bir ürünün adı | "Prepper Disk TR" | Açık soru. Planın önerisi: **Afet Bilgi Kutusu** |

## 5. Mimari özeti

```
Arayüz      Cihaz ekranı (Basit mod)          Telefon (Tam mod)
            └───────── tek web uygulaması ─────────┘
Servisler   Asistan · Türkçe arama · Harita · Rota · Rehber kartları
            İlaçlar · Wikipedia · Hayattayım · Güç/GPS durumu
Sürücüler   gps (gpsfake ↔ gpsd)  ·  güç (sahte ↔ ESP32+INA226)  ·  tuşlar (klavye ↔ ESP32)
Veri        SQLite FTS5 · PMTiles · Valhalla rota verisi · Kiwix ZIM · GGUF modeller
Sistem      Docker (sim)  ↔  Raspberry Pi OS Lite 64-bit, salt okunur kök (pi)
```

| Katman | Seçim |
|---|---|
| Arka uç | Python FastAPI |
| Arama | SQLite FTS5 + Türkçe karakter/kök toleransı + eş anlamlılar |
| Harita | PMTiles + MapLibre GL JS (OpenStreetMap, Geofabrik Türkiye) |
| Rota | Valhalla (araç ve yaya) |
| Wikipedia | kiwix-serve, Türkçe ZIM (resimli) |
| Asistan | Arama + llama.cpp ile 1–4 milyar parametreli model (Qwen / Gemma sınıfı) |
| Cihaz ekranı | Cage + Chromium tam ekran (sim'de: 720×1280 tarayıcı penceresi) |
| Kontrol kartı | ESP32-C3, ESP-IDF, Pi ile UART üzerinden satır başına bir JSON |

Önerilen klasör yapısı:

```
PrepperDisk/
├── app/            # FastAPI, servisler, web arayüzü
├── drivers/        # gps, guc, tuslar — her biri sim/ ve pi/ altında
├── content/        # kartlar (Markdown + YAML başlık), ilaçlar, bitkiler
├── data/           # indirilen harita, rota, ZIM, modeller (git dışı)
├── firmware/       # ESP32-C3 (donanım aşamasında)
├── eval/           # 100 komutluk test seti ve ölçüm betikleri
├── docker/         # Dockerfile, compose
└── docs/           # rapor, şemalar, kasa modeli
```

---

## 6. Takvim

### Aşama 0 — Kurulum ve kararlar · 2–14 Aralık

- [ ] Docker kur, ilk `docker compose up` ile boş FastAPI ayağa kalksın
- [ ] Git deposu aç, klasör yapısını kur, iş bölümünü yaz
- [ ] Plandaki **6 açık soruyu** cevapla (bkz. Bölüm 8)
- [ ] Danışman hocaya donanımsız başlama planını ve yeni kapsamı göster, onay al
- [ ] İlk yardım kartlarını kontrol edecek kişiyi belirle
- [ ] Kart formatını kararlaştır (başlık, uyarı kutusu, adımlar, "kendine / başkasına" sekmeleri, kaynak, kontrol eden kişi)

**Çıktı:** `docker compose up` sonrası `http://localhost` açılıyor. Açık soruların cevapları yazılı.

### Aşama 1 — Sanal cihaz ve içerik çekirdeği · 15 Aralık – 11 Ocak

- [ ] Basit mod arayüzü: 6 büyük kutucuk (İlk yardım, Harita, Asistan, Hayatta kalma, İlaçlar, Tamir). Her karta en fazla 3 dokunuş
- [ ] Tam mod arayüzü (telefon)
- [ ] Sürücü arayüzleri ve sahte sürümleri: `gps` (gpsfake ile kayıtlı NMEA), `guc` (adaptör / powerbank / kablo çekildi senaryoları), `tuslar` (Güç, Wi-Fi, Konum, Ana sayfa için klavye kısayolları)
- [ ] Kart sistemi ve **ilk 30 kart**: 10 ilk yardım, 10 hayatta kalma, 10 tamir
- [ ] Türkçe arama (SQLite FTS5): ı/i, ş/s toleransı, yazım hatası ("hastahane"), eş anlamlılar ("acil" → hastane)
- [ ] Telefonla bağlantı: bilgisayarın etkin noktası üzerinden `http://<ip>` ile tam mod açılıyor

**Çıktı:** Telefon sanal cihaza bağlanıyor. "kanama" araması "Ciddi kanama" kartını ilk sırada gösteriyor.

### Aşama 2 — Harita, konum ve asistan · 12 Ocak – 8 Şubat

- [ ] Türkiye OSM verisi → PMTiles. MapLibre ile sokak düzeyinde harita
- [ ] Acil noktalar katmanı: hastane, sağlık ocağı, eczane, polis, jandarma, itfaiye, toplanma alanı, çeşme
- [ ] Valhalla rota verisini bilgisayarda üret. Araç ve yaya rotası
- [ ] "En yakın hastane": sahte GPS konumundan en yakın 5 hastane, mesafe ve "Yol tarifi" butonu
- [ ] llama.cpp entegrasyonu. 3–4 küçük modeli dene
- [ ] Asistan yönlendirici: önce arama, emin değilse dil modeli. Hayati konularda yalnızca kart açar
- [ ] **100 komutluk Türkçe test seti** (`eval/`) ve otomatik ölçüm betiği: ilk sırada doğru, ilk 3'te doğru, cevap süresi
- [ ] Ocak sonu: parça listesini güncel fiyatlarla çıkar, bütçe başvurusu / laboratuvardan ödünç kart talebi

**Çıktı:** "en yakın hastane" ve "ankara'ya nasıl giderim" çalışıyor. Üç yöntemin (yalnızca arama / yalnızca dil modeli / ikisi birlikte) ilk ölçümleri alındı.

### Aşama 3 — Kalan modüller · 9 Şubat – 8 Mart

- [ ] İlaç rehberi: TİTCK kısa ürün bilgisi ve kullanma talimatlarından ~200 ilaç. **Doz bilgisi yok.** Ticari ad, etken madde ve halk diliyle arama ("parol" → parasetamol)
- [ ] Hayattayım: ad soyad, kısa mesaj, toplanma alanı. Yalnızca tam adla arama, silme kodu, 30 gün sonra otomatik silme. T.C. no, telefon ve kesin konum yok (KVKK)
- [ ] Türkçe Wikipedia (Kiwix ZIM, resimli). Asistan rehberde bulamazsa buraya bakar
- [ ] Bitki ve mantar sayfaları: Wikimedia Commons fotoğrafları, **benzeri zehirli türler yan yana**, "emin değilsen yeme" uyarısı
- [ ] Wi-Fi tuşu davranışı: şifreli / herkese açık mod (3 sn basılı tut + onay). Herkese açık modda Hayattayım öne çıkar
- [ ] İçerik kontrolü: ilk yardım kartları hekim veya eğitmen kontrolüne gönderilsin
- [ ] Donanım tasarımı (üretimsiz): devre şeması, güç zinciri şeması, 3D kasa modeli

**Çıktı:** Tüm modüller sanal cihazda çalışıyor. Donanım tasarımı çizim olarak hazır.

### Aşama 4 — Çekirdek sürüm ve akademik ölçüm · 9 – 31 Mart

- [ ] Akademik çekirdeğin tam ölçümü: 100 komut × 3 yöntem × 3–4 model
- [ ] Basit modda erişilebilirlik ve "3 dokunuş" kontrolü
- [ ] Hata düzeltme, içerik tamamlama
- [ ] Demo senaryosu: bilgisayar cihaz gibi açılır → izleyici telefonla bağlanır → "en yakın hastane" yazılır

**Çıktı:** Çekirdek sürüm tamam. Ölçüm tabloları rapora girmeye hazır.

### Aşama 5 — Test · Nisan

- [ ] 8–10 kişilik kullanıcı testi (telefonla bağlanma, basit modda kart bulma)
- [ ] Farklı telefonlarla bağlantı testi (iPhone, Android)
- [ ] Donanım varsa: Aşama D'nin testleri (bkz. Bölüm 7)
- [ ] Zaman kalırsa ekstra: merkezi sunucu ve web paneli (internet bulununca Hayattayım kayıtlarını gönderme, içerik güncelleme)

**Çıktı:** Kabul testleri geçti.

### Aşama 6 — Rapor ve sunum · Mayıs

- [ ] Ölçüm raporu, mimari, içerik kaynakları ve lisanslar
- [ ] Demo provası ve **yedek demo videosu**
- [ ] Donanım yoksa: 3D kasa modeli + devre şeması + "tasarım hazır, üretim bütçe bekliyor" anlatımı

---

## 7. Donanım hattı (bütçeye bağlı)

Bütçe veya ödünç kart geldiği anda başlar, yazılım hattıyla paralel ilerler.

| Karar noktası | Durum | Ne yapılır |
|---|---|---|
| **15 Şubat'a kadar** bütçe geldi | Tam donanım | D1–D3'ün hepsi. Nisan'da saha testi |
| **15 Mart'a kadar** bütçe geldi | Kısmi donanım | D1 + D2. Kasa yerine açık masa üstü prototip |
| 15 Mart'tan sonra veya hiç | Donanımsız sunum | Sanal cihaz + 3D model + şema. Donanım ölçümleri "gelecek çalışma" olarak raporda |

**D1 — Karta taşıma (1 hafta).** Pi 5 8 GB + M.2 HAT+ + 256 GB NVMe (2230/2242) + Touch Display 2. Pi OS Lite 64-bit, salt okunur kök. Docker imajları olduğu gibi çalışır. `HW_MODE=pi`. hostapd + dnsmasq + captive portal cevapları. **Asistan hızını ve 100 komut ölçümünü gerçek kartta tekrarla.**

**D2 — GPS, güç ve kontrol kartı (2–3 hafta).** u-blox M10 GNSS + gpsd. USB-C PD tetikleyici (9 V) → sigorta ve ters akım koruması → süperkapasitör (≥15 sn) → 5,1 V 5 A dönüştürücü. ESP32-C3: 4 IP67 ışıklı buton, gerilim izleme, güvenli kapanma. INA226 ile soru başına enerji ölçümü.
Kabul: powerbank'le çalışıyor, kablo çekilince **10/10 güvenli kapanma**.

**D3 — Kasa ve saha testi (2–3 hafta).** IP65 ABS/PC kutu, ekran penceresi, havalandırma membranı, alüminyum ısı plakası, fan yok. Wi-Fi ve GPS tarafı plastik kalır.
Testler: güneş altında ısınma (asistan yoğun), su püskürtme, 10.000 / 20.000 / 26.800 mAh powerbank süreleri, GPS ilk konum süresi.

Tahmini tüketim ve süreler (ilk prototipte ölçülecek):

| Kaynak | Normal (~6,5 W) | Yoğun (~9 W) |
|---|---|---|
| Orijinal adaptör / araç PD şarjı | Sınırsız | Sınırsız |
| Powerbank 20.000 mAh | ~8 saat | ~6 saat |

---

## 8. Açık sorular

| # | Soru | Plandaki önerim |
|---|---|---|
| 1 | Raporun akademik çekirdeği ne olsun? | **C:** Arama, dil modeli ve ikisi birlikte. Doğruluk, süre, enerji karşılaştırması |
| 2 | Cihaz jüriye hangi adla sunulsun? | **Afet Bilgi Kutusu** |
| 3 | Cihaz güneş altında sık kullanılacak mı? | Çoğunlukla içeride → resmi 7" ekran yeter |
| 4 | Kasa nasıl yapılacak? | Hazır IP65 kutu, işlenerek |
| 5 | İlk yardım kartlarını kim kontrol edecek? | Henüz belirlenmedi |
| 6 | Danışman yeni kapsamı ve donanımsız başlamayı gördü mü? | Henüz belirlenmedi |
| 7 | *(yeni)* Enerji ölçümü donanımsız yapılamıyor. Akademik çekirdek donanım gelmezse doğruluk + süre ile mi sınırlı kalsın? | Evet, enerji "donanımla ölçülecek" diye ayrılsın |
| 8 | *(yeni)* Bütçe kaynağı ne: okul, TÜBİTAK 2209-A, sponsor, laboratuvardan ödünç kart? | Ocak sonuna kadar en az birine başvurulsun |

---

## 9. Riskler

| # | Risk | Önlem |
|---|---|---|
| R1 | Bütçe hiç gelmez | Donanım tasarımı çizim olarak hazır. Sunum sanal cihazla yapılır. Ölçülemeyenler açıkça "donanımla ölçülür" diye ayrılır |
| R2 | Docker'daki hız Pi'deki hızı yansıtmaz | CPU/bellek sınırı yaklaşımdır. Asistan hızı raporda "geliştirme ortamı" diye etiketlenir, kart gelince yeniden ölçülür |
| R3 | Captive portal donanımsız tam test edilemez | Eski bir dizüstüne Linux + USB Wi-Fi adaptör takıp hostapd + dnsmasq ile denenir. Olmazsa demoda adres elle açılır (`http://10.42.0.1`) |
| R4 | Telefonlar etkin noktada "internet yok" deyip mobil veriye döner | Giriş sayfasında "Bağlı kal" anlatımı. Demoda telefonların mobil verisi kapatılır |
| R5 | Küçük dil modelleri bilgi uydurur | Hayati konularda yalnızca kontrol edilmiş kart açılır |
| R6 | Mantar ve bitki tanıma ölümcül olabilir | Fotoğrafla kesin tanı yok. Benzer zehirli türler yan yana. "Emin değilsen yeme" |
| R7 | İlaç sitelerinden kopyalama telif ihlali | Yalnızca TİTCK belgeleri. Türkilaçrehberi ve RxMediaPharma yalnızca kontrol için |
| R8 | "Prepper Disk" ABD'deki bir ürünün adı | Jüriye farklı adla sunulur (Soru 2) |
| R9 | Çizimlerin lisansı | Çizimler ekipçe yapılır ya da açık lisanslı olur. iFixit içeriği ticari olmayan lisanslıdır |
| R10 | Sızdırmazlık ile soğutma çatışır (donanımda) | Fansız alüminyum plaka. Güneşte ısınma testi |

---

## 10. İçerik ve lisans kontrol listesi

- [ ] OpenStreetMap (ODbL): arayüzde "© OpenStreetMap katkıcıları" atfı
- [ ] Wikipedia ve Wikimedia Commons (CC BY-SA): atıf sayfası
- [ ] TİTCK belgeleri: kullanım şartları kontrol edildi
- [ ] AFAD toplanma alanları: izin gerekip gerekmediği soruldu
- [ ] FM 21-76 çevirisi (kamu malı): kaynak belirtildi
- [ ] Dil modeli lisansları kontrol edildi
- [ ] Her kartta "Bu cihaz tıbbi teşhis koymaz" ve "112'ye ulaşabiliyorsan önce ara"

---

## 11. Bu hafta yapılacaklar

1. Docker'ı kur ve depoyu aç.
2. Açık soruları (Bölüm 8) cevapla. Özellikle **ad** ve **akademik çekirdek**.
3. Danışmana bu yol haritasını göster.
4. Sunumdaki "pil" ifadelerini plandaki güç kararıyla uyumlu hale getir.
5. Kart formatını yaz ve ilk 3 kartı (Ciddi kanama, CPR yetişkin, Ateş yakma) örnek olarak hazırla.
