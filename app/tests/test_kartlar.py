from fastapi.testclient import TestClient

from app.main import app

istemci = TestClient(app)


def test_liste_hayatta_kalma_kartlarini_iceriyor():
    r = istemci.get("/api/kartlar", params={"kategori": "hayatta_kalma"})
    assert r.status_code == 200
    kartlar = r.json()
    adlar = {k["ad"] for k in kartlar}
    assert "ates-yakma" in adlar
    assert len(adlar) == 10
    assert all(k["kategori"] == "hayatta_kalma" for k in kartlar)


def test_sablon_ve_readme_listelenmiyor():
    adlar = {k["ad"] for k in istemci.get("/api/kartlar").json()}
    assert "_sablon" not in adlar
    assert "README" not in adlar


def test_kart_aciliyor():
    r = istemci.get("/api/kartlar/hayatta_kalma/ates-yakma")
    assert r.status_code == 200
    j = r.json()
    assert j["baslik"]
    assert "## Hemen yap" in j["govde"]
    assert j["kaynaklar"]


def test_yanit_utf8_olarak_isaretli():
    r = istemci.get("/api/kartlar")
    assert "charset=utf-8" in r.headers["content-type"]


def test_olmayan_kart_404():
    assert istemci.get("/api/kartlar/hayatta_kalma/yok-boyle-kart").status_code == 404
    assert istemci.get("/api/kartlar/baska/ates-yakma").status_code == 404


def test_kart_cizimlerini_listeliyor():
    j = istemci.get("/api/kartlar/hayatta_kalma/ates-yakma").json()
    assert "uyari" in j["gorseller"]
    assert "adim-1" in j["gorseller"]


def test_cizim_sunuluyor():
    r = istemci.get("/api/kartlar/hayatta_kalma/ates-yakma/gorsel/adim-1.svg")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/svg+xml")
    assert r.text.startswith("<svg")


def test_olmayan_ya_da_gecersiz_cizim_404():
    assert istemci.get("/api/kartlar/hayatta_kalma/ates-yakma/gorsel/yok.svg").status_code == 404
    assert istemci.get("/api/kartlar/hayatta_kalma/ates-yakma/gorsel/..%2F..%2Fates-yakma.md").status_code == 404
    assert istemci.get("/api/kartlar/hayatta_kalma/ates-yakma/gorsel/adim-1.png").status_code == 404


def test_cizimi_olmayan_kartta_bos_liste():
    j = istemci.get("/api/kartlar/ilk_yardim/ciddi-kanama").json()
    assert j["gorseller"] == []
