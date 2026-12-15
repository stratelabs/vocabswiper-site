#!/usr/bin/env python3
"""English vocabulary level tests, one page per native language of the app's interface.

    /pt-br/ingles/teste-de-vocabulario/   "teste de vocabulário em inglês"
    /ja/eigo/tango-test/                  "英単語テスト"
    … and one per file in _tools/entest/ (es, fr, ko, zh, ru, tr, id, ms, tl, nl, pl, ar, fa)

36 multiple-choice questions, 6 per CEFR level, A1 to C2, scored like the JLPT test (wrong guesses
cost a third of a right answer, and a level that is clearly out of reach ends the test). Around the
test, each page has a text that blurs the words above your level, a level explorer, facts on how
many words you need, a false-friends game, a time-to-next-level calculator, study tips and an FAQ.
The page script is learn/entest.js and the styles learn/entest.css.

_tools/entest/words.json is the word pool: level, English word and the sense to translate, checked
against the app's English deck (decks/words_en_en.json) so a word's level here is its level in the
app. _tools/entest/<lang>.json holds that language's page text, game and a meaning for every word;
"-" leaves a word out of that language's test: look-alikes such as "unanimous" / "unânime", and
loanwords such as "camera" / カメラ, since you can answer those without having learned them.
_tools/entest/en.json is the English source the other languages were translated from (no page).

    python3 _tools/english_test_pages.py              # writes every page
    python3 _tools/english_test_pages.py --check fr   # checks one language file, writes nothing
    python3 _tools/learn_pages.py                     # also calls this, and lists the pages in the sitemap
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"
LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]
STORE_TAG = {"pt": "ptbr"}  # campaign tag on the store links; the language code otherwise

# Word list (level, word, the sense to translate) lives in _tools/entest/words.json and each
# language's meanings, page text and game in _tools/entest/<lang>.json.
ENTEST = os.path.join(HERE, "entest")


def langs():
    return sorted(f[:-5] for f in os.listdir(ENTEST) if f.endswith(".json") and f not in ("words.json", "en.json"))


def load_lang(k):
    return json.load(open(os.path.join(ENTEST, k + ".json"), encoding="utf-8"))


# The "text at your level" paragraph. Every word must be in the deck (or in TEXT_LEVELS).
TEXT = ("Last summer my grandmother found an old metal box in the attic. Inside, wrapped in a velvet ribbon, was a pile of "
        "letters her father wrote during the war. Some were cheerful, with jokes about stale bread and stubborn donkeys. "
        "Others were written quickly by candlelight. Reading them, she felt grief and gratitude at the same time, and she "
        "resolved to preserve every fragile page for her grandson.")
TEXT_LEVELS = {"a": "A1"}
IRREGULAR = {"found": "find", "was": "be", "were": "be", "wrote": "write", "written": "write", "felt": "feel",
             "them": "they", "her": "she", "my": "i", "an": "a"}


def esc(s):
    return html.escape(str(s), quote=True)


def deck_path():
    d = ROOT
    while d != os.path.dirname(d):
        p = os.path.join(os.path.dirname(d), "vocabswiper_ios", "decks", "words_en_en.json")
        if os.path.exists(p):
            return p
        d = os.path.dirname(d)
    p = os.path.expanduser("~/Desktop/VocabSwiper/vocabswiper_ios/decks/words_en_en.json")  # from a worktree elsewhere
    if os.path.exists(p):
        return p
    raise SystemExit("vocabswiper_ios/decks/words_en_en.json not found")


def load_deck():
    """word -> lowest level index, and the number of cards per level (what the level pages count)."""
    rows = json.load(open(deck_path(), encoding="utf-8"))
    level, count = {}, {L: 0 for L in LEVELS}
    for r in rows:
        tag = next((t[5:] for t in r.get("tags", []) if t.startswith("cefr:")), None)
        if tag not in count:
            continue
        count[tag] += 1
        w = r["translations"]["en"]["word"].lower()
        level[w] = min(level.get(w, 9), LEVELS.index(tag))
    return level, count


def master(level):
    """The word pool, checked against the deck's levels."""
    words = json.load(open(os.path.join(ENTEST, "words.json"), encoding="utf-8"))
    bad = [f"{w['word']}: {w['level']} here, {LEVELS[level[w['word']]] if w['word'] in level else 'missing'} in the deck"
           for w in words if level.get(w["word"]) != LEVELS.index(w["level"])]
    if bad:
        raise SystemExit("words out of step with the deck:\n  " + "\n  ".join(bad))
    return words


def pool(P, words):
    """{level: [[word, meaning], ...]} for one language; a problem list instead if the file is incomplete."""
    out, problems = {L: [] for L in LEVELS}, []
    for w in words:
        g = P["words"].get(w["word"])
        if g is None:
            problems.append(f"no meaning for {w['word']}")
        elif g != "-":
            out[w["level"]].append([w["word"], g.strip()])
    for L in LEVELS:
        glosses = [g for _, g in out[L]]
        dup = sorted({g for g in glosses if glosses.count(g) > 1})
        if dup:
            problems.append(f"{L}: the same meaning on two words: {dup}")
        if len(glosses) < 24:
            problems.append(f"{L}: only {len(glosses)} words left (needs 24 or more)")
        long = [g for g in glosses if len(g) > 40]
        if long:
            problems.append(f"{L}: meanings too long for a button: {long}")
    return out, problems


def tag_text(level):
    """[[token, level index]], -1 for spaces and punctuation."""
    out = []
    for tok in re.findall(r"[A-Za-z]+|[^A-Za-z]+", TEXT):
        if not tok[0].isalpha():
            out.append([tok, -1])
            continue
        t = tok.lower()
        if t in TEXT_LEVELS:
            out.append([tok, LEVELS.index(TEXT_LEVELS[t])])
            continue
        c = [t, IRREGULAR.get(t, "")]
        if t.endswith("ies"):
            c.append(t[:-3] + "y")
        if t.endswith("es"):
            c.append(t[:-2])
        if t.endswith("s"):
            c.append(t[:-1])
        if t.endswith("ed"):
            c += [t[:-2], t[:-1], t[:-3]]
        if t.endswith("ing"):
            c += [t[:-3], t[:-3] + "e"]
        if t.endswith("ly"):
            c.append(t[:-2])
        got = [level[x] for x in c if x in level]
        if not got:
            raise SystemExit(f"text word not in the deck: {tok}")
        out.append([tok, min(got)])
    return out


# ---------------------------------------------------------------- page

def page(P, H, pool_, text, count, others, alts):
    k = P["lang"]
    path = P["path"]
    url, up = f"{SITE}/{path}", "../../../"
    levels = [dict(name=L, count=count[L], label=P["levels"][n][0], can=P["levels"][n][1], eq=P["levels"][n][2])
              for n, L in enumerate(LEVELS)]
    cfg = dict(lang=k, locale=P["locale"], levels=levels, pool=pool_, text=text, s=P["s"],
               game=[dict(q=q, o=o, a=0, w=w) for q, o, w in P["game"]])
    # Breadcrumbs: home, the language's English-lessons hub where it has one, this page.
    root = path.split("/")[0] + "/" if P.get("hub") else ""
    trail = [("Vocab Swiper", f"{SITE}/{root}", "../../" if P.get("hub") else up, P["home"])]
    if P.get("hub"):
        trail.append((P["hub"], f"{SITE}/{'/'.join(path.split('/')[:2])}/", "../", P["hub"]))
    crumbs = [{"@type": "ListItem", "position": n + 1, "name": name, "item": item} for n, (name, item, _, _) in enumerate(trail)]
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": P["crumb"], "item": url})
    P = dict(P, crumbs=" / ".join(f'<a href="{href}">{esc(label)}</a>' for _, _, href, label in trail) + " / " + esc(P["crumb"]))
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs},
          {"@context": "https://schema.org", "@type": "Quiz", "name": P["h1"], "description": P["desc"], "url": url,
           "inLanguage": P["hreflang"], "about": "English vocabulary", "educationalLevel": "CEFR A1–C2",
           "isAccessibleForFree": True,
           "provider": {"@type": "Organization", "name": "Strate Labs Limited", "url": "https://stratelabs.net"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in P["faq"]]}]
    alt = "".join(f'<link rel="alternate" hreflang="{h}" href="{SITE}/{pth}">' for h, pth in alts)
    extra = (alt + f'\n<link rel="stylesheet" href="{up}learn/entest.css?v=2">\n'
             + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
    out = H["HEAD"].format(title=esc(P["title"] + " | Vocab Swiper"), desc=esc(P["desc"]), url=url, site=SITE, up=up,
                           store=H["APP_STORE"], jsonld=extra)
    S = P["s"]
    chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in P["chips"])
    how = "".join(f"<li>{h}</li>" for h in P["how"])
    total, cum_rows = 0, ""
    top = sum(count.values())
    for L in LEVELS:
        total += count[L]
        cum_rows += (f'<div class="lvl"><span class="lname">{L}</span><span class="bar"><i style="width:{max(3, round(100 * total / top))}%">'
                     f'</i></span><span class="lcount">{total:,}</span></div>')
    cum_rows = cum_rows.replace(",", P["group"])
    facts = "".join(f'<div class="fact"><b>{esc(n)}</b><p>{esc(p)}</p><small>{esc(s)}</small></div>' for n, p, s in P["facts"])
    tips = "".join(f'<div class="step"><b>{n + 1}. {esc(h)}</b><p>{esc(p)}</p>' + (f"<small>{esc(s)}</small>" if s else "") + "</div>"
                   for n, (h, p, s) in enumerate(P["tips"]))
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in P["faq"])
    more = ""
    if others:
        pills = "".join(f'<a class="pill" href="../{s}/">{esc(t)}</a>' for s, t in others)
        more = (f'<nav class="more" aria-label="{esc(P["more_h"])}"><h2>{esc(P["more_h"])}</h2>'
                f'<div class="pills">{pills}</div><p style="margin-top:18px"><a class="next" href="../">{esc(P["more_all"])}</a></p></nav>')
    out += f"""<main class="wrap et">
<header class="hero">
  <div class="eyebrow">{P['crumbs']}</div>
  <h1>{P.get('h1_html') or esc(P['h1'])}</h1>
  <p class="lede">{esc(P['lede'])}</p>
  <div class="chips">{chips}</div>
</header>

<section id="test" class="card test">
  <div id="intro">
    <h2>{esc(P['how_h'])}</h2>
    <ul class="howto">{how}</ul>
    <p id="last" class="last" hidden></p>
    <button id="start" class="go-btn" type="button">{esc(S['start'])}</button>
    <p class="kbd">{esc(S['kbd'])}</p>
  </div>
  <div id="quiz" hidden>
    <div class="qhead"><span id="qlevel" class="qlevel"></span><span id="qn" class="qn"></span></div>
    <div class="progress"><i id="bar"></i></div>
    <div class="qword"><span id="qword" lang="en" dir="ltr"></span><button id="qsay" class="say" type="button" aria-label="{esc(S['hear'])}"></button></div>
    <p class="qask">{esc(S['ask'])}</p>
    <div id="opts" class="opts"></div>
    <button id="skip" class="skip" type="button">{esc(S['dontknow'])}</button>
  </div>
  <div id="result" hidden>
    <p class="eyebrow">{esc(S['your_result'])}</p>
    <div id="rlevel" class="rlevel"></div>
    <p id="rname" class="rname"></p>
    <p id="rknown" class="rknown"></p>
    <p id="rline" class="rline"></p>
    <p id="rcan" class="rcan"></p>
    <div id="req" class="req"></div>
    <div id="rbars" class="levels"></div>
    <div class="ractions">
      <button id="share" class="go-btn" type="button">{esc(S['share'])}</button>
      <button id="again" class="tog" type="button">{esc(S['again'])}</button>
    </div>
    <div class="rcta"><p id="rcta-t"></p><div class="sl"><a href="{H['APP_STORE']}" target="_blank" rel="noopener">App Store</a><a href="{H['PLAY_STORE']}" target="_blank" rel="noopener">Google Play</a></div></div>
    <div id="rmiss" class="rsec"></div>
    <div id="rnext" class="rsec"></div>
    <div class="rsec jump"><a href="#texto">{esc(S['jump_text'])}</a><a href="#tempo">{esc(S['jump_calc'])}</a></div>
    <p class="note">{esc(P['note'])}</p>
  </div>
</section>

<section class="card sec" id="texto">
  <h2>{esc(P['text_h'])}</h2>
  <p class="sub">{esc(P['text_sub'])}</p>
  <div class="ltabs" id="ttabs" role="tablist"></div>
  <p class="tline" id="tline"></p>
  <p class="ptext" id="ptext" lang="en" dir="ltr"></p>
  <p class="note">{esc(P['text_note'])}</p>
</section>

<section class="sec" id="niveis">
  <h2>{esc(P['levels_h'])}</h2>
  <p class="sub">{esc(P['levels_sub'])}</p>
  <div class="ltabs" id="ltabs" role="tablist"></div>
  <div class="card lpanel" id="lpanel"></div>
</section>

<section class="card sec" id="quantas">
  <h2>{esc(P['many_h'])}</h2>
  <div class="facts">{facts}</div>
  <h3 class="ch">{esc(P['cum_h'])}</h3>
  <div class="levels cum">{cum_rows}</div>
  <p class="note">{esc(P['cum_note'])}</p>
</section>

<section class="card sec" id="jogo">
  <h2>{esc(P['game_h'])}</h2>
  <p class="sub">{esc(P['game_sub'])}</p>
  <div id="game"></div>
  {f'<p class="more-link">{P["game_more"]}</p>' if P['game_more'] else ''}
</section>

<section class="card sec" id="tempo">
  <h2>{esc(P['calc_h'])}</h2>
  <div class="calc">
    <label>{esc(P['calc_from'])}<select id="cfrom"></select></label>
    <label>{esc(P['calc_to'])}<select id="cto"></select></label>
    <label class="full"><span>{esc(P['calc_day'])} <b id="cdayv"></b></span><input type="range" id="cday" min="3" max="40" value="10"></label>
  </div>
  <p class="cout" id="cout" aria-live="polite"></p>
  <p class="note">{esc(P['calc_note'])}</p>
</section>

<section class="method sec" id="como">
  <h2>{esc(P['tips_h'])}</h2>
  <p class="sub">{esc(P['tips_sub'])}</p>
  <div class="steps s4">{tips}</div>
</section>

<section class="cta">
  <h2>{esc(P['cta_h'])}</h2>
  <p class="free">{esc(P['cta_p'])}</p>
  {H['BADGE'].format(store=H['APP_STORE'], play=H['PLAY_STORE'])}
</section>

<section class="card faq" id="faq">
  <h2>{esc(P['faq_h'])}</h2>
  {faq}
</section>

{more}
<p class="credit">{esc(P['credit'])}</p>
</main>
<script type="application/json" id="cfg">{json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")}</script>
<script src="{up}learn/entest.js?v=2"></script>
"""
    out += H["FOOT"].format(up=up, langs="")
    return path, localise(out, P, H)


def localise(s, P, H):
    L = P["loc"]
    rtl = ' dir="rtl"' if P["dir"] == "rtl" else ""
    s = s.replace('<html lang="en">', f'<html lang="{P["hreflang"]}"{rtl}>', 1)
    s = s.replace(">Get the app</a>", f">{L['get']}</a>")
    for en, out in L["badge"] + L["foot"]:
        s = s.replace(en, out)
    tag = STORE_TAG.get(P["lang"], P["lang"])
    s = s.replace(f'"{H["APP_STORE"]}"', f'"{H["APP_STORE"]}?ct=web-{tag}&mt=8"')
    s = s.replace(f'"{H["PLAY_STORE"]}"', f'"{H["PLAY_STORE"]}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')
    return s


KEYS = ["lang", "hreflang", "dir", "path", "group", "home", "crumb", "locale", "title", "desc", "h1", "lede", "chips",
        "how_h", "how", "note", "text_h", "text_sub", "text_note", "levels_h", "levels_sub", "many_h", "facts", "cum_h",
        "cum_note", "game_h", "game_sub", "game_more", "calc_h", "calc_from", "calc_to", "calc_day", "calc_note", "tips_h",
        "tips_sub", "tips", "cta_h", "cta_p", "faq_h", "faq", "credit", "more_h", "more_all", "levels", "s", "game", "loc",
        "words"]
SHAPE = {"chips": 4, "how": 4, "facts": 4, "tips": 4, "faq": 7, "levels": 6, "game": 12}


def check(P, en, words):
    """Everything a language file needs, so a translation can be checked before it is built."""
    problems = [f"missing {key}" for key in KEYS if key not in P]
    if problems:
        return problems
    for key, n in SHAPE.items():
        if len(P[key]) != n:
            problems.append(f"{key}: {len(P[key])} items, needs {n}")
    for key, v in en["s"].items():
        want = sorted(re.findall(r"\{\w+\}", v))
        mine = P["s"].get(key)
        # a string, or plural forms {"one": ..., "few": ..., "other": ...} for languages whose nouns change with the number
        forms = list(mine.values()) if isinstance(mine, dict) else [mine]
        if mine is None:
            problems.append(f"s.{key} missing")
        elif isinstance(mine, dict) and "other" not in mine:
            problems.append(f"s.{key}: plural forms need an \"other\" form")
        elif sorted(re.findall(r"\{\w+\}", forms[-1] if not isinstance(mine, dict) else mine["other"])) != want \
                or any(not set(re.findall(r"\{\w+\}", f)) <= set(want) for f in forms):
            # plural forms other than "other" may leave the number out (Arabic "شهرين" = two months)
            problems.append(f"s.{key}: keep exactly these placeholders: {' '.join(want)}")
    for n, g in enumerate(P["game"]):
        if len(g) != 3 or len(g[1]) != 2 or g[1][0] == g[1][1]:
            problems.append(f"game {n + 1}: needs [sentence, [right English, wrong English], why]")
    for n, lv in enumerate(P["levels"]):
        if len(lv) != 3 or not isinstance(lv[2], list):
            problems.append(f"levels {n + 1}: needs [label, what you can do, [exam equivalents]]")
    if not re.fullmatch(r"[a-z-]+/[a-z0-9-]+/[a-z0-9-]+/", P["path"]):
        problems.append("path: three lowercase ASCII parts ending in /")
    if P["dir"] not in ("ltr", "rtl"):
        problems.append("dir: ltr or rtl")
    for key in ("title", "desc", "h1", "lede", "note", "credit", "cta_p"):
        if re.search(r"<(?!/?b>)", P[key]):
            problems.append(f"{key}: no HTML here")
    _, pp = pool(P, words)
    return problems + pp


def write_all(H, only=None):
    """Writes every page (or checks one language with only=); returns their paths for the sitemap."""
    level, count = load_deck()
    # The page text quotes these counts (406 A1 words, 2,306 from B1 to B2, about 1,100 / 2,600 / 4,900 in the FAQ).
    if count != {"A1": 406, "A2": 711, "B1": 1477, "B2": 2306, "C1": 3162, "C2": 2011}:
        raise SystemExit(f"the deck's level counts changed ({count}): update the numbers in every _tools/entest/*.json")
    words = master(level)
    text = tag_text(level)
    en = json.load(open(os.path.join(ENTEST, "en.json"), encoding="utf-8"))
    if only:
        problems = check(load_lang(only), en, words)
        print("\n".join(problems) if problems else f"{only}: OK")
        return []
    sys.path.insert(0, HERE)
    import english_pages
    # ENTEST_ONLY=es,zh builds just those (for previews while other languages are still being written).
    keep = [x for x in os.environ.get("ENTEST_ONLY", "").split(",") if x]
    files = [load_lang(k) for k in langs() if not keep or k in keep]
    for P in files:
        problems = check(P, en, words)
        if problems:
            raise SystemExit(f"{P['lang']}.json:\n  " + "\n  ".join(problems))
    alts = [(P["hreflang"], P["path"]) for P in files]
    paths = []
    for P in files:
        k = P["lang"]
        others = [(m[k][0], m[k][1]) for _, m in english_pages.LESSONS] if k in english_pages.LOC else []
        path, html_ = page(P, H, pool(P, words)[0], text, count, others, alts)
        os.makedirs(os.path.join(ROOT, path), exist_ok=True)
        open(os.path.join(ROOT, path, "index.html"), "w", encoding="utf-8").write(html_)
        paths.append(path)
    return paths


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import english_pages
    if len(sys.argv) == 3 and sys.argv[1] == "--check":
        write_all(english_pages.helpers(), only=sys.argv[2])
    else:
        print("wrote", write_all(english_pages.helpers()))
