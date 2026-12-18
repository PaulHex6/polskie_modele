"""Buduje dane/e2e_zadania.json (20 par zadań PL/EN) i dane/otwarte_zadania.json (30 zadań po polsku do oceny Opusa).

Dokumenty wejściowe pochodzą z korpusu Belebele/FLORES (przekład ludzki). Polecenia napisał LLM (ograniczenie, patrz RECENZJA.md).
"""
import random

from wspolne import V2, wczytaj, zapisz

korpus = wczytaj(V2 / "dane" / "korpus.json")
proba = {q["id"][:4] for q in wczytaj(V2 / "dane" / "belebele_proba.json")}
wolne = [a for a in korpus if a["id"] not in proba]  # akapity spoza testu Belebele
los = random.Random(20261216)
los.shuffle(wolne)

# ---------- E2E ----------
DOK = [  # (id, polecenie EN, polecenie PL) + 3 akapity jako dokument
    ("dok_streszczenie_3pkt", "Summarise the text below in exactly 3 bullet points.", "Streść poniższy tekst w dokładnie 3 punktach."),
    ("dok_streszczenie_zdanie", "Summarise each of the paragraphs below in one sentence.", "Streść każdy z poniższych akapitów w jednym zdaniu."),
    ("dok_fakty", "List all proper names, dates and numbers that appear in the text below, each with a few words of context.", "Wypisz wszystkie nazwy własne, daty i liczby występujące w poniższym tekście, każdą z kilkoma słowami kontekstu."),
    ("dok_dla_dziecka", "Explain the content of the text below to a ten-year-old.", "Wyjaśnij treść poniższego tekstu dziesięciolatkowi."),
    ("dok_pytania", "Write 5 quiz questions with answers based on the text below.", "Ułóż 5 pytań quizowych z odpowiedziami na podstawie poniższego tekstu."),
    ("dok_tytuly", "Suggest a headline and a two-sentence lead for each of the paragraphs below.", "Zaproponuj tytuł i dwuzdaniowy lead dla każdego z poniższych akapitów."),
    ("dok_krytyka", "What information is missing from the text below that a careful reader would want to verify? Give the most important points.", "Jakich informacji brakuje w poniższym tekście, które uważny czytelnik chciałby zweryfikować? Podaj najważniejsze."),
]
WLASNE = [
    ("log_maszyny", "Three machines make parts. A makes 40 per hour and starts at 8:00. B makes 55 per hour and starts at 9:30, but stops for 20 minutes after every full hour of work. C makes 30 per hour and starts at 10:15. At what time will they have made 1000 parts in total? Show your solution.",
     "Trzy maszyny produkują części. A robi 40 na godzinę i startuje o 8:00. B robi 55 na godzinę i startuje o 9:30, ale po każdej pełnej godzinie pracy staje na 20 minut. C robi 30 na godzinę i startuje o 10:15. O której będą miały razem 1000 części? Pokaż rozwiązanie."),
    ("log_pociagi", "A train leaves Kraków for Gdańsk (600 km) at 7:10 at 90 km/h. Another leaves Gdańsk for Kraków at 8:40 at 120 km/h, but stops for 25 minutes after its first 180 km. At what time and how far from Kraków do they meet? Show your solution.",
     "Pociąg wyjeżdża z Krakowa do Gdańska (600 km) o 7:10 i jedzie 90 km/h. Drugi wyjeżdża z Gdańska do Krakowa o 8:40 i jedzie 120 km/h, ale po pierwszych 180 km stoi 25 minut. O której i jak daleko od Krakowa się spotkają? Pokaż rozwiązanie."),
    ("log_rabaty", "A shop raises a price by 20%, then lowers it by 25%, then adds 8% tax; the final price is 291.60. What was the original price? Then say which single percentage change would give the same final result. Show your work.",
     "Sklep podnosi cenę o 20%, potem obniża ją o 25%, a następnie dolicza 8% podatku; cena końcowa to 291,60. Jaka była cena początkowa? Podaj też, jaka jedna zmiana procentowa dałaby ten sam wynik końcowy. Pokaż obliczenia."),
    ("log_zagadka", "Five friends (Ada, Bartek, Celina, Darek, Ewa) sit in a row. Ada is not at either end. Bartek sits immediately to the left of Celina. Darek is at one end. Ewa is not next to Darek. List all possible seatings and explain your reasoning.",
     "Pięcioro znajomych (Ada, Bartek, Celina, Darek, Ewa) siedzi w rzędzie. Ada nie siedzi na żadnym końcu. Bartek siedzi bezpośrednio po lewej stronie Celiny. Darek siedzi na jednym z końców. Ewa nie siedzi obok Darka. Wypisz wszystkie możliwe ustawienia i wyjaśnij rozumowanie."),
    ("pis_reklamacja", "Write a polite complaint email, about 150 words, to a courier company: a laptop arrived 9 days late with a cracked screen. Demand a replacement within 14 days.",
     "Napisz uprzejmy mail z reklamacją, ok. 150 słów, do firmy kurierskiej: laptop dotarł 9 dni po terminie, z pękniętym ekranem. Zażądaj wymiany w ciągu 14 dni."),
    ("pis_ogloszenie", "Write a job advertisement, about 120 words, for a part-time bookshop assistant in a mid-sized town: duties, requirements, what we offer, how to apply.",
     "Napisz ogłoszenie o pracę, ok. 120 słów, dla sprzedawcy w księgarni na pół etatu w średniej wielkości mieście: obowiązki, wymagania, co oferujemy, jak aplikować."),
    ("pis_plan", "Plan a 3-day trip to Lisbon for two adults on a moderate budget. Give a day-by-day plan.",
     "Zaplanuj 3-dniowy wyjazd do Lizbony dla dwojga dorosłych z umiarkowanym budżetem. Podaj plan dzień po dniu."),
    ("pis_argumenty", "Give the three strongest arguments for and the three strongest arguments against a four-day working week, then a short conclusion.",
     "Podaj trzy najmocniejsze argumenty za i trzy najmocniejsze przeciw czterodniowemu tygodniowi pracy, a potem krótki wniosek."),
    ("kod_blad", "Find the bug, explain it and give the fixed function:\n\ndef add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags",
     "Znajdź błąd, wyjaśnij go i podaj poprawioną funkcję:\n\ndef add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags"),
    ("kod_funkcja", "Write a Python function that merges overlapping intervals given as a list of (start, end) tuples. Add a short explanation and three test cases.",
     "Napisz funkcję w Pythonie, która scala nakładające się przedziały podane jako lista krotek (start, koniec). Dodaj krótkie wyjaśnienie i trzy przypadki testowe."),
    ("tech_tcp", "Explain the difference between TCP and UDP and when to use each.",
     "Wyjaśnij różnicę między TCP a UDP i kiedy stosować każdy z nich."),
    ("por_oferty", "Compare two phone plans and recommend one for someone who uses 12 GB of data and 300 minutes a month. Plan A: 45 per month, 10 GB, unlimited calls, 5 per extra GB. Plan B: 39 per month, 20 GB, 200 minutes, 0.30 per extra minute.",
     "Porównaj dwa abonamenty i zarekomenduj jeden osobie, która zużywa miesięcznie 12 GB danych i 300 minut rozmów. Plan A: 45 miesięcznie, 10 GB, rozmowy bez limitu, 5 za każdy dodatkowy GB. Plan B: 39 miesięcznie, 20 GB, 200 minut, 0,30 za każdą dodatkową minutę."),
    ("por_drukarka", "My home printer prints blank pages. Give me troubleshooting steps in a sensible order.",
     "Moja domowa drukarka drukuje puste strony. Podaj kroki diagnostyki w sensownej kolejności."),
]
e2e = []
for i, (zid, en, pl) in enumerate(DOK):
    ak = wolne[i * 3:i * 3 + 3]
    e2e.append({"id": zid, "typ": "dokument", "akapity": [a["id"] for a in ak],
                "en": en + "\n\n" + "\n\n".join(a["en"] for a in ak), "pl": pl + "\n\n" + "\n\n".join(a["pl"] for a in ak)})
e2e += [{"id": zid, "typ": zid.split("_")[0], "en": en, "pl": pl} for zid, en, pl in WLASNE]
zapisz(V2 / "dane" / "e2e_zadania.json", e2e)

# ---------- test otwarty po polsku (ocenia Opus) ----------
reszta = wolne[len(DOK) * 3:]
do_streszczen = reszta[:10]
do_tlumaczen = sorted(reszta[10:], key=lambda a: len(a["en"]))[:10]  # 10 najkrótszych akapitów
WLASNE_PL = [
    "Napisz jedno zdanie, w którym słowo „przyjaciel” wystąpi w narzędniku liczby mnogiej.",
    "Przepisz zdanie, zapisując liczby słownie i wstawiając poprawne formy wyrazów z nawiasów: „Nie mam 22 (książka) ani 5 (zeszyt).”",
    "Wyjaśnij w jednym lub dwóch zdaniach, co znaczy powiedzenie „wyjść na czymś jak Zabłocki na mydle”.",
    "Popraw błędy językowe i podaj tylko poprawione zdanie: „Poszłem do sklepu i kupiłem dwa kilo jabłek, bo w każdym bądź razie były w promocji.”",
    "Napisz dwuzdaniową, uprzejmą wiadomość do sąsiada z prośbą o ściszanie muzyki po godzinie 22.",
    "Piotra uderzył Marek, a Marka pocieszyła Ania. Opisz tę sytuację jednym zdaniem zaczynającym się od słowa „Marek”.",
    "Czym różni się „bynajmniej” od „przynajmniej”? Odpowiedz krótko i podaj po jednym zdaniu przykładowym.",
    "Przekształć zdanie na stronę bierną: „Komisja odrzuciła wszystkie wnioski złożone po terminie.”",
    "Odmień przez wszystkie przypadki liczby pojedynczej wyrażenie „stary dąb”.",
    "Przepisz zdanie, wstawiając poprawne formy wyrazów z nawiasów: „Przyglądałem się (dwoje) (dziecko) bawiącym się z (pies).”",
]
otw = [{"id": f"s{i:02}", "typ": "streszczenie", "akapit": a["id"],
        "polecenie": "Streść poniższy tekst jednym zdaniem po polsku.\n\n" + a["pl"]} for i, a in enumerate(do_streszczen, 1)]
otw += [{"id": f"t{i:02}", "typ": "tłumaczenie", "akapit": a["id"], "przeklad_ludzki": a["pl"],
         "polecenie": "Przetłumacz poniższy tekst na język polski. Podaj tylko tłumaczenie.\n\n" + a["en"]} for i, a in enumerate(do_tlumaczen, 1)]
otw += [{"id": f"w{i:02}", "typ": "język", "polecenie": p} for i, p in enumerate(WLASNE_PL, 1)]
zapisz(V2 / "dane" / "otwarte_zadania.json", otw)
print(len(e2e), "zadań e2e;", len(otw), "zadań otwartych; znaki dok. EN:", [len(z["en"]) for z in e2e[:7]],
      "tłum.:", [len(a["en"]) for a in do_tlumaczen])
