"""Pobiera Belebele (facebook/belebele, CC BY-SA 4.0, bez bramki) po angielsku i po polsku do testy/dane_zewn/belebele/.

Dane testowe nie są w repo (autorzy FLORES+ proszą, by nie publikować tych tekstów otwarcie, bo trafiają do danych
treningowych). Odtworzenie: python3 pobierz_belebele.py && python3 -I przygotuj_dane.py && python3 zbuduj_zadania.py
Wynik: testy/dane/korpus.json, belebele_proba.json, otwarte_zadania.json (te same co w pomiarach z 18.12.2026).
"""
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

cel = Path(__file__).resolve().parent / "dane_zewn" / "belebele"
cel.mkdir(parents=True, exist_ok=True)
(cel.parent.parent / "dane").mkdir(exist_ok=True)
for jezyk in ("eng_Latn", "pol_Latn"):
    plik = hf_hub_download("facebook/belebele", f"data/{jezyk}.jsonl", repo_type="dataset")
    shutil.copy(plik, cel / f"{jezyk}.jsonl")
    print("pobrano", jezyk)
