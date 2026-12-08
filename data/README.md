# data/ — Büyük veriler (git DIŞI)

**Aşama:** 2 (harita, rota, modeller) · 3 (Wikipedia)
Bu klasörün içeriği git'e girmez (`.gitignore`). Yalnızca bu README ve boş klasörler girer.
Ekipte herkes verileri **kendi bilgisayarında** aşağıdaki talimatlarla üretir/indirir.

Toplam yer: **~15–40 GB**. İndirmeden önce `df -h ~` ile boş yere bakın.
> Boyutlar yaklaşıktır. İndirmeden önce kaynak sayfadaki güncel boyutu kontrol edin.

```
data/
├── harita/     # turkey-latest.osm.pbf → turkiye.pmtiles
├── rota/       # Valhalla karoları (valhalla_tiles/)
├── zim/        # Türkçe Wikipedia ZIM (resimli)
├── modeller/   # GGUF dil modelleri (1–4 milyar parametre)
└── hayattayim.sqlite   # çalışma anında oluşur, KİŞİSEL VERİ
```

---

## 1. Harita — `harita/` (Aşama 2)

Kaynak: Geofabrik Türkiye çıkarımı (ODbL lisanslı, atıf zorunlu).

```bash
cd data/harita
curl -LO https://download.geofabrik.de/europe/turkey-latest.osm.pbf
```

PMTiles'a dönüştürme (Planetiler, Docker ile; Java kurmaya gerek yok):
```bash
docker run --rm -v "$PWD":/data ghcr.io/onthegomap/planetiler:latest \
  --osm-path=/data/turkey-latest.osm.pbf --output=/data/turkiye.pmtiles --download
```
- Çıktı: `turkiye.pmtiles`. Tarayıcıda MapLibre + `pmtiles` JS kütüphanesi ile açılır.
- Önizleme: <https://pmtiles.io> sayfasına dosyayı sürükleyip bırak (dosya yüklenmez, yerelde açılır).
- Acil noktalar (hastane, eczane…) için ayrıca `osmium tags-filter` ile ayrı bir küçük dosya çıkarıp SQLite'a aktarın.

## 2. Rota — `rota/` (Aşama 2)

Valhalla karolarını **bilgisayarda** üretin (Pi'de üretmek çok uzun sürer), sonra kopyalayın.
```bash
cp data/harita/turkey-latest.osm.pbf data/rota/
docker run --rm -v "$PWD/data/rota":/custom_files -p 8002:8002 ghcr.io/valhalla/valhalla-scripted:latest
# İlk çalıştırmada karolar üretilir (zaman alır). Bittiğinde test:
curl "http://localhost:8002/route" -d '{"locations":[{"lat":39.92,"lon":32.85},{"lat":39.94,"lon":32.86}],"costing":"pedestrian"}'
```
Sonra `docker/docker-compose.yml` içindeki `valhalla` servisini açın.

## 3. Wikipedia — `zim/` (Aşama 3)

Kaynak: <https://download.kiwix.org/zim/wikipedia/> → `wikipedia_tr_all_maxi_YYYY-MM.zim` (resimli).
Resimsiz ve çok daha küçük sürüm: `..._nopic_...`. Disk yetmezse onu kullanın.
```bash
cd data/zim && curl -LO https://download.kiwix.org/zim/wikipedia/wikipedia_tr_all_maxi_YYYY-MM.zim
```
Lisans: CC BY-SA → atıf sayfası.

## 4. Dil modelleri — `modeller/` (Aşama 2)

1–4 milyar parametreli, Türkçe'si iyi, **Q4_K_M** nicemlemeli GGUF modeller. 3–4 tanesini deneyin.
Hugging Face'te arayın ("<model adı> GGUF"). Örnek sınıflar: Qwen2.5 (1.5B / 3B), Gemma (2B / 4B), Llama 3.2 (1B / 3B).
```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli download <depo-adi> <dosya>.gguf --local-dir data/modeller
```
- Her modelin **lisansını** `docs/LISANSLAR.md`'ye yazın (bazılarının kullanım kısıtları var).
- Q4_K_M, 3B model ≈ 2 GB. Pi 5 8 GB'da 4B üstü zorlanır.

## 5. Hayattayım veritabanı

Uygulama çalışırken `data/hayattayim.sqlite` oluşur. **Kişisel veri:** git'e, e-postaya, buluta koymayın.
30 günden eski kayıtlar otomatik silinir.

## Pi'ye taşıma (D1)

Tüm `data/` klasörü NVMe SSD'ye kopyalanır (`rsync -avh --progress data/ pi:/srv/prepperdisk/data/`).
Kök dosya sistemi salt okunur olacağı için `data/` ayrı, yazılabilir bir bölümde durmalı.
