# İş bölümü

Ekip: **Kişi A** = ______ (Mac, 128 GB) · **Kişi B** = ______ (Windows, 256 GB)

> Bölüşüm bilgisayarlara göre: büyük veri (harita, rota, Wikipedia, dil modelleri: 15–40 GB) B'de,
> uygulama, arayüz ve içerik A'da. Demo bilgisayarı B'ninki. B, A'ya yalnızca küçük test parçalarını
> (Ankara harita parçası, en küçük model) USB/Drive ile verir.

> "Sahip" demek tek başına yapmak değil, o işin bitmesinden sorumlu olmak demek. Kartları ve test komutlarını iki kişi çapraz kontrol eder.

| Aşama | İş | Sahip | Destek | Bitti |
|---|---|---|---|---|
| 0 | Docker kurulumu, depo, `make up` | A | B | [x] |
| 0 | Açık soruların cevapları (docs/KARARLAR.md) | A + B | | [ ] |
| 0 | Danışman görüşmesi | A + B | | [ ] |
| 0 | Kart formatı + ilk 3 kart | A + B | | [ ] |
| 1 | Basit mod arayüzü (6 kutucuk, ≤3 dokunuş) | A | | [ ] |
| 1 | Tam mod arayüzü | A | | [ ] |
| 1 | Sürücü sahte sürümleri (gpsfake, güç, tuşlar) | A | | [ ] |
| 1 | 30 kart (10 + 10 + 10) | B | A (ilk yardımın yarısı) | [ ] |
| 1 | Türkçe arama (FTS5) | A | B (eş anlamlılar) | [ ] |
| 2 | Harita (PMTiles + MapLibre) + acil noktalar | B | A (arayüz) | [ ] |
| 2 | Rota (Valhalla) + en yakın hastane | B | A (arayüz) | [ ] |
| 2 | llama.cpp + asistan yönlendirici | B | A | [ ] |
| 2 | 100 komutluk test seti + ölçüm betiği | B | A (kontrol) | [ ] |
| 2 | Parça listesi + bütçe başvurusu | A | B | [ ] |
| 3 | İlaç rehberi (~200) | A | B (kontrol) | [ ] |
| 3 | Hayattayım | A | | [ ] |
| 3 | Wikipedia (Kiwix) | B | | [ ] |
| 3 | Bitki / mantar sayfaları | A | B (kontrol) | [ ] |
| 3 | Wi-Fi tuşu davranışı | A | | [ ] |
| 3 | İçerik kontrolüne gönderim | A + B | | [ ] |
| 3 | Devre + güç zinciri şeması, 3D kasa | A | | [ ] |
| 4 | Tam ölçüm (100 × 3 × 3–4) | B | A (Mac/ARM turu) | [ ] |
| 4 | Erişilebilirlik / 3 dokunuş kontrolü | A | | [ ] |
| 4 | Demo senaryosu | A | B (demo bilgisayarı) | [ ] |
| 5 | Kullanıcı testi (8–10 kişi) | A + B | | [ ] |
| 5 | Telefon uyumluluk testi | A | B | [ ] |
| 6 | Rapor | A + B | | [ ] |
| 6 | Sunum + yedek demo videosu | A + B | | [ ] |

## Çalışma düzeni (öneri)
- Haftada bir 30 dk ekip toplantısı → not: `toplantilar/YYYY-MM-DD.md`
- Her iş bir git dalında (`ozellik/arama`), birleştirmeden önce diğer kişi göz atar
- Aşama sonunda: çıktı gösterilebiliyor mu, kabul kriteri sağlandı mı? → YOL_HARITASI'nda kutuları işaretle
