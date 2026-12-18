"""Minimalne funkcje dla przygotuj_dane.py i zbuduj_zadania.py (skopiowanych z testów szkolenia JS 2026_12, v2)."""
import json
from pathlib import Path

V2 = Path(__file__).resolve().parent  # katalog testy/: wejście dane_zewn/, wyjście dane/


def zapisz(plik, dane):
    tmp = Path(str(plik) + ".tmp")
    tmp.write_text(json.dumps(dane, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(plik)


def wczytaj(plik, domyslne=None):
    return json.loads(Path(plik).read_text(encoding="utf-8")) if Path(plik).exists() else domyslne
