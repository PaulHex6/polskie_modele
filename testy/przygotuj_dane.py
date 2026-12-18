"""Buduje dane v2 z pobranego Belebele (FLORES-200, przekład ludzki EN->PL). Uruchamiaj: python3 -I przygotuj_dane.py

Wejście (niezaufane, tylko json.loads): dane_zewn/belebele/{eng,pol}_Latn.jsonl
Wyjście: dane/korpus.json (unikalne akapity EN/PL), dane/belebele_proba.json (po 1 pytaniu na akapit, losowo, seed 2026).
"""
import json
import random
import unicodedata
from pathlib import Path

V2 = Path(__file__).resolve().parent
N_PROBA = 200


def wczytaj(jezyk):
    w = {}
    for linia in (V2 / "dane_zewn" / "belebele" / f"{jezyk}_Latn.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(linia)
        w[r["link"], int(r["question_number"])] = r
    return w


def nfc(s):
    return unicodedata.normalize("NFC", str(s)).strip()


en, pl = wczytaj("eng"), wczytaj("pol")
assert en.keys() == pl.keys() and len(en) == 900, (len(en), len(pl))
assert all(en[k]["correct_answer_num"] == pl[k]["correct_answer_num"] for k in en)

akapity = {}
for (link, _), r in sorted(en.items()):
    akapity.setdefault(link, {"id": f"a{len(akapity):03}", "zrodlo": link, "en": nfc(r["flores_passage"])})
for (link, _), r in pl.items():
    akapity[link]["pl"] = nfc(r["flores_passage"])
korpus = list(akapity.values())
(V2 / "dane" / "korpus.json").write_text(json.dumps(korpus, ensure_ascii=False, indent=1), encoding="utf-8")

los = random.Random(2026)
linki = sorted(akapity)
los.shuffle(linki)
proba = []
for link in linki[:N_PROBA]:
    nr = los.choice(sorted(q for l, q in en if l == link))
    e, p = en[link, nr], pl[link, nr]
    proba.append({"id": f"{akapity[link]['id']}q{nr}", "poprawna": "ABCD"[int(e["correct_answer_num"]) - 1],
                  **{j: {"akapit": nfc(r["flores_passage"]), "pytanie": nfc(r["question"]),
                         "opcje": [nfc(r[f"mc_answer{i}"]) for i in range(1, 5)]} for j, r in (("en", e), ("pl", p))}})
(V2 / "dane" / "belebele_proba.json").write_text(json.dumps(proba, ensure_ascii=False, indent=1), encoding="utf-8")
print("akapity:", len(korpus), "znaki EN/PL:", sum(len(a["en"]) for a in korpus), sum(len(a["pl"]) for a in korpus),
      "proba:", len(proba), "rozklad odpowiedzi:", {x: sum(q["poprawna"] == x for q in proba) for x in "ABCD"})
