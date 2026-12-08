# Kayıtlı NMEA dosyaları

`gpsfake` ile oynatılacak GPS kayıtları buraya konur (`*.nmea`, küçük dosyalar, git'e girebilir).

Önerilen senaryolar:
- `ankara_kizilay_sabit.nmea` — sabit konum, iyi sinyal
- `ankara_yuruyus.nmea` — 10 dakikalık yürüyüş (rota testi için)
- `soguk_baslangic.nmea` — ilk 60 sn konum yok, sonra fix (arayüzün "konum aranıyor" durumu)

Kayıt üretme yolları:
- Telefonda bir NMEA kayıt uygulamasıyla gerçek yürüyüş kaydı
- GPX dosyasından dönüştürme: `gpsbabel -i gpx -f yol.gpx -o nmea -F yol.nmea`

Oynatma (konteyner içinde, Aşama 1):
```bash
apt-get install -y gpsd gpsd-clients
gpsfake -c 0.5 drivers/gps/sim/kayitlar/ankara_yuruyus.nmea
```
