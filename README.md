# Polskie modele językowe: katalog, karty modeli i benchmarki

Katalog modeli budowanych dla polskiego (Bielik, PLLuM, Trurl, Qra, Polka, APT3, Poziomka) z kartą każdego modelu,
benchmarkami publicznymi i własnymi pomiarami na jednej karcie (B200, vLLM, BF16): cold start, pierwszy token,
tokeny na sekundę, koszt 1 mln tokenów, tokeny polskiego tekstu wobec angielskiego, Belebele PL i EN, 30 zadań po polsku
z oceną Claude Opus.

![Strona: wykresy jakości i kosztu, tokeny polskiego tekstu, czas startu, wersje Bielika i początek tabeli modeli](docs/zrzut_strona.png)

- Strona: `strona/polskie_modele.html` (jeden plik: wykresy jakości i kosztu, filtry, sortowanie, karta modelu, porównanie modeli obok siebie).
- Jak działa projekt, etapy i zasady danych: `AGENTS.md`. Stan prac: `STAN.md`. Do poprawy: `bugs.md`.
- Dane: `dane/01–04`, plan pomiarów: `plan/`, skrypty pomiaru i oceny: `testy/`.

Dane testowe w `testy/dane/` pochodzą z Belebele i FLORES-200 (Meta); przed upublicznieniem repo sprawdzić ich licencje
i dopisać atrybucję.
