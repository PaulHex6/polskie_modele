# Stan prac

| Etap | Stan | Uwagi |
|---|---|---|
| 1. Lista modeli | zrobione 18.12 | 27 modeli do porównania, 5 wyłączonych z powodem |
| 2. Metadane | zrobione 18.12 | 25 z 27 configów z oficjalnych repo (Paul zaakceptował warunki 18.12). Bielik Minitron 7B v3.0: nadal 403, config z kopii `cpral/...-ungated` (nieoficjalnej); PLLuM 12B nc 2507: dostęp ograniczony, bez configu; Poziomka: 65,9 GB plików przy 4,1 mld parametrów, sprawdzić, który checkpoint |
| 3. Benchmarki publiczne | w toku | agent zbiera z leaderboardów i kart |
| 4. Nasze pomiary | do zrobienia | |
| 5. Strona | do zrobienia | zakładka główna „Polskie modele”, dalej „Wyniki 16–17.12” i „Bez polskich znaków” ze szkolenia |
| 6. Plan własnych benchmarków | do zrobienia | |

## Dziennik

- 18.12.2026: projekt założony. Punkt wyjścia: lista 29 modeli z badania 18.12 (`dane/00_badanie_1812.json`, opisowa,
  nieporównywalna) i strona `onepager_v4.html` z galerii szkolenia.
- 18.12.2026: Paul: porównanie ma mieć cold start, rozmiary, ceny i czasy na jednej karcie, która mieści najwięcej modeli (np. H100). Ceny Modal 18.12: B200 192 GB 7,49 USD/h, H200 141 GB 4,99, H100 80 GB 4,29, RTX PRO 6000 96 GB 3,39, A100 80 GB 2,69, L40S 48 GB 1,99, L4 24 GB 0,74 (modal.com/pricing).
