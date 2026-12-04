#!/usr/bin/env python3
"""
Le Dénicheur (gw2-cheap-unlocks) - Guild Wars 2
FR : trouve les déblocages manquants de votre compte qui s'obtiennent pour pas cher.
EN : finds the unlocks missing from your account that are cheapest to get.

    python gw2_cheap_unlocks.py API_KEY [--lang fr|en] [--max-gold 5] [--csv] [--refresh] [--no-open]
    (no argument / sans argument : interactive mode / mode interactif, used by the .exe)

Key permissions / Permissions de la clé : account + unlocks + progression (achievements / succès).  Python 3.8+, no dependency / aucune dépendance.
Default output / Sortie par défaut : gw2_cheap_unlocks_report.html (CSV only with --csv or via the report's button).
"""
import argparse, base64, csv, json, os, re, sys, time, webbrowser, urllib.request, urllib.error, urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

API = "https://api.guildwars2.com"
WIKI = {"fr": "https://wiki-fr.guildwars2.com/index.php?search=", "en": "https://wiki.guildwars2.com/index.php?search="}
LANG = "fr"
sys.setrecursionlimit(10000)

# ----------------------------------------------------------------------------- textes FR / EN
TXT = {
    "reading_unlocks": ("Lecture de vos déblocages…", "Reading your unlocks…"),
    "reading_prices": ("Lecture des prix du Comptoir…", "Reading Trading Post prices…"),
    "reading_recipes": ("Lecture des recettes…", "Reading recipes…"),
    "reading_ach": ("Lecture des succès…", "Reading achievements…"),
    "assoc": ("Association objets ↔ déblocages…", "Matching items ↔ unlocks…"),
    "nokey": ("Clé API manquante.", "Missing API key."),
    "apierr": ("Erreur API {0} sur {1} : {2}", "API error {0} on {1}: {2}"),
    "netfail": ("Échec réseau sur {0}", "Network failure on {0}"),
    "locked_file": ("  '{0}' est verrouillé (ouvert dans Excel ?) -> écriture dans '{1}'",
                    "  '{0}' is locked (open in Excel?) -> writing to '{1}'"),
    "nolimit": ("aucune limite", "no limit"),
    "summary": ("\n{0} déblocages (achat/craft) · {1} récompenses de succès",
                "\n{0} unlocks (buy/craft) · {1} achievement rewards"),
    "report": ("Rapport visuel : {0}", "Visual report: {0}"),
    "csvw": ("CSV : {0}", "CSV: {0}"),
    "yes": ("oui", "yes"),
    # aide
    "h_max": ("prix maximum en pièces d'or (sans cette option : aucune limite)", "maximum price in gold (without this option: no limit)"),
    "h_lang": ("langue : fr ou en (noms d'objets, interface et wiki)", "language: fr or en (item names, interface and wiki)"),
    "h_csv": ("écrit aussi les fichiers CSV (sinon : rapport HTML seul)", "also write the CSV files (otherwise: HTML report only)"),
    "h_noopen": ("ne pas ouvrir le rapport automatiquement", "do not open the report automatically"),
    # interface du rapport
    "title": ("Le Dénicheur – Guild Wars 2", "Le Dénicheur – Guild Wars 2"),
    "search": ("Rechercher un nom…", "Search a name…"),
    "maxgold": ("Prix max (or)", "Max price (gold)"),
    "both": ("Achat + Craft", "Buy + Craft"),
    "buy": ("Achat", "Buy"),
    "craft": ("Craft", "Craft"),
    "so_p": ("Prix croissant", "Price: low to high"),
    "so_d": ("Prix décroissant", "Price: high to low"),
    "so_n": ("Nom A→Z", "Name A→Z"),
    "so_ap": ("Plus avancés d'abord", "Most advanced first"),
    "so_ad": ("Moins avancés d'abord", "Least advanced first"),
    "all": ("Tout", "All"),
    "tab_ach": ("Succès", "Achievements"),
    "more": ("Afficher plus", "Show more"),
    "empty": ("Aucun résultat avec ces filtres.", "No result with these filters."),
    "footer": ("Données : API officielle Guild Wars 2 · prix d'achat immédiat du Comptoir au moment de la génération · le coût de craft ignore les recettes à ingrédients non achetables.",
               "Data: official Guild Wars 2 API · Trading Post instant-buy prices at generation time · craft cost ignores recipes with non-purchasable ingredients."),
    "found": ("déblocages manquants trouvés", "missing unlocks found"),
    "cap": ("plafond :", "cap:"),
    "gen": ("généré le", "generated on"),
    "achrew": ("récompenses de succès à débloquer", "achievement rewards to unlock"),
    "done": ("Terminé", "Done"),
    "locked": ("Verrouillé", "Locked"),
    "claim": ("À réclamer ou à utiliser (courrier, inventaire)", "To claim or use (mail, inventory)"),
    "or_tp": ("Ou au Comptoir :", "Or on the Trading Post:"),
    "csv": ("⬇ CSV", "⬇ CSV"),
    "buylbl": ("Achat :", "Buy:"),
    "craftlbl": ("Craft :", "Craft:"),
    "copy": ("Copier le lien", "Copy link"),
    "copied": ("Copié", "Copied"),
    "rec_ok": ("Recettes connues", "Recipes known"),
    "rec_no": ("{0} recette(s) à débloquer", "{0} recipe(s) to unlock"),
    "rec_k": ("connue", "known"),
    "rec_u": ("inconnue", "unknown"),
    "alt": ("Avec vos recettes :", "With your recipes:"),
    "known_only": ("Recettes connues seulement", "Known recipes only"),
    "cache_hit": ("Cache local : {0} entrées réutilisées (--refresh pour le reconstruire).",
                  "Local cache: {0} entries reused (--refresh to rebuild it)."),
    "h_refresh": ("ignore et reconstruit le cache local", "ignore and rebuild the local cache"),
    "press_enter": ("\nAppuyez sur Entrée pour fermer…", "\nPress Enter to close…"),
}
UNITS = (["or", "arg", "cu"], ["g", "s", "c"])
HEADS = {
    "items": (["Catégorie", "Nom", "Meilleur prix", "Méthode", "Prix achat", "Coût craft", "Recette", "Métier", "ID objet"],
              ["Category", "Name", "Best price", "Method", "Buy price", "Craft cost", "Recipe", "Profession", "Item ID"]),
    "ach": (["Catégorie", "Récompense", "Succès", "Condition", "Progression", "%", "Terminé", "Verrouillé", "Prix Comptoir", "ID objet"],
            ["Category", "Reward", "Achievement", "Requirement", "Progress", "%", "Done", "Locked", "Trading Post price", "Item ID"]),
}
CATS = ["Apparence", "Mini", "Teinture", "Planeur", "Finisher", "Tenue", "Monture", "Courrier", "Nouveauté"]
CATL = {"Apparence": ("Apparence", "Skin"), "Mini": ("Mini", "Miniature"), "Teinture": ("Teinture", "Dye"),
        "Planeur": ("Planeur", "Glider"), "Finisher": ("Finisher", "Finisher"), "Tenue": ("Tenue", "Outfit"),
        "Monture": ("Monture", "Mount skin"), "Courrier": ("Courrier", "Mail carrier"), "Nouveauté": ("Babiole", "Novelty")}


def idx():
    return 0 if LANG == "fr" else 1


def t(key, *a):
    s = TXT[key][idx()]
    return s.format(*a) if a else s


def catl(c):
    return CATL[c][idx()]


def mlabel(m):
    return t("buy") if m == "Achat" else t("craft")


# ----------------------------------------------------------------------------- API
def get(path, params=None, key=None, lang=None, soft=False):
    params = dict(params or {})
    params.setdefault("lang", lang or LANG)
    url = f"{API}{path}?{urllib.parse.urlencode(params, safe=',')}"
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(2 * (attempt + 1))
                continue
            if e.code == 404:
                return []
            if e.code in (401, 403) and soft:
                return None
            hint = t("permhint") if e.code in (401, 403) else ""
            raise SystemExit(t("apierr", e.code, path, e.read().decode(errors="ignore")[:200]) + hint)
        except urllib.error.URLError:
            time.sleep(2 * (attempt + 1))
    raise SystemExit(t("netfail", path))


def bulk(path, ids, chunk=200):
    ids = list(ids)
    chunks = [ids[i:i + chunk] for i in range(0, len(ids), chunk)]
    with ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(lambda c: get(path, {"ids": ",".join(map(str, c))}), chunks):
            yield from res


def open_out(name):
    """Ouvre un fichier en écriture ; s'il est verrouillé (ex. ouvert dans Excel), crée une copie horodatée."""
    try:
        return open(name, "w", newline="", encoding="utf-8-sig"), name
    except PermissionError:
        base, ext = os.path.splitext(name)
        alt = base + time.strftime("_%H%M%S") + ext
        print(t("locked_file", name, alt))
        return open(alt, "w", newline="", encoding="utf-8-sig"), alt


def fmt(copper):
    copper = int(round(copper))
    g, rest = divmod(copper, 10000)
    s, c = divmod(rest, 100)
    return f"{g}g {s:02d}s {c:02d}c"


# ----------------------------------------------------------------------------- cache local
CACHE, CACHE_PATH, CACHE_TTL = {}, None, 14 * 86400


def base_dir():
    return os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))


def cache_load(refresh=False):
    """Données quasi statiques (objets, recettes, apparences, succès) : gardées 14 jours, par langue. Les prix, eux, sont toujours frais."""
    global CACHE, CACHE_PATH
    CACHE_PATH = os.path.join(base_dir(), f"gw2_cheap_unlocks_cache_{LANG}.json")
    CACHE = {"_created": time.time()}
    if refresh or not os.path.exists(CACHE_PATH):
        return
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            data = json.load(f)
        if time.time() - data.get("_created", 0) <= CACHE_TTL:
            CACHE = data
            n = sum(len(v) for k, v in CACHE.items() if k != "_created")
            if n:
                print(t("cache_hit", n))
    except (OSError, ValueError):
        pass


def cache_save():
    try:
        tmp = CACHE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(CACHE, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, CACHE_PATH)
    except OSError:
        pass  # dossier en lecture seule : on continue sans cache


def cached_bulk(path, ids, slim=None):
    """Comme bulk(), mais ne télécharge que les identifiants absents du cache."""
    store = CACHE.setdefault(path, {})
    ids = list(ids)
    missing = [i for i in ids if str(i) not in store]
    for e in bulk(path, missing):
        store[str(e["id"])] = slim(e) if slim else e
    for i in missing:
        store.setdefault(str(i), None)  # identifiant inconnu de l'API : on ne le redemande pas
    return [store[str(i)] for i in ids if store.get(str(i)) is not None]


def _pick(e, keys):
    return {k: e[k] for k in keys if k in e}


def slim_cat(e):
    d = _pick(e, ("id", "name", "icon", "item_id", "item", "unlock_items", "unlock_item"))
    if e.get("cloth"):
        d["cloth"] = {"rgb": e["cloth"].get("rgb")}
    return d


def slim_recipe(e):
    return _pick(e, ("id", "output_item_id", "output_item_count", "ingredients", "disciplines", "min_rating", "flags"))


def slim_ach(e):
    d = _pick(e, ("id", "name", "requirement", "flags", "prerequisites", "rewards"))
    d["tiers"] = [{"count": x.get("count", 1)} for x in (e.get("tiers") or [])[-1:]]
    return d


def slim_item(e):
    return _pick(e, ("id", "name", "default_skin"))


def slim_skin(e):
    return _pick(e, ("id", "flags", "icon"))


# Catégorie : (endpoint compte, endpoint catalogue, fonction -> objets qui débloquent)
SPECS = {
    "Mini": ("/v2/account/minis", "/v2/minis", lambda m: [m["item_id"]]),
    "Teinture": ("/v2/account/dyes", "/v2/colors", lambda c: [c["item"]] if c.get("item") else []),
    "Planeur": ("/v2/account/gliders", "/v2/gliders", lambda g: g.get("unlock_items", [])),
    "Finisher": ("/v2/account/finishers", "/v2/finishers", lambda f: f.get("unlock_items", [])),
    "Tenue": ("/v2/account/outfits", "/v2/outfits", lambda o: o.get("unlock_items", [])),
    "Monture": ("/v2/account/mounts/skins", "/v2/mounts/skins", lambda m: m.get("unlock_items", [])),
    "Courrier": ("/v2/account/mailcarriers", "/v2/mailcarriers", lambda m: m.get("unlock_items", [])),
    "Nouveauté": ("/v2/account/novelties", "/v2/novelties", lambda n: n.get("unlock_item", n.get("unlock_items", []))),
}


# ----------------------------------------------------------------------------- sorties
def write_csvs(rows, ach_rows):
    H = {k: v[idx()] for k, v in HEADS.items()}
    f, n1 = open_out("gw2_cheap_unlocks.csv")
    with f:
        w = csv.writer(f, delimiter=";")
        w.writerow(H["items"])
        for cat, eff, name, iid, buy, craft, method, disc, _m, cm, ck in rows:
            rec = "" if craft is None else (t("rec_u") if cm else t("rec_k"))
            w.writerow([catl(cat), name, fmt(eff), mlabel(method), fmt(buy) if buy else "", fmt(craft) if craft else "", rec, disc, iid])
    print(t("csvw", n1))
    f, n2 = open_out("gw2_cheap_unlocks_achievement.csv")
    with f:
        w = csv.writer(f, delimiter=";")
        w.writerow(H["ach"])
        for r in ach_rows:
            w.writerow([catl(r["cat"]), r["name"], r["ach"], r["req"], f"{r['cur']}/{r['mx']}", r["pct"],
                        t("yes") if r["done"] else "", t("yes") if r["locked"] else "",
                        fmt(r["buy"]) if r["buy"] else "", r["iid"]])
    print(t("csvw", n2))
def write_html(rows, limit_txt, ach, auto_open=True):
    """Rapport HTML autonome et partageable (ne contient jamais votre clé API)."""
    items = [{"cat": catl(c), "name": n, "eff": int(e), "buy": b, "craft": int(cr) if cr else None, "method": m,
              "disc": d, "iid": i, "cm": cm, "ck": int(ck) if ck is not None else None, "icon": mt.get("icon"), "rgb": mt.get("rgb")}
             for c, e, n, i, b, cr, m, d, mt, cm, ck in rows]
    ach = [dict(r, cat=catl(r["cat"])) for r in ach]
    L = {k: v[idx()] for k, v in TXT.items()}
    L["u"] = UNITS[idx()]
    L.update({"h_" + k: v[idx()] for k, v in HEADS.items()})
    payload = json.dumps({"lang": LANG, "wiki": WIKI[LANG], "L": L, "items": items, "ach": ach,
                          "limit": limit_txt, "date": time.strftime("%d/%m/%Y %H:%M" if LANG == "fr" else "%Y-%m-%d %H:%M")},
                         ensure_ascii=False).replace("</", "<\\/")
    f, out = open_out("gw2_cheap_unlocks_report.html")
    with f:
        f.write(HTML_TEMPLATE.replace("__DATA__", payload))
    print(t("report", out))
    if auto_open:
        try:
            webbrowser.open("file:///" + os.path.abspath(out).replace("\\", "/"))
        except Exception:
            pass


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Le Dénicheur</title>
<style>
:root{--bg:#0f1218;--card:#181d27;--txt:#e8ecf3;--mut:#8b95a7;--acc:#e4b04a;--line:#262d3b;--g:#f0c64f;--s:#c3cad6;--c:#d58a5a;--ok:#4cc38a;--cr:#6aa7ff;--bad:#ef6b6b}
@media(prefers-color-scheme:light){:root{--bg:#f4f1ea;--card:#fff;--txt:#1b2230;--mut:#667085;--acc:#a8731a;--line:#e3ddd0;--g:#a8731a;--s:#6b7686;--c:#9a5a2f;--ok:#1f8f5f;--cr:#2f6fd0;--bad:#c0392b}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.4 system-ui,Segoe UI,Roboto,sans-serif}
header{padding:28px 20px 8px;max-width:1200px;margin:auto}
h1{margin:0;font-size:26px}h1 span{color:var(--acc)}
.sub{color:var(--mut);margin-top:4px;font-size:13px}
.wrap{max-width:1200px;margin:auto;padding:0 20px 40px}
.bar{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0}
.bar input,.bar select,.btn{background:var(--card);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font:inherit}
.btn{cursor:pointer}.btn:hover{border-color:var(--acc)}
.bar input[type=search]{flex:1;min-width:180px}.bar input[type=number]{width:130px}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
.tab{background:var(--card);border:1px solid var(--line);color:var(--txt);border-radius:999px;padding:7px 14px;cursor:pointer;font:inherit}
.tab.on{background:var(--acc);color:#1b1305;border-color:var(--acc);font-weight:600}.tab small{opacity:.7;margin-left:4px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}
.card{display:flex;gap:12px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;text-decoration:none;color:inherit}
.card:hover{border-color:var(--acc)}
.ic{width:56px;height:56px;border-radius:10px;background:var(--line);flex:none;display:grid;place-items:center;overflow:hidden}
.ic img{width:100%;height:100%;object-fit:cover}.sw{width:34px;height:34px;border-radius:50%;border:2px solid rgba(255,255,255,.3)}
.bd{min-width:0;flex:1}h3{margin:0 0 4px;font-size:15px;overflow-wrap:anywhere}
.meta{display:flex;gap:6px;align-items:center;font-size:12px;color:var(--mut);flex-wrap:wrap}
.tag{padding:1px 8px;border-radius:999px;font-weight:600;font-size:11px;border:1px solid currentColor}.tag.Achat{color:var(--ok)}.tag.Craft{color:var(--cr)}
.price{margin-top:6px;font-size:17px;font-weight:700}.g{color:var(--g)}.s{color:var(--s)}.c{color:var(--c)}.co{width:14px;height:14px;margin:0 7px 0 3px;vertical-align:-2px}
.det{color:var(--mut);font-size:12px;margin-top:3px}s{opacity:.55}
.pb{height:6px;background:var(--line);border-radius:99px;margin:8px 0 4px;overflow:hidden}.pb div{height:100%;background:var(--ok)}
.tag.Fini{color:var(--ok)}.tag.Lock{color:var(--mut)}.req{font-size:12px;color:var(--mut);margin-top:3px}
.tag.Known{color:var(--ok)}.tag.Block{color:var(--bad)}.chk{display:flex;align-items:center;gap:6px;color:var(--mut);font-size:13px}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px}.dot.good{background:var(--ok)}.dot.bad{background:var(--bad)}
.cp{margin-top:8px;background:transparent;border:1px solid var(--line);color:var(--mut);border-radius:8px;padding:3px 9px;font:inherit;font-size:12px;cursor:pointer}.cp:hover{border-color:var(--acc);color:var(--txt)}
.more{display:block;margin:20px auto;background:var(--acc);color:#1b1305;border:0;border-radius:10px;padding:10px 22px;font:inherit;font-weight:600;cursor:pointer}
.empty{color:var(--mut);padding:40px;text-align:center}
footer{color:var(--mut);font-size:12px;text-align:center;padding:20px}
</style></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="cg" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7.2" fill="#e8b830" stroke="#a87a10" stroke-width="1.2"/><circle cx="8" cy="8" r="4.6" fill="none" stroke="#a87a10" stroke-width="1" opacity=".6"/><path d="M4.6 6a4.2 4.2 0 0 1 4.6-2.2" fill="none" stroke="#fff6c8" stroke-width="1.3" stroke-linecap="round" opacity=".85"/></symbol>
<symbol id="cs" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7.2" fill="#c9d0da" stroke="#7c8696" stroke-width="1.2"/><circle cx="8" cy="8" r="4.6" fill="none" stroke="#7c8696" stroke-width="1" opacity=".6"/><path d="M4.6 6a4.2 4.2 0 0 1 4.6-2.2" fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".9"/></symbol>
<symbol id="cc" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7.2" fill="#cf7a45" stroke="#8a4a22" stroke-width="1.2"/><circle cx="8" cy="8" r="4.6" fill="none" stroke="#8a4a22" stroke-width="1" opacity=".6"/><path d="M4.6 6a4.2 4.2 0 0 1 4.6-2.2" fill="none" stroke="#ffd9bd" stroke-width="1.3" stroke-linecap="round" opacity=".85"/></symbol>
</defs></svg>
<header><h1>Le Dénicheur <span>· Guild Wars 2</span></h1>
<div class="sub" id="sub"></div></header>
<div class="wrap">
<div class="bar">
<input type="search" id="q">
<input type="number" id="mx" min="0" step="1">
<select id="md"></select>
<select id="so"><option value="p"></option><option value="d"></option><option value="n"></option></select>
<label class="chk"><input type="checkbox" id="kn"><span id="knl"></span></label>
<button class="btn" id="csv"></button>
</div>
<div class="tabs" id="tabs"></div>
<div class="grid" id="grid"></div>
<button class="more" id="more" hidden></button>
</div>
<footer id="foot"></footer>
<script id="d" type="application/json">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById("d").textContent),L=D.L;
const $=id=>document.getElementById(id);
const esc=t=>String(t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const coin=(id,u)=>`<svg class="co" role="img" aria-label="${u}"><use href="#${id}"/></svg>`;
function money(v){v=Math.round(v);const g=Math.floor(v/10000),s=Math.floor(v%10000/100),c=v%100,u=L.u;
 return (g?`<span class="g">${g}</span>${coin("cg",u[0])}`:"")+((g||s)?`<span class="s">${s}</span>${coin("cs",u[1])}`:"")+`<span class="c">${c}</span>${coin("cc",u[2])}`}
function txt(v){v=Math.round(v);return Math.floor(v/10000)+"g "+String(Math.floor(v%10000/100)).padStart(2,"0")+"s "+String(v%100).padStart(2,"0")+"c"}
const ml=m=>m==="Achat"?L.buy:L.craft;
const wiki=n=>D.wiki+encodeURIComponent(n);
const cats=[...new Set(D.items.map(i=>i.cat))];
let tab="all",shown=60,cur=null;
document.documentElement.lang=D.lang;document.title=L.title;
$("q").placeholder=L.search;$("mx").placeholder=L.maxgold;$("csv").textContent=L.csv;$("knl").textContent=L.known_only;$("more").textContent=L.more;$("foot").textContent=L.footer;
$("md").innerHTML=`<option value="">${L.both}</option><option value="Achat">${L.buy}</option><option value="Craft">${L.craft}</option>`;
function dl(name,rows){const csv="\ufeff"+rows.map(r=>r.map(x=>'"'+String(x==null?"":x).replace(/"/g,'""')+'"').join(";")).join("\r\n");
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
$("csv").onclick=()=>{if(cur)dl(cur.name,[cur.head,...cur.rows])};
const kn=$("kn");
function view(i){if(!kn.checked)return i;
 const o=[];if(i.buy!=null)o.push([i.buy,"Achat"]);if(i.ck!=null)o.push([i.ck,"Craft"]);
 if(!o.length)return null;o.sort((a,b)=>a[0]-b[0]);return {...i,eff:o[0][0],method:o[0][1],craft:i.ck,cm:0}}
function chat(id){return "[&"+btoa(String.fromCharCode(2,1,id&255,(id>>8)&255,(id>>16)&255,(id>>24)&255))+"]"}
function copyText(s){if(navigator.clipboard&&window.isSecureContext)return navigator.clipboard.writeText(s);
 return new Promise((ok,ko)=>{const x=document.createElement("textarea");x.value=s;document.body.appendChild(x);x.select();
  try{document.execCommand("copy")?ok():ko()}catch(e){ko()}x.remove()})}
$("grid").onclick=e=>{const b=e.target.closest(".cp");if(!b)return;e.preventDefault();e.stopPropagation();
 const code=chat(+b.dataset.id);
 copyText(code).then(()=>{b.textContent="✓ "+L.copied;setTimeout(()=>{b.textContent="🔗 "+L.copy},1500)}).catch(()=>window.prompt(L.copy,code))};
function tabs(){const t=[["all",L.all,D.items.length],...cats.map(c=>[c,c,D.items.filter(i=>i.cat===c).length])];
 if(D.ach.length)t.push(["ach",L.tab_ach,D.ach.length]);
 $("tabs").innerHTML=t.map(([id,n,k])=>`<button class="tab ${id===tab?"on":""}" data-t="${esc(id)}">${esc(n)}<small>${k}</small></button>`).join("");
 document.querySelectorAll(".tab").forEach(b=>b.onclick=()=>{tab=b.dataset.t;shown=60;tabs();render()})}
function vis(o){return o.icon?`<img src="${esc(o.icon)}" loading="lazy" alt="" onerror="this.remove()">`:(o.rgb?`<div class="sw" style="background:rgb(${o.rgb.join(",")})"></div>`:"")}
function render(){
 const q=$("q").value.toLowerCase().trim(),mx=parseFloat($("mx").value),md=$("md").value,so=$("so").value;
 const so0=$("so").options,isA=tab==="ach";
 so0[0].text=isA?L.so_ap:L.so_p;so0[1].text=isA?L.so_ad:L.so_d;so0[2].text=L.so_n;
 let html="",total=0;
 if(isA){
  let l=D.ach.filter(a=>!q||(a.name+" "+a.ach).toLowerCase().includes(q));
  l.sort(so==="n"?(a,b)=>a.name.localeCompare(b.name,D.lang):so==="d"?(a,b)=>a.pct-b.pct:(a,b)=>b.pct-a.pct||a.remaining-b.remaining);total=l.length;
  cur={name:"gw2_cheap_unlocks_achievement.csv",head:L.h_ach,rows:l.map(a=>[a.cat,a.name,a.ach,a.req,a.cur+"/"+a.mx,a.pct,a.done?L.yes:"",a.locked?L.yes:"",a.buy?txt(a.buy):"",a.iid])};
  html=l.slice(0,shown).map(a=>`<a class="card" href="${wiki(a.name)}" target="_blank" rel="noopener"><div class="ic">${vis(a)}</div><div class="bd"><h3>${esc(a.name)}</h3>
   <div class="meta">${a.done?`<span class="tag Fini">${L.done}</span>`:""}${a.locked?`<span class="tag Lock">${L.locked}</span>`:""}<span>${esc(a.cat)}</span></div>
   <div class="pb"><div style="width:${a.pct}%"></div></div>
   <div class="det">${a.done?L.claim:a.cur+" / "+a.mx+" · "+a.pct+"%"} · ${esc(a.ach)}</div>
   ${a.req?`<div class="req">${esc(a.req)}</div>`:""}
   ${a.buy?`<div class="det">${L.or_tp} ${money(a.buy)}</div>`:""}
   <button class="cp" data-id="${a.iid}">🔗 ${L.copy}</button></div></a>`).join("");
 }else{
  let l=D.items.map(view).filter(Boolean).filter(i=>(tab==="all"||i.cat===tab)&&(!q||i.name.toLowerCase().includes(q))&&(!md||i.method===md)&&(isNaN(mx)||i.eff<=mx*10000));
  l.sort({p:(a,b)=>a.eff-b.eff,d:(a,b)=>b.eff-a.eff,n:(a,b)=>a.name.localeCompare(b.name,D.lang)}[so]);total=l.length;
  cur={name:"gw2_cheap_unlocks.csv",head:L.h_items,rows:l.map(i=>[i.cat,i.name,txt(i.eff),ml(i.method),i.buy?txt(i.buy):"",i.craft?txt(i.craft):"",i.craft==null?"":(i.cm?L.rec_u:L.rec_k),i.disc||"",i.iid])};
  html=l.slice(0,shown).map(i=>`<a class="card" href="${wiki(i.name)}" target="_blank" rel="noopener"><div class="ic">${vis(i)}</div><div class="bd"><h3>${esc(i.name)}</h3>
   <div class="meta"><span class="tag ${i.method}">${ml(i.method)}</span><span>${esc(i.cat)}</span>${i.craft!=null?`<span class="tag ${i.cm?"Block":"Known"}">${i.cm?L.rec_no.replace("{0}",i.cm):L.rec_ok}</span>`:""}</div>
   <div class="price">${money(i.eff)}</div>
   <div class="det">${L.buylbl} ${i.buy?money(i.buy):"—"} · ${L.craftlbl} ${i.craft!=null?`<span class="dot ${i.cm?"bad":"good"}"></span>${money(i.craft)}`:"—"}${i.craft!=null&&i.disc?" · "+esc(i.disc):""}${i.cm&&i.ck!=null?`<br>${L.alt} ${money(i.ck)}`:""}</div>
   <button class="cp" data-id="${i.iid}">🔗 ${L.copy}</button></div></a>`).join("");
 }
 $("grid").innerHTML=html||`<div class="empty">${L.empty}</div>`;
 $("more").hidden=total<=shown;
}
$("sub").textContent=`${D.items.length} ${L.found} · ${L.cap} ${D.limit} · ${L.gen} ${D.date}`+(D.ach.length?` · ${D.ach.length} ${L.achrew}`:"");
["q","mx","md","so","kn"].forEach(id=>$(id).oninput=()=>{shown=60;render()});
$("more").onclick=()=>{shown+=60;render()};
tabs();render();
</script></body></html>"""


# ----------------------------------------------------------------------------- programme principal
def main():
    global LANG
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--lang", default="fr")
    LANG = "en" if pre.parse_known_args()[0].lang.lower().startswith("en") else "fr"

    ap = argparse.ArgumentParser(description="Le Dénicheur - gw2-cheap-unlocks")
    ap.add_argument("key", nargs="?", default=os.environ.get("GW2_API_KEY"))
    ap.add_argument("--lang", default="fr", choices=["fr", "en"], help=t("h_lang"))
    ap.add_argument("--max-gold", "--max-or", dest="max_gold", type=float, default=None, help=t("h_max"))
    ap.add_argument("--csv", action="store_true", help=t("h_csv"))
    ap.add_argument("--no-open", action="store_true", help=t("h_noopen"))
    ap.add_argument("--refresh", action="store_true", help=t("h_refresh"))
    a = ap.parse_args()
    if not a.key:
        sys.exit(t("nokey"))
    limit = int(a.max_gold * 10000) if a.max_gold else float("inf")
    limit_txt = fmt(limit) if a.max_gold else t("nolimit")

    cache_load(a.refresh)
    print(t("reading_unlocks"))
    owned = {"Apparence": set(get("/v2/account/skins", key=a.key))}
    item_to_unlock, meta = {}, {}
    for cat, (acc, cat_path, unlock_fn) in SPECS.items():
        raw = get(acc, key=a.key)
        owned[cat] = {x["id"] for x in raw if x.get("permanent", True)} if raw and isinstance(raw[0], dict) else set(raw)
        for e in cached_bulk(cat_path, get(cat_path), slim_cat):
            meta[(cat, e["id"])] = {"icon": e.get("icon"), "rgb": (e.get("cloth") or {}).get("rgb")}
            for it in unlock_fn(e):
                item_to_unlock[it] = (cat, e["id"], e["name"])

    print(t("reading_prices"))
    prices = {}
    for p in bulk("/v2/commerce/prices", get("/v2/commerce/prices")):
        s = p.get("sells", {})
        if s.get("quantity", 0) > 0 and s.get("unit_price", 0) > 0:
            prices[p["id"]] = s["unit_price"]  # achat immédiat

    print(t("reading_recipes"))
    recipes = defaultdict(list)
    for r in cached_bulk("/v2/recipes", get("/v2/recipes"), slim_recipe):
        recipes[r["output_item_id"]].append(r)
    known = set(get("/v2/account/recipes", key=a.key))  # recettes débloquées sur le compte

    cmemo, busy = {}, set()

    def unit_cost(item_id, ko):
        """(coût, nb de recettes à débloquer) du moyen le moins cher pour obtenir 1 exemplaire."""
        opts = []
        if item_id in prices:
            opts.append((prices[item_id], 0))
        cc = craft_cost(item_id, ko)
        if cc:
            opts.append((cc[0], cc[2]))
        return min(opts) if opts else None

    def craft_cost(item_id, ko):
        """(coût unitaire, métier, recettes à débloquer) ou None si un ingrédient n'est pas achetable.
        ko=True : n'utilise que les recettes déjà connues du compte."""
        key = (item_id, ko)
        if key in cmemo:
            return cmemo[key]
        if key in busy:
            return None
        busy.add(key)
        best = None
        for r in recipes.get(item_id, []):
            miss = 0 if (r["id"] in known or "AutoLearned" in r.get("flags", [])) else 1
            if ko and miss:
                continue
            total, ok = 0, True
            for ing in r["ingredients"]:
                itype = ing.get("type", "Item")
                iid = ing.get("id", ing.get("item_id"))
                if itype == "Currency" and iid == 1:
                    total += ing["count"]
                    continue
                if itype != "Item" or iid is None:
                    ok = False
                    break
                c = unit_cost(iid, ko)
                if c is None:
                    ok = False
                    break
                total += c[0] * ing["count"]
                miss += c[1]
            if ok:
                c = total / max(r.get("output_item_count", 1), 1)
                if best is None or (c, miss) < (best[0], best[2]):
                    best = (c, f"{'/'.join(r.get('disciplines', [])) or 'Forge'} {r.get('min_rating', '')}".strip(), miss)
        busy.discard(key)
        cmemo[key] = best
        return best

    print(t("reading_ach"))
    raw_ach = get("/v2/account/achievements", key=a.key, soft=True)
    if raw_ach is None:  # clé sans la permission "progression" : on saute les succès
        print(t("noprog"))
        achs, acc_ach = [], {}
    else:
        achs = cached_bulk("/v2/achievements", get("/v2/achievements"), slim_ach)
        acc_ach = {x["id"]: x for x in raw_ach}
    reward_items = {rw["id"] for ach in achs for rw in ach.get("rewards", []) if rw.get("type") == "Item"}

    print(t("assoc"))
    cand = [i for i in set(i for i, p in prices.items() if p <= limit) | set(recipes) | reward_items
            if i not in item_to_unlock]
    for it in cached_bulk("/v2/items", cand, slim_item):
        if it.get("default_skin"):
            item_to_unlock[it["id"]] = ("Apparence", it["default_skin"], it["name"])

    # Écarte les "apparences" techniques/invisibles (jamais listées dans la garde-robe)
    pending = {u for c, u, _ in item_to_unlock.values() if c == "Apparence" and u not in owned["Apparence"]}
    visible = set()
    for sk in cached_bulk("/v2/skins", pending, slim_skin):
        if "ShowInWardrobe" in sk.get("flags", []):
            visible.add(sk["id"])
            meta[("Apparence", sk["id"])] = {"icon": sk.get("icon")}
    item_to_unlock = {i: v for i, v in item_to_unlock.items() if v[0] != "Apparence" or v[1] in visible}
    cache_save()

    # Récompenses de succès non obtenues (classées par progression)
    ach_best = {}
    for ach in achs:
        st = acc_ach.get(ach["id"], {})
        done = bool(st.get("done"))
        tiers = ach.get("tiers") or [{"count": 1}]
        mx = st.get("max") or tiers[-1].get("count") or 1
        cur = mx if done else min(st.get("current", 0), mx)
        locked = "RequiresUnlock" in ach.get("flags", []) or any(
            not acc_ach.get(pq, {}).get("done") for pq in ach.get("prerequisites", []))
        req = re.sub(r"<[^>]+>", "", ach.get("requirement", "")).replace("[%str1%]", str(mx)).strip()
        for rw in ach.get("rewards", []):
            info = item_to_unlock.get(rw.get("id")) if rw.get("type") == "Item" else None
            if not info or info[1] in owned[info[0]]:
                continue
            k = (info[0], info[1])
            row = {"cat": info[0], "name": info[2], "ach": ach["name"], "req": req, "cur": cur, "mx": mx,
                   "pct": int(100 * cur / mx), "remaining": mx - cur, "done": done, "locked": locked,
                   "buy": prices.get(rw["id"]), "icon": meta.get(k, {}).get("icon"),
                   "rgb": meta.get(k, {}).get("rgb"), "iid": rw["id"]}
            if k not in ach_best or row["pct"] > ach_best[k]["pct"]:
                ach_best[k] = row
    ach_rows = sorted(ach_best.values(), key=lambda r: (-r["pct"], r["remaining"]))

    best = {}
    for item_id, (cat, uid, name) in item_to_unlock.items():
        if uid in owned[cat]:
            continue
        buy = prices.get(item_id)
        cr = craft_cost(item_id, False)
        ck = craft_cost(item_id, True)
        craft = cr[0] if cr else None
        opts = [(v, m) for v, m in ((buy, "Achat"), (craft, "Craft")) if v]
        if not opts:
            continue
        eff, method = min(opts)
        if eff > limit:
            continue
        k = (cat, uid)
        if k not in best or eff < best[k][0]:
            best[k] = (eff, name, item_id, buy, craft, method, cr[1] if cr else "", meta.get(k, {}),
                       cr[2] if cr else 0, ck[0] if ck else None)
    rows = sorted(((c, *v) for (c, _), v in best.items()), key=lambda r: r[1])

    print(t("summary", len(rows), len(ach_rows)))
    write_html(rows, limit_txt, ach_rows, not a.no_open)
    if a.csv:
        write_csvs(rows, ach_rows)


def wizard():
    """Sans argument (double-clic sur l'exe) : pose les questions au lieu d'exiger une ligne de commande."""
    try:
        lang = input("Langue / Language [fr/en] (Entrée = fr) : ").strip().lower()
    except EOFError:
        return
    lang = "en" if lang.startswith("en") else "fr"
    key = os.environ.get("GW2_API_KEY")
    if not key:
        # Saisie visible : une saisie masquée (getpass) n'accepte pas le collage dans la console Windows.
        key = input("Collez votre clé API (elle sera visible, l'écran est effacé ensuite) : " if lang == "fr"
                    else "Paste your API key (it will be visible, the screen is cleared afterwards): ")
        key = key.strip().strip("\"'")
        os.system("cls" if os.name == "nt" else "clear")
    sys.argv = [sys.argv[0]] + ([key] if key else []) + ["--lang", lang]


if __name__ == "__main__":
    # Double-clic sur l'exe (ou lancement sans argument) : mode interactif, avec pause finale pour lire les messages.
    interactive = len(sys.argv) == 1 and (getattr(sys, "frozen", False) or (sys.stdin is not None and sys.stdin.isatty()))
    rc = 0
    try:
        if interactive:
            wizard()
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            print(e.code, file=sys.stderr)
            rc = 1
    except Exception:  # erreur inattendue : on l'affiche (et on la garde dans un fichier) au lieu de fermer la fenêtre
        import traceback
        err = traceback.format_exc()
        print(err, file=sys.stderr)
        try:
            with open(os.path.join(base_dir(), "gw2_cheap_unlocks_error.log"), "w", encoding="utf-8") as f:
                f.write(err)
        except OSError:
            pass
        rc = 1
    if interactive:
        try:
            input(t("press_enter"))
        except (EOFError, RuntimeError):
            pass
    sys.exit(rc)
