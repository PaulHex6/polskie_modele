"""Etap 6: nasze pomiary na jednej karcie (B200, Modal), vLLM, BF16. Plan: plan/06_plan_benchmarkow.md.

  modal run testy/modal_pomiar.py --modele "speakleash/Bielik-11B-v3.2-Instruct,speakleash/Bielik-PL-11B-v3.0-Instruct" --budzet 3

Dla każdego modelu: (1) wagi do Volume "polskie-modele-wagi" kontenerem bez GPU (raz), (2) jedna funkcja na B200 mierzy
cold start (od wywołania do pierwszego tokenu, wagi z Volume), pierwszy token przy prompcie ok. 2000 tokenów, generowanie
1 strumienia i 32 strumieni, oraz testy: Q1 tokeny (488 akapitów EN/PL/bez ogonków), Q2 Belebele 150 x EN/PL (jedno
pytanie na zapytanie, odpowiedź wymuszona schematem JSON jak na szkoleniu), Q3 30 zadań po polsku, Q4 10 streszczeń bez
ogonków. Odpowiedzi Q3/Q4 ocenia potem Opus (testy/ocena_opus.py), poza Modal.

Budżet: koszt = czas funkcji GPU x cena B200 (+ procesor i pamięć); przed każdym modelem sprawdzamy, czy suma z
testy/wyniki/koszty.json plus najgorszy przypadek (limit czasu funkcji) mieści się w --budzet. Wynik: testy/wyniki/<model>.json.
"""
import json
import time
from pathlib import Path

import modal

TU = Path(__file__).resolve().parent
WYNIKI = TU / "wyniki"
GPU, CENA_GPU_S = "B200", 0.002081           # modal.com/pricing, 18.12.2026: 7,49 USD/h
CENA_CPU_S, CENA_GIB_S = 0.0000131, 0.00000222  # za rdzeń i GiB na sekundę
RDZENIE, PAMIEC_GIB = 8, 64
LIMIT_S = 900                                  # twardy limit funkcji GPU: najwyżej 1,87 USD + procesor/pamięć
MAX_LEN = 8192

app = modal.App("polskie-modele-pomiar")
wagi = modal.Volume.from_name("polskie-modele-wagi", create_if_missing=True)
# flashinfer (jądra vLLM na B200) kompiluje w locie i potrzebuje nvcc: obraz NVIDIA z pełnym CUDA 13 (torch 2.14 = CUDA 13).
# Pierwsza próba 18.12 na debian_slim padła na "Could not find nvcc". Cache kompilacji w Volume, żeby kompilować raz.
obraz = (modal.Image.from_registry("nvidia/cuda:13.0.3-devel-ubuntu24.04", add_python="3.12").entrypoint([])
         .pip_install("vllm==0.35.0", "huggingface_hub[hf_transfer]")
         .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "CUDA_HOME": "/usr/local/cuda"})
         .add_local_dir(TU / "dane", "/dane"))
cache = modal.Volume.from_name("polskie-modele-cache", create_if_missing=True)
pobieranie = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub[hf_transfer]").env({"HF_HUB_ENABLE_HF_TRANSFER": "1"})
WZORCE = ["*.json", "*.safetensors", "tokenizer*", "*.model", "*.jinja", "*.txt"]


@app.function(image=pobieranie, volumes={"/wagi": wagi}, timeout=3600, cpu=4, memory=8 * 1024,
              secrets=[modal.Secret.from_name("hf-token")])
def pobierz(repo: str) -> dict:
    from huggingface_hub import HfApi, snapshot_download
    cel = Path("/wagi") / repo
    if (cel / "config.json").exists():
        return {"repo": repo, "juz_bylo": True}
    t = time.time()
    pliki = HfApi().list_repo_files(repo)
    wzorce = WZORCE if any(f.endswith(".safetensors") for f in pliki) else WZORCE + ["pytorch_model*.bin"]  # Trurl: tylko .bin
    snapshot_download(repo, local_dir=str(cel), allow_patterns=wzorce)
    wagi.commit()
    gb = sum(f.stat().st_size for f in cel.rglob("*") if f.is_file()) / 1e9
    return {"repo": repo, "sekundy": round(time.time() - t), "gb": round(gb, 1)}


@app.function(image=pobieranie, volumes={"/wagi": wagi}, timeout=600)
def usun(repo: str) -> str:
    import shutil
    cel = Path("/wagi") / repo
    if cel.exists():
        shutil.rmtree(cel)
        wagi.commit()
    return repo


BEZ_MYSLENIA = {"reasoning_effort": "none", "enable_thinking": False}  # ten sam tryb dla wszystkich; szablony bez tych opcji je pomijają
BOGOGONKI = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
T_BEL = {"en": ("Read the passage and answer the question by choosing one of the options.", "Passage", "Question",
                'Reply in JSON: {"answer": "X"}, where X is the letter A, B, C or D.', "answer"),
         "pl": ("Przeczytaj tekst i odpowiedz na pytanie, wybierając jedną z opcji.", "Tekst", "Pytanie",
                'Odpowiedz w formacie JSON: {"odpowiedz": "X"}, gdzie X to litera A, B, C lub D.', "odpowiedz")}


@app.function(image=obraz, gpu=GPU, volumes={"/wagi": wagi, "/root/.cache": cache}, timeout=LIMIT_S, cpu=RDZENIE, memory=PAMIEC_GIB * 1024, scaledown_window=2)
def pomiar(repo: str, max_len: int, czat: bool) -> dict:
    t_start = time.time()
    import vllm
    from vllm import LLM, SamplingParams
    sciezka = str(Path("/wagi") / repo)
    llm = LLM(model=sciezka, dtype="bfloat16", max_model_len=max_len, gpu_memory_utilization=0.9, seed=42)
    t_zaladowany = time.time()
    llm.generate(["Witaj"], SamplingParams(max_tokens=1, temperature=0), use_tqdm=False)
    t_pierwszy = time.time()
    tok = llm.get_tokenizer()
    czat = czat and bool(getattr(tok, "chat_template", None))   # bez szablonu czatu (np. Trurl, Qra): uzupełnianie tekstu
    korpus = json.loads(Path("/dane/korpus.json").read_text())
    W = {"vllm": vllm.__version__, "t_start": t_start, "t_zaladowany": t_zaladowany, "t_pierwszy": t_pierwszy}

    # Q1 tokeny: te same akapity EN, PL, PL bez ogonków (bez tokenów specjalnych)
    ile = lambda s: len(tok.encode(s, add_special_tokens=False))
    W["q1"] = {j: sum(ile(a["en"] if j == "en" else (a["pl"] if j == "pl" else a["pl"].translate(BOGOGONKI))) for a in korpus)
               for j in ("en", "pl", "bez")}
    W["q1"]["akapitow"] = len(korpus)
    W["q1"]["slow_en"] = sum(len(a["en"].split()) for a in korpus)

    # szybkość: pierwszy token przy ok. 2000 tokenach promptu, generowanie 1 i 32 strumieni po 256 tokenów
    dlugi = "\n\n".join(a["pl"] for a in korpus)
    ids = tok.encode(dlugi, add_special_tokens=False)[:2000]
    prompt2k = tok.decode(ids)
    sp1 = SamplingParams(max_tokens=1, temperature=0)
    t = time.time(); llm.generate([prompt2k], sp1, use_tqdm=False); W["ttft_ms"] = round((time.time() - t) * 1000)
    W["prefill_tok_s"] = round(len(ids) / ((time.time() - t) or 1e-9))
    t = time.time(); llm.generate(["Napisz jedno zdanie o Warszawie."], sp1, use_tqdm=False); W["ttft_krotki_ms"] = round((time.time() - t) * 1000)
    sp256 = SamplingParams(max_tokens=256, temperature=0, ignore_eos=True)
    t = time.time(); llm.generate(["Opowiedz o Krakowie."], sp256, use_tqdm=False); d1 = time.time() - t
    W["tok_s"] = round(256 / d1, 1)
    W["tpot_ms"] = round(d1 / 256 * 1000, 2)                       # czas na jeden token wyjścia, 1 strumień
    W["odp_300_s"] = round(W["ttft_krotki_ms"] / 1000 + 300 * d1 / 256, 2)  # krótka prośba, odpowiedź 300 tokenów
    t = time.time(); llm.generate([f"Opowiedz o mieście numer {i}." for i in range(32)], sp256, use_tqdm=False); d32 = time.time() - t
    W["tok_s_32"] = round(32 * 256 / d32, 1)

    def rozmowy(teksty, system=None):
        if not czat:
            return None
        return [([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": x}] for x in teksty]

    def odpowiedzi(teksty, sp, system=None):
        if czat:
            out = llm.chat(rozmowy(teksty, system), sp, use_tqdm=False, chat_template_kwargs=BEZ_MYSLENIA)
        else:
            out = llm.generate(teksty, sp, use_tqdm=False)
        return [(o.outputs[0].text, len(o.outputs[0].token_ids), o.outputs[0].finish_reason) for o in out]

    # Q2 Belebele: jedno pytanie na zapytanie, litera wymuszona schematem JSON (jak format=... w Ollamie na szkoleniu)
    bel = json.loads(Path("/dane/belebele_proba.json").read_text())[:150]
    W["q2"] = {}
    for j in ("en", "pl"):
        wstep, a, p, koniec, klucz = T_BEL[j]
        teksty = [f"{wstep}\n\n{a}: {q[j]['akapit']}\n\n{p}: {q[j]['pytanie']}\n" + "\n".join(f"{l}. {o}" for l, o in zip("ABCD", q[j]["opcje"]))
                  + f"\n\n{koniec}" for q in bel]
        schemat = {"type": "object", "properties": {klucz: {"type": "string", "enum": list("ABCD")}}, "required": [klucz]}
        try:
            from vllm.sampling_params import StructuredOutputsParams
            sp = SamplingParams(max_tokens=40, temperature=0, structured_outputs=StructuredOutputsParams(json=schemat))
        except ImportError:
            from vllm.sampling_params import GuidedDecodingParams
            sp = SamplingParams(max_tokens=40, temperature=0, guided_decoding=GuidedDecodingParams(json=schemat))
        wyn = []
        for q, (txt, _, _) in zip(bel, odpowiedzi(teksty, sp)):
            try:
                lit = json.loads(txt).get(klucz)
            except (ValueError, AttributeError):
                lit = None
            wyn.append({"id": q["id"], "odp": lit, "ok": lit == q["poprawna"]})
        W["q2"][j] = {"n": len(wyn), "trafne": sum(r["ok"] for r in wyn), "bez_odpowiedzi": sum(r["odp"] is None for r in wyn), "pytania": wyn}

    # Q3: 30 zadań po polsku, Q4: 10 streszczeń z wejściem bez ogonków (z ogonkami i bez w odpowiedzi)
    zad = json.loads(Path("/dane/otwarte_zadania.json").read_text())
    sp = SamplingParams(max_tokens=300, temperature=0)
    W["q3"] = {z["id"]: {"odpowiedz": t.strip(), "tokeny": n, "uciete": f == "length"}
               for z, (t, n, f) in zip(zad, odpowiedzi([z["polecenie"] for z in zad], sp))}
    akapit = {a["id"]: a for a in korpus}
    stres = [z for z in zad if z["typ"] == "streszczenie"]
    W["q4"] = {}
    for wariant, dopisek in (("bez_z", "Odpowiedz z polskimi znakami."), ("bez_bez", "Odpowiedz bez polskich znakow.")):
        teksty = ["Streść poniższy tekst jednym zdaniem po polsku. ".translate(BOGOGONKI) + dopisek + "\n\n" + akapit[z["akapit"]]["pl"].translate(BOGOGONKI)
                  for z in stres]
        W["q4"][wariant] = {z["id"]: {"odpowiedz": t.strip(), "tokeny": n} for z, (t, n, f) in zip(stres, odpowiedzi(teksty, sp, "Jestes pomocnym asystentem."))}
    W["t_koniec"] = time.time()
    cache.commit()
    return W


@app.local_entrypoint()
def main(modele: str, budzet: float = 3.0, powtorz: bool = False):
    WYNIKI.mkdir(exist_ok=True)
    plik_k = WYNIKI / "koszty.json"
    K = json.loads(plik_k.read_text()) if plik_k.exists() else {"przebiegi": []}
    meta = json.loads((TU.parent / "dane" / "02_metadane.json").read_text())["modele"]
    lista = {m["id"]: m for m in json.loads((TU.parent / "dane" / "01_modele.json").read_text())["modele"]}
    najgorszy = LIMIT_S * (CENA_GPU_S + RDZENIE * CENA_CPU_S + PAMIEC_GIB * CENA_GIB_S)
    for repo in [m.strip() for m in modele.split(",") if m.strip()]:
        wydane = sum(p["usd"] for p in K["przebiegi"])
        if wydane + najgorszy > budzet:
            print(f"STOP: wydane {wydane:.2f} USD + najgorszy przypadek {najgorszy:.2f} > budżet {budzet:.2f}")
            break
        if not powtorz and (WYNIKI / (repo.replace("/", "__") + ".json")).exists():
            print(repo, "jest wynik, pomijam", flush=True)
            continue
        try:
            print(repo, "pobieranie:", pobierz.remote(repo), flush=True)
        except Exception as e:
            K["przebiegi"].append({"repo": repo, "data": time.strftime("%Y-%m-%d %H:%M"), "gpu_s": 0, "usd": 0.0, "blad": "pobieranie: " + repr(e)[:300]})
            plik_k.write_text(json.dumps(K, ensure_ascii=False, indent=1), encoding="utf-8")
            print(repo, "BŁĄD pobierania:", repr(e)[:200], flush=True)
            continue
        max_len = min(MAX_LEN, meta.get(repo, {}).get("kontekst") or MAX_LEN)
        czat = lista.get(repo, {}).get("wariant") != "base"
        t0 = time.time()
        try:
            W = pomiar.remote(repo, max_len, czat)
            blad = None
        except Exception as e:  # limit czasu albo błąd vLLM: koszt i tak liczymy
            W, blad = {}, repr(e)[:500]
        t_wroc = time.time()
        gpu_s = (t_wroc - t0) + 2  # cały czas kontenera od wywołania (start, ładowanie, testy) + 2 s wygaszania
        usd = gpu_s * (CENA_GPU_S + RDZENIE * CENA_CPU_S + PAMIEC_GIB * CENA_GIB_S)
        if W:
            W["cold_start_s"] = round(W["t_pierwszy"] - t0, 1)       # od wywołania do pierwszego tokenu
            W["ladowanie_s"] = round(W["t_zaladowany"] - W["t_start"], 1)
            W["gpu_s"] = round(gpu_s, 1)
            W["usd"] = round(usd, 3)
            W["karta"], W["max_len"], W["czat"], W["tryb"] = GPU, max_len, czat, BEZ_MYSLENIA
            (WYNIKI / (repo.replace("/", "__") + ".json")).write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding="utf-8")
        usun.remote(repo)
        K["przebiegi"].append({"repo": repo, "data": time.strftime("%Y-%m-%d %H:%M"), "gpu_s": round(gpu_s, 1), "usd": round(usd, 3), "blad": blad})
        plik_k.write_text(json.dumps(K, ensure_ascii=False, indent=1), encoding="utf-8")
        print(repo, "koszt", round(usd, 2), "USD", "błąd: " + blad if blad else
              f"cold start {W['cold_start_s']} s, {W['tok_s']} tok/s, x32 {W['tok_s_32']} tok/s, Belebele PL {W['q2']['pl']['trafne']}/150", flush=True)
    for repo in [p["repo"] for p in K["przebiegi"]]:  # wagi wcześniej zmierzonych modeli też nie zostają w Volume
        usun.remote(repo)
    print("razem wydane:", round(sum(p["usd"] for p in K["przebiegi"]), 2), "USD z budżetu", budzet)
