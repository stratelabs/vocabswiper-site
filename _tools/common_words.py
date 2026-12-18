#!/usr/bin/env python3
"""The 1000 most common English words, one page per language the app explains English in.

    /en/english/1000-most-common-words/                     in English, with a plain-English meaning
    /pt-br/ingles/palavras-mais-usadas-em-ingles/           "palavras mais usadas em inglês"
    /hi/<slug>/                                             … one per _tools/l10n/<language>.json

Every word, pronunciation, level and meaning comes from the app's English deck
(../vocabswiper_ios/decks/words_en_en.json), the deck a learner swipes in the app. The order is how
often each word is said in films and TV shows (the zipf values the app uses), so the list is the
English people actually hear. A word with no meaning in a language is skipped there, so every page
still has 1000 rows. The page text is in _tools/l10n/<language>.json under "common"; {p100} and
{p1000} in it are worked out here from the same frequencies.

    python3 _tools/common_words.py      # writes the pages
    python3 _tools/learn_pages.py       # also calls this and lists them in the sitemap

A language sits under its English hub (/tr/ingilizce/…) when the l10n file names one ("hub"),
otherwise straight under its folder (/hi/…).
"""
import glob
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"
DECK = os.path.join(os.path.dirname(ROOT), "vocabswiper_ios", "decks", "words_en_en.json")
N = 1000
BLOCK = 100
LEVELS = ("A1", "A2", "B1", "B2", "C1", "C2")

# Left out of the list:
#  - sound labels that subtitles write as words (narrator, applause, laughter)
#  - words counted mostly as a name or brand while the deck teaches another sense
#    (trump the card, twitter the bird sound, nick a small cut, ray of light)
#  - halves of contractions (haven from haven't), the prefix anti, cent from "per cent"
#  - ma and yo, and two words that can get a page blocked by school filters (sex, gay)
SKIP = {"narrator", "applause", "laughter", "trump", "twitter", "nick", "ray", "anti", "cent",
        "haven", "don", "isn", "aren", "didn", "wasn", "couldn", "wouldn", "shouldn", "ain", "doesn",
        "hasn", "hadn", "weren", "mustn", "needn", "ma", "yo", "sex", "gay"}

STYLE = """<style>
.cw-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:18px}
.cw-facts div{background:var(--bg2);border-radius:16px;padding:18px 16px;text-align:center}
.cw-facts b{display:block;font-size:28px;font-weight:900;color:var(--accent2);line-height:1.1}
.cw-facts span{display:block;font-size:14px;color:var(--muted);margin-top:6px;line-height:1.5}
.cw-tools{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;justify-content:space-between}
.cw-hide{font-weight:700;font-size:15px;cursor:pointer;display:flex;gap:8px;align-items:center}
.cw-hide input{width:18px;height:18px;accent-color:var(--accent)}
.cw-jump{font-size:13.5px;color:var(--muted);display:flex;flex-wrap:wrap;gap:4px 10px}
.cw-jump a{color:var(--accent2);font-weight:700;text-decoration:none}
.cw-tip{font-size:13.5px;color:var(--muted);margin-top:8px}
.cw-block{margin-top:26px;font-size:18px}
.cw{width:100%;border-collapse:collapse;margin-top:8px;font-size:15.5px}
.cw th{font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted);text-align:start;padding:6px 8px;border-bottom:1px solid var(--line)}
.cw td{padding:8px;border-bottom:1px solid var(--line);vertical-align:middle}
.cw .n{color:var(--muted);font-size:12.5px;width:2.8em}
.cw .w{font-weight:800;font-size:16.5px;white-space:nowrap}
.cw .w .say{width:28px;height:28px;vertical-align:middle;margin-inline-start:8px}
.cw .ipa{color:var(--accent2);font-size:13.5px;white-space:nowrap}
.cw .lv{font-size:12px;font-weight:800;color:var(--muted);text-align:center;width:3em}
.cw-hidden .cw .m{filter:blur(7px);cursor:pointer;user-select:none}
.cw-hidden .cw .m.shown{filter:none}
.cw-how{display:grid;gap:14px;margin-top:10px}
.cw-how h3{font-size:16.5px}
.cw-how p,.cw-faq p{color:var(--muted);line-height:1.6;margin-top:4px}
.cw-faq details{border-bottom:1px solid var(--line);padding:12px 0}
.cw-faq summary{font-weight:800;cursor:pointer}
.cw-credit{font-size:12.5px;color:var(--muted);margin-top:16px}
.cw-more{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:12px}
@media(max-width:640px){.cw-facts{grid-template-columns:1fr}.cw .ipa,.cw th.ipa{display:none}.cw{font-size:15px}}
</style>"""

HIDE_JS = """<script>
(function(){
  var box=document.getElementById('cw-hide'), main=document.querySelector('main');
  if(!box)return;
  box.addEventListener('change',function(){
    main.classList.toggle('cw-hidden',box.checked);
    [].forEach.call(main.querySelectorAll('.cw .m.shown'),function(c){c.classList.remove('shown');});
  });
  main.addEventListener('click',function(e){
    var c=e.target.closest('.cw .m');
    if(c&&main.classList.contains('cw-hidden'))c.classList.toggle('shown');
  });
})();
</script>"""


def esc(s):
    return html.escape(str(s), quote=True)


def ranked_words():
    """The deck's English words, most said first: one list of entries per written word."""
    by_word = {}
    for e in json.load(open(DECK, encoding="utf-8")):
        if any(t.startswith("quality:") for t in e["tags"]):
            continue
        w = e["translations"]["en"]["word"].strip()
        # A hyphen or space means a phrase, whose count is really its first word's (so-so, all-out).
        if not w or re.search(r"[\s-]", w) or w.lower() in SKIP:
            continue
        by_word.setdefault(w.lower(), []).append(e)
    zipf = lambda es: max(e["translations"]["en"].get("zipf") or 0 for e in es)
    return sorted(by_word.values(), key=lambda es: (-zipf(es), min(e["id"] for e in es)))


def share(groups):
    """The part of all words said in films and TV that these words make up (zipf = log10 per billion)."""
    return sum(10 ** max(e["translations"]["en"].get("zipf") or 0 for e in es) for es in groups) / 1e9


def level(es):
    tags = {t.split(":")[1] for e in es for t in e["tags"] if t.startswith("cefr:")}
    return next((l for l in LEVELS if l in tags), "")


def meanings(es, deck):
    out = []
    for e in sorted(es, key=lambda e: e["id"]):
        m = e["concept"] if deck == "en" else (e["translations"].get(deck) or {}).get("word", "")
        m = (m or "").strip()
        if re.search(r"\w", m) and m not in out:  # "-" or "—" in a deck means no word of its own
            out.append(m)
    return out[:2]


def rows(deck, ranked):
    out = []
    for es in ranked:
        m = meanings(es, deck)
        if not m:
            continue
        en = es[0]["translations"]["en"]
        out.append((en["word"].strip(), (en.get("ipa") or "").strip(), m, level(es)))
        if len(out) == N:
            break
    if len(out) < N:
        raise SystemExit(f"{deck}: only {len(out)} words have a meaning")
    return out


def languages(only=None):
    """Every _tools/l10n/<language>.json with a "common" block, English first.
    With only, a file outside it that is broken or half written is left out with a note."""
    out = []
    for path in sorted(glob.glob(os.path.join(HERE, "l10n", "*.json"))):
        mine = not only or os.path.basename(path)[:-5] in only
        try:
            L = json.load(open(path, encoding="utf-8"))
            if "common" in L:
                page_path(L)
                out.append(L)
        except (ValueError, KeyError, TypeError) as e:
            if mine:
                raise SystemExit(f"{os.path.basename(path)}: {e!r}")
            print(f"note: left out {os.path.basename(path)} for now ({e!r})", file=sys.stderr)
    return sorted(out, key=lambda L: (L["deck"] != "en", L["deck"]))


def page_path(L):
    hub = f'{L["hub"]}/' if L.get("hub") else ""
    return f'{L["folder"]}/{hub}{L["common"]["slug"]}/'


def tests():
    """The English vocabulary test page per language (english_test_pages.py), if it has one."""
    out = {}
    for f in glob.glob(os.path.join(HERE, "entest", "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        # entest/en.json is only the source the tests were translated from: no page of its own
        if isinstance(d, dict) and d.get("path") and os.path.exists(os.path.join(ROOT, d["path"], "index.html")):
            out[d["lang"]] = (d["path"], d["crumb"])
    return out


def fill(v, nums):
    """{p100} and {p1000} filled in, in strings and in lists of strings."""
    if isinstance(v, list):
        return [fill(x, nums) for x in v]
    if isinstance(v, str):
        return v.replace("{p100}", nums["p100"]).replace("{p1000}", nums["p1000"])
    return v


def localise(page, L, H):
    """The shared header, badges and footer in this page's language, store links tagged."""
    ui = L.get("ui", {})
    page = page.replace('<html lang="en">', f'<html lang="{L["code"]}" dir="{L.get("dir", "ltr")}">', 1)
    if ui.get("get"):
        page = page.replace(">Get the app</a>", f">{esc(ui['get'])}</a>")
    for en, out in ui.get("badge", []) + ui.get("foot", []):
        page = page.replace(en, out)
    tag = L["store_tag"]
    page = page.replace(f'"{H["APP_STORE"]}"', f'"{H["APP_STORE"]}?ct=web-{tag}&mt=8"')
    page = page.replace(f'"{H["PLAY_STORE"]}"', f'"{H["PLAY_STORE"]}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')
    return page


def table(block, start, L, c):
    trs = []
    for i, (word, ipa, mean, lv) in enumerate(block, start):
        trs.append(f'<tr><td class="n">{i}</td>'
                   f'<td class="w"><span lang="en">{esc(word)}</span>'
                   f'<button class="say" type="button" data-say="{esc(word)}" aria-label="{esc(c["hear"])}: {esc(word)}"></button></td>'
                   f'<td class="ipa" lang="en">{esc(ipa)}</td>'
                   f'<td class="m" lang="{L["code"]}">{esc(", ".join(mean))}</td>'
                   f'<td class="lv">{lv}</td></tr>')
    head = (f'<thead><tr><th>#</th><th>{esc(c["col_word"])}</th><th class="ipa">{esc(c["col_ipa"])}</th>'
            f'<th>{esc(c["col_mean"])}</th><th>{esc(c["col_level"])}</th></tr></thead>')
    return f'<table class="cw">{head}<tbody>{"".join(trs)}</tbody></table>'


def page(L, words, nums, alt, H, test):
    c = {k: fill(v, nums) for k, v in L["common"].items()}
    path = page_path(L)
    url, up = f"{SITE}/{path}", "../" * path.count("/")
    home_path = f'{L["folder"]}/' if L.get("home") and os.path.exists(os.path.join(ROOT, L["folder"], "index.html")) else ""
    hub_path = f'{L["folder"]}/{L["hub"]}/' if L.get("hub") else None
    if hub_path and not os.path.exists(os.path.join(ROOT, hub_path, "index.html")):
        hub_path = None

    crumbs = [(c["home"], home_path)] + ([(c["hub_crumb"], hub_path)] if hub_path and c.get("hub_crumb") else [])
    eyebrow = " / ".join(f'<a href="{up}{p}">{esc(n)}</a>' for n, p in crumbs)
    items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{p}"} for i, (n, p) in enumerate(crumbs)]
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": c["crumb"], "item": url})
    plain = lambda s: re.sub(r"<[^>]+>", "", s)
    jsonld = ('<script type="application/ld+json">' + json.dumps([
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items},
        {"@context": "https://schema.org", "@type": "LearningResource", "name": c["h1"], "description": c["desc"],
         "inLanguage": L["code"], "teaches": "English vocabulary", "learningResourceType": "word list",
         "isAccessibleForFree": True, "url": url},
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": L["code"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in c["faq"]]}],
        ensure_ascii=False) + "</script>")

    facts = "".join(f"<div><b>{esc(big)}</b><span>{esc(text)}</span></div>" for big, text in c["facts"])
    blocks = [words[i:i + BLOCK] for i in range(0, len(words), BLOCK)]
    jump = " ".join(f'<a href="#w{i * BLOCK + 1}">{i * BLOCK + 1}-{i * BLOCK + len(b)}</a>' for i, b in enumerate(blocks))
    lists = "".join(f'<h2 class="cw-block" id="w{i * BLOCK + 1}">{i * BLOCK + 1}-{i * BLOCK + len(b)}</h2>'
                    + table(b, i * BLOCK + 1, L, c) for i, b in enumerate(blocks))
    how = "".join(f"<div><h3>{esc(h)}</h3><p>{esc(p)}</p></div>" for h, p in c["how"])
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in c["faq"])
    more = []
    if test:
        more.append(f'<a class="pill" href="{up}{test[0]}">{esc(test[1])}</a>')
    if hub_path and c.get("lessons"):
        more.append(f'<a class="pill" href="{up}{hub_path}">{esc(c["lessons"])}</a>')
    if L.get("home") and c.get("home_link"):
        more.append(f'<a class="pill" href="{up}{home_path}">{esc(c["home_link"])}</a>')
    if L["deck"] == "en":
        more.append(f'<a class="pill" href="{up}learn/">Learn another language</a>')
    more_html = (f'<nav class="more" aria-label="{esc(c["more_h"])}"><h2>{esc(c["more_h"])}</h2>'
                 f'<div class="cw-more">{"".join(more)}</div></nav>') if more else ""

    out = H["HEAD"].format(title=esc(c["title"] + " | Vocab Swiper"), desc=esc(c["desc"]), url=url, site=SITE, up=up,
                           store=H["APP_STORE"], jsonld=alt + jsonld + STYLE)
    out += f"""<main class="wrap">
<header class="hero">
  <div class="eyebrow">{eyebrow}</div>
  <h1>{esc(c['h1'])}</h1>
  <p class="lede">{esc(c['lede'])}</p>
</header>
<div class="cw-facts">{facts}</div>

<section class="card" data-speech="en-US">
  <div class="cw-tools">
    <label class="cw-hide"><input type="checkbox" id="cw-hide"> {esc(c['hide'])}</label>
    <nav class="cw-jump" aria-label="{esc(c['jump'])}">{esc(c['jump'])}: {jump}</nav>
  </div>
  <p class="cw-tip">{esc(c['tap'])}</p>
  {lists}
  <p class="cw-credit">{esc(c['credit'])}</p>
</section>

<section class="card">
  <h2>{esc(c['how_h'])}</h2>
  <div class="cw-how">{how}</div>
</section>

<section class="cta">
  <h2>{esc(c['cta_h'])}</h2>
  <p class="free">{esc(c['cta_p'])}</p>
  {H['BADGE'].format(store=H['APP_STORE'], play=H['PLAY_STORE'])}
</section>

<section class="card cw-faq">
  <h2>{esc(c['faq_h'])}</h2>
  {faq}
</section>
{more_html}
</main>
{H['SAY_JS']}
{HIDE_JS}
"""
    langs = H["foot_langs"](H["ALL_LANGS"], up) if L["deck"] == "en" and H.get("foot_langs") else ""
    out += H["FOOT"].format(up=up, langs=langs)
    return path, localise(out, L, H)


def check(L):
    """Stop on page text that breaks the house style or would break the page."""
    c = L["common"]
    need = ("slug", "title", "desc", "h1", "lede", "home", "crumb", "facts", "hide", "tap", "jump", "col_word",
            "col_ipa", "col_mean", "col_level", "hear", "how_h", "how", "faq_h", "faq", "cta_h", "cta_p", "more_h", "credit")
    missing = [k for k in need if not c.get(k)]
    if missing:
        raise SystemExit(f'{L["deck"]}: missing {missing}')
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", c["slug"]):
        raise SystemExit(f'{L["deck"]}: slug must be plain a-z, 0-9 and hyphens: {c["slug"]}')
    text = json.dumps(c, ensure_ascii=False)
    if "\u2014" in text:
        raise SystemExit(f'{L["deck"]}: em dash in the page text')


def write_all(H, only=None):
    """Writes every page; returns their paths for the sitemap. H: helpers from learn_pages.
    only: a set of deck codes, to build and check just those (the hreflang list still names all)."""
    ranked = ranked_words()
    nums = {"p100": str(round(100 * share(ranked[:100]))), "p1000": str(round(100 * share(ranked[:N])))}
    langs = languages(only)
    for L in langs:
        if not only or L["deck"] in only:
            check(L)
    test = tests()
    alt = "".join(f'<link rel="alternate" hreflang="{L["code"]}" href="{SITE}/{page_path(L)}">' for L in langs)
    en = [L for L in langs if L["deck"] == "en"]
    if en:
        alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}/{page_path(en[0])}">'
    paths = []
    for L in langs:
        if only and L["deck"] not in only:
            continue
        path, html_ = page(L, rows(L["deck"], ranked), nums, alt, H, test.get(L["deck"]))
        os.makedirs(os.path.join(ROOT, path), exist_ok=True)
        open(os.path.join(ROOT, path, "index.html"), "w", encoding="utf-8").write(html_)
        paths.append(path)
    return paths


def link_for(deck):
    """(path, label) of this language's word list, for other generators to link to."""
    f = os.path.join(HERE, "l10n", f"{deck}.json")
    if not os.path.exists(f):
        return None
    L = json.load(open(f, encoding="utf-8"))
    return (page_path(L), L["common"]["crumb"]) if "common" in L else None


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import learn_pages
    import topic_pages
    H = {"HEAD": learn_pages.HEAD, "FOOT": learn_pages.FOOT, "BADGE": learn_pages.BADGE, "APP_STORE": learn_pages.APP_STORE,
         "PLAY_STORE": learn_pages.PLAY_STORE, "SAY_JS": topic_pages.SAY_JS}
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    out = write_all(H, only)
    print(f"wrote {len(out)} pages: " + " ".join(out))
