"""Etap 4 (część B200): wyniki z testy/wyniki/<model>.json (i ocena Opusa z testy/wyniki/ocena/<model>.json) do
dane/04_nasze_pomiary.json, sekcja "b200". Pola pochodne:
  usd_1m          = cena kontenera za godzinę / (przepustowość 32 strumieni x 3600) x 1 000 000
  usd_1000_stron  = koszt wygenerowania 1000 stron po polsku (1800 znaków) przy tej przepustowości i tokenach PL z Q1
Użycie: python3 04_import_testow.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WYN = ROOT / "testy" / "wyniki"
CENA_H = 7.49 + 8 * 0.0472 + 64 * 0.0080   # B200 + 8 rdzeni + 64 GiB, modal.com/pricing 18.12.2026 (ok. 8,38 USD/h)
korpus = json.loads((ROOT / "testy" / "dane" / "korpus.json").read_text(encoding="utf-8"))
znaki_pl = sum(len(a["pl"]) for a in korpus)

p4 = ROOT / "dane" / "04_nasze_pomiary.json"
D = json.loads(p4.read_text(encoding="utf-8"))
D["b200"] = {"opis": f"Pomiary na B200 w Modal, vLLM, BF16, temperatura 0, bez trybu myślenia. Cena kontenera {CENA_H:.2f} USD/h. Skrypt testy/modal_pomiar.py.", "modele": {}}
for f in sorted(WYN.glob("*__*.json")):
    W = json.loads(f.read_text(encoding="utf-8"))
    repo = f.stem.replace("__", "/", 1)
    q1, q2 = W["q1"], W["q2"]
    tpc = q1["pl"] / znaki_pl
    usd_1m = CENA_H / (W["tok_s_32"] * 3600) * 1e6
    r = {"cold_start": W["cold_start_s"], "ladowanie": W["ladowanie_s"], "ttft": W["ttft_ms"], "ttft_krotki": W.get("ttft_krotki_ms"),
         "prefill_tok_s": W.get("prefill_tok_s"), "tok_s": W["tok_s"], "tpot_ms": W.get("tpot_ms"), "odp_300_s": W.get("odp_300_s"), "tok_s_32": W["tok_s_32"],
         "usd_1m": round(usd_1m, 2), "usd_1000_stron": round(1800 * tpc * 1000 / 1e6 * usd_1m, 2), "usd_test": W["usd"],
         "pl_do_en": round(q1["pl"] / q1["en"], 2), "bez_do_pl": round(q1["bez"] / q1["pl"], 2),
         "tokeny_pl_100_slow": round(q1["pl"] / q1["slow_en"] * 100), "tokeny_en_100_slow": round(q1["en"] / q1["slow_en"] * 100),
         "belebele_en": round(q2["en"]["trafne"] / q2["en"]["n"] * 100, 1), "belebele_pl": round(q2["pl"]["trafne"] / q2["pl"]["n"] * 100, 1),
         "vllm": W.get("vllm"), "max_len": W.get("max_len"), "czat": W.get("czat")}
    oc = WYN / "ocena" / f.name
    if oc.exists():
        O = json.loads(oc.read_text(encoding="utf-8"))
        r.update({k: O[k] for k in ("q3_tresc", "q3_polszczyzna", "q4_bez_z", "q4_bez_bez", "q4_bez_z_ogonki", "q4_bez_bez_ogonki") if k in O})
    D["b200"]["modele"][repo] = r
    print(repo, r)
p4.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
