#!/usr/bin/env python3
"""English lessons for Portuguese and Spanish speakers: /pt-br/ingles/<slug>/ and /es/ingles/<slug>/.

Ten of the English carousels (vocabswiper-content/carousels/year_en_q*.py) as search pages, so
"palavras em inglês para entrevista" or "errores comunes en inglés" land on a page with the whole
list and one pair of store buttons. The carousel items are the source: the words, their plain-
English meanings and the example sentences are shown as posted. Only the page text around them is
in Portuguese or Spanish.

    python3 _tools/english_pages.py          # writes the 22 pages
    python3 _tools/learn_pages.py            # also calls this, and lists the pages in the sitemap

Add a lesson by adding a row to LESSONS.
"""
import html
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"


def _content_dir():
    """vocabswiper-content/carousels, next to the VocabSwiper folder (also from a worktree)."""
    d = ROOT
    while d != os.path.dirname(d):
        c = os.path.join(os.path.dirname(d), "vocabswiper-content", "carousels")
        if os.path.isdir(c):
            return c
        d = os.path.dirname(d)
    c = os.path.expanduser("~/Desktop/vocabswiper-content/carousels")  # from a worktree elsewhere
    if os.path.isdir(c):
        return c
    raise SystemExit("vocabswiper-content/carousels not found")


LOC = {
    "pt": dict(code="pt-BR", dir="pt-br", hub="ingles", store_tag="ptbr",
               test=("teste-de-vocabulario", "Teste de vocabulário em inglês",
                     "descubra seu nível (A1 a C2) e quantas palavras você sabe. 36 perguntas, uns 4 minutos."),
               hub_title="Aulas de inglês grátis: palavras, expressões e erros comuns",
               hub_desc="Listas curtas de inglês pra quem fala português: palavras do trabalho e de viagem, phrasal verbs, falsos cognatos e os erros mais comuns, cada uma com frases de exemplo.",
               hub_h1="Inglês pra quem fala português",
               hub_lede="Listas curtas, cada palavra com uma frase de exemplo em inglês. Toque no alto-falante pra ouvir.",
               crumbs=("Início", "Inglês"), get="Baixar o app", hear="Ouvir",
               mean="Significado em inglês simples:", wrong="Errado", right="Certo",
               cta_h="Aprenda inglês com vídeos de verdade",
               cta_p="Toque na palavra que você não sabe e veja o significado em português. Cada palavra salva volta como flashcard. Grátis, sem anúncios e sem precisar de conta.",
               more="Mais listas de inglês", all="Todas as listas de inglês →",
               badge=(("Download on the App Store", "Baixar na App Store"), ("DOWNLOAD ON THE", "BAIXAR NA"),
                      ("Get it on Google Play", "Disponível no Google Play"), ("GET IT ON", "DISPONÍVEL NO")),
               foot=(("Flashcard app", "App de flashcards"), ("Languages", "Idiomas"), ("Privacy", "Privacidade"), ("Support", "Suporte"))),
    "es": dict(code="es-419", dir="es", hub="ingles", store_tag="es",
               test=("test-de-vocabulario", "Test de vocabulario en inglés",
                     "descubre tu nivel (A1 a C2) y cuántas palabras sabes. 36 preguntas, unos 4 minutos."),
               hub_title="Clases de inglés gratis: palabras, expresiones y errores comunes",
               hub_desc="Listas cortas de inglés para hispanohablantes: palabras del trabajo y de viaje, phrasal verbs, falsos amigos y los errores más comunes, cada una con frases de ejemplo.",
               hub_h1="Inglés para hispanohablantes",
               hub_lede="Listas cortas, cada palabra con una frase de ejemplo en inglés. Toca el altavoz para escucharla.",
               crumbs=("Inicio", "Inglés"), get="Descargar la app", hear="Escuchar",
               mean="Significado en inglés sencillo:", wrong="Incorrecto", right="Correcto",
               cta_h="Aprende inglés con videos reales",
               cta_p="Toca la palabra que no sabes y ve su significado en español. Cada palabra que guardas vuelve como flashcard. Gratis, sin anuncios y sin necesidad de cuenta.",
               more="Más listas de inglés", all="Todas las listas de inglés →",
               badge=(("Download on the App Store", "Descargar en el App Store"), ("DOWNLOAD ON THE", "CONSÍGUELO EN EL"),
                      ("Get it on Google Play", "Disponible en Google Play"), ("GET IT ON", "DISPONIBLE EN")),
               foot=(("Flashcard app", "App de flashcards"), ("Languages", "Idiomas"), ("Privacy", "Privacidad"), ("Support", "Soporte"))),
}

# carousel -> {lang: (slug, title, description, intro)}
LESSONS = [
    ("job-interview-en", {
        "pt": ("palavras-em-ingles-entrevista-de-emprego", "8 palavras em inglês pra entrevista de emprego",
               "As palavras em inglês que você vai ouvir numa entrevista de emprego, como hire, skills e salary, cada uma com uma frase de exemplo.",
               "Aprenda estas antes de entrar na sala. Cada palavra vem com o significado e uma frase de exemplo."),
        "es": ("palabras-en-ingles-entrevista-de-trabajo", "8 palabras en inglés para una entrevista de trabajo",
               "Las palabras en inglés que vas a escuchar en una entrevista de trabajo, como hire, skills y salary, cada una con una frase de ejemplo.",
               "Apréndelas antes de entrar. Cada palabra viene con su significado y una frase de ejemplo.")}),
    ("false-friends-1-en", {
        "pt": ("falsos-cognatos-em-ingles", "7 falsos cognatos em inglês que enganam brasileiros",
               "Actually, pretend, parents, attend: palavras em inglês que parecem português e querem dizer outra coisa.",
               "Elas parecem palavras que você já conhece, mas o significado é outro. Veja o que cada uma quer dizer de verdade."),
        "es": ("falsos-amigos-en-ingles", "7 falsos amigos en inglés que engañan a los hispanohablantes",
               "Actually, pretend, parents, attend: palabras en inglés que parecen español y significan otra cosa.",
               "Parecen palabras que ya conoces, pero significan otra cosa. Mira qué quiere decir cada una de verdad.")}),
    ("phrasal-verbs-daily-en", {
        "pt": ("phrasal-verbs-do-dia-a-dia", "8 phrasal verbs que você ouve todo dia em inglês",
               "Wake up, give up, find out, hang out: os phrasal verbs mais comuns do inglês, com significado e frase de exemplo.",
               "Um verbo mais uma palavrinha formam um significado novo. Estes aparecem em toda conversa."),
        "es": ("phrasal-verbs-mas-usados", "8 phrasal verbs que escuchas todos los días en inglés",
               "Wake up, give up, find out, hang out: los phrasal verbs más comunes del inglés, con significado y frase de ejemplo.",
               "Un verbo más una palabra pequeña forman un significado nuevo. Estos salen en cualquier conversación.")}),
    ("mistakes-1-en", {
        "pt": ("erros-comuns-em-ingles", "6 erros de inglês que brasileiros cometem",
               "I have 25 years, I am agree, depends of: os erros de inglês mais comuns de quem fala português e como corrigir cada um.",
               "Todos vêm de traduzir palavra por palavra. Veja a frase errada, a certa e o porquê."),
        "es": ("errores-comunes-en-ingles", "6 errores de inglés que cometen los hispanohablantes",
               "I have 25 years, I am agree, depends of: los errores de inglés más comunes de quien habla español y cómo corregir cada uno.",
               "Todos vienen de traducir palabra por palabra. Mira la frase incorrecta, la correcta y el porqué.")}),
    ("airport-en", {
        "pt": ("ingles-no-aeroporto", "8 palavras em inglês pro aeroporto",
               "Check in, boarding pass, gate, delay: o inglês que você precisa no aeroporto, com frases de exemplo.",
               "Do check-in até o portão de embarque. Cada palavra vem com uma frase que você pode usar na viagem."),
        "es": ("ingles-en-el-aeropuerto", "8 palabras en inglés para el aeropuerto",
               "Check in, boarding pass, gate, delay: el inglés que necesitas en el aeropuerto, con frases de ejemplo.",
               "Del check-in a la puerta de embarque. Cada palabra viene con una frase que puedes usar en tu viaje.")}),
    ("ordering-food-en", {
        "pt": ("pedir-comida-em-ingles", "8 frases em inglês pra pedir comida",
               "A table for two, menu, the bill: as frases em inglês pra pedir comida num restaurante, com exemplos.",
               "Da chegada até a conta. Frases curtas que você pode usar hoje num restaurante."),
        "es": ("pedir-comida-en-ingles", "8 frases en inglés para pedir comida",
               "A table for two, menu, the bill: las frases en inglés para pedir comida en un restaurante, con ejemplos.",
               "De la llegada a la cuenta. Frases cortas que puedes usar hoy en un restaurante.")}),
    ("idioms-1-en", {
        "pt": ("expressoes-em-ingles", "8 expressões em inglês e o que elas querem dizer",
               "A piece of cake, break the ice e outras expressões idiomáticas em inglês, com o significado e uma frase de exemplo.",
               "Expressões que nativos usam o tempo todo. Traduzidas ao pé da letra, não fazem sentido."),
        "es": ("expresiones-en-ingles", "8 expresiones en inglés y lo que significan",
               "A piece of cake, break the ice y otras expresiones idiomáticas en inglés, con su significado y una frase de ejemplo.",
               "Expresiones que los nativos usan todo el tiempo. Traducidas palabra por palabra, no tienen sentido.")}),
    ("uk-vs-us-en", {
        "pt": ("ingles-britanico-e-americano", "8 palavras que mudam entre o inglês britânico e o americano",
               "Flat ou apartment, lift ou elevator: palavras diferentes no inglês britânico e no americano, com exemplos.",
               "A mesma coisa com dois nomes. Veja qual se usa no Reino Unido e qual nos Estados Unidos."),
        "es": ("ingles-britanico-y-americano", "8 palabras que cambian entre el inglés británico y el americano",
               "Flat o apartment, lift o elevator: palabras distintas en el inglés británico y el americano, con ejemplos.",
               "La misma cosa con dos nombres. Mira cuál se usa en el Reino Unido y cuál en Estados Unidos.")}),
    ("say-or-tell-en", {
        "pt": ("say-ou-tell", "Say ou tell? 6 erros pra parar de cometer",
               "Quando usar say e quando usar tell em inglês: 6 erros comuns de quem fala português, com a frase certa.",
               "Os dois querem dizer “dizer”, mas não se usam do mesmo jeito. A regra cabe em uma linha."),
        "es": ("say-o-tell", "¿Say o tell? 6 errores para dejar de cometer",
               "Cuándo usar say y cuándo usar tell en inglés: 6 errores comunes de quien habla español, con la frase correcta.",
               "Los dos significan “decir”, pero no se usan igual. La regla cabe en una línea.")}),
    ("since-for-ago-en", {
        "pt": ("since-for-ago", "Since, for ou ago? 6 erros pra corrigir",
               "Como usar since, for e ago em inglês sem errar: os erros comuns de quem fala português, com a frase certa.",
               "Em português tudo vira “desde” ou “há”. Em inglês são três palavras com regras diferentes."),
        "es": ("since-for-ago", "¿Since, for o ago? 6 errores para corregir",
               "Cómo usar since, for y ago en inglés sin equivocarte: los errores comunes de quien habla español, con la frase correcta.",
               "En español todo es “desde” o “hace”. En inglés son tres palabras con reglas distintas.")}),
]

STYLE = """<style>
.ph{list-style:none;margin-top:12px;display:grid;gap:8px}
.ph li{display:grid;grid-template-columns:1fr 34px;gap:2px 12px;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:var(--bg)}
.ph .w{font-size:19px;font-weight:800}
.ph .rd{grid-column:1;font-size:13.5px;color:var(--accent2)}
.ph .g{grid-column:1;font-size:15px;margin-top:4px}
.ph .g small{color:var(--muted)}
.ph .nt{grid-column:1;font-size:14.5px;color:var(--muted);line-height:1.55}
.ph .nt b{color:var(--text)}
.ph .x{color:#F08A7E;font-weight:700}
.ph .ok{color:#3FB27F;font-weight:700}
.ph .say{grid-row:1/span 2;grid-column:2}
.related{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:12px}
</style>"""


def esc(s):
    return html.escape(str(s), quote=True)


def bold(s):
    """Carousel text: **word** is bold, and the rest is plain text."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def specs():
    path = _content_dir()
    sys.path.insert(0, path)
    cwd = os.getcwd()
    os.chdir(path)
    try:
        out = {}
        for mod in ("year_en_q1", "year_en_q2", "year_en_q3", "year_en_q4"):
            for s in importlib.import_module(mod).SPECS:
                out[s["name"]] = s
        return out
    finally:
        os.chdir(cwd)


def rows(spec, L):
    out = []
    for it in spec["items"]:
        if spec["fmt"] == "fix":
            tag, first, note, second, why = it
            say = re.sub(r"\*\*", "", second)
            out.append(f'<li><span class="w">{esc(tag)}</span>'
                       f'<button class="say" type="button" data-say="{esc(say)}" aria-label="{L["hear"]}: {esc(say)}"></button>'
                       f'<span class="g"><span class="x">✗ {L["wrong"]}:</span> <s lang="en">{esc(first)}</s>'
                       + (f' <small>({esc(note)})</small>' if note else "") + '</span>'
                       f'<span class="g"><span class="ok">✓ {L["right"]}:</span> <span lang="en">{esc(second)}</span></span>'
                       f'<span class="nt" lang="en">{bold(why)}</span></li>')
            continue
        if spec["fmt"] == "ffen":
            word, meaning, looks, example = it
            sound, extra = None, f'<span class="nt">{looks}</span>'
        elif len(it) == 4:
            word, sound, meaning, example = it
            extra = ""
        else:
            word, meaning, example = it
            sound, extra = None, ""
        out.append(f'<li><span class="w" lang="en">{esc(word)}</span>'
                   f'<button class="say" type="button" data-say="{esc(word)}" aria-label="{L["hear"]}: {esc(word)}"></button>'
                   + (f'<span class="rd">{esc(sound)}</span>' if sound else "")
                   + f'<span class="g"><small>{L["mean"]}</small> <span lang="en">{esc(meaning)}</span></span>'
                   + extra + f'<span class="nt" lang="en">{bold(example)}</span></li>')
    return "".join(out)


def localise(s, L, H):
    s = s.replace('<html lang="en">', f'<html lang="{L["code"]}">', 1)
    s = s.replace(">Get the app</a>", f">{L['get']}</a>")
    for en, out in L["badge"] + L["foot"]:
        s = s.replace(en, out)
    tag = L["store_tag"]
    s = s.replace(f'"{H["APP_STORE"]}"', f'"{H["APP_STORE"]}?ct=web-{tag}&mt=8"')
    s = s.replace(f'"{H["PLAY_STORE"]}"', f'"{H["PLAY_STORE"]}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')
    return s


def test_line(L, up):
    """The vocabulary level test (english_test_pages.py), where the language has one."""
    if "test" not in L:
        return ""
    slug, title, desc = L["test"]
    return f'<a class="testlink" href="{up}{slug}/"><b>{esc(title)}</b>: {esc(desc)}</a>'


def alternates(paths):
    return "".join(f'<link rel="alternate" hreflang="{LOC[k]["code"]}" href="{SITE}/{p}">' for k, p in paths.items())


def lesson(k, spec, meta, others, alt, H):
    L = LOC[k]
    slug, title, desc, intro = meta
    path = f'{L["dir"]}/{L["hub"]}/{slug}/'
    url, up = f"{SITE}/{path}", "../../../"
    jsonld = ('<script type="application/ld+json">' + json.dumps([
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Vocab Swiper", "item": f"{SITE}/{L['dir']}/"},
            {"@type": "ListItem", "position": 2, "name": L["crumbs"][1], "item": f"{SITE}/{L['dir']}/{L['hub']}/"},
            {"@type": "ListItem", "position": 3, "name": title, "item": url}]},
        {"@context": "https://schema.org", "@type": "LearningResource", "name": title, "description": desc,
         "inLanguage": L["code"], "teaches": "English", "isAccessibleForFree": True, "url": url}],
        ensure_ascii=False) + "</script>")
    more = "".join(f'<a class="pill" href="../{s}/">{esc(t)}</a>' for s, t in others)
    page = H["HEAD"].format(title=esc(title + " | Vocab Swiper"), desc=esc(desc), url=url, site=SITE, up=up,
                            store=H["APP_STORE"], jsonld=alt + jsonld + STYLE)
    page += f"""<main class="wrap">
<header class="hero">
  <div class="eyebrow"><a href="../../">{L['crumbs'][0]}</a> / <a href="../">{L['crumbs'][1]}</a></div>
  <h1>{esc(title)}</h1>
  <p class="lede">{esc(intro)}</p>
</header>

<section class="card">
  <ol class="ph" data-speech="en-US">{rows(spec, L)}</ol>
</section>

<section class="cta">
  <h2>{L['cta_h']}</h2>
  <p class="free">{L['cta_p']}</p>
  {H['BADGE'].format(store=H['APP_STORE'], play=H['PLAY_STORE'])}
</section>

<nav class="more" aria-label="{L['more']}">
  <h2>{L['more']}</h2>
  <div class="related">{more}</div>{test_line(L, "../")}
  <p style="margin-top:18px"><a class="all" href="../">{L['all']}</a></p>
</nav>
</main>
{H['SAY_JS']}
"""
    page += H["FOOT"].format(up=up, langs="")
    return path, localise(page, L, H)


def hub(k, items, H):
    L = LOC[k]
    path = f'{L["dir"]}/{L["hub"]}/'
    url, up = f"{SITE}/{path}", "../../"
    alt = alternates({kk: f'{LOC[kk]["dir"]}/{LOC[kk]["hub"]}/' for kk in LOC})
    links = "".join(f'<li><a href="{s}/"><b>{esc(t)}</b></a><br><span style="color:var(--muted);font-size:14.5px">{esc(d)}</span></li>'
                    for s, t, d in items)
    page = H["HEAD"].format(title=esc(L["hub_title"] + " | Vocab Swiper"), desc=esc(L["hub_desc"]), url=url, site=SITE,
                            up=up, store=H["APP_STORE"], jsonld=alt)
    page += f"""<main class="wrap">
<header class="hero">
  <div class="eyebrow"><a href="../">{L['crumbs'][0]}</a></div>
  <h1>{L['hub_h1']}</h1>
  <p class="lede">{L['hub_lede']}</p>
</header>
{test_line(L, "")}<section class="card">
  <ul style="list-style:none;display:grid;gap:16px;margin-top:6px">{links}</ul>
</section>
<section class="cta">
  <h2>{L['cta_h']}</h2>
  <p class="free">{L['cta_p']}</p>
  {H['BADGE'].format(store=H['APP_STORE'], play=H['PLAY_STORE'])}
</section>
</main>
"""
    page += H["FOOT"].format(up=up, langs="")
    return path, localise(page, L, H)


def write_all(H):
    """Writes every page; returns their paths for the sitemap."""
    sp = specs()
    paths = []
    for k in LOC:
        L = LOC[k]
        listed = [(m[k][0], m[k][1], m[k][2]) for _, m in LESSONS]
        for name, metas in LESSONS:
            if name not in sp:
                raise SystemExit(f"carousel not found: {name}")
            others = [(s, t) for s, t, _ in listed if s != metas[k][0]]
            alt = alternates({kk: f'{LOC[kk]["dir"]}/{LOC[kk]["hub"]}/{metas[kk][0]}/' for kk in LOC})
            paths.append(lesson(k, sp[name], metas[k], others, alt, H))
        paths.append(hub(k, listed, H))
    for path, page in paths:
        os.makedirs(os.path.join(ROOT, path), exist_ok=True)
        open(os.path.join(ROOT, path, "index.html"), "w", encoding="utf-8").write(page)
    return [p for p, _ in paths]


def helpers():
    sys.path.insert(0, HERE)
    import learn_pages
    import topic_pages
    return {"HEAD": learn_pages.HEAD, "FOOT": learn_pages.FOOT, "BADGE": learn_pages.BADGE,
            "APP_STORE": learn_pages.APP_STORE, "PLAY_STORE": learn_pages.PLAY_STORE, "SAY_JS": topic_pages.SAY_JS}


if __name__ == "__main__":
    out = write_all(helpers())
    print(f"wrote {len(out)} pages")
