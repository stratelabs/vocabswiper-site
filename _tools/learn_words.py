#!/usr/bin/env python3
"""The 1000 most common words of each language the app teaches: /learn/<language>/1000-most-common-words/.

For people searching "1000 most common Turkish words", "basic Hindi words" and the like (Search
Console shows those searches landing on the language pages). Every word, reading, meaning and level
comes from the app's own deck (../vocabswiper_ios/decks/words_<code>_en.json), so the list is what
the app teaches. The order is how often each word is used, from the frequency lists the decks were
ranked on (OpenSubtitles, or other text where a language has few subtitles). A deck without
frequency numbers keeps its own order, which is that ranking, and its page says "basic" in place of
"most common" and leaves out the percentages.

English is not here: its list is the English-learner page in every language (common_words.py).

    python3 _tools/learn_pages.py     # writes these too, links each from its language page, adds them to the sitemap
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"
SLUG = "1000-most-common-words"
N = 1000
BLOCK = 100
NO_SPACES = {"ja", "zh", "th"}  # scripts written without spaces: a space there is not a phrase


def esc(s):
    return html.escape(str(s), quote=True)


def deck_rows(decks, code):
    """The deck's words, most used first: [(word, reading, [meanings], [entries])]. None if it has under N."""
    deck = json.load(open(os.path.join(decks, f"words_{code}_en.json"), encoding="utf-8"))
    by, order = {}, []
    for i, e in enumerate(deck):
        if any(t.startswith("quality:") for t in e.get("tags", [])):
            continue
        t = e["translations"].get(code) or {}
        w = (t.get("word") or "").strip()
        if not w or w == "-" or (" " in w and code not in NO_SPACES):
            continue
        if w not in by:
            by[w] = []
            order.append(w)
        by[w].append((i, e))
    if len(order) < N:
        return None, False
    zipfs = {w: max((e["translations"][code].get("zipf") or 0) for _, e in by[w]) for w in order}
    ranked = sum(1 for z in zipfs.values() if z > 0) >= 0.9 * len(order)
    if ranked:
        order.sort(key=lambda w: (-zipfs[w], by[w][0][0]))
    out = []
    for w in order[:N]:
        es = [e for _, e in by[w]]
        t = es[0]["translations"][code]
        reading = (t.get("romanization") or "").strip()
        means = []
        for e in es:
            m = ((e["translations"].get("en") or {}).get("word") or e.get("concept") or "").strip()
            if re.search(r"\w", m) and m not in means:
                means.append(m)
        out.append((w, reading if reading.lower() != w.lower() else "", means[:2], es, zipfs[w]))
    return out, ranked


def share(rows):
    return sum(10 ** z for *_, z in rows if z > 0) / 1e9


def level_of(es, scale):
    _, tags, label = scale
    have = {t for e in es for t in e.get("tags", [])}
    return next((label(t) for t in tags if t in have), "")


def page(lang, rows, ranked, H):
    code, name, slug_ = lang["code"], lang["name"], lang["slug"]
    path = f"learn/{slug_}/{SLUG}/"
    url, up = f"{SITE}/{path}", "../../../"
    scale = H["SCALES"].get(code, H["CEFR"])
    rtl = ' dir="rtl"' if code in H["RTL"] else ""
    speech = H["SPEECH_LANG"].get(code, code)
    has_reading = sum(1 for r in rows if r[1]) > len(rows) // 2
    most = "most common" if ranked else "basic"
    Most = "Most Common" if ranked else "Basic"
    title = f"{N} {Most} {name} Words (with English Meanings)"
    h1 = f"The {N} {most} {name} words"
    first = ", ".join(r[0] for r in rows[:6])
    if ranked:
        desc = (f"The {N} {name} words people use most, in order, each with its English meaning"
                f"{', reading' if has_reading else ''} and {scale[0]} level. Tap to hear each one.")
        lede = (f"In order of how often each word is used, with its English meaning{', reading' if has_reading else ''} "
                f"and {scale[0]} level. Tap the speaker to hear a word.")
    else:
        desc = (f"{N} basic {name} words to learn first, each with its English meaning"
                f"{', reading' if has_reading else ''} and {scale[0]} level. Tap to hear each one.")
        lede = (f"The first {N} words of the Vocab Swiper {name} deck, which starts from the words used most, "
                f"each with its English meaning{', reading' if has_reading else ''} and {scale[0]} level.")
    p100, p1000 = round(100 * share(rows[:100])), round(100 * share(rows))
    deck_n = len(lang["rows"])
    facts = ([(f"{p100}%", f"of the {name} words in the frequency data are one of the first 100 on this list."),
              (f"{p1000}%", f"are one of these {N}. Learn them first and you can follow a lot of everyday {name}.")]
             if ranked and 0 < p1000 <= 100 else [])
    facts.append((f"{deck_n:,}", f"{name} words in the Vocab Swiper deck, for when you know these."))

    blocks = [rows[i:i + BLOCK] for i in range(0, len(rows), BLOCK)]
    jump = " ".join(f'<a href="#w{i * BLOCK + 1}">{i * BLOCK + 1}-{i * BLOCK + len(b)}</a>' for i, b in enumerate(blocks))
    head = (f'<thead><tr><th>#</th><th>Word</th>' + ('<th class="ipa">Reading</th>' if has_reading else "")
            + '<th>Meaning</th><th>Level</th></tr></thead>')

    def table(b, start):
        trs = []
        for i, (w, reading, means, es, _) in enumerate(b, start):
            trs.append(f'<tr><td class="n">{i}</td>'
                       f'<td class="w"><span lang="{code}"{rtl}>{esc(w)}</span>'
                       f'<button class="say" type="button" data-say="{esc(w)}" aria-label="Listen: {esc(w)}"></button></td>'
                       + (f'<td class="ipa">{esc(reading)}</td>' if has_reading else "")
                       + f'<td class="m">{esc("; ".join(means))}</td>'
                       f'<td class="lv">{esc(level_of(es, scale))}</td></tr>')
        return f'<table class="cw">{head}<tbody>{"".join(trs)}</tbody></table>'

    lists = "".join(f'<h2 class="cw-block" id="w{i * BLOCK + 1}">{i * BLOCK + 1}-{i * BLOCK + len(b)}</h2>'
                    + table(b, i * BLOCK + 1) for i, b in enumerate(blocks))
    fact_html = "".join(f"<div><b>{esc(big)}</b><span>{esc(text)}</span></div>" for big, text in facts)

    faq = [(f"What are the most common {name} words?",
            f"The most used {name} words are short everyday ones like {first}. "
            + (f"This list puts {N} of them in order of how often they are used." if ranked else
               f"This list has {N} basic words in the order the Vocab Swiper deck teaches them, starting from the most used."))]
    if ranked and 0 < p1000 <= 100:
        faq.append((f"How many {name} words do I need to know?",
                    f"The first 100 words on this list make up about {p100}% of the {name} words in the frequency data, "
                    f"and the first {N} about {p1000}%. To follow most everyday conversation you need a few thousand."))
    faq.append((f"How can I learn these {name} words?",
                f"Learn a few a day and test yourself instead of rereading: hide the meanings above and say what each word means "
                f"before you check. The Vocab Swiper app turns each word into a flashcard with audio and brings it back just "
                f"before you would forget it."))
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)

    jsonld = ('<script type="application/ld+json">' + json.dumps([
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Vocab Swiper", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Languages", "item": SITE + "/learn/"},
            {"@type": "ListItem", "position": 3, "name": f"Learn {name}", "item": f"{SITE}/learn/{slug_}/"},
            {"@type": "ListItem", "position": 4, "name": h1[4:].capitalize(), "item": url}]},
        {"@context": "https://schema.org", "@type": "LearningResource", "name": h1, "description": desc,
         "inLanguage": "en", "teaches": f"{name} vocabulary", "learningResourceType": "word list",
         "isAccessibleForFree": True, "url": url},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}],
        ensure_ascii=False) + "</script>")

    level_links = ""
    if code in H["LEVEL_PAGES"]:
        level_links = "".join(f'<a class="pill" href="../{H["level_slug"](t)}/">{esc(scale[2](t))} words</a>' for t in scale[1])
    out = H["HEAD"].format(title=esc(title + " | Vocab Swiper"), desc=esc(desc), url=url, site=SITE, up=up,
                           store=H["APP_STORE"], jsonld=jsonld + H["STYLE"])
    out += f"""<main class="wrap">
<header class="hero">
  <div class="eyebrow"><a href="../../">Languages</a> / <a href="../">{esc(name)}</a></div>
  <h1>{esc(h1)}</h1>
  <p class="lede">{esc(lede)}</p>
</header>
<div class="cw-facts">{fact_html}</div>

<section class="card" data-speech="{speech}">
  <div class="cw-tools">
    <label class="cw-hide"><input type="checkbox" id="cw-hide"> Hide the meanings and test yourself</label>
    <nav class="cw-jump" aria-label="Jump to">Jump to: {jump}</nav>
  </div>
  <p class="cw-tip">With the meanings hidden, tap one to check it.</p>
  {lists}
  <p class="cw-credit">Words, readings, meanings and levels: the Vocab Swiper {esc(name)} deck.{" Order: word frequency lists (OpenSubtitles and other text)." if ranked else ""}</p>
</section>

<section class="cta">
  <h2>Learn these {esc(name)} words with Vocab Swiper</h2>
  <p class="free">Swipe them as flashcards with native audio, and watch short {esc(name)} videos where you can tap any word. Free on iPhone and Android.</p>
  {H['BADGE'].format(store=H['APP_STORE'], play=H['PLAY_STORE'])}
</section>

<section class="card cw-faq">
  <h2>Questions</h2>
  {faq_html}
</section>

<nav class="more" aria-label="More {esc(name)}">
  <h2>More {esc(name)}</h2>
  <div class="cw-more"><a class="pill" href="../">All {deck_n:,} {esc(name)} words by level</a>{level_links}<a class="pill" href="../../">Learn another language</a></div>
</nav>
</main>
{H['SAY_JS']}
{H['HIDE_JS']}
"""
    out += H["FOOT"].format(up=up, langs=H["foot_langs"](H["ALL_LANGS"], up))
    return path, out


def write_all(langs, decks, H):
    """One page per language whose deck has N words. Returns {lang slug: (path, link label)}."""
    import common_words
    H = dict(H, STYLE=common_words.STYLE, HIDE_JS=common_words.HIDE_JS)
    out = {}
    for lang in langs:
        if lang["code"] == "en":
            continue
        rows, ranked = deck_rows(decks, lang["code"])
        if not rows:
            continue
        path, html_ = page(lang, rows, ranked, H)
        os.makedirs(os.path.join(ROOT, path), exist_ok=True)
        open(os.path.join(ROOT, path, "index.html"), "w", encoding="utf-8").write(html_)
        out[lang["slug"]] = (path, f"The {N} {'most common' if ranked else 'basic'} {lang['name']} words")
    return out
