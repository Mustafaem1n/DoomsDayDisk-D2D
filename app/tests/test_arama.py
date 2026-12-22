import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import arama

istemci = TestClient(app)


def ara(q):
    r = istemci.get("/api/arama", params={"q": q})
    assert r.status_code == 200
    return r.json()


def adlar(q):
    return [k["ad"] for k in ara(q)]


def test_kanama_ilk_sirada_ciddi_kanama():
    """Aşama 1 kabul kriteri."""
    ilk = ara("kanama")[0]
    assert ilk["baslik"] == "Ciddi kanama"
    assert ilk["kategori"] == "ilk_yardim"


# Panikte yazılabilecek sorgular → ilk sırada beklenen kart(lar)
@pytest.mark.parametrize("sorgu, beklenen", [
    ("kan durmuyo", {"ciddi-kanama", "ciddi-kanama-kendine"}),
    ("KANIYOR", {"ciddi-kanama", "ciddi-kanama-kendine"}),
    ("elim kesildi", {"ciddi-kanama", "ciddi-kanama-kendine"}),
    ("nefes almıyor", {"cpr-yetiskin", "cpr-cocuk-bebek"}),
    ("nefes alamıyorum", {"hava-yolu-tikanmasi-kendine", "hava-yolu-tikanmasi"}),
    ("bebek nefes almıyor", {"cpr-cocuk-bebek"}),
    ("yandı", {"yanik", "yanik-kendine"}),
    ("yanik", {"yanik", "yanik-kendine"}),
    ("kirik", {"kirik-cikik", "kirik-cikik-kendine"}),
    ("gaz kokusu", {"gaz-kokusu"}),
    ("deprem", {"deprem-aninda"}),
    ("sel geldi", {"sel-aninda"}),
    ("yılan soktu", {"kene-yilan-akrep"}),
    ("ateş nasıl yakılır", {"ates-yakma"}),
    ("lastik", {"lastik-degistirme"}),
    ("telefon şarj", {"telefon-arac-sarj"}),
    ("soba zehirlenmesi", {"karbonmonoksit"}),
    ("su temizleme", {"su-aritma"}),
    ("şalter", {"elektrik-salter"}),
])
def test_ilk_sonuc_dogru_kart(sorgu, beklenen):
    assert adlar(sorgu)[0] in beklenen


@pytest.mark.parametrize("yanlis, beklenen", [
    ("turnkie", "ciddi-kanama"),
    ("depren", "deprem-aninda"),
    ("karbonmonoksid", "karbonmonoksit"),
])
def test_yazim_hatasi(yanlis, beklenen):
    assert beklenen in adlar(yanlis)[:2]


def test_yazarken_yarim_kelime():
    assert "ciddi-kanama" in adlar("kana")
    assert "deprem-aninda" in adlar("dep")


def test_buyuk_i_harfi():
    assert adlar("İP DÜĞÜM")[0] == "ip-dugum"
    assert adlar("YILAN")[0] == "kene-yilan-akrep"


def test_kendine_ve_baskasina_kartlari_ayirt_edilebiliyor():
    kimler = {k["kime"] for k in ara("kanama") if k["baslik"] == "Ciddi kanama"}
    assert kimler == {"kendine", "baskasina"}


def test_sonuc_alanlari():
    k = ara("kanama")[0]
    assert {"kategori", "ad", "baslik", "durum", "hayati", "kime", "ikon", "skor"} <= set(k)


def test_anlamsiz_ya_da_bos_sorgu():
    assert ara("asdfgh") == []
    assert ara("") == []
    assert ara("   ") == []
    assert ara("?!") == []


def test_yalnizca_govdede_gecen_kelime_sonuc_sayilmaz():
    """'hastane' birçok kartın metninde geçer ama hiçbiri hastane kartı değil."""
    assert ara("hastane") == []
    assert ara("hastahane") == []


@pytest.mark.parametrize("q", ['"', "kan*", "kan OR yanık", "baslik:kan", "NEAR(kan)", "kan'", "-kan", "(", "^kan"])
def test_ozel_karakterler_hata_vermiyor(q):
    ara(q)


def test_cok_uzun_sorgu_reddediliyor():
    assert istemci.get("/api/arama", params={"q": "a" * 201}).status_code == 422


def test_en_fazla_sonuc_sayisi():
    assert len(ara("su")) <= arama.EN_FAZLA


def test_kart_degisince_dizin_yenileniyor(tmp_path, monkeypatch):
    klasor = tmp_path / "kartlar" / "tamir"
    klasor.mkdir(parents=True)
    monkeypatch.setenv("CONTENT_DIR", str(tmp_path))
    kart = "---\nid: tamir/{0}\nbaslik: {1}\nkategori: tamir\n---\n\n## Hemen yap\n1. Dene.\n"
    (klasor / "musluk.md").write_text(kart.format("musluk", "Damlatan musluk"), encoding="utf-8")
    assert adlar("musluk") == ["musluk"]      # sözlük ve anahtar kelime olmadan da çalışır
    (klasor / "kilit.md").write_text(kart.format("kilit", "Sıkışan kilit"), encoding="utf-8")
    assert adlar("kilit") == ["kilit"]


@pytest.mark.parametrize("sorgu", ["kanıyor", "yandım", "kolum kırıldı", "boğuluyorum", "donuyorum"])
def test_ilk_yardimin_kendine_ve_baskasina_karti_birlikte_gelir(sorgu):
    """Yalnız yaralanan kişi, yalnızca başkasına uygulanan kartı görmemeli (ve tersi)."""
    s = ara(sorgu)
    assert s[0]["baslik"] == s[1]["baslik"]
    assert {s[0]["kime"], s[1]["kime"]} == {"kendine", "baskasina"}


def test_ilk_harfi_farkli_kelime_yazim_hatasi_sayilmaz():
    assert adlar("tanama") == []
