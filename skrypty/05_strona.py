"""Etap 5: strona/polskie_modele.html z dane/01-04, planu (plan/06) i zakładek ze szkolenia (dane/05_szkolenie_onepager_v4.html).

Użycie: python3 05_strona.py
Zakładki: Polskie modele (główna: tabela, filtry, sortowanie, karta modelu, porównanie obok siebie), Plan testów,
Wyniki 16-17.12 (bez zmian ze szkolenia). Jeden plik HTML, bez bibliotek z sieci.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "dane"


def wczytaj(nazwa, domyslne=None):
    p = D / nazwa
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else domyslne


lista = wczytaj("01_modele.json")
meta = wczytaj("02_metadane.json")["modele"]
bench = wczytaj("03_benchmarki.json", {"benchmarki": {}, "wyniki": {}})
nasze = wczytaj("04_nasze_pomiary.json")

KOMERCYJNIE = {"apache-2.0": "tak", "mit": "tak", "llama3.1": "warunkowo", "llama2": "warunkowo", "gemma": "warunkowo",
               "cc-by-nc-4.0": "nie", "openmdw-1.1": "niepotwierdzone"}
modele = []
for m in lista["modele"]:
    x = meta.get(m["id"], {})
    lic = m.get("licencja_reczna") or x.get("licencja")
    kom = m.get("komercyjnie_recznie") or KOMERCYJNIE.get((lic or "").lower(), "nie" if "nc" in m["id"].lower() else "niepotwierdzone")
    b = {k: v for k, v in (bench.get("wyniki", {}).get(m["id"]) or {}).items() if v and v.get("wartosc") is not None}
    modele.append({
        "id": m["id"], "nazwa": m["nazwa"], "rodzina": m["rodzina"], "tworca": m["tworca"], "wariant": m["wariant"],
        "uwaga": m.get("uwaga", ""), "url": x.get("url") or f"https://huggingface.co/{m['id']}",
        "tokenizer": m.get("tokenizer"), "polski_tok": "APT" in (m.get("tokenizer") or ""),
        "data": m.get("data_ogloszenia") or x.get("utworzone"), "data_repo": x.get("utworzone"), "zmienione": x.get("zmienione"),
        "parametry": x.get("parametry_mld"), "wagi_gb": x.get("wagi_gb"), "kontekst": x.get("kontekst"), "slownik": x.get("slownik"),
        "architektura": x.get("architektura"), "warstwy": x.get("warstwy"), "eksperci": x.get("eksperci"),
        "licencja": lic, "komercyjnie": kom, "bramka": bool(x.get("bramka")), "pobrania": x.get("pobrania_30_dni"),
        "gguf": x.get("pliki_gguf"), "config_zrodlo": x.get("config_zrodlo"),
        "bench": b, "nasze": nasze["modele"].get(m["id"]), "oper": (nasze.get("b200") or {}).get("modele", {}).get(m["id"]),
    })

# pola: klucz, nazwa, jednostka, grupa, kierunek (1 = więcej lepiej, -1 = mniej lepiej, 0 = bez oceny), domyślnie w tabeli
POLA = [
    ("data", "Data wydania", "", "Podstawowe", 0, True),
    ("rodzina", "Rodzina", "", "Podstawowe", 0, False),
    ("tworca", "Twórca", "", "Podstawowe", 0, False),
    ("wariant", "Wariant", "", "Podstawowe", 0, False),
    ("parametry", "Parametry", "mld", "Rozmiar i budowa", 0, True),
    ("wagi_gb", "Wagi BF16", "GB", "Rozmiar i budowa", -1, True),
    ("kontekst", "Kontekst", "tokenów", "Rozmiar i budowa", 1, True),
    ("architektura", "Architektura", "", "Rozmiar i budowa", 0, False),
    ("warstwy", "Warstwy", "", "Rozmiar i budowa", 0, False),
    ("eksperci", "Eksperci (MoE)", "", "Rozmiar i budowa", 0, False),
    ("tokenizer", "Tokenizer", "", "Tokenizer", 0, True),
    ("slownik", "Słownik", "tokenów", "Tokenizer", 0, False),
    ("licencja", "Licencja", "", "Licencja i dostęp", 0, False),
    ("komercyjnie", "Komercyjnie", "", "Licencja i dostęp", 0, True),
    ("bramka", "Bramka na HF", "", "Licencja i dostęp", 0, False),
    ("gguf", "GGUF w repo", "", "Licencja i dostęp", 0, False),
    ("pobrania", "Pobrania (30 dni)", "", "Licencja i dostęp", 1, False),
]
for k, v in bench.get("benchmarki", {}).items():
    if any(k in mm["bench"] for mm in modele):
        POLA.append(("b:" + k, v["nazwa"] + (f" ({v.get('wersja_ustawienie')})" if v.get("wersja_ustawienie") else ""), v.get("skala", ""),
                     "Benchmarki publiczne", 1 if v.get("wyzej_lepiej", True) else -1, False))
for k, v in nasze["pola"].items():
    POLA.append(("n:" + k, v["nazwa"], "", "Nasze pomiary (szkolenie, różne ustawienia)", 1 if v["wyzej_lepiej"] else -1, False))
OPER = [("o:cold_start", "Cold start", "s", -1), ("o:ladowanie", "Ładowanie wag i start vLLM", "s", -1),
        ("o:ttft_krotki", "Pierwszy token, krótka prośba (TTFT)", "ms", -1), ("o:ttft", "Pierwszy token, prompt 2000 tokenów", "ms", -1),
        ("o:prefill_tok_s", "Przetwarzanie promptu (prefill)", "tok/s", 1), ("o:tok_s", "Generowanie, 1 strumień", "tok/s", 1),
        ("o:tpot_ms", "Czas na token wyjścia (TPOT)", "ms", -1), ("o:odp_300_s", "Odpowiedź 300 tokenów, krótka prośba", "s", -1),
        ("o:tok_s_32", "Przepustowość, 32 strumienie", "tok/s", 1), ("o:usd_1m", "Koszt 1 mln tokenów wyjścia", "USD", -1),
        ("o:usd_1000_stron", "Koszt 1000 stron po polsku", "USD", -1), ("o:usd_test", "Koszt całego testu modelu", "USD", -1),
        ("o:pl_do_en", "PL / EN (tokeny, 488 akapitów)", "", -1),
        ("o:belebele_pl", "Belebele PL (150 pytań)", "%", 1), ("o:belebele_en", "Belebele EN (150 pytań)", "%", 1),
        ("o:q3_tresc", "Zadania PL: treść (Opus)", "0–2", 1), ("o:q3_polszczyzna", "Zadania PL: polszczyzna (Opus)", "0–2", 1),
        ("o:tryb", "Tryb testu", "", 0), ("o:uwaga_pomiaru", "Uwaga do pomiaru", "", 0)]
for k, n, j, kier in OPER:
    POLA.append((k, n, j, "Na wspólnej karcie B200 (vLLM, BF16, etap 6)", kier, k in ("o:cold_start", "o:ttft_krotki", "o:tok_s", "o:tok_s_32", "o:usd_1m", "o:pl_do_en", "o:belebele_pl")))
# najczęściej obsadzone benchmarki publiczne domyślnie w tabeli (do 3)
domyslne_b = {"b:olb_avg_5shot", "b:cptub_average", "b:plcc_mean6"}
POLA = [(k, n, j, g, kier, d or k in domyslne_b) for k, n, j, g, kier, d in POLA]

# ---- markdown planu -> html (nagłówki, tabele, listy, akapity) ----
def md(tekst):
    e = lambda s: re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", html.escape(s, quote=False)))
    out, linie, i = [], tekst.splitlines(), 0
    while i < len(linie):
        l = linie[i]
        if l.startswith("|"):
            wiersze = []
            while i < len(linie) and linie[i].startswith("|"):
                if not re.match(r"^\|[-| ]+\|$", linie[i]):
                    wiersze.append([c.strip() for c in linie[i].strip("|").split("|")])
                i += 1
            out.append("<div style='overflow-x:auto'><table class='plan'><thead><tr>" + "".join(f"<th>{e(c)}</th>" for c in wiersze[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in w) + "</tr>" for w in wiersze[1:]) + "</tbody></table></div>")
            continue
        if l.startswith("#"):
            poz = len(l) - len(l.lstrip("#"))
            out.append(f"<h{min(poz, 3) if poz > 1 else 1}>{e(l.lstrip('#').strip())}</h{min(poz, 3) if poz > 1 else 1}>")
        elif re.match(r"^(\d+\.|-) ", l):
            tag = "ol" if l[0].isdigit() else "ul"
            pozycje = []
            while i < len(linie) and (re.match(r"^(\d+\.|-) ", linie[i]) or (linie[i].startswith("   ") and pozycje)):
                if re.match(r"^(\d+\.|-) ", linie[i]):
                    pozycje.append(re.sub(r"^(\d+\.|-) ", "", linie[i]))
                else:
                    pozycje[-1] += " " + linie[i].strip()
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{e(p)}</li>" for p in pozycje) + f"</{tag}>")
            continue
        elif l.strip():
            akapit = [l]
            while i + 1 < len(linie) and linie[i + 1].strip() and not linie[i + 1].startswith(("#", "|", "- ")) and not re.match(r"^\d+\. ", linie[i + 1]):
                i += 1
                akapit.append(linie[i])
            out.append("<p>" + e(" ".join(akapit)) + "</p>")
        i += 1
    return "\n".join(out)


plan_html = md((ROOT / "plan" / "06_plan_benchmarkow.md").read_text(encoding="utf-8"))

# ---- zakładki ze szkolenia ----
v4 = (D / "05_szkolenie_onepager_v4.html").read_text(encoding="utf-8")
css_v4 = v4[v4.index("<style>") + 7:v4.index("</style>")]
taby = re.findall(r"<div class='tab(?: on)?'>(.*?)</div>(?=<div class='tab|<script)", v4, re.S)
assert len(taby) == 3, len(taby)
tab_wyniki, tab_bez = taby[0], taby[1]

SKROT = {"b:olb_avg_5shot": "Open PL 5-shot", "b:olb_avg_0shot": "Open PL 0-shot", "b:cptub_average": "CPTUB", "b:plcc_mean6": "PLCC",
         "b:med_avg_5shot": "Medyczny PL 5-shot", "b:eq_bench_v2_pl_paper": "EQ-Bench PL", "b:eq_bench_v2_pl_leaderboard": "EQ-Bench PL (lb)",
         "b:mt_bench_pl_pl_score": "MT-Bench PL", "b:belebele_pol_csv": "Belebele PL", "b:include44_polish_csv": "INCLUDE PL",
         "n:pl_do_en": "PL/EN tokeny", "n:belebele_pl": "Belebele PL (nasz)", "n:opus_tresc": "Zadania PL (Opus)",
         "o:cold_start": "Cold start", "o:tok_s_32": "Przepustowość ×32", "o:usd_1m": "USD / 1 mln tok.", "o:ttft_krotki": "TTFT", "o:tok_s": "tok/s", "o:tpot_ms": "TPOT", "o:prefill_tok_s": "Prefill", "o:pl_do_en": "PL/EN tokeny", "o:belebele_pl": "Belebele PL"}
DANE = {"modele": modele, "pola": [{"k": k, "n": n, "s": SKROT.get(k, n), "j": j, "g": g, "kier": kier, "dom": d} for k, n, j, g, kier, d in POLA],
        "bench": bench.get("benchmarki", {}), "nasze_pola": nasze["pola"], "odniesienie": nasze.get("odniesienie", {}),
        "odczyt": meta and wczytaj("02_metadane.json").get("odczyt"), "bench_odczyt": bench.get("odczyt"), "braki": bench.get("braki", "")}
dane_js = json.dumps(DANE, ensure_ascii=False).replace("</", "<\\/")
n_pl = sum(1 for m in modele if m["polski_tok"])
n_zm = sum(1 for m in modele if m["oper"])
najnowszy = max((m for m in modele if m["data"]), key=lambda m: m["data"])

GLOWNA = f"""
<h1>Polskie modele językowe: karty, porównanie i benchmarki</h1>
<p class="sub">{len(modele)} modeli budowanych dla polskiego, stan na 18.12.2026. Kliknij nazwę, żeby otworzyć kartę modelu. Zaznacz 2–4 modele i porównaj je obok siebie. Kolumny sortujesz kliknięciem nagłówka.</p>
<div class="k">
 <div><b>{len(modele)}</b><small>modeli w porównaniu; 5 innych (pomocnicze, klasyfikatory, obrazowe) poza listą</small></div>
 <div><b>{n_pl}</b><small>z polskim tokenizerem APT3 albo APT4 (Poziomka: niepotwierdzone); polski tekst w ok. 2 razy mniej tokenów niż u Mistrala</small></div>
 <div><b>{html.escape(najnowszy['data'])}</b><small>najnowszy: {html.escape(najnowszy['nazwa'])}. 17–18.12 nic nowego nie wyszło</small></div>
 <div><b>{n_zm} z {len(modele)}</b><small>zmierzonych na wspólnej karcie B200: cold start, szybkość, koszt, Belebele i zadania po polsku; reszta partiami (zakładka „Plan testów”)</small></div>
</div>

<div class="wykresy">
 <div class="wk" style="grid-area:a"><h3>Jakość po polsku a koszt</h3><p class="n">Oś pozioma: koszt wygenerowania 1000 stron po polsku na B200 (skala logarytmiczna). Oś pionowa: średnia ocena 30 zadań po polsku (Opus, 0–2). Wielkość punktu: liczba parametrów. Pusty punkt: model bez szablonu czatu (test jako uzupełnianie tekstu). Najlepiej: lewy górny róg.</p><div id="w_jakosc"></div></div>
 <div class="wk" style="grid-area:b"><h3>Koszt 1000 stron po polsku</h3><p class="n">USD za wygenerowanie 1000 stron (1800 znaków) na B200 przy 32 równoległych zapytaniach. Łączy cenę karty, szybkość modelu i liczbę tokenów polskiego tekstu. † bez szablonu czatu.</p><div id="w_strony"></div></div>
 <div class="wk" style="grid-area:c"><h3>Ile tokenów zajmuje polski tekst</h3><p class="n">Tokeny polskiego tekstu na 1 token tej samej treści po angielsku (488 akapitów FLORES). Mniej = taniej i więcej treści w oknie kontekstu.</p><div id="w_tokeny"></div></div>
 <div class="wk" style="grid-area:e"><h3>Czas startu a rozmiar wag</h3><p class="n">Od wywołania do pierwszego tokenu, wagi z Modal Volume (obie osie logarytmiczne). Start zależy bardziej od kompilacji vLLM niż od rozmiaru. Pusty punkt: pierwszy start z jednorazową kompilacją jąder.</p><div id="w_start"></div></div>
 <div class="wk" style="grid-area:d"><h3>Bielik 11B: kolejne wersje</h3><p class="n">Te same testy na B200 dla wersji od v2.3 do v3.2. Niebieski punkt: Bielik-PL 11B z polskim tokenizerem APT4.</p><div id="w_bielik"></div></div>
</div>
<div class="filtry">
 <input id="f_szukaj" type="search" placeholder="Szukaj: nazwa, twórca, id">
 <select id="f_rodzina"><option value="">Rodzina: wszystkie</option></select>
 <select id="f_tok"><option value="">Tokenizer: każdy</option><option value="pl">polski (APT)</option><option value="inny">inny</option></select>
 <select id="f_kom"><option value="">Komercyjnie: każdy</option><option>tak</option><option>warunkowo</option><option>nie</option><option>niepotwierdzone</option></select>
 <select id="f_roz"><option value="">Rozmiar: każdy</option><option value="0-5">do 5 mld</option><option value="5-14">5–14 mld</option><option value="14-999">ponad 14 mld</option></select>
 <details class="kol"><summary>Kolumny</summary><div id="kolumny"></div></details>
 <button id="b_porownaj" disabled>Porównaj (0)</button>
 <button id="b_wyczysc">Wyczyść</button>
</div>
<div id="widok_tabela"><div style="overflow-x:auto"><table class="mt" id="tabela"></table></div>
<p class="n" id="licznik"></p>
<p class="n">Źródła: Hugging Face (API i config.json każdego repo, odczyt {html.escape(str(DANE['odczyt']))}), benchmarki publiczne z leaderboardów i kart modeli (odczyt {html.escape(str(DANE['bench_odczyt'] or 'w toku'))}), nasze pomiary ze szkolenia 16–18.12.2026 (inne ustawienia sprzętu, opis w karcie modelu). Puste pole = brak danych, nie zero.</p></div>
<div id="widok_porownanie" hidden></div>
<div id="karta" class="okno" hidden><div class="okno_w"><button class="zamknij" aria-label="Zamknij">×</button><div id="karta_tresc"></div></div></div>
"""

CSS = """

.wykresy{display:grid;grid-template-columns:1fr 1fr;grid-template-areas:"a a" "b c" "b e" "d d";gap:12px;margin:14px 0 6px}
@media (max-width:760px){.wykresy{grid-template-columns:1fr;grid-template-areas:"a" "b" "c" "e" "d"}}
.wk{background:#fff;border:1px solid var(--siatka);border-radius:10px;padding:10px 12px;min-width:0}
.wk h3{font-size:14px;margin:0 0 2px;color:var(--tx)}.wk p.n{margin:0 0 6px}
.wk svg{display:block;overflow:visible}.wk svg text{font:11px system-ui,sans-serif;fill:var(--tx)}.wk svg text.os{fill:var(--tx2)}
.wk svg .siatka{stroke:var(--siatka);stroke-width:1}.wk svg [data-t]{cursor:default}
.leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:11.5px;color:var(--tx2);margin:0 0 4px}.leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.tipw{position:fixed;display:none;pointer-events:none;background:#191919;color:#fff;font-size:12px;line-height:1.4;padding:6px 8px;border-radius:6px;z-index:30;max-width:300px}
.filtry{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:12px 0 8px}
.filtry input,.filtry select,.filtry button{font:inherit;font-size:12.5px;padding:5px 8px;border:1px solid var(--siatka);border-radius:6px;background:#fff;color:var(--tx)}
.filtry input{min-width:200px}.filtry button{cursor:pointer}.filtry button:disabled{opacity:.5;cursor:default}
#b_porownaj:not(:disabled){background:#1d4f86;color:#fff;border-color:#1d4f86}
details.kol{position:relative}details.kol summary{cursor:pointer;font-size:12.5px;padding:5px 8px;border:1px solid var(--siatka);border-radius:6px;list-style:none}
details.kol>div{position:absolute;z-index:5;background:#fff;border:1px solid var(--siatka);border-radius:8px;padding:8px 10px;width:300px;max-height:360px;overflow:auto;box-shadow:0 4px 16px rgba(0,0,0,.12)}
details.kol label{display:block;font-size:12px;margin:2px 0}details.kol .g{font-weight:600;margin-top:6px;color:#1d4f86;font-size:11.5px}
table.mt{font-size:12px;min-width:880px}table.mt th{cursor:pointer;user-select:none;white-space:nowrap;position:sticky;top:0;background:#fff}
table.mt th.s::after{content:' ▲'}table.mt th.s.d::after{content:' ▼'}table.mt td.t,table.mt th.t{text-align:left}
table.mt tr.pl td{background:#eef4fb}table.mt td .ci{display:block}table.mt a{color:#1d4f86;font-weight:600;text-decoration:none;cursor:pointer}
.puste{color:#b9c0c7}
.okno{position:fixed;inset:0;background:rgba(0,0,0,.35);z-index:20;display:flex;align-items:flex-start;justify-content:center;padding:4vh 10px;overflow:auto}
.okno[hidden]{display:none}.okno_w{background:#fff;border-radius:10px;max-width:760px;width:100%;padding:16px 18px;position:relative}
.zamknij{position:absolute;right:10px;top:8px;border:0;background:transparent;font-size:24px;cursor:pointer;color:var(--tx2)}
table.karta{table-layout:fixed;width:100%}table.karta td:first-child{color:var(--tx2);width:48%;text-align:left}table.karta td{text-align:left;overflow-wrap:anywhere}.okno_w{box-sizing:border-box}table.karta h3{margin:0}
table.por{font-size:12px;min-width:520px}table.por td,table.por th{text-align:left}table.por td.naj{font-weight:700;color:#0b6b2b}
table.por tr.g td{background:#f3f5f7;font-weight:600;color:#1d4f86}
table.plan{font-size:12px}table.plan td,table.plan th{text-align:left}
"""

JS = r"""
const DANE=__DANE__;const M=DANE.modele,P=DANE.pola;
const fmt=(v,k)=>{if(v===null||v===undefined||v==='')return '<span class="puste">–</span>';if(typeof v==='boolean')return v?'tak':'nie';
 if(typeof v==='number')return v.toLocaleString('pl-PL',{maximumFractionDigits:k==='parametry'||k==='wagi_gb'?1:2});return String(v).replace(/&/g,'&amp;').replace(/</g,'&lt;')};
function wart(m,k){if(k.startsWith('b:')){const b=m.bench[k.slice(2)];return b?b.wartosc:null}
 if(k.startsWith('n:'))return m.nasze?m.nasze[k.slice(2)]??null:null;if(k.startsWith('o:'))return (m.oper||{})[k.slice(2)]??null;return m[k]??null}
let kol=new Set(P.filter(p=>p.dom).map(p=>p.k)),sort={k:'data',d:-1},wyb=new Set();
// filtry
const rodz=[...new Set(M.map(m=>m.rodzina))];f_rodzina.insertAdjacentHTML('beforeend',rodz.map(r=>`<option>${r}</option>`).join(''));
let g0='';kolumny.innerHTML=P.map(p=>{const g=p.g!==g0?`<div class="g">${p.g}</div>`:'';g0=p.g;return g+`<label><input type="checkbox" data-k="${p.k}" ${kol.has(p.k)?'checked':''}> ${p.n}${p.j?' ('+p.j+')':''}</label>`}).join('');
kolumny.addEventListener('change',e=>{const k=e.target.dataset.k;e.target.checked?kol.add(k):kol.delete(k);rysuj()});
[f_szukaj,f_rodzina,f_tok,f_kom,f_roz].forEach(el=>el.addEventListener('input',rysuj));
function filtr(m){const q=f_szukaj.value.trim().toLowerCase();if(q&&!(m.nazwa+' '+m.id+' '+m.tworca).toLowerCase().includes(q))return false;
 if(f_rodzina.value&&m.rodzina!==f_rodzina.value)return false;if(f_tok.value==='pl'&&!m.polski_tok)return false;if(f_tok.value==='inny'&&m.polski_tok)return false;
 if(f_kom.value&&m.komercyjnie!==f_kom.value)return false;if(f_roz.value){const[a,b]=f_roz.value.split('-').map(Number);if(m.parametry==null||m.parametry<a||m.parametry>=b)return false}return true}
function rysuj(){const pola=P.filter(p=>kol.has(p.k));
 let w=M.filter(filtr);w.sort((a,b)=>{const x=sort.k==='nazwa'?a.nazwa:wart(a,sort.k),y=sort.k==='nazwa'?b.nazwa:wart(b,sort.k);
  if(x==null&&y==null)return 0;if(x==null)return 1;if(y==null)return -1;return (x>y?1:x<y?-1:0)*sort.d});
 const th=(k,n,t,tt)=>`<th data-k="${k}" title="${(tt||'').replace(/"/g,'&quot;')}" class="${t?'t ':''}${sort.k===k?'s'+(sort.d<0?' d':''):''}">${n}</th>`;
 tabela.innerHTML='<thead><tr><th class="t">✓</th>'+th('nazwa','Model',1)+pola.map(p=>th(p.k,p.s+(p.j&&!p.k.startsWith('b:')?'<br><span class="ci">'+p.j+'</span>':''),typeof wart(M[0],p.k)!=='number'&&!p.k.startsWith('b:')&&!p.k.startsWith('n:')&&!p.k.startsWith('o:')&&p.k!=='kontekst'&&p.k!=='parametry'&&p.k!=='wagi_gb',p.n+(p.j?' · '+p.j:''))).join('')+'</tr></thead><tbody>'+
 w.map(m=>`<tr class="${m.polski_tok?'pl':''}"><td class="t"><input type="checkbox" data-id="${m.id}" ${wyb.has(m.id)?'checked':''}></td><td class="t"><a data-karta="${m.id}">${m.nazwa}</a><span class="ci">${m.tworca}</span></td>`+
  pola.map(p=>{const v=wart(m,p.k);return `<td class="${typeof v==='number'?'':'t'}">${fmt(v,p.k)}</td>`}).join('')+'</tr>').join('')+'</tbody>';
 licznik.textContent=`Widać ${w.length} z ${M.length} modeli. Niebieskie tło: polski tokenizer.`}
tabela.addEventListener('click',e=>{const h=e.target.closest('th[data-k]');if(h){const k=h.dataset.k;sort=sort.k===k?{k,d:-sort.d}:{k,d:(k==='nazwa'?1:-1)};rysuj();return}
 const a=e.target.closest('[data-karta]');if(a)karta_otworz(a.dataset.karta)});
tabela.addEventListener('change',e=>{const id=e.target.dataset.id;if(!id)return;e.target.checked?wyb.add(id):wyb.delete(id);if(wyb.size>4){wyb.delete(id);e.target.checked=false}
 b_porownaj.disabled=wyb.size<2;b_porownaj.textContent=`Porównaj (${wyb.size})`});
b_wyczysc.onclick=()=>{[f_szukaj,f_rodzina,f_tok,f_kom,f_roz].forEach(el=>el.value='');wyb.clear();b_porownaj.disabled=true;b_porownaj.textContent='Porównaj (0)';widok_porownanie.hidden=true;widok_tabela.hidden=false;rysuj()};
// karta modelu
function zrodlo(m,k){if(k.startsWith('b:')){const b=m.bench[k.slice(2)];return b&&b.zrodlo?` <a href="${b.zrodlo}" target="_blank" rel="noopener">źródło</a>`:''}return ''}
function karta_otworz(id){const m=M.find(x=>x.id===id);let g0='',r='';
 P.forEach(p=>{if(p.g!==g0){r+=`<tr><td colspan="2"><h3 style="margin:10px 0 2px;font-size:13px;color:#1d4f86">${p.g}</h3></td></tr>`;g0=p.g}
  r+=`<tr><td>${p.n}${p.j?'<span class="ci" style="display:block">'+p.j+'</span>':''}</td><td>${fmt(wart(m,p.k),p.k)}${zrodlo(m,p.k)}</td></tr>`});
 karta_tresc.innerHTML=`<h2 style="margin-top:0">${m.nazwa}</h2><p class="sub"><a href="${m.url}" target="_blank" rel="noopener">${m.id}</a> · ${m.tworca}${m.uwaga?' · '+m.uwaga:''}</p>`+
  (m.nasze?`<p class="n"><b>Nasze pomiary:</b> ${m.nasze.ustawienie}</p>`:'')+
  `<p class="n">Data wydania: ${m.data||'–'}; repo na Hugging Face od ${m.data_repo||'–'}, ostatnia zmiana ${m.zmienione||'–'}.${m.config_zrodlo&&m.config_zrodlo.includes('nieoficjalna')?' Config z kopii nieoficjalnej.':''}</p>`+
  `<table class="karta"><tbody>${r}</tbody></table>`;karta.hidden=false}
karta.addEventListener('click',e=>{if(e.target===karta||e.target.classList.contains('zamknij'))karta.hidden=true});
addEventListener('keydown',e=>{if(e.key==='Escape')karta.hidden=true});
// porównanie obok siebie
b_porownaj.onclick=()=>{const ms=[...wyb].map(id=>M.find(m=>m.id===id));let g0='',r='';
 P.forEach(p=>{const vs=ms.map(m=>wart(m,p.k));if(vs.every(v=>v==null))return;if(p.g!==g0){r+=`<tr class="g"><td colspan="${ms.length+1}">${p.g}</td></tr>`;g0=p.g}
  const liczby=vs.filter(v=>typeof v==='number');const rozne=new Set(liczby).size>1;const naj=p.kier&&rozne?(p.kier>0?Math.max(...liczby):Math.min(...liczby)):null;
  r+=`<tr><td>${p.n}${p.j?'<span class="ci" style="display:block">'+p.j+'</span>':''}</td>`+vs.map((v,i)=>`<td class="${naj!==null&&v===naj?'naj':''}">${fmt(v,p.k)}${zrodlo(ms[i],p.k)}</td>`).join('')+'</tr>'});
 widok_porownanie.innerHTML=`<p><button id="b_wroc" class="wroc">← Wróć do tabeli</button></p><h2>Porównanie obok siebie</h2><p class="n">Zielone pogrubienie: najlepsza wartość w wierszu (tam, gdzie „lepiej” ma sens). Wiersze bez danych u żadnego z modeli są ukryte.</p>`+
  `<div style="overflow-x:auto"><table class="por"><thead><tr><th></th>${ms.map(m=>`<th><a data-karta="${m.id}" style="cursor:pointer;color:#1d4f86">${m.nazwa}</a></th>`).join('')}</tr></thead><tbody>${r}</tbody></table></div>`;
 widok_tabela.hidden=true;widok_porownanie.hidden=false;scrollTo(0,0)};
widok_porownanie.addEventListener('click',e=>{if(e.target.id==='b_wroc'){widok_porownanie.hidden=true;widok_tabela.hidden=false}const a=e.target.closest('[data-karta]');if(a)karta_otworz(a.dataset.karta)});
// zakładki
const B=[...document.querySelectorAll('nav.tabs button')],Z=[...document.querySelectorAll('.tab')];
B.forEach((b,i)=>b.onclick=()=>{B.forEach((x,j)=>x.setAttribute('aria-selected',j===i));Z.forEach((z,j)=>z.classList.toggle('on',j===i));scrollTo(0,0)});

// ---- wykresy (te same dane co tabela; rysowane przy starcie i zmianie szerokości) ----
const KOL={pl:'#257de0',mistral:'#f47230',inne:'#00b894'};
const NAZ_G={pl:'polski tokenizer (APT)',mistral:'tokenizer Mistrala',inne:'inny (Llama, Tekken, TinyLlama)'};
const grp=m=>m.polski_tok?'pl':(/^(Mistral|Mixtral)$/.test(m.tokenizer||'')?'mistral':'inne');
const ZM=M.filter(m=>m.oper&&m.oper.usd_1000_stron!=null);
const czat=m=>m.oper.tryb==='czat';
const tipw=document.createElement('div');tipw.className='tipw';document.body.appendChild(tipw);
function podp(el){el.querySelectorAll('[data-t]').forEach(g=>{g.addEventListener('mousemove',e=>{tipw.innerHTML=g.dataset.t;tipw.style.display='block';
 tipw.style.left=Math.max(6,Math.min(e.clientX+12,innerWidth-tipw.offsetWidth-8))+'px';tipw.style.top=Math.min(e.clientY+12,innerHeight-tipw.offsetHeight-8)+'px'});
 g.addEventListener('mouseleave',()=>tipw.style.display='none')})}
const f=(v,n=2)=>v==null?'–':v.toLocaleString('pl-PL',{maximumFractionDigits:n});
const at=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const sk=(d0,d1,r0,r1,log)=>log?(v=>r0+(Math.log10(v)-Math.log10(d0))/(Math.log10(d1)-Math.log10(d0))*(r1-r0)):(v=>r0+(v-d0)/(d1-d0)*(r1-r0));
const svgo=(w,h,a)=>`<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${at(a)}">`;
const osX=(x,t,y0,y1,fm)=>t.map(v=>`<line x1="${x(v)}" x2="${x(v)}" y1="${y0}" y2="${y1}" class="siatka"/><text x="${x(v)}" y="${y1+14}" text-anchor="middle" class="os">${fm(v)}</text>`).join('');
const osY=(y,t,x0,x1,fm)=>t.map(v=>`<line x1="${x0}" x2="${x1}" y1="${y(v)}" y2="${y(v)}" class="siatka"/><text x="${x0-6}" y="${y(v)+4}" text-anchor="end" class="os">${fm(v)}</text>`).join('');
const leg=(dod)=>'<div class="leg">'+['pl','mistral','inne'].map(g=>`<span><i style="background:${KOL[g]}"></i>${NAZ_G[g]}</span>`).join('')+(dod||'')+'</div>';
const opis=m=>`<b>${at(m.nazwa)}</b><br>Treść PL ${f(m.oper.q3_tresc)} · polszczyzna ${f(m.oper.q3_polszczyzna)}<br>Belebele PL ${f(m.oper.belebele_pl,1)}% · PL/EN ${f(m.oper.pl_do_en)}<br>1000 stron ${f(m.oper.usd_1000_stron,3)} USD · ${f(m.oper.tok_s,0)} tok/s · start ${f(m.oper.cold_start,0)} s${czat(m)?'':'<br>bez szablonu czatu'}`;
function w_jakosc(){const el=document.getElementById('w_jakosc'),W=Math.max(300,el.clientWidth),H=W<500?300:340,L=40,R=14,T=10,B=34;
 const x=sk(0.03,2,L,W-R,true),y=sk(0,2,H-B,T);let s=svgo(W,H,'Jakość po polsku a koszt 1000 stron');
 s+=osX(x,[0.05,0.1,0.2,0.5,1,2],T,H-B,v=>f(v))+osY(y,[0,0.5,1,1.5,2],L,W-R,v=>f(v,1));
 s+=`<text x="${W-R}" y="${H-2}" text-anchor="end" class="os">USD za 1000 stron po polsku →</text>`;
 const LAB={'speakleash/Bielik-11B-v3.1-Instruct':['Bielik 11B v3.1','g'],'speakleash/Bielik-PL-11B-v3.0-Instruct':['Bielik-PL 11B (APT4)','g'],'CYFRAGOVPL/Llama-PLLuM-70B-instruct-2512':['Llama-PLLuM 70B','l'],
  'speakleash/Bielik-1.5B-v3.0-Instruct':['Bielik 1.5B','p'],'eryk-mazus/polka-1.1b-chat':['Polka 1.1B','p'],'CYFRAGOVPL/PLLuM-12B-instruct-2512':['PLLuM 12B','d'],'CYFRAGOVPL/PLLuM-8x7B-instruct-2412':['PLLuM 8x7B','l']};
 if(W<560){LAB['CYFRAGOVPL/Llama-PLLuM-70B-instruct-2512'][1]='g';LAB['CYFRAGOVPL/PLLuM-8x7B-instruct-2412'][1]='g';delete LAB['CYFRAGOVPL/PLLuM-12B-instruct-2512']}  // telefon: mniej podpisów, reszta w podpowiedzi
 [...ZM].sort((a,b)=>(b.parametry||0)-(a.parametry||0)).forEach(m=>{const cx=x(m.oper.usd_1000_stron),cy=y(m.oper.q3_tresc||0),r=3.5+Math.sqrt(m.parametry||1)*1.15,c=KOL[grp(m)];
  s+=`<g data-t="${at(opis(m))}"><circle cx="${cx}" cy="${cy}" r="${r+5}" fill="transparent"/><circle cx="${cx}" cy="${cy}" r="${r}" fill="${czat(m)?c:'#fff'}" fill-opacity="${czat(m)?0.85:1}" stroke="${czat(m)?'#fff':c}" stroke-width="2"/></g>`;
  const l=LAB[m.id];if(l){const[t,k]=l;s+=k==='g'?`<text x="${cx}" y="${cy-r-5}" text-anchor="middle">${t}</text>`:k==='d'?`<text x="${cx}" y="${cy+r+13}" text-anchor="middle">${t}</text>`:k==='l'?`<text x="${cx-r-5}" y="${cy+4}" text-anchor="end">${t}</text>`:`<text x="${cx+r+5}" y="${cy+4}">${t}</text>`}});
 el.innerHTML=leg('<span>○ bez szablonu czatu</span>')+s+'</svg>';podp(el)}
function w_strony(){const el=document.getElementById('w_strony'),W=Math.max(300,el.clientWidth),lab=W<420?118:170,R=48,rh=19,T=4,dane=[...ZM].sort((a,b)=>a.oper.usd_1000_stron-b.oper.usd_1000_stron),H=T+dane.length*rh+20;
 const x=sk(0,Math.max(...dane.map(m=>m.oper.usd_1000_stron))*1.05,lab,W-R);let s=svgo(W,H,'Koszt 1000 stron po polsku');
 s+=osX(x,[0,0.25,0.5,0.75,1,1.25].filter(v=>v<=Math.max(...dane.map(m=>m.oper.usd_1000_stron))*1.05),T,H-20,v=>f(v));
 dane.forEach((m,i)=>{const yy=T+i*rh,c=KOL[grp(m)],w=Math.max(2,x(m.oper.usd_1000_stron)-lab),nz=(m.nazwa.length>(W<420?18:28)?m.nazwa.slice(0,W<420?17:27)+'…':m.nazwa)+(czat(m)?'':' †');
  s+=`<g data-t="${at(opis(m))}"><rect x="0" y="${yy}" width="${W}" height="${rh}" fill="transparent"/><text x="${lab-6}" y="${yy+13}" text-anchor="end">${at(nz)}</text><rect x="${lab}" y="${yy+3}" width="${w}" height="${rh-7}" rx="3" fill="${c}" fill-opacity="${czat(m)?0.9:0.35}"/><text x="${lab+w+4}" y="${yy+13}" class="os">${f(m.oper.usd_1000_stron,2)}</text></g>`});
 el.innerHTML=leg()+s+'</svg>';podp(el)}
function w_tokeny(){const el=document.getElementById('w_tokeny'),W=Math.max(280,el.clientWidth),lab=W<420?120:150,R=36,rh=22,T=4;
 const g={};ZM.forEach(m=>{const k=(m.tokenizer||'').replace(', niepotwierdzone','');(g[k]=g[k]||{v:[],gr:grp(m),n:[]}).v.push(m.oper.pl_do_en);g[k].n.push(m.nazwa)});
 let d=Object.entries(g).map(([k,o])=>({k,v:o.v.reduce((a,b)=>a+b,0)/o.v.length,c:KOL[o.gr],t:`<b>${at(k)}</b><br>PL/EN ${f(o.v.reduce((a,b)=>a+b,0)/o.v.length)}<br>${o.n.map(at).join(', ')}`}));
 const cl=DANE.odniesienie&&DANE.odniesienie['Claude Sonnet 5.5'];if(cl)d.push({k:'Claude 5.5 (dla porównania)',v:cl.pl_do_en,c:'#9aa3ad',t:'<b>Claude Opus, Sonnet, Haiku 5.5</b><br>PL/EN '+f(cl.pl_do_en)+' (pomiar ze szkolenia, ten sam korpus)'});
 d.sort((a,b)=>a.v-b.v);const H=T+d.length*rh+20,x=sk(0,2.1,lab,W-R);let s=svgo(W,H,'Tokeny polskiego tekstu wobec angielskiego');
 s+=osX(x,[0,0.5,1,1.5,2],T,H-20,v=>f(v,1))+`<line x1="${x(1)}" x2="${x(1)}" y1="${T}" y2="${H-20}" stroke="#191919" stroke-dasharray="3 3"/>`;
 d.forEach((o,i)=>{const yy=T+i*rh;s+=`<g data-t="${at(o.t)}"><rect x="0" y="${yy}" width="${W}" height="${rh}" fill="transparent"/><text x="${lab-6}" y="${yy+14}" text-anchor="end">${at(o.k)}</text><rect x="${lab}" y="${yy+4}" width="${x(o.v)-lab}" height="${rh-9}" rx="3" fill="${o.c}"/><text x="${x(o.v)+4}" y="${yy+14}" class="os">${f(o.v)}</text></g>`});
 el.innerHTML=s+`</svg><p class="n" style="margin:2px 0 0">Kreska: tyle samo tokenów co po angielsku.</p>`;podp(el)}
function w_start(){const el=document.getElementById('w_start'),W=Math.max(280,el.clientWidth),H=240,L=40,R=12,T=8,B=34;
 const x=sk(2,200,L,W-R,true),y=sk(40,1000,H-B,T,true);let s=svgo(W,H,'Czas startu a rozmiar wag');
 s+=osX(x,[2,5,10,20,50,100,200],T,H-B,v=>f(v))+osY(y,[50,100,200,500,1000],L,W-R,v=>f(v));
 s+=`<text x="${W-R}" y="${H-2}" text-anchor="end" class="os">wagi BF16, GB →</text><text x="${L}" y="${T-1}" class="os">s</text>`;
 ZM.forEach(m=>{const cx=x(m.wagi_gb||2),cy=y(Math.min(1000,Math.max(40,m.oper.cold_start))),c=KOL[grp(m)],pierw=!!m.oper.uwaga_pomiaru;
  s+=`<g data-t="${at('<b>'+m.nazwa+'</b><br>start '+f(m.oper.cold_start,0)+' s · wagi '+f(m.wagi_gb,1)+' GB'+(pierw?'<br>'+m.oper.uwaga_pomiaru:''))}"><circle cx="${cx}" cy="${cy}" r="10" fill="transparent"/><circle cx="${cx}" cy="${cy}" r="5" fill="${pierw?'#fff':c}" stroke="${pierw?c:'#fff'}" stroke-width="2"/></g>`;
  if(pierw)s+=`<text x="${cx-8}" y="${cy+4}" text-anchor="end">${at(m.nazwa.replace(' (2412)','').replace('-Instruct',''))}</text>`});
 el.innerHTML=s+'</svg>';podp(el)}
function w_bielik(){const el=document.getElementById('w_bielik'),W=Math.max(300,el.clientWidth),dwa=W>=620,PW=dwa?(W-16)/2:W,PH=210;
 const ser=['v2.3','v2.5','v2.6','v3.0','v3.1','v3.2'].map(v=>ZM.find(m=>m.id==='speakleash/Bielik-11B-'+v+'-Instruct')).filter(Boolean),pl=ZM.find(m=>m.id==='speakleash/Bielik-PL-11B-v3.0-Instruct');
 const t=d=>new Date(d).getTime(),t0=t('2024-07-01'),t1=t('2027-01-01');
 const panel=(klucz,nazwa,d0,d1,ticks,fm)=>{const L=38,R=10,T=14,B=30,x=sk(t0,t1,L,PW-R),y=sk(d0,d1,PH-B,T);let s=svgo(PW,PH,nazwa)+`<text x="${L}" y="10" style="font-weight:600">${nazwa}</text>`;
  s+=osX(x,['2025-01-01','2025-07-01','2026-01-01','2026-07-01'].map(t),T,PH-B,v=>{const d=new Date(v);return (d.getMonth()+1)+'.'+d.getFullYear()})+osY(y,ticks,L,PW-R,fm);
  s+=`<path d="${ser.map((m,i)=>(i?'L':'M')+x(t(m.data))+' '+y(m.oper[klucz])).join('')}" fill="none" stroke="${KOL.mistral}" stroke-width="2"/>`;
  const blisko=(a,b)=>a&&b&&Math.abs(t(a.data)-t(b.data))<90*864e5;  // wersje blisko w czasie: podpisy w lewo i w prawo
  ser.forEach((m,i)=>{const cx=x(t(m.data)),cy=y(m.oper[klucz]),nz=m.nazwa.replace('Bielik 11B ','');
   const pod=blisko(m,ser[i+1])?`<text x="${cx-8}" y="${cy+4}" text-anchor="end" class="os">${nz}</text>`:blisko(ser[i-1],m)?`<text x="${cx+8}" y="${cy+4}" class="os">${nz}</text>`:`<text x="${cx}" y="${cy-8}" text-anchor="middle" class="os">${nz}</text>`;
   s+=`<g data-t="${at(opis(m)+'<br>wydany '+m.data)}"><circle cx="${cx}" cy="${cy}" r="9" fill="transparent"/><circle cx="${cx}" cy="${cy}" r="4.5" fill="${KOL.mistral}" stroke="#fff" stroke-width="2"/></g>`+pod});
  if(pl){const cx=x(t(pl.data)),cy=y(pl.oper[klucz]);s+=`<g data-t="${at(opis(pl)+'<br>wydany '+pl.data)}"><circle cx="${cx}" cy="${cy}" r="9" fill="transparent"/><circle cx="${cx}" cy="${cy}" r="5" fill="${KOL.pl}" stroke="#fff" stroke-width="2"/></g><text x="${cx}" y="${cy+16}" text-anchor="middle" class="os">PL (APT4)</text>`}
  return s+'</svg>'};
 el.innerHTML=`<div style="display:flex;flex-wrap:wrap;gap:16px">${panel('belebele_pl','Belebele PL, %',80,95,[80,85,90,95],v=>f(v,0))}${panel('q3_tresc','Zadania po polsku: treść (Opus, 0–2)',1,2,[1,1.25,1.5,1.75,2],v=>f(v))}</div>`;podp(el)}
function wykresy(){if(!ZM.length)return;w_jakosc();w_strony();w_tokeny();w_start();w_bielik()}
let wt;addEventListener('resize',()=>{clearTimeout(wt);wt=setTimeout(wykresy,150)});
rysuj();wykresy();
"""

zakladki = [("Polskie modele", GLOWNA), ("Plan testów", plan_html), ("Wyniki 16–17.12", tab_wyniki)]  # test bez ogonków pominięty (Paul, 18.12.2026)
nav = "<nav class='tabs' role='tablist'>" + "".join(f"<button role='tab' aria-selected='{'true' if i == 0 else 'false'}'>{t}</button>" for i, (t, _) in enumerate(zakladki)) + "</nav>"
body = "".join(f"<div class='tab{' on' if i == 0 else ''}'>{c}</div>" for i, (_, c) in enumerate(zakladki))
strona = ("<!DOCTYPE html>\n<html lang=\"pl\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width\">\n"
          "<title>Polskie modele językowe: karty, porównanie i benchmarki</title>\n<style>" + css_v4 + CSS + "body{max-width:1100px}</style>\n"
          + nav + body + "<script>" + JS.replace("__DANE__", dane_js) + "</script>\n</html>\n")
(ROOT / "strona" / "polskie_modele.html").write_text(strona, encoding="utf-8")
print(ROOT / "strona" / "polskie_modele.html", len(strona), "modeli", len(modele), "pól", len(POLA))
