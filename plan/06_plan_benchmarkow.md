# Etap 6: plan własnych benchmarków

Każdy model przechodzi ten sam zestaw: ta sama karta, ten sam silnik, ta sama precyzja, te same dane. Tylko wtedy
czasy, koszty i wyniki da się porównać w jednej tabeli. Pomiary ze szkolenia (Ollama, Q8, L4 albo procesor) zostają
w osobnych kolumnach, bo mają inne ustawienie; dwa Bieliki z tamtego testu mierzymy tu od nowa.

## Ustawienie

| | Wybór | Dlaczego |
|---|---|---|
| Karta | **B200 (192 GB)**, decyzja Paula 18.12.2026 | jedyna, na której mieszczą się wszystkie 27 modeli w BF16 (tabela niżej) |
| Silnik | vLLM, wagi BF16 z repo, temperatura 0, szablon czatu z repo | obsługuje wszystkie architektury z listy (Llama, Mistral, Mixtral, Gemma 3, BailingMoeV2), docs.vllm.ai 18.12.2026 |
| Kontekst | 8192 tokeny albo mniej, jeśli model ma mniej (Qra, Trurl, Polka 4096; APT3 2048) | ten sam limit dla wszystkich |
| Wagi | pobrane wcześniej do Modal Volume, kontenerem bez GPU | cold start mierzy ładowanie z Volume, nie pobieranie z Hugging Face; Modal: wagi w Volume skracają start z minut do sekund (modal.com/docs/guide/cold-start) |
| Ocena zadań otwartych | Claude Opus 5.5, na ślepo, w abonamencie | jak w testach szkolenia |

### Która karta mieści najwięcej modeli (BF16, wagi + pamięć na kontekst)

| Karta (Modal, 18.12.2026) | Pamięć | USD/h | Modele w BF16 | Nie wchodzą |
|---|---|---|---|---|
| B200 | 192 GB | 7,49 | 27 z 27 | – |
| H200 | 141 GB | 4,99 | 26 z 27 | Llama-PLLuM 70B (141 GB samych wag) |
| RTX PRO 6000 | 96 GB | 3,39 | 25 z 27 | j.w. i PLLuM 8x7B (93 GB wag, brak miejsca na kontekst) |
| H100 | 80 GB | 4,29 | 25 z 27 | j.w. |
| A100 80 GB | 80 GB | 2,69 | 25 z 27 | j.w. |
| L40S | 48 GB | 1,99 | 25 z 27 | j.w. (największy z pozostałych: Qra 13B, 26 GB) |

Wniosek: jedna karta dla wszystkich = B200. Jeśli wystarczy 25 modeli, A100 80 GB daje te same 25 za 63% ceny H100,
ale wolniej; H100 jest standardem, z którym łatwiej porównać wyniki z innych źródeł.

## Co mierzymy (pola strony)

Operacyjne, na wybranej karcie:

| Pole | Jednostka | Jak |
|---|---|---|
| Cold start | s | od wywołania funkcji Modal do pierwszego tokenu: start kontenera, ładowanie wag z Volume, start vLLM, pierwszy token; 2 świeże kontenery, mediana |
| Wagi BF16 | GB | z etapu 2 (pliki repo) |
| Pamięć karty po załadowaniu | GB | `nvidia-smi` po starcie vLLM, przy tym samym limicie kontekstu |
| Pierwszy token (TTFT) | ms | prompt 2000 tokenów, 1 strumień |
| Generowanie, 1 strumień | tokeny/s | 256 tokenów odpowiedzi |
| Przepustowość, 32 strumienie | tokeny/s | 32 równoległe zapytania po 256 tokenów |
| Koszt 1 mln tokenów wyjścia | USD | cena karty za godzinę / (przepustowość × 3600) × 1 000 000 |
| Koszt strony tekstu po polsku | USD za 1000 stron | jak wyżej, z tokenami polskiego tekstu na stronę (1800 znaków) z pomiaru Q1 |
| Koszt całego testu modelu | USD | czas karty × cena, sprawdzony w rachunku Modal |

Jakość i język (te same dane co na szkoleniu):

| Test | Co | Koszt |
|---|---|---|
| Q1 Tokeny | PL i EN na 488 akapitach Belebele/FLORES, tokenizerem modelu | sekundy karty |
| Q2 Belebele | 150 pytań po PL i EN, 1 pytanie na zapytanie, odpowiedź literą | ok. 1 min karty |
| Q3 Zadania po polsku | 30 zadań (streszczenie, tłumaczenie, gramatyka), ocena Opusa: treść i polszczyzna 0–2 | ok. 1 min karty + Opus |

## Kolejność

1. Pilot na 2 modelach: Bielik 11B v3.2 (tokenizer Mistrala) i Bielik-PL 11B v3.0 (APT4). Sprawdza czas i koszt na model,
   zanim puścimy resztę. Koszt: ok. 2 USD.
2. Pozostałe modele do 13 mld parametrów (23).
3. PLLuM 8x7B i Llama-PLLuM 70B na końcu (najdłuższy start, najdroższe).
4. Q1 dla wszystkich od razu (bez karty).

## Budżet (szacunek przed pilotem)

Założenie: model do 13 mld ok. 7 min karty (cold start 1–3 min, Q2–Q3 ok. 3 min, pomiary szybkości ok. 2 min); 8x7B ok. 10 min;
70B ok. 20 min. Pilot zastąpi założenie zmierzonym czasem.

| Wariant | Karta | Szacunek |
|---|---|---|
| Wszystkie 27 na jednej karcie | B200 | 25 × 7 min + 10 + 20 min ≈ 3,4 h ≈ **26 USD** |
| 25 na H100, dwa duże na B200 | H100 + B200 | 25 × 7 min na H100 ≈ 12,5 USD + 30 min B200 ≈ 3,7 USD ≈ **16 USD** (czasy dużych nieporównywalne) |
| 25 na A100 80 GB, dwa duże na B200 | A100 + B200 | ≈ 8 + 3,7 ≈ **12 USD** (wolniejsze czasy) |

Dodatkowo: pobranie wag (ok. 800 GB) kontenerem bez GPU, szacunkowo poniżej 1 USD; przechowywanie Volume według cennika
Modal (do sprawdzenia przed startem); ocena Opusa w abonamencie. Limit Modal w grudniu: 30 USD, zostało 21,89 USD (18.12).

## Kalibracja do darmowego kredytu Modal (Paul, 18.12.2026)

Testy mieszczą się w darmowym kredycie: 30 USD na miesiąc, 18.12 zostało 21,89 USD. Modal pokazuje zużycie dnia
dopiero następnego dnia, a 18.12 działały też inne zadania (wideo), więc budżet testów w grudniu to 14 USD.
Skrypt (`testy/modal_pomiar.py --budzet`) przed każdym modelem sprawdza: wydane + najgorszy przypadek (limit funkcji
15 min na B200, ok. 2,1 USD z procesorem i pamięcią) mieści się w budżecie, inaczej staje. Koszt liczony z całego czasu
kontenera, więc raczej zawyżony.

Kolejność partiami, nie wszystko naraz:
1. Pilot: 2 Bieliki 11B (budżet 3 USD). Daje prawdziwy koszt modelu.
2. Grudzień, do 14 USD łącznie: modele do 13 mld parametrów od najnowszych, ile się zmieści.
3. Styczeń (nowy kredyt od 1.01): reszta, na końcu PLLuM 8x7B i Llama-PLLuM 70B.

Wszystkie polecenia i dane testów po polsku piszemy z polskimi znakami. Test „bez ogonków” (Q4) i liczenie tokenów
tekstu bez ogonków odpadły 18.12.2026 (Paul); wyniki z pilota zostają w surowych plikach, strona ich nie pokazuje.

## Ryzyka

- PLLuM 12B nc 2507: dostęp ograniczony, bez wag nie zmierzymy.
- Modele bazowe (Qra) nie mają szablonu czatu: Q2 i Q3 w formie uzupełniania tekstu, oznaczone na stronie.
- Poziomka: repo ma 65,9 GB plików przy 4,1 mld parametrów (kilka checkpointów); przed testem ustalić właściwy checkpoint.
- Wyniki Q3 ocenia jeden sędzia (Opus); przy ocenie modeli Anthropic mógłby faworyzować swoje, tu ocenia tylko modele polskie.
