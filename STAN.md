# Stan prac

| Etap | Stan | Uwagi |
|---|---|---|
| 1. Lista modeli | zrobione 18.12 | 27 modeli do porównania, 5 wyłączonych z powodem; tokenizer i data ogłoszenia ręcznie; Poziomka = `cpral/Poziomka-Instruct-2026-10-20` |
| 2. Metadane | zrobione 18.12 | 25 z 27 configów z oficjalnych repo (Paul zaakceptował warunki 18.12). Bielik Minitron 7B v3.0: nadal 403, config z kopii `cpral/...-ungated` (nieoficjalnej); PLLuM 12B nc 2507: dostęp ograniczony, bez configu; Poziomka: 65,9 GB plików przy 4,1 mld parametrów, sprawdzić, który checkpoint |
| 3. Benchmarki publiczne | zrobione 18.12 | 69 pól (Open PL 0/5-shot, Medyczny, EQ-Bench, MT-Bench, CPTUB, PLCC, INCLUDE, Belebele, FLORES, karty), wyniki dla 21 z 27; brak dla PLLuM 2512 instruct, Trurl 13B, Poziomki; rozbieżności źródeł jako osobne pola (`braki` w pliku) |
| 4. Nasze pomiary | import 18.12 | ze szkolenia: Bielik 4.5B v3 i 11B v3.2 (+ Claude Sonnet 5.5 jako odniesienie); inne ustawienia sprzętu niż etap 6 |
| 5. Strona | zrobione 18.12 | `strona/polskie_modele.html`: tabela (filtry, sortowanie, wybór kolumn), karta modelu, porównanie 2–4 modeli; zakładki Metoda i Wyniki 16–17.12. Nie wgrana do galerii |
| 6. Plan i pomiary | partia 1 zrobiona 18.12: 22 modele | B200 (Paul, 18.12), partiami w darmowym kredycie Modal: grudzień do 14 USD, reszta w styczniu; skrypt `testy/modal_pomiar.py` |

## Dziennik

- 18.12.2026: projekt założony. Punkt wyjścia: lista 29 modeli z badania 18.12 (`dane/00_badanie_1812.json`, opisowa,
  nieporównywalna) i strona `onepager_v4.html` z galerii szkolenia.
- 18.12.2026: Paul: porównanie ma mieć cold start, rozmiary, ceny i czasy na jednej karcie, która mieści najwięcej modeli (np. H100). Ceny Modal 18.12: B200 192 GB 7,49 USD/h, H200 141 GB 4,99, H100 80 GB 4,29, RTX PRO 6000 96 GB 3,39, A100 80 GB 2,69, L40S 48 GB 1,99, L4 24 GB 0,74 (modal.com/pricing).
- 18.12.2026: strona wgrana do galerii szkolenia (pozycja `tokeny-pl-en-dzien2`, tytuł „Polskie modele”). Pilot B200: Bielik 11B v3.2 i Bielik-PL 11B v3.0.
- 18.12.2026: pilot B200 udany (Bielik 11B v3.2 0,52 USD z jednorazową kompilacją, Bielik-PL 11B 0,19, Bielik 1.5B 0,20); same testy ok. 7 s, koszt = cold start. Partia 1: pozostałe 23 modele, testy podstawowe, budżet łączny 14 USD. Wagi usuwane z Volume po teście (Volume: 1 TiB/mies. za darmo, potem 0,09 USD/GiB).
- 18.12.2026 (16:20): partia 1 zakończona, 22 modele na B200 + ocena Opusa, wgrane do galerii. Wydane łącznie 8,07 USD (z pilotem i nieudaną próbą). Do naprawy: Bielik 4.5B (vLLM bierze ścieżkę za repo), PLLuM 4B (procesor obrazu Gemma 3), Poziomka (wymaga trust_remote_code, czeka na zgodę Paula), Minitron 7B (bramka HF). Bez szablonu czatu: Trurl 13B/7B, Qra 13B/7B, APT3 1B (tryb uzupełniania).
- 18.12.2026: błędy 4 modeli i inne poprawki zapisane w `bugs.md` (Paul: na przyszłość, nie teraz). W notatkach szkolenia JS 2026_12 (`prowadzacy/wnioski.md`, druga edycja) wpis: pokazać ten katalog i wyniki sali na następnym szkoleniu (M7).
- 18.12.2026: surowe logi Modal (pilot, partia 1, oceny) usunięte z historii gita przed pierwszym wysłaniem (zawierały nazwę konta Modal); przy tym przepisanie historii skasowało je też z dysku. Wyniki JSON są całe, wnioski z logów są w `bugs.md` i tutaj. Logi od teraz poza gitem (`.gitignore`).
- 18.12.2026: repo na GitHubie, prywatne: https://github.com/PaulHex6/polskie_modele. Upublicznienie po zgodzie Paula; przed tym sprawdzić licencje Belebele i FLORES-200 i dopisać atrybucję (README).
- 18.12.2026, przed upublicznieniem repo i Pages (Paul rozważa): karta FLORES+ (CC BY-SA 4.0, z bramką) prosi „Please do not redistribute this file publicly, unless you protect it from automatic scraping” i nie używać do treningu. W repo są `testy/dane/korpus.json` (488 akapitów FLORES EN/PL), `belebele_proba.json` (Belebele, tag CC BY-SA 4.0, karta nieprzeczytana do końca) i `otwarte_zadania.json` (akapity FLORES w poleceniach). Przed public: usunąć je z repo i z historii, dodać skrypt, który pobiera je z Hugging Face po akceptacji warunków, w README cytowania (NLLB Team 2022/2024, Flores-101, Belebele). Strona (Pages) tych tekstów nie zawiera; sprawdzić to jeszcze raz przed włączeniem.
- 18.12.2026: repo publiczne (https://github.com/PaulHex6/polskie_modele), strona na GitHub Pages: https://paulhex6.github.io/polskie_modele/ (wejście `index.html` przekierowuje do `strona/`). Przed upublicznieniem dane testowe (FLORES/Belebele) usunięte z repo i z historii, odtwarzane skryptami z `testy/` (sprawdzone bajt w bajt). GitHub może jeszcze przez jakiś czas trzymać stare commity dostępne tylko po pełnym identyfikatorze.
