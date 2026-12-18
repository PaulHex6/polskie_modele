"""Etap 2: metadane każdego modelu z dane/01_modele.json, z API Hugging Face i config.json repo.

Użycie: python3 02_metadane.py      -> dane/02_metadane.json (surowe odpowiedzi w cache/, poza gitem)
Token HF (dla repo z bramką) z ~/.cache/huggingface/token albo HF_TOKEN; nigdy nie jest wypisywany.
Repo z bramką bez akceptacji warunków daje 403 na config.json: wtedy pola z configu = null, "config_403": true.
"""
import json
import os
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

TU = Path(__file__).resolve().parent
ROOT = TU.parent
CACHE = ROOT / "cache"
CACHE.mkdir(exist_ok=True)
plik_tok = Path.home() / ".cache" / "huggingface" / "token"
TOKEN = os.environ.get("HF_TOKEN") or (plik_tok.read_text().strip() if plik_tok.exists() else "")


def pobierz(url, nazwa):
    c = CACHE / nazwa
    if c.exists():
        return json.loads(c.read_text(encoding="utf-8"))
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        d = {"_http": e.code}
    c.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def pierwszy(cfg, *klucze):
    for k in klucze:
        if cfg.get(k) is not None:
            return cfg[k]
    tc = cfg.get("text_config") or {}
    for k in klucze:
        if tc.get(k) is not None:
            return tc[k]
    return None


modele = json.loads((ROOT / "dane" / "01_modele.json").read_text(encoding="utf-8"))["modele"]
wynik = {"opis": "Etap 2: metadane z API Hugging Face i config.json. Źródło każdego pola: https://huggingface.co/<id>.",
         "odczyt": date.today().isoformat(), "modele": {}}
for m in modele:
    mid = m["id"]
    bezp = mid.replace("/", "__")
    api = pobierz(f"https://huggingface.co/api/models/{mid}?blobs=true", bezp + ".api.json")
    if api.get("_http"):
        wynik["modele"][mid] = {"blad": f"API HTTP {api['_http']}"}
        print(mid, "API", api["_http"])
        continue
    cfg = pobierz(f"https://huggingface.co/{mid}/resolve/main/config.json", bezp + ".config.json")
    cfg_zrodlo = f"https://huggingface.co/{mid}/blob/main/config.json"
    if cfg.get("_http"):  # bramka: publiczna kopia cpral/<nazwa>-ungated, oznaczona jako nieoficjalna
        kopia = "cpral/" + mid.split("/")[1] + "-ungated"
        k = pobierz(f"https://huggingface.co/{kopia}/resolve/main/config.json", kopia.replace("/", "__") + ".config.json")
        cfg_zrodlo = None
        if not k.get("_http"):
            cfg, cfg_zrodlo = k, f"https://huggingface.co/{kopia}/blob/main/config.json (kopia nieoficjalna)"
    card = api.get("cardData") or {}
    st = api.get("safetensors") or {}
    eksperci = pierwszy(cfg, "num_local_experts", "num_experts", "n_routed_experts")
    rope = pierwszy(cfg, "rope_scaling")
    d = {
        "url": f"https://huggingface.co/{mid}",
        "utworzone": (api.get("createdAt") or "")[:10] or None,
        "zmienione": (api.get("lastModified") or "")[:10] or None,
        "bramka": api.get("gated") or False,
        "licencja": card.get("license"),
        "licencja_nazwa": card.get("license_name"),
        "jezyki": card.get("language"),
        "model_bazowy": card.get("base_model"),
        "pobrania_30_dni": api.get("downloads"),
        "polubienia": api.get("likes"),
        "parametry_mld": round(st["total"] / 1e9, 2) if st.get("total") else None,
        "wagi_gb": round(sum(x.get("size") or 0 for x in api.get("siblings", []) if x["rfilename"].endswith((".safetensors", ".bin")) and "training_args" not in x["rfilename"]) / 1e9, 1) or None,
        "wagi_format": "safetensors" if any(x["rfilename"].endswith(".safetensors") for x in api.get("siblings", [])) else ("bin" if any(x["rfilename"].endswith(".bin") for x in api.get("siblings", [])) else None),
        "pliki_gguf": any(s["rfilename"].endswith(".gguf") for s in api.get("siblings", [])),
        "config_403": bool(cfg.get("_http")),
        "config_zrodlo": cfg_zrodlo,
        "architektura": (pierwszy(cfg, "architectures") or [None])[0],
        "typ": pierwszy(cfg, "model_type"),
        "warstwy": pierwszy(cfg, "num_hidden_layers"),
        "wymiar": pierwszy(cfg, "hidden_size"),
        "kontekst": pierwszy(cfg, "max_position_embeddings"),
        "rope_skalowanie": rope.get("type") or rope.get("rope_type") if isinstance(rope, dict) else None,
        "slownik": pierwszy(cfg, "vocab_size"),
        "eksperci": eksperci,
        "eksperci_aktywni": pierwszy(cfg, "num_experts_per_tok"),
        "precyzja": pierwszy(cfg, "torch_dtype", "dtype"),
    }
    wynik["modele"][mid] = d
    print(mid, d["parametry_mld"], d["kontekst"], d["slownik"], d["licencja"], d["utworzone"], "cfg403" if d["config_403"] else "")
(ROOT / "dane" / "02_metadane.json").write_text(json.dumps(wynik, ensure_ascii=False, indent=1), encoding="utf-8")
