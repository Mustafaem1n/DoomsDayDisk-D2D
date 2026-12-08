# Doomsday Disk TR (çalışma adı) — Afet Bilgi Kutusu

İnternetsiz çalışan, çantaya sığan Türkçe bilgi cihazı. Önce bilgisayarda Docker içinde
**sanal cihaz** olarak geliştirilir. Bütçe gelince aynı yazılım Raspberry Pi 5'e taşınır.

> Ana belge: [YOL_HARITASI.md](YOL_HARITASI.md). Her klasördeki `README.md`, haritanın o klasörü
> ilgilendiren kısmını, yapılacakları ve kullanım talimatını içerir.

---

## Hızlı başlangıç (Aşama 0)

1. **Docker kur.** Seçeneklerden biri yeterli:
   - [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Apple Silicon sürümü)
   - `brew install colima docker docker-compose && colima start --cpu 4 --memory 8`
   - [OrbStack](https://orbstack.dev/) (Mac'te hafif ve hızlı)
2. Ortam dosyasını oluştur:
   ```bash
   cp .env.example .env
   ```
3. Sanal cihazı başlat:
   ```bash
   make up          # ya da: docker compose -f docker/docker-compose.yml up --build
   ```
4. Tarayıcıda aç:
   - <http://localhost> → **Tam mod** (telefon arayüzü)
   - <http://localhost/basit/> → **Basit mod** (cihaz ekranı, 720×1280 pencerede bak)
   - <http://localhost/api/saglik> → `{"durum":"ok", ...}` dönmeli
   - <http://localhost/docs> → FastAPI'nin otomatik API belgesi

**Aşama 0 çıktısı:** `make up` sonrası `http://localhost` açılıyor. ✅ bu iskeletle sağlanır.

Durdurmak için `make down`. Tüm komutlar için `make help`.

---

## Klasör haritası

| Klasör | Ne var | Hangi aşamada | Sorumlu |
|---|---|---|---|
| [app/](app/) | FastAPI arka ucu, servisler, web arayüzü (basit + tam mod) | 0 → 4 | |
| [drivers/](drivers/) | `gps`, `guc`, `tuslar` sürücüleri. Her biri `sim/` ve `pi/` | 1 (sim), D1–D2 (pi) | |
| [content/](content/) | Rehber kartları, ilaçlar, bitki/mantar sayfaları, eş anlamlılar sözlüğü | 1 → 4 | |
| [data/](data/) | Büyük indirilen veriler: harita, rota, ZIM, modeller (**git dışı**) | 2 → 3 | |
| [firmware/](firmware/) | ESP32-C3 kontrol kartı yazılımı ve UART protokolü | D2 | |
| [eval/](eval/) | 100 komutluk test seti ve ölçüm betiği | 2, 4 | |
| [docker/](docker/) | Dockerfile ve compose | 0 | |
| [docs/](docs/) | Kararlar, iş bölümü, lisanslar, rapor, şemalar, kasa, demo | sürekli | |

> "Sorumlu" sütununu iş bölümüne göre doldurun (bkz. [docs/IS_BOLUMU.md](docs/IS_BOLUMU.md)).

## Aşama → nereye bakmalı

| Aşama | Tarih | Ana klasörler |
|---|---|---|
| 0 — Kurulum ve kararlar | 2–14 Aralık | `docker/`, `docs/KARARLAR.md`, `content/KART_FORMATI.md` |
| 1 — Sanal cihaz ve içerik çekirdeği | 15 Ara – 11 Oca | `app/web/`, `drivers/*/sim/`, `content/kartlar/`, `app/services/arama.py` |
| 2 — Harita, konum, asistan | 12 Oca – 8 Şub | `data/`, `app/services/harita.py`, `rota.py`, `asistan.py`, `eval/` |
| 3 — Kalan modüller | 9 Şub – 8 Mar | `content/ilaclar/`, `content/bitkiler_mantarlar/`, `app/services/hayattayim.py`, `wikipedia.py`, `docs/semalar/`, `docs/kasa/` |
| 4 — Çekirdek sürüm ve ölçüm | 9–31 Mart | `eval/`, `docs/rapor/`, `docs/demo/` |
| 5 — Test | Nisan | `docs/rapor/kullanici_testi.md`, `drivers/*/pi/` (donanım varsa) |
| 6 — Rapor ve sunum | Mayıs | `docs/rapor/`, `docs/demo/` |

## Temel ilkeler (unutmayın)

1. **Önce yazılım.** Her özellik donanımsız gösterilebilir olmalı.
2. **Donanım bir sürücü katmanıdır.** `HW_MODE=sim | pi` ile seçilir. Uygulama kodu donanımı doğrudan çağırmaz, `drivers.surucu_al("gps")` gibi bir sürücü üzerinden ister.
3. **Her aşama çalışan bir şeyle biter.**
4. **Hayati içerikte uydurma yok.** İlk yardım, ilaç, mantar, bitki → yalnızca kontrol edilmiş kart.
5. **Çekirdek sürüm Mart sonunda biter.**

## Yerel geliştirme (Docker'sız, isteğe bağlı)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r app/requirements.txt
make dev         # http://localhost:8000
```
