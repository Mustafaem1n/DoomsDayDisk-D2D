# app/services/ — Servisler

Her dosya bir servis. Şu an yalnızca **ne yapacaklarını anlatan taslaklar**. Her servis bir FastAPI
`APIRouter` olarak yazılıp [../main.py](../main.py) içinde `include_router` ile eklenecek.

| Dosya | Aşama | Bağımlılık | Kabul kriteri |
|---|---|---|---|
| [kartlar.py](kartlar.py) | 1 | `content/kartlar/` | 30 kart listeleniyor ve açılıyor |
| [arama.py](arama.py) | 1 | SQLite FTS5, eş anlamlılar | "kanama" → "Ciddi kanama" ilk sırada |
| [harita.py](harita.py) | 2 | `data/harita/*.pmtiles`, sürücü `gps` | En yakın 5 hastane + mesafe |
| [rota.py](rota.py) | 2 | Valhalla servisi | "ankara'ya nasıl giderim" çalışıyor |
| [asistan.py](asistan.py) | 2 | arama + llama.cpp | 3 yöntem `eval/` ile ölçülebiliyor |
| [ilaclar.py](ilaclar.py) | 3 | `content/ilaclar/` | "parol" → parasetamol, doz yok |
| [wikipedia.py](wikipedia.py) | 3 | kiwix-serve | Asistan bulamazsa Wikipedia'ya bakıyor |
| [hayattayim.py](hayattayim.py) | 3 | SQLite | Tam adla arama, silme kodu, 30 gün |

## Yeni servis eklerken şablon

```python
from fastapi import APIRouter
router = APIRouter(tags=["arama"])

@router.get("")
def ara(q: str):
    ...
```

```python
# main.py
from app.services import arama
app.include_router(arama.router, prefix="/api/arama")
```

Her servis için `app/tests/test_<servis>.py` yazın; `make test` ile çalışır.
