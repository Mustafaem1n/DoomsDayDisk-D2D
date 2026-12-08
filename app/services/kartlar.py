"""Kart servisi: content/kartlar/<kategori>/<ad>.md dosyalarını API olarak sunar.

  GET /api/kartlar?kategori=hayatta_kalma  -> kart listesi
  GET /api/kartlar/{kategori}/{ad}         -> tek kart (başlık alanları + Markdown gövde)

Format: content/KART_FORMATI.md
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

import yaml
from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["kartlar"])

KATEGORILER = {"ilk_yardim", "hayatta_kalma", "tamir"}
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


@router.get("")
def listele(kategori: Optional[str] = None):
    sonuc = []
    for k in tum_kartlar():
        if kategori and k.get("kategori") != kategori:
            continue
        kat, ad = k["id"].split("/", 1)
        sonuc.append({
            "kategori": kat,
            "ad": ad,
            "baslik": k["baslik"],
            "durum": k.get("durum", "taslak"),
            "hayati": bool(k.get("hayati")),
        })
    return sonuc


@router.get("/{kategori}/{ad}")
def getir(kategori: str, ad: str):
    if kategori not in KATEGORILER or not AD_KURALI.match(ad):
        raise HTTPException(404, "Kart bulunamadı")
    yol = _kok() / kategori / f"{ad}.md"
    if not yol.is_file():
        raise HTTPException(404, "Kart bulunamadı")
    return kart_oku(yol)