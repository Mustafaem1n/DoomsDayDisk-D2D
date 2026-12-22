import re

from fastapi.testclient import TestClient

from app.main import app

istemci = TestClient(app)


def test_saglik():
    r = istemci.get("/api/saglik")
    assert r.status_code == 200
    assert r.json()["durum"] == "ok"


def test_durum_konum_ve_guc_donuyor():
    j = istemci.get("/api/durum").json()
    assert j["konum"]["sabit"] is True
    assert j["guc"]["kablo_bagli"] in (True, False)


def test_kablo_cekildi_senaryosu():
    j = istemci.post("/api/sim/guc/kablo_cekildi").json()
    assert j["kablo_bagli"] is False
    assert 0 <= j["kapanmaya_kalan_sn"] <= 15
    istemci.post("/api/sim/guc/adaptor")


def test_ana_sayfalar_aciliyor():
    assert istemci.get("/").status_code == 200
    assert istemci.get("/basit/").status_code == 200


def test_arayuzler_dis_kaynak_kullanmiyor():
    """Cihaz internetsiz: sayfalar dışarıdan font, betik ya da görsel istememeli."""
    for yol in ("/", "/basit/"):
        assert not re.search(r"""(?:src|href)=["'](?:https?:)?//|url\(["']?https?:|@import""", istemci.get(yol).text)
