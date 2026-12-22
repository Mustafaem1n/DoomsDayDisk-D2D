"""Türkçe arama: kartlar üzerinde SQLite FTS5.

  GET /api/arama?q=kan durmuyo  -> en iyi eşleşen kartlar (kart listesiyle aynı alanlar + skor)

Türkçe toleransları:
  - Karakter katlama: ı→i, İ→i, ş→s, ğ→g, ü→u, ö→o, ç→c (hem dizinde hem sorguda)
  - Yarım kelime ve ek: "kana" → kanama, "zehirlenmesi" → zehirlenme
  - Yazım hatası: "turnkie" → turnike (yalnızca kelime başka türlü bulunamazsa)
  - Eş anlamlılar: kartın kendi alanları + content/sozluk/es_anlamlilar.yaml
  - İlk yardımda kendine ve başkasına kartı birlikte gelir

Yalnızca gövdede geçen kelime tek başına sonuç getirmez: "hastane" birçok ilk yardım kartında
geçer ama hiçbiri "hastane nerede" sorusunun cevabı değildir. Gövde yalnızca sıralamaya yardım eder.

Dizin bellektedir; kart ya da sözlük dosyası değişince kendiliğinden yenilenir.
"""
from __future__ import annotations

import os
import re
import sqlite3
import threading
from pathlib import Path

import yaml
from fastapi import APIRouter, Query

from app.services import kartlar

router = APIRouter(tags=["arama"])

EN_FAZLA = 8                     # dönen en çok kart
AGIRLIK = "10.0, 8.0, 6.0"       # bm25 sütun ağırlıkları: başlık, anahtar kelimeler, eş anlamlılar
ESIK = 0.35                      # en iyi sonucun bu oranının altında kalan kart gösterilmez
KATLA = str.maketrans("ıİIşŞğĞüÜöÖçÇâÂîÎûÛ", "iiissgguuooccaaiiuu")
# Tek başına anlam taşımayan kelimeler sıralamayı bozmasın
DOLGU = {"bir", "ve", "ile", "icin", "ne", "nasil", "ben", "bana", "cok", "mi", "mu", "de", "da", "yapilir", "yapmali"}


def katla(metin: str) -> str:
    """Küçük harf + Türkçe karakterlerin yalın hali."""
    return metin.translate(KATLA).lower()


def kelimeler(metin: str) -> list:
    return [k for k in re.findall(r"[a-z0-9]+", katla(metin)) if len(k) > 1]


def _uzaklik(a: str, b: str, sinir: int) -> int:
    """Harf düzeltme uzaklığı (ekle, sil, değiştir, yan yana iki harfi takas et). Sınırı aşınca sinir + 1."""
    if abs(len(a) - len(b)) > sinir:
        return sinir + 1
    onceki2, onceki = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        satir = [i]
        for j, y in enumerate(b, 1):
            d = min(onceki[j] + 1, satir[j - 1] + 1, onceki[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                d = min(d, onceki2[j - 2] + 1)
            satir.append(d)
        if min(satir) > sinir:
            return sinir + 1
        onceki2, onceki = onceki, satir
    return onceki[-1]


def _kok_benzerligi(a: str, b: str) -> float:
    """Ek farkı: en az 4 harf ve kısa olanın dörtte üçü baştan aynıysa, uzun kelimeye göre ortak oran; yoksa 0."""
    n = len(os.path.commonprefix([a, b]))
    return n / max(len(a), len(b)) if n >= 4 and n >= min(len(a), len(b)) * 0.75 else 0


class Dizin:
    def __init__(self, kart_listesi: list, sozluk: dict):
        self.kartlar = kart_listesi
        self.kilit = threading.Lock()    # tek bellek içi bağlantı, istekler farklı iş parçacıklarında
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.execute("CREATE VIRTUAL TABLE kart USING fts5(baslik, anahtar, es)")
        self.db.execute("CREATE VIRTUAL TABLE govde USING fts5(metin)")
        self.ifadeler, self.sozcukler = [], set()
        for i, k in enumerate(kart_listesi):
            anahtar = [str(x) for x in k.get("anahtar_kelimeler") or []]
            es = [str(x) for x in k.get("es_anlamlilar") or []]
            alanlar = [" ".join(kelimeler(x)) for x in (k["baslik"], " ".join(anahtar), " ".join(es))]
            govde = re.sub(r"<!--.*?-->", " ", k["govde"], flags=re.S)     # kaynak notları aranmaz
            self.db.execute("INSERT INTO kart(rowid, baslik, anahtar, es) VALUES (?,?,?,?)", (i, *alanlar))
            self.db.execute("INSERT INTO govde(rowid, metin) VALUES (?,?)", (i, " ".join(kelimeler(govde))))
            self.ifadeler.append([" ".join(kelimeler(x)) for x in [k["baslik"], *anahtar, *es]])
            self.sozcukler.update(" ".join(alanlar).split())
        # sözlük: eş anlamlı ifade → ana kelimeler
        self.sozluk = {}
        for ana, liste in sozluk.items():
            for es_ifade in liste or []:
                self.sozluk.setdefault(" ".join(kelimeler(str(es_ifade))), set()).update(kelimeler(str(ana)))

    def _adaylar(self, kelime: str) -> dict:
        """Sorgu kelimesinin dizindeki karşılıkları: {sözcük: benzerlik}."""
        bulunan = {}
        for s in self.sozcukler:
            if s == kelime:
                bulunan[s] = 1.0
            elif len(kelime) > 2 and s.startswith(kelime):
                bulunan[s] = 0.8
            elif _kok_benzerligi(s, kelime):
                bulunan[s] = round(0.8 * _kok_benzerligi(s, kelime), 2)
        if not bulunan and len(kelime) >= 5:
            sinir = 1 if len(kelime) < 8 else 2
            uzaklik = {s: _uzaklik(kelime, s, sinir) for s in self.sozcukler if s[0] == kelime[0]}
            en_az = min(uzaklik.values(), default=sinir + 1)
            if en_az <= sinir:
                bulunan = {s: 0.6 for s, u in uzaklik.items() if u == en_az}
        return bulunan

    def _puanla(self, tablo: str, adaylar: dict) -> dict:
        """{kart no: puan}; kartta geçen en iyi karşılığın puanı sayılır."""
        agirlik = f", {AGIRLIK}" if tablo == "kart" else ""
        puan = {}
        for benzerlik in set(adaylar.values()):
            # sözcükler yalnızca a-z0-9 içerir ve tırnaklıdır: FTS5 söz dizimine karışamaz
            sorgu = " OR ".join(f'"{s}"' for s, b in adaylar.items() if b == benzerlik)
            for no, p in self.db.execute(
                    f"SELECT rowid, -bm25({tablo}{agirlik}) FROM {tablo} WHERE {tablo} MATCH ?", (sorgu,)):
                puan[no] = max(puan.get(no, 0), p * benzerlik)
        return puan

    def ara(self, q: str) -> list:
        """[(kart, skor)] — en iyi eşleşme önce."""
        hepsi = kelimeler(q)
        sorgu = [k for k in hepsi if k not in DOLGU] or hepsi
        if not sorgu:
            return []
        ifade = " ".join(hepsi)
        toplam, bulunan = {}, {}
        with self.kilit:
            for k in sorgu:
                adaylar = self._adaylar(k)
                for no, p in self._puanla("kart", adaylar).items():
                    toplam[no] = toplam.get(no, 0) + p
                    bulunan[no] = bulunan.get(no, 0) + 1
            ek = set()
            for es_ifade, ana in self.sozluk.items():
                if f" {es_ifade} " in f" {ifade} ":
                    ek |= ana
            for no, p in self._puanla("kart", {k: 0.6 for k in ek - set(sorgu)}).items():
                toplam[no] = toplam.get(no, 0) + p
            govde = self._puanla("govde", {k: 1.0 for k in sorgu})
        sonuc = []
        for no, p in toplam.items():
            p += 0.3 * govde.get(no, 0)
            p *= 0.4 + 0.6 * bulunan.get(no, 0) / len(sorgu)      # bütün kelimeleri karşılayan öne geçer
            if len(ifade) > 3:
                if ifade in self.ifadeler[no]:
                    p *= 2
                elif any(f" {x}".find(f" {ifade}") >= 0 for x in self.ifadeler[no]):
                    p *= 1.6
            sonuc.append((self.kartlar[no], round(p, 3)))
        # eşitlikte hayati kart önce
        sonuc.sort(key=lambda x: (-x[1], not x[0].get("hayati"), x[0]["id"]))
        sonuc = [x for x in sonuc if x[1] >= sonuc[0][1] * ESIK]
        return self._eslerini_ekle(sonuc)[:EN_FAZLA]

    def _eslerini_ekle(self, sonuc: list) -> list:
        """İlk yardımda kendine / başkasına kartı çifttir: biri bulunduysa diğeri hemen altında gösterilir.
        Yalnız yaralanan kişi "kanıyor" yazınca yalnızca başkasına uygulanan kartı görmemeli."""
        cikti, eklenen = [], set()
        for kart, skor in sonuc:
            if kart["id"] in eklenen:
                continue
            cift = [(kart, skor)] + [(k, skor) for k in self.kartlar
                                     if kart.get("kime") and k["baslik"] == kart["baslik"] and k["id"] != kart["id"]]
            cikti += cift
            eklenen.update(k["id"] for k, _ in cift)
        return cikti


_dizin, _imza, _kilit = None, None, threading.Lock()


def dizin() -> Dizin:
    """Güncel dizin; dosyalar değiştiyse yeniden kurulur."""
    global _dizin, _imza
    kok = Path(os.environ.get("CONTENT_DIR", "content"))
    sozluk_yolu = kok / "sozluk" / "es_anlamlilar.yaml"
    dosyalar = sorted(kok.glob("kartlar/*/*.md")) + ([sozluk_yolu] if sozluk_yolu.is_file() else [])
    imza = tuple((str(d), d.stat().st_mtime_ns) for d in dosyalar)
    with _kilit:
        if imza != _imza:
            sozluk = yaml.safe_load(sozluk_yolu.read_text(encoding="utf-8")) if sozluk_yolu.is_file() else {}
            _dizin, _imza = Dizin(kartlar.tum_kartlar(), sozluk or {}), imza
        return _dizin


@router.get("")
def ara(q: str = Query("", max_length=200)):
    return [{**kartlar.ozet(k), "skor": skor} for k, skor in dizin().ara(q)]
