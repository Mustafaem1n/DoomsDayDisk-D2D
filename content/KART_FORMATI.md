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
sekmeler: [kendine, baskasina]      # isteğe bağlı; yoksa tek akış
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

## Kendine
(Kişi kendi başına uyguluyorsa farklı olan adımlar)

## Başkasına
(Başkasına uygulanıyorsa farklı olan adımlar)

## Yapma
- Sık yapılan, zararlı hatalar

## Ne zaman yardım çağır
- ...
```

Arayüz her kartın altına otomatik ekler (dosyaya yazmayın):
> Bu cihaz tıbbi teşhis koymaz. 112'ye ulaşabiliyorsan önce ara.
> Kaynak: … · Kontrol eden: … (tarih) — ya da "TASLAK — kontrol edilmedi"

## 3. Yazım kuralları

- Cümle en fazla ~15 kelime. Halk dili; tıbbi terim gerekiyorsa parantezde açıkla.
- Her adım bir fiille başlar: "Bastır", "Kaldır", "Ara".
- Basit modda ekrana sığmalı: "Hemen yap" en fazla 7 adım.
- Çizim varsa `content/kartlar/<kategori>/gorseller/` altına; lisansı kaynaklara yaz (Risk R9).
- **Hayati kartlarda (ilk yardım) kaynak ve kontrol eden olmadan `durum: onayli` yapılmaz.**

## 4. Durum akışı

```
taslak  ──(ekip yazdı, kaynak eklendi)──▶  kontrolde  ──(hekim/eğitmen onayladı)──▶  onayli
```
Kontrole gönderilen kartların listesi ve geri bildirimler: `docs/toplantilar/` altında tutulsun.
