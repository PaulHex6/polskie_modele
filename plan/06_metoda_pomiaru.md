# Metoda pomiaru

Każdy model przechodzi ten sam zestaw: karta B200 (192 GB) w Modal, vLLM 0.35 w BF16, temperatura 0, bez trybu
myślenia, kontekst 8192 tokeny (mniej, gdy model ma mniej). Szablon czatu z repo modelu; model bez szablonu testujemy
jako uzupełnianie tekstu i oznaczamy na stronie. Wagi pobiera kontener bez GPU do Modal Volume, po teście są usuwane.
Polecenia i dane testów po polsku piszemy z polskimi znakami. Skrypt: `testy/modal_pomiar.py`, ocena: `testy/ocena_opus.py`.

## Dlaczego B200

Tylko na niej mieszczą się wszystkie modele w BF16 (wagi i pamięć na kontekst). Ceny Modal z 18.12.2026.

| Karta | Pamięć | USD/h | Modele w BF16 |
|---|---|---|---|
| B200 | 192 GB | 7,49 | 27 z 27 |
| H200 | 141 GB | 4,99 | 26 (bez Llama-PLLuM 70B) |
| H100, A100 80 GB, RTX PRO 6000 | 80–96 GB | 2,69–4,29 | 25 (bez 70B i PLLuM 8x7B) |

## Co mierzymy

| Pole | Jak |
|---|---|
| Cold start | od wywołania do pierwszego tokenu: start kontenera, wagi z Volume, start vLLM |
| TTFT | pierwszy token: krótka prośba oraz prompt 2000 tokenów |
| Prefill | tokeny promptu na sekundę przy prompcie 2000 tokenów |
| tok/s, TPOT | generowanie 256 tokenów w 1 strumieniu; czas na token |
| Odpowiedź 300 tokenów | krótka prośba, 300 tokenów odpowiedzi, w sekundach |
| Przepustowość ×32 | 32 równoległe zapytania po 256 tokenów |
| USD za 1 mln tokenów, za 1000 stron | cena kontenera / przepustowość ×32; strona = 1800 znaków polskiego tekstu |
| Tokeny PL/EN | ta sama treść po polsku i angielsku, 488 akapitów FLORES, tokenizer modelu |
| Belebele PL i EN | 150 pytań w każdym języku, jedno na zapytanie, litera wymuszona schematem JSON |
| Zadania po polsku | 30 zadań (streszczenie, tłumaczenie, gramatyka), Opus ocenia treść i polszczyznę 0–2 |

## Koszt (18.12.2026)

22 modele za 8,07 USD, razem z pilotem i nieudaną pierwszą próbą. Model do 13 mld parametrów: ok. 0,20 USD (start
60–110 s, same testy kilka sekund). Llama-PLLuM 70B: 0,60 USD. PLLuM 8x7B: 1,99 USD przez pierwszy start mieszanki
ekspertów. Koszt liczony z czasu kontenera, więc raczej zawyżony; skrypt pilnuje łącznego budżetu (`--budzet`).

Testy dodatkowe: `plan/07_testy_dodatkowe.md`. Znane problemy: `bugs.md`.
