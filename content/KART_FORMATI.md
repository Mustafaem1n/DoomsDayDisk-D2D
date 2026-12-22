# Kart formatı (taslak — Aşama 0'da kararlaştırılacak)

Her kart **bir Markdown dosyasıdır**: üstte YAML başlık, altta gövde.
Dosya adı: küçük harf, Türkçe karaktersiz, tireli → `ciddi-kanama.md`

## 1. YAML başlık

```yaml
---
id: ilk_yardim/ciddi-kanama        # kategori/dosya-adi, benzersiz
baslik: Ciddi kanama
kategori: ilk_yardim                # ilk_yardim | hayatta_kalma | tamir
hayati: true                        # true → asistan YALNIZCA bu kartı açar, dil modeli özetlemez
anahtar_kelimeler: [kanama, kan, yaralanma, kesik]
es_anlamlilar: [kan kaybı, kan akıyor]
kime: baskasina                     # yalnızca ilk_yardim: kendine | baskasina (aşağıya bakın)
kaynaklar:
  - ad: "Kaynak adı"
    url: "https://..."
    lisans: "..."                   # kamu malı, CC BY-SA, izinli...
    erisim_tarihi: 2026-12-10
kontrol_eden: null                  # "Dr. Ad Soyad (unvan)" — kontrol edilince doldurulur
kontrol_tarihi: null
durum: taslak                       # taslak | kontrolde | onayli
surum: 1
---
```

## 2. Gövde bölümleri (bu sırayla)

```markdown
> [!UYARI]
> En önemli tek cümle. (ör. "112'yi ara.")

## Hemen yap
1. Kısa, emir kipinde adımlar. Bir adımda bir iş.
2. ...

## Yardım ederken
(İsteğe bağlı: yalnızca yardım edenin bilmesi gerekenler — başkasına kartlarında)

## Yapma
- Sık yapılan, zararlı hatalar

## Ne zaman yardım çağır
- ...
```

Arayüz her kartın altına otomatik ekler (dosyaya yazmayın):
> Bu cihaz tıbbi teşhis koymaz. 112'ye ulaşabiliyorsan önce ara.
> Kaynak: … · Kontrol eden: … (tarih) — ya da "TASLAK — kontrol edilmedi"

## 2a. İlk yardım: kendine ve başkasına ayrı kartlar

Kendi kanamasını durduran kişiyle başkasının kanamasını durduran kişi aynı adımları uygulayamaz.
Bu yüzden ilk yardım kartları **kime uygulandığına göre ayrı yazılır**; kart içinde sekme yoktur.

- `kime: baskasina` → yardım edene göre yazılır. Dosya adı konunun adıdır: `ciddi-kanama.md`.
- `kime: kendine` → kişinin kendi başına uygulayacağı adımlar. Dosya adı `-kendine` ile biter: `ciddi-kanama-kendine.md`.
- İki kartın `baslik` alanı aynı olabilir; arayüz ve arama ayrımı `kime` ile gösterir.
- Kendine uygulanamayan konuların (kalp masajı, bilinç kaybı) yalnızca başkasına kartı olur.
- Basit modda ana sayfadaki İlk yardım kutusu ikiye bölünür: **Kendime** | **Başkasına** (yine 3 dokunuş: kutucuk → liste → kart).
- API: `GET /api/kartlar?kategori=ilk_yardim&kime=kendine`.

## 3. Yazım kuralları

- Cümle en fazla ~15 kelime. Halk dili; tıbbi terim gerekiyorsa parantezde açıkla.
- Her adım bir fiille başlar: "Bastır", "Kaldır", "Ara".
- Basit mod, iki noktadan önceki fiili büyük yazar; sonraki ilk cümleyi kalın, kalan cümleleri kısa madde olarak gösterir. En önemli bilgiyi ilk cümleye koyun.
- Basit modda ekrana sığmalı: "Hemen yap" en fazla 7 adım.
- Çizim varsa `content/kartlar/<kategori>/gorseller/` altına; dışarıdan alınan görselin lisansını kaynaklara yaz (Risk R9).

## 3a. Çizimler

Basit mod kartı ekran ekran gösterir: önce uyarı, sonra her adım ayrı bir kart, en sonda liste bölümleri.
Her ekranın üstünde bir SVG çizim olabilir:

```
content/kartlar/<kategori>/gorseller/<kart-adı>/
  uyari.svg            uyarı kutusu
  adim-1.svg …         "Hemen yap" bölümünün adımları
  <bolum>-1.svg …      başka numaralı bölümün adımları (ör. kaynatamiyorsan-camasir-suyuyla-2.svg)
  <bolum>.svg          madde işaretli bölümün tek çizimi (ör. disaridaysan.svg)
```
`<bolum>` = bölüm başlığının küçük harfli, Türkçe karaktersiz, tireli hali. Çizimi olmayan ekran yalnızca yazıyla görünür.

- Ekip çizimleri `tools/gorsel_uret.py` ile üretilir: `python3 tools/gorsel_uret.py`. SVG'leri elle değil, bu dosyadan düzeltin.
  Elle kurulmuş birkaç büyük sahne `tools/gorsel_ozel.py` içindedir. `tools/kadraj.json` sahneyi çerçeveye oturtan ölçek ve
  kaydırmayı tutar; bir sahnenin yerleşimini değiştirirseniz o satırı güncelleyin ya da silin (kaydı olmayan çizim 1:1 basılır).
- **Çizim dili** her kartta aynıdır; yeni çizim de buna uyar:
  - Zemin rengi bölümü gösterir: ilk yardım kırmızı, hayatta kalma yeşil, tamir sarı. Uyarı ekranı her bölümde kırmızıdır.
  - Mavi ok = hareket. Kırmızı halka ya da çarpı = yapma. Yeşil tik = doğru. Koyu, iki uçlu çizgi = ölçü.
  - Yardım eden yeşil, yaralı gri giyer; kendine uygulanan kartta kişinin kendisi gridir.
  - Çizimde tek bir iş öne çıkar. İçine yalnızca ölçü, süre ve ayırt edici ad yazılır (ör. "5–7 cm"); kart metni tekrarlanmaz.
- **Çizim yalnızca kartta yazanı gösterir.** Kart metni değişirse çizimi de gözden geçirin; çizimler de metin gibi kontrol edilir.
- **Hayati kartlarda (ilk yardım) kaynak ve kontrol eden olmadan `durum: onayli` yapılmaz.**

## 4. Durum akışı

```
taslak  ──(ekip yazdı, kaynak eklendi)──▶  kontrolde  ──(hekim/eğitmen onayladı)──▶  onayli
```
Kontrole gönderilen kartların listesi ve geri bildirimler: `docs/toplantilar/` altında tutulsun.
