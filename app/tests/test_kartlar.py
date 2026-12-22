from fastapi.testclient import TestClient

from app.main import app

istemci = TestClient(app)


def test_liste_hayatta_kalma_kartlarini_iceriyor():
    r = istemci.get("/api/kartlar", params={"kategori": "hayatta_kalma"})
    assert r.status_code == 200
    kartlar = r.json()
    adlar = {k["ad"] for k in kartlar}
    assert "ates-yakma" in adlar
    assert len(adlar) == 15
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


def _cizimsiz_kart(tmp_path, monkeypatch):
    """Geçici içerik klasöründe çizimi ve ikonu olmayan tek bir kart."""
    klasor = tmp_path / "kartlar" / "ilk_yardim"
    klasor.mkdir(parents=True)
    (klasor / "cizimsiz.md").write_text(
        "---\nid: ilk_yardim/cizimsiz\nbaslik: Çizimsiz\nkategori: ilk_yardim\n---\n\n## Hemen yap\n1. Dene.\n",
        encoding="utf-8")
    monkeypatch.setenv("CONTENT_DIR", str(tmp_path))


def test_cizimi_olmayan_kartta_bos_liste(tmp_path, monkeypatch):
    _cizimsiz_kart(tmp_path, monkeypatch)
    j = istemci.get("/api/kartlar/ilk_yardim/cizimsiz").json()
    assert j["gorseller"] == []


def test_yiyecek_karti_bolum_cizimleri():
    j = istemci.get("/api/kartlar/hayatta_kalma/yiyecek-saklama").json()
    assert "## Kuru yiyeceği sakla" in j["govde"]
    assert {"uyari", "adim-7", "kuru-yiyecegi-sakla-1", "kuru-yiyecegi-sakla-5", "bunlari-at", "evde-elektrik-kesildiyse"} <= set(j["gorseller"])


def test_listede_ikon_bilgisi():
    kartlar = istemci.get("/api/kartlar", params={"kategori": "hayatta_kalma"}).json()
    assert all(k["ikon"] for k in kartlar)
    r = istemci.get("/api/kartlar/hayatta_kalma/ates-yakma/gorsel/ikon.svg")
    assert r.status_code == 200
    ilk = {k["ad"]: k for k in istemci.get("/api/kartlar", params={"kategori": "ilk_yardim"}).json()}
    assert ilk["ciddi-kanama"]["ikon"] is True


def test_ikonu_olmayan_kart_listede_false(tmp_path, monkeypatch):
    _cizimsiz_kart(tmp_path, monkeypatch)
    kartlar = istemci.get("/api/kartlar", params={"kategori": "ilk_yardim"}).json()
    assert [k["ikon"] for k in kartlar] == [False]


def test_ilk_yardim_kartlari_kime_alanini_tasiyor():
    kartlar = istemci.get("/api/kartlar", params={"kategori": "ilk_yardim"}).json()
    assert kartlar
    assert all(k["kime"] in ("kendine", "baskasina") for k in kartlar)


def test_kime_suzgeci():
    baskasina = {k["ad"] for k in istemci.get(
        "/api/kartlar", params={"kategori": "ilk_yardim", "kime": "baskasina"}).json()}
    assert {"ciddi-kanama", "cpr-yetiskin"} <= baskasina
    kendine = istemci.get("/api/kartlar", params={"kategori": "ilk_yardim", "kime": "kendine"}).json()
    assert all(k["kime"] == "kendine" for k in kendine)
    assert "ciddi-kanama-kendine" in {k["ad"] for k in kendine}
    assert not baskasina & {k["ad"] for k in kendine}


def test_gecersiz_kime_400():
    assert istemci.get("/api/kartlar", params={"kime": "herkese"}).status_code == 400


def test_ilk_yardim_kartlarinda_sekme_yok():
    """Kendine ve başkasına ayrı kartlar: kart içinde sekme bölümü kalmamalı."""
    for k in istemci.get("/api/kartlar", params={"kategori": "ilk_yardim"}).json():
        j = istemci.get(f"/api/kartlar/ilk_yardim/{k['ad']}").json()
        assert "sekmeler" not in j, k["ad"]
        basliklar = {s.strip() for s in j["govde"].split("\n") if s.startswith("## ")}
        assert not basliklar & {"## Kendine", "## Başkasına"}, k["ad"]
