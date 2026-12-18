# Polskie modele językowe: katalog, karty modeli i benchmarki

Katalog modeli budowanych dla polskiego (Bielik, PLLuM, Trurl, Qra, Polka, APT3, Poziomka) z kartą każdego modelu,
benchmarkami publicznymi i własnymi pomiarami na jednej karcie (B200, vLLM, BF16): cold start, pierwszy token,
tokeny na sekundę, koszt 1 mln tokenów, tokeny polskiego tekstu wobec angielskiego, Belebele PL i EN, 30 zadań po polsku
z oceną Claude Opus.

**Strona: [paulhex6.github.io/polskie_modele](https://paulhex6.github.io/polskie_modele/)**

[![Strona: wykresy jakości i kosztu, tokeny polskiego tekstu, czas startu, wersje Bielika i początek tabeli modeli](docs/zrzut_strona.png)](https://paulhex6.github.io/polskie_modele/)

- Strona: `strona/polskie_modele.html` (jeden plik: wykresy jakości i kosztu, filtry, sortowanie, karta modelu, porównanie modeli obok siebie).
- Jak działa projekt, etapy i zasady danych: `AGENTS.md`. Stan prac: `STAN.md`. Do poprawy: `bugs.md`.
- Dane: `dane/01–04`, plan pomiarów: `plan/`, skrypty pomiaru i oceny: `testy/`.

## Dane testowe

Teksty testów nie są w repo: autorzy FLORES+ proszą, by nie publikować ich otwarcie, bo trafiają do danych treningowych
modeli. Odtworzysz je skryptami z `testy/` (te same pliki co w pomiarach z 18.12.2026, sprawdzone bajt w bajt):

```
cd testy
python3 pobierz_belebele.py          # facebook/belebele z Hugging Face, eng_Latn i pol_Latn
python3 -I przygotuj_dane.py         # dane/korpus.json (488 akapitów EN/PL), dane/belebele_proba.json (200 pytań)
python3 zbuduj_zadania.py            # dane/otwarte_zadania.json (30 zadań po polsku)
```

Źródła (CC BY-SA 4.0): Belebele, L. Bandarkar i in., „The Belebele Benchmark: a Parallel Reading Comprehension Dataset
in 122 Language Variants” (2023, arXiv:2308.16884); akapity pochodzą z FLORES-200, NLLB Team, „No Language Left Behind:
Scaling Human-Centered Machine Translation” (2022, arXiv:2207.04672). Wyniki benchmarków publicznych w `dane/03_benchmarki.json`
mają przy każdej wartości adres źródła.

## Licencja

MIT (plik `LICENSE`): skrypty, strona i nasze wyniki pomiarów. Dane zewnętrzne zachowują licencje źródeł: Belebele
i FLORES-200 CC BY-SA 4.0 (nie są w repo), wyniki benchmarków publicznych w `dane/03_benchmarki.json` z adresem źródła
przy każdej wartości.
