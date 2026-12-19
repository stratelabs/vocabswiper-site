#!/usr/bin/env python3
"""The homepage in every language the app itself speaks: /pt-br/, /es/, /fr/, /ja/, /ar/ …

Each page is the English index.html with its text swapped, so it keeps the same markup, styles and
script. Each language's text is in _tools/home/<k>.json. Run this after any change to index.html
or to those files:

    python3 _tools/home_l10n.py            # every language
    python3 _tools/home_l10n.py fr ja      # just these (index.html still lists them all)

Every English string in a language file must still be found in index.html, or the script stops and
names it, so a homepage edit can't quietly leave a page half translated.

Copy rules are the homepage's own: no prices, no user numbers, no promises of fluency. The numbers
that appear (56 languages, 30+ video feeds, 100 flashcards a day) are the ones on the English page.
The pages are English-first (audit 2026-12-12, growth.md finding 5): people who land on them come to
learn English, so the head, the hero and the first demo clip are about English, and the other
languages follow further down. The store buttons carry campaign tags (store_tag), and the guides
list opens with that language's English lessons, 1000-word list and vocabulary test.

index.html itself gets the hreflang tags and the footer's language links for every page here
(stamp_index), so all the homepages point at each other.

A language file holds:
  k, code, path, dir, endonym   short name, language tag, folder, text direction, the language's own name
  store_tag      campaign tag on the store buttons (web-<tag>)
  own_clip       the demo clip in the visitor's own language, left out (es, jp, fr, kr, de), or ""
  english        "English" in that language: the name on the first demo clip
  caption_en     true: the "tappable captions" example is an English sentence (the French one stays
                 on the Portuguese and Spanish pages)
  hub_label      optional label for the English lessons link (else _tools/l10n/<k>.json "lessons")
  text           [English as in index.html, translation] pairs; whitespace in the English is loose
  faq, ld_desc   the questions (page and structured data) and the app description
  names          the 56 language names, English -> translation
  en_lines       the English clip: per line its translation and each word's meaning
  lines, mean, mean_at   the other clips: line translations and word meanings (by English meaning,
                 or by [word, English meaning] where one English meaning stands for different words)
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"
APPLE = "https://apps.apple.com/app/id6782795150"
PLAY = "https://play.google.com/store/apps/details?id=com.stratelabs.vocab"

# Campaign tags on the store buttons, so installs from these pages show up in App Store Connect
# (Analytics > Acquisition > Campaigns) and in the Play install referrer. Apple only counts `ct`
# when the link also carries `pt=<provider id>`: put the provider id in APPLE_PT when it is known.
APPLE_PT = ""

# ---- the English clip that leads every page ------------------------------------------------------
# Nick DiGiovanni, "I Ate EVERY Italian Street Food" (zF2wnJsvBLg), a short in the app's English
# feed. Line times are YouTube's own caption times; each word's time is spread across its line by
# length. demo/gb.mp4 is 2.0-11.0 s of the video (540x960, cut 19 Dec 2026; its first two frames
# repeat the third, which hides the end of the intro). The video fades in from white there, so
# demo/gb.jpg is the clip's frame at 0.6 s and not its first frame as with the other clips.
EN_CLIP_ID, EN_CLIP_BY, EN_FROM, EN_TO = "zF2wnJsvBLg", "Nick DiGiovanni", 2.0, 10.9
# (start, end, words); a trailing * = already in the deck. Each language gives the meanings.
EN_LINES = [
    (2.11, 4.20, ["For", "breakfast,*", "I", "grabbed", "a", "cappuccino", "and*", "a", "cornetto."]),
    (4.28, 6.29, ["Then", "I", "passed", "by", "this*", "orange*", "tree,*", "so", "I", "picked", "one,"]),
    (6.38, 8.06, ["but*", "it", "looked", "a", "little", "weird", "on", "the", "inside,"]),
    (8.14, 10.93, ["so", "I", "kept", "walking*", "and", "found*", "this", "place*", "to", "get", "fresh*",
                   "pomegranate", "juice,*"]),
]

# The "tappable captions" example as an English sentence, for pages with caption_en. Its English
# labels are then translated like the rest: the aria-label, <b>baker</b><span>baker</span>, Add,
# and the line under it.
CAPTION_FR = re.compile(r'<div class="spec" aria-label="Example captions: a French sentence with a word looked up">.*?'
                        r'<div class="tr">I\'ve been a baker for ten years\.</div>\s*</div>', re.S)
CAPTION_EN = """<div class="spec" aria-label="Example captions: an English sentence with a word looked up">
        <div class="wcard">
          <div class="t"><b>baker</b><span>baker</span></div>
          <button type="button" tabindex="-1" aria-hidden="true">Add</button>
        </div>
        <div class="line sp">
          <span class="w said">I've</span><span class="w said">been</span><span class="w said">a</span><span class="w now picked">baker</span>
          <span class="w deck">for</span><span class="w">ten</span><span class="w deck">years.</span>
        </div>
        <div class="tr">I've been a baker for ten years.</div>
      </div>"""

Q = r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""


def languages(only=None):
    """Every _tools/home/<k>.json, Portuguese and Spanish first (the order of the hreflang list).
    With only, a file outside it that is broken or half written is left out with a note."""
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, "home", "*.json"))):
        k = os.path.basename(f)[:-5]
        if k.startswith("_"):
            continue
        try:
            L = json.load(open(f, encoding="utf-8"))
            L["code"], L["path"], L["endonym"]
            out.append(L)
        except (ValueError, KeyError) as e:
            if not only or k in only:
                raise SystemExit(f"{k}.json: {e!r}")
            print(f"note: left out {k}.json for now ({e!r})", file=sys.stderr)
    first = {"pt": 0, "es": 1}
    return sorted(out, key=lambda L: (first.get(L["k"], 2), L["k"]))


def write(path, s):
    """Write through a temporary file, so a page is never seen half written."""
    tmp = path + ".tmp"
    open(tmp, "w", encoding="utf-8").write(s)
    os.replace(tmp, path)


def check_scripts(s, k):
    """The page's own scripts must still parse (a stray ' in a translated script string breaks the demo)."""
    import shutil
    import subprocess
    import tempfile
    node = shutil.which("node")
    if not node:
        print(f"note: node not found, {k} scripts not checked", file=sys.stderr)
        return
    for i, js in enumerate(re.findall(r"<script>(.*?)</script>", s, re.S)):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        if r.returncode:
            raise SystemExit(f"{k}: page script {i} no longer parses: {r.stderr.strip()[-400:]}")


def js_str(lit):
    """The value of a JavaScript string literal as written in the page."""
    return re.sub(r"\\(.)", r"\1", lit[1:-1])


def loose(s):
    return r"\s+".join(re.escape(p) for p in s.split())


def en_clip(L):
    lines = []
    if len(L["en_lines"]) != len(EN_LINES):
        raise SystemExit(f'{L["k"]}: en_lines needs {len(EN_LINES)} lines')
    for (a, b, words), row in zip(EN_LINES, L["en_lines"]):
        got = [w for w, _ in row["w"]]
        if got != words:
            raise SystemExit(f'{L["k"]}: en_lines words must be exactly {words}, got {got}')
        total = sum(len(w) + 1 for w in words)
        at, w_out = 0, []
        for w, mean in row["w"]:
            w_out.append([w, round(a + (b - a) * at / total, 2), mean])
            at += len(w) + 1
        lines.append("    {tr:" + json.dumps(row["tr"], ensure_ascii=False) + ", w:"
                     + json.dumps(w_out, ensure_ascii=False) + "}")
    return (f"  {{flag:'gb', name:{json.dumps(L['english'], ensure_ascii=False)}, spaced:true, id:'{EN_CLIP_ID}', "
            f"by:{json.dumps(EN_CLIP_BY)}, from:{EN_FROM}, to:{EN_TO},\n"
            f"   c:['#E9B872','#B5793A','#3A2A1C'], lines:[\n" + ",\n".join(lines) + "]},\n")


def tag_stores(s, tag):
    if APPLE not in s or PLAY not in s:
        raise SystemExit("homepage changed: store links not found")
    pt = f"pt={APPLE_PT}&" if APPLE_PT else ""
    s = s.replace(f'"{APPLE}"', f'"{APPLE}?{pt}ct=web-{tag}&mt=8"')
    return s.replace(f'"{PLAY}"', f'"{PLAY}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')


def demo(block, L):
    """The caption demo's other clips: line translations, word meanings and language names."""
    k = L["k"]
    mean_at = {(w, en): out for w, en, out in L.get("mean_at", [])}

    def line(m):
        en = js_str(m.group(1))
        out = L["lines"].get(en)
        if not out:
            raise SystemExit(f"{k}: no translation for demo line: {en}")
        return "tr:" + json.dumps(out, ensure_ascii=False)

    def word(m):
        raw, when, en = js_str(m.group(1)), m.group(2), js_str(m.group(3))
        out = mean_at.get((raw.rstrip("*").strip(".,?!¿¡ "), en)) or L["mean"].get(en)
        if not out:
            raise SystemExit(f"{k}: no meaning for demo word {raw!r}: {en}")
        return f"[{m.group(1)},{when},{json.dumps(out, ensure_ascii=False)}"

    block = re.sub(r"tr:" + Q, line, block)
    block = re.sub(r"\[" + Q + r",\s*([\d.]+),\s*" + Q, word, block)
    return re.sub(r"name:'([A-Za-z]+)'", lambda m: "name:" + json.dumps(L["names"][m.group(1)], ensure_ascii=False), block)


def guides(L):
    """(link from the page, label) for this language's English lessons, word list and test, where they exist."""
    k, out = L["k"], []
    l10n = os.path.join(HERE, "l10n", f"{k}.json")
    W = json.load(open(l10n, encoding="utf-8")) if os.path.exists(l10n) else None
    home = L["path"]

    def rel(path):
        return path[len(home):] if path.startswith(home) else "../" + path

    if W and W.get("hub") and os.path.exists(os.path.join(ROOT, W["folder"], W["hub"], "index.html")):
        label = L.get("hub_label") or W["common"].get("lessons")
        if label:
            out.append((rel(f'{W["folder"]}/{W["hub"]}/'), label))
    if W and "common" in W:
        hub = f'{W["hub"]}/' if W.get("hub") else ""
        path = f'{W["folder"]}/{hub}{W["common"]["slug"]}/'
        if os.path.exists(os.path.join(ROOT, path, "index.html")):
            out.append((rel(path), W["common"]["h1"]))
    test = os.path.join(HERE, "entest", f"{k}.json")
    if os.path.exists(test):
        T = json.load(open(test, encoding="utf-8"))
        if T.get("path") and os.path.exists(os.path.join(ROOT, T["path"], "index.html")):
            out.append((rel(T["path"]), T["h1"]))
    return out


def stamp_index(langs):
    """index.html: hreflang tags and footer language links for the English page and every one here."""
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    tags = [("en", f"{SITE}/")] + [(L["code"], f'{SITE}/{L["path"]}') for L in langs] + [("x-default", f"{SITE}/")]
    block = "".join(f'<link rel="alternate" hreflang="{c}" href="{u}">\n' for c, u in tags)
    s, n = re.subn(r'(?:<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n)+', lambda m: block, s, count=1)
    if not n:
        raise SystemExit("homepage changed: hreflang tags not found")
    links = ['<a href="./" hreflang="en" lang="en">English</a>'] + [
        f'<a href="{L["path"]}" hreflang="{L["code"]}" lang="{L["code"]}">{L["endonym"]}</a>' for L in langs]
    foot = '<div class="wrap" style="margin-bottom:16px;font-size:13px">' + " &nbsp;·&nbsp; ".join(links) + "</div>"
    s, n = re.subn(r'<div class="wrap" style="margin-bottom:16px;font-size:13px">.*?</div>', lambda m: foot, s, count=1)
    if not n:
        raise SystemExit("homepage changed: footer language links not found")
    if s != open(p, encoding="utf-8").read():
        write(p, s)


def build(L):
    k = L["k"]
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

    # the caption demo: the visitor's own clip out, the English clip first, the rest translated
    a, z = s.index("const CLIPS = ["), s.index("];\nconst still")
    block = s[a:z]
    if L.get("own_clip"):
        x = block.index("  {flag:'%s'" % L["own_clip"])
        nxt = block.find("\n  {flag:'", x + 1)
        block = block[:x] + (block[nxt + 1:] if nxt >= 0 else "")
    block = demo(block, L)
    head = "const CLIPS = [\n"
    block = head + en_clip(L) + block[len(head):]
    s = s[:a] + block + s[z:]
    for old, new in (('src="flags/es.svg" alt=""><span id="pill-name">', 'src="flags/gb.svg" alt=""><span id="pill-name">'),
                     ('<link rel="preload" as="image" href="https://i.ytimg.com/vi/PLqhm6F2fKc/maxresdefault.jpg" fetchpriority="high">',
                      '<link rel="preload" as="image" href="demo/gb.jpg" fetchpriority="high">')):
        if old not in s:
            raise SystemExit("homepage changed, not found: " + old)
        s = s.replace(old, new)
    s = tag_stores(s, L["store_tag"])
    if L.get("caption_en"):
        s, n = CAPTION_FR.subn(lambda m: CAPTION_EN, s, count=1)
        if not n:
            raise SystemExit("homepage changed: the French caption example not found")

    # the text
    for en, out in L["text"]:
        pat = loose(en)
        if not re.search(pat, s):
            raise SystemExit(f"{k}: homepage changed or typo, English text not found: {en}")
        s = re.sub(pat, lambda m: out, s)

    # the questions, in the page and in the structured data
    faq = "\n".join(f'    <details>\n      <summary>{q}</summary>\n      <div class="a">{a_}</div>\n    </details>'
                    for q, a_ in L["faq"])
    m = re.search(r'    <details>.*</details>(?=\s*</div>\s*</section>\s*<!-- =+ final)', s, re.S)
    if not m:
        raise SystemExit("homepage changed: FAQ block not found")
    s = s[:m.start()] + faq + s[m.end():]

    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    ld = json.loads(m.group(2))
    ld[0]["description"] = L["ld_desc"]
    ld[0]["inLanguage"] = L["code"]
    ld[0]["url"] = f'{SITE}/{L["path"]}'
    ld = [ld[0], {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": L["code"], "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s*<a .*?</a>", "", a_)}}
        for q, a_ in L["faq"]]}]
    s = s[:m.start(2)] + "\n" + json.dumps(ld, ensure_ascii=False, indent=1) + "\n" + s[m.end(2):]

    # language names: the twelve cards and the footer list
    names = L["names"]
    s = re.sub(r"<span>([A-Za-zā]+)<small>", lambda m: f"<span>{names.get(m.group(1), m.group(1))}<small>", s)
    s = re.sub(r'(<a href="learn/[a-z]+/">)([A-Za-zā]+)(</a>)', lambda m: m.group(1) + names.get(m.group(2), m.group(2)) + m.group(3), s)

    # head: language, address
    rtl = ' dir="rtl"' if L.get("dir") == "rtl" else ""
    if rtl:  # the demo's captions are left-to-right languages: keep their word order on a right-to-left page
        for old, new in (('<div class="line" id="line">', '<div class="line" id="line" dir="ltr">'),
                         ('<b id="wc-word">', '<b id="wc-word" dir="ltr">'),
                         ('<div class="line sp">', '<div class="line sp" dir="ltr">')):
            if old not in s:
                raise SystemExit("homepage changed, not found: " + old)
            s = s.replace(old, new)
    s = s.replace('<html lang="en">', f'<html lang="{L["code"]}"{rtl}>', 1)
    s = s.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/{L["path"]}">', 1)
    s = s.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/{L["path"]}">', 1)

    # this page lives one folder down
    s = re.sub(r'\b(href|src)="(?!https?:|#|/|\.|mailto:|data:)', r'\1="../', s)
    s = s.replace("`flags/${", "`../flags/${").replace("`demo/${", "`../demo/${")
    s = s.replace('href="./" hreflang="en"', 'href="../" hreflang="en"')
    s = s.replace(f'href="../{L["path"]}" hreflang="{L["code"]}"', f'href="./" hreflang="{L["code"]}"')

    # the English lessons, word list and test in this language, first in the guides list
    if '<ul class="guides">' not in s:
        raise SystemExit("homepage changed: guides list not found")
    items = "".join(f'\n      <li><a href="{h}">{t}</a></li>' for h, t in guides(L))
    s = s.replace('<ul class="guides">', '<ul class="guides">' + items, 1)

    body = re.sub(r"<script.*?</script>", "", s, flags=re.S)
    left = [w for w in ("Learn a language", "Tap any", "Free on", "Get it on", "Download on") if w in body]
    if left:
        raise SystemExit(f"{k}: English left on the page: {left}")
    if "\u2014" in json.dumps(L, ensure_ascii=False):
        raise SystemExit(f"{k}: em dash in the text")
    check_scripts(s, k)

    out = os.path.join(ROOT, L["path"])
    os.makedirs(out, exist_ok=True)
    write(os.path.join(out, "index.html"), s)
    return L["path"]


def build_all(only=None):
    """Stamps index.html and writes every homepage (or just `only`); returns their paths."""
    langs = languages(only)
    stamp_index(langs)
    return [build(L) for L in langs if not only or L["k"] in only]


if __name__ == "__main__":
    wrote = build_all(set(sys.argv[1:]) or None)
    print("wrote", " ".join(p + "index.html" for p in wrote))
