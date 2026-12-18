# Do poprawy

Modele, których pomiar na B200 nie przeszedł w partii 1 (18.12.2026). Każdy padł przed testami, koszt prób razem
0,13 USD. Poprawić przed kolejną partią (Paul, 18.12.2026: zapisać na przyszłość, nie naprawiać teraz).

| Model | Błąd | Przyczyna (hipoteza) | Poprawka do sprawdzenia |
|---|---|---|---|
| `speakleash/Bielik-4.5B-v3.0-Instruct` | `OSError: Repo id must be in the form 'repo_name' or 'namespace/repo_name': '/wagi/speakleash/...'` | któryś plik konfiguracji (np. `config.json` albo `tokenizer_config.json`) wskazuje nazwę repo zamiast ścieżki, więc transformers szuka go w sieci; wagi (9,5 GB) pobrały się poprawnie | obejrzeć pliki w Volume po pobraniu; ewentualnie `tokenizer=` jawnie albo `HF_HUB_OFFLINE=1`, żeby błąd wskazał plik |
| `CYFRAGOVPL/PLLuM-4B-instruct-2512` | `OSError: Can't load image processor` | architektura Gemma 3 z częścią obrazową; w repo brak plików procesora obrazu albo nie pasują do `WZORCE` pobierania | wczytać jako model tekstowy (`hf_overrides` z architekturą `Gemma3ForCausalLM`) albo dobrać pobieranie `preprocessor_config.json` |
| `cpral/Poziomka-Instruct-2026-10-20` | `ModelConfig: The repository ... contains custom code` | BailingMoeV2 z kodem w repo autora; vLLM wymaga `trust_remote_code=True` | tylko za zgodą Paula: uruchamia kod z repo w kontenerze Modal (bez sekretów, z dostępem do Volume z wagami) |
| `speakleash/Bielik-Minitron-7B-v3.0-Instruct` | pobieranie: 403 (bramka) | warunki na Hugging Face niezaakceptowane dla konta z tokenem w sekrecie Modal `hf-token` | Paul akceptuje warunki: https://huggingface.co/speakleash/Bielik-Minitron-7B-v3.0-Instruct |

Inne do poprawy:

- Modele bez szablonu czatu (Trurl 13B i 7B, Qra 13B i 7B, APT3 1B) testowane jako uzupełnianie tekstu; ich Belebele
  i zadania nie porównują się wprost z modelami czatowymi. Rozważyć prosty szablon instrukcji z karty modelu (Trurl:
  format Llama 2 chat) albo zostawić z oznaczeniem.
- PLLuM 8x7B: pierwszy start 832 s (rozgrzewka jąder mieszanki ekspertów 676 s), koszt 1,99 USD blisko limitu 15 min
  na model. Przy kolejnym pomiarze jądra są w cache; dla nowych modeli MoE podnieść limit albo rozgrzać osobno.
- `koszty.json` liczy czas od wywołania, z kolejką na kartę, więc koszt jest zawyżony; porównać z rachunkiem Modal
  z 18.12 (pokaże się 19.12).
- Myślenie włączone (Bielik v3.1, v3.2) i test 15 wymagają serwera vLLM w kontenerze; dziś tylko tryb offline bez myślenia.
