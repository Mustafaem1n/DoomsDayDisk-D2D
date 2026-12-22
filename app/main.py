"""Prepper Disk TR — sanal cihaz arka ucu.

Çalıştırma:  make up   (Docker)   ya da   make dev   (yerel)
API belgesi: http://localhost/docs
"""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from drivers import hw_mode, surucu_al

SURUM = "0.0.1"
WEB = Path(__file__).parent / "web"

class UTF8JSONResponse(JSONResponse):
    """charset belirtilmezse Safari Türkçe karakterleri bozuk gösteriyor."""
    media_type = "application/json; charset=utf-8"


app = FastAPI(title="Prepper Disk TR", version=SURUM, default_response_class=UTF8JSONResponse)


# ------------------------------------------------------------------ Genel
@app.get("/api/saglik")
def saglik():
    return {"durum": "ok", "surum": SURUM, "hw_mode": hw_mode()}


@app.get("/api/durum")
def durum():
    """Cihaz durum çubuğu için: konum + güç."""
    return {
        "konum": asdict(surucu_al("gps").konum()),
        "guc": asdict(surucu_al("guc").durum()),
    }


# ------------------------------------------------------------------ Yalnızca sim
def _sim_gerekli():
    if hw_mode() != "sim":
        raise HTTPException(404, "Yalnızca HW_MODE=sim iken kullanılabilir")


@app.post("/api/sim/guc/{senaryo}")
def sim_guc(senaryo: str):
    _sim_gerekli()
    try:
        surucu_al("guc").ayarla(senaryo)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return asdict(surucu_al("guc").durum())


@app.post("/api/sim/gps")
def sim_gps(enlem: float, boylam: float):
    _sim_gerekli()
    surucu_al("gps").ayarla(enlem, boylam)
    return asdict(surucu_al("gps").konum())


@app.post("/api/sim/tus/{tus}")
def sim_tus(tus: str, uzun: bool = False):
    _sim_gerekli()
    try:
        olay = surucu_al("tuslar").bas(tus, "uzun_bas" if uzun else "bas")
    except ValueError as e:
        raise HTTPException(400, str(e))
    return asdict(olay)


# ------------------------------------------------------------------ Servisler
from app.services import arama, kartlar  # noqa: E402

app.include_router(kartlar.router, prefix="/api/kartlar")
app.include_router(arama.router, prefix="/api/arama")


# ------------------------------------------------------------------ Arayüz
# API yolları yukarıda tanımlandığı için önceliklidir; geri kalan her şey statik.
app.mount("/basit", StaticFiles(directory=WEB / "basit", html=True), name="basit")
app.mount("/", StaticFiles(directory=WEB / "tam", html=True), name="tam")
