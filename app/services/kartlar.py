"""Kart servisi: content/kartlar/<kategori>/<ad>.md dosyalarını API olarak sunar.

  GET /api/kartlar?kategori=hayatta_kalma  -> kart listesi (ikon: liste karosunun çizimi var mı)
  GET /api/kartlar?kategori=ilk_yardim&kime=kendine -> yalnızca kendine uygulanan ilk yardım kartları
  GET /api/kartlar/{kategori}/{ad}         -> tek kart (başlık alanları + Markdown gövde + çizim listesi)
  GET /api/kartlar/{kategori}/{ad}/gorsel/{anahtar}.svg -> kartın çizimi

Çizimler: content/kartlar/<kategori>/gorseller/<ad>/<anahtar>.svg (tools/gorsel_uret.py üretir)

Format: content/KART_FORMATI.md
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

import yaml
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(tags=["kartlar"])

KATEGORILER = {"ilk_yardim", "hayatta_kalma", "tamir"}
KIMLER = {"kendine", "baskasina"}   # ilk yardım kartı kime uygulanır (YAML: kime)
AD_KURALI = re.compile(r"^[a-z0-9-]+$")


def _kok() -> Path:
    """Kartların bulunduğu klasör."""
    return Path(os.environ.get("CONTENT_DIR", "content")) / "kartlar"


def kart_oku(yol: Path) -> dict:
    """Bir .md dosyasını okur: YAML başlık + gövde."""
    metin = yol.read_text(encoding="utf-8")
    if not metin.startswith("---"):
        raise ValueError(f"{yol}: YAML başlık yok")
    _, baslik_yaml, govde = metin.split("---", 2)
    kart = yaml.safe_load(baslik_yaml) or {}
    kart["govde"] = govde.strip()
    return kart


def tum_kartlar() -> list:
    """Bütün kartlar; şablon ve README hariç."""
    kartlar = []
    for yol in sorted(_kok().glob("*/*.md")):
        if yol.name.startswith("_") or yol.name == "README.md":
            continue
        kartlar.append(kart_oku(yol))
    return kartlar


def ozet(k: dict) -> dict:
    """Kartın listede ve arama sonucunda görünen alanları."""
    kat, ad = k["id"].split("/", 1)
    return {
        "kategori": kat,
        "ad": ad,
        "baslik": k["baslik"],
        "durum": k.get("durum", "taslak"),
        "hayati": bool(k.get("hayati")),
        "kime": k.get("kime"),
        "ikon": (_kok() / kat / "gorseller" / ad / "ikon.svg").is_file(),
    }


@router.get("")
def listele(kategori: Optional[str] = None, kime: Optional[str] = None):
    if kime is not None and kime not in KIMLER:
        raise HTTPException(400, "kime: kendine ya da baskasina olmalı")
    sonuc = []
    for k in tum_kartlar():
        if kategori and k.get("kategori") != kategori:
            continue
        if kime and k.get("kime") != kime:
            continue
        sonuc.append(ozet(k))
    return sonuc


@router.get("/{kategori}/{ad}")
def getir(kategori: str, ad: str):
    if kategori not in KATEGORILER or not AD_KURALI.match(ad):
        raise HTTPException(404, "Kart bulunamadı")
    yol = _kok() / kategori / f"{ad}.md"
    if not yol.is_file():
        raise HTTPException(404, "Kart bulunamadı")
    kart = kart_oku(yol)
    klasor = _kok() / kategori / "gorseller" / ad
    kart["gorseller"] = sorted(p.stem for p in klasor.glob("*.svg")) if klasor.is_dir() else []
    return kart


@router.get("/{kategori}/{ad}/gorsel/{dosya}")
def gorsel(kategori: str, ad: str, dosya: str):
    anahtar = dosya[:-4] if dosya.endswith(".svg") else ""
    if kategori not in KATEGORILER or not AD_KURALI.match(ad) or not AD_KURALI.match(anahtar):
        raise HTTPException(404, "Çizim bulunamadı")
    yol = _kok() / kategori / "gorseller" / ad / dosya
    if not yol.is_file():
        raise HTTPException(404, "Çizim bulunamadı")
    return FileResponse(yol, media_type="image/svg+xml")