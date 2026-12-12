#!/usr/bin/env python3
"""Homepage in Brazilian Portuguese (/pt-br/) and Latin American Spanish (/es/).

Both pages are built from the English index.html: same markup, styles and script, with the text
swapped. Run it after any change to index.html:

    python3 _tools/home_l10n.py

Every English string below must still be found in index.html, or the script stops and names the
string, so a homepage edit can't silently leave a page half translated.

Copy rules are the homepage's own: no prices, no user numbers, no promises of fluency. The numbers
that appear (56 languages, 30+ video feeds, 50 flashcards a day) are the ones on the English page.
Both pages are English-first (audit 2026-12-12, growth.md finding 5): Brazilians and Latin
Americans come to learn English, so the head, the hero and the first demo clip are about English,
and the other languages follow further down. The store buttons carry campaign tags (STORE_TAGS).

Word choices follow growth/ptbr_content_pack.md and growth/latam_es_content_pack.md ("flashcards",
"legenda" / "subtítulos", "pra" in Portuguese).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://vocabswiper.com"

LOCALES = {"pt": dict(code="pt-BR", path="pt-br/"), "es": dict(code="es-419", path="es/")}

# (English, Portuguese, Spanish). Whitespace in the English is matched loosely.
TEXT = [
    # head
    ("<title>Vocab Swiper: Learn Languages with Short Videos &amp; Flashcards</title>",
     "<title>Vocab Swiper: aprenda inglês com vídeos de verdade</title>",
     "<title>Vocab Swiper: aprende inglés con videos reales</title>"),
    ("Scroll short videos in the language you're learning, tap any word in the captions to see what it means, then swipe flashcards to remember it. 56 languages. Free on iPhone and Android.",
     "Aprenda inglês com vídeos de verdade. Toque na palavra que você não sabe pra ver o significado em português e salve como flashcard. Grátis no iPhone e no Android.",
     "Aprende inglés con videos reales. Toca la palabra que no sabes para ver su significado en español y guárdala como flashcard. Gratis en iPhone y Android."),
    ("Vocab Swiper: Learn a language by watching videos",
     "Vocab Swiper: aprenda inglês com vídeos de verdade",
     "Vocab Swiper: aprende inglés con videos reales"),
    ("Short videos in the language you're learning, captions you can tap word by word, and flashcards that make it stick.",
     "Vídeos curtos em inglês, legendas que você toca palavra por palavra e flashcards pra fixar.",
     "Videos cortos en inglés, subtítulos que puedes tocar palabra por palabra y flashcards para que se te queden."),
    # nav
    ('<nav aria-label="Main">', '<nav aria-label="Principal">', '<nav aria-label="Principal">'),
    (">Features</a>", ">Recursos</a>", ">Funciones</a>"),
    ('<a href="#pro">Free vs Pro</a>', '<a href="#pro">Grátis e Pro</a>', '<a href="#pro">Gratis y Pro</a>'),
    ('<a href="#languages">Languages</a>', '<a href="#languages">Idiomas</a>', '<a href="#languages">Idiomas</a>'),
    ('<a href="#faq">FAQ</a>', '<a href="#faq">Dúvidas</a>', '<a href="#faq">Preguntas</a>'),
    (">Get the app</a>", ">Baixar o app</a>", ">Descargar la app</a>"),
    # hero
    ("<h1>Learn a language by watching videos</h1>",
     "<h1>Aprenda inglês com vídeos de verdade</h1>",
     "<h1>Aprende inglés con videos reales</h1>"),
    ("Real short videos in the language you're learning. Tap any word to see what it means.",
     "Toque na palavra que você não sabe e veja o significado em português.",
     "Toca la palabra que no sabes y ve su significado en español."),
    ('aria-label="Download on the App Store"', 'aria-label="Baixar na App Store"', 'aria-label="Descargar en el App Store"'),
    ("<small>DOWNLOAD ON THE</small>", "<small>BAIXAR NA</small>", "<small>CONSÍGUELO EN EL</small>"),
    ('aria-label="Get it on Google Play"', 'aria-label="Disponível no Google Play"', 'aria-label="Disponible en Google Play"'),
    ("<small>GET IT ON</small>", "<small>DISPONÍVEL NO</small>", "<small>DISPONIBLE EN</small>"),
    ("Free · 56 languages · No account needed",
     "Grátis · Sem anúncios · Sem precisar de conta",
     "Gratis · Sin anuncios · Sin necesidad de cuenta"),
    ('aria-label="Demo: a video with captions you can tap"',
     'aria-label="Demonstração: um vídeo com legendas que você pode tocar"',
     'aria-label="Demostración: un video con subtítulos que puedes tocar"'),
    ('aria-label="Sound"', 'aria-label="Som"', 'aria-label="Sonido"'),
    ('<span id="pill-name">Spanish</span>', '<span id="pill-name">Inglês</span>', '<span id="pill-name">Inglés</span>'),
    ('<button type="button" id="wc-add">Add</button>',
     '<button type="button" id="wc-add">Salvar</button>',
     '<button type="button" id="wc-add">Guardar</button>'),
    ("A real video from the feed. Tap any word.",
     "Um vídeo de verdade do feed. Toque em qualquer palavra.",
     "Un video real del feed. Toca cualquier palabra."),
    ('<p class="credit">Video by ', '<p class="credit">Vídeo de ', '<p class="credit">Video de '),
    ("</a> on YouTube</p>", "</a> no YouTube</p>", "</a> en YouTube</p>"),
    # feed
    ("The video feed", "O feed de vídeos", "El feed de videos"),
    ("<h2>Short videos in the language you're learning</h2>",
     "<h2>Vídeos curtos no idioma que você está aprendendo</h2>",
     "<h2>Videos cortos en el idioma que estás aprendiendo</h2>"),
    ("Real people talking at real speed", "Gente de verdade falando na velocidade real", "Gente real hablando a velocidad real"),
    ("Every video checked to be in your language",
     "Cada vídeo é conferido pra garantir que está no idioma que você escolheu",
     "Cada video se revisa para confirmar que está en el idioma que elegiste"),
    ("New videos daily in 30+ languages", "Vídeos novos todo dia em mais de 30 idiomas", "Videos nuevos cada día en más de 30 idiomas"),
    ('aria-label="Languages with a video feed"', 'aria-label="Idiomas com feed de vídeos"', 'aria-label="Idiomas con feed de videos"'),
    # captions
    ('aria-label="Example captions: a French sentence with a word looked up"',
     'aria-label="Exemplo de legenda: uma frase em francês com uma palavra consultada"',
     'aria-label="Ejemplo de subtítulos: una frase en francés con una palabra consultada"'),
    ("<b>boulanger</b><span>baker</span>", "<b>boulanger</b><span>padeiro</span>", "<b>boulanger</b><span>panadero</span>"),
    ('aria-hidden="true">Add</button>', 'aria-hidden="true">Salvar</button>', 'aria-hidden="true">Guardar</button>'),
    ("I've been a baker for ten years.", "Sou padeiro há dez anos.", "Soy panadero desde hace diez años."),
    ("Tappable captions", "Legendas que dá pra tocar", "Subtítulos que puedes tocar"),
    ("Tap any word while you watch", "Toque em qualquer palavra enquanto assiste", "Toca cualquier palabra mientras ves el video"),
    ("Words light up as they're said", "As palavras acendem conforme são faladas", "Las palabras se iluminan a medida que se dicen"),
    ("Tap one to pause and see what it means", "Toque em uma pra pausar e ver o significado", "Toca una para pausar y ver qué significa"),
    ("Save it to your flashcards in one tap", "Salve nos seus flashcards com um toque", "Guárdala en tus flashcards con un toque"),
    ("Works for Japanese, Chinese and Korean too", "Funciona também com japonês, chinês e coreano", "También funciona con japonés, chino y coreano"),
    # flashcards
    ("Vocab swiping", "Deslizar pra aprender", "Desliza para aprender"),
    ("Swipe flashcards so the words stick", "Deslize flashcards pra fixar as palavras", "Desliza flashcards para que las palabras se te queden"),
    ("Swipe right if you knew it, left if you didn't",
     "Deslize pra direita se sabia, pra esquerda se não sabia",
     "Desliza a la derecha si la sabías, a la izquierda si no"),
    ("Spaced repetition brings each word back just in time",
     "A repetição espaçada traz cada palavra de volta na hora certa",
     "La repetición espaciada trae de vuelta cada palabra justo a tiempo"),
    ("Thousands of ready-made words per language", "Milhares de palavras prontas por idioma", "Miles de palabras listas por idioma"),
    ("More about the flashcard app →", "Mais sobre o app de flashcards (em inglês) →", "Más sobre la app de flashcards (en inglés) →"),
    ("A quiz question: pick the picture that matches the Spanish word rey",
     "Uma pergunta de quiz: escolha a imagem que combina com a palavra rey, em espanhol",
     "Una pregunta de quiz: elige la imagen que corresponde a la palabra rey"),
    ("A Spanish flashcard for copa with its meaning and an example sentence",
     "Um flashcard em espanhol da palavra copa, com o significado e uma frase de exemplo",
     "Un flashcard de la palabra copa con su significado y una frase de ejemplo"),
    ("The dictionary: every word in the language, lighting up as you learn it",
     "O dicionário: todas as palavras do idioma, que acendem conforme você aprende",
     "El diccionario: todas las palabras del idioma, que se iluminan a medida que las aprendes"),
    ("<h3>Graded decks</h3><p>Levelled to JLPT, CEFR and HSK.</p>",
     "<h3>Decks por nível</h3><p>Organizados por JLPT, CEFR e HSK.</p>",
     "<h3>Mazos por nivel</h3><p>Organizados según JLPT, MCER y HSK.</p>"),
    ("<h3>Hear every word</h3><p>Audio for words and sentences.</p>",
     "<h3>Ouça cada palavra</h3><p>Áudio das palavras e das frases.</p>",
     "<h3>Escucha cada palabra</h3><p>Audio de palabras y frases.</p>"),
    ("<h3>Spell it, type it, say it</h3><p>Harder practice as a word sticks.</p>",
     "<h3>Soletre, digite, fale</h3><p>O treino fica mais difícil conforme a palavra fixa.</p>",
     "<h3>Deletrea, escribe, dilo</h3><p>La práctica sube de nivel a medida que la palabra se te queda.</p>"),
    ("<h3>Read it in context</h3><p>Stories and sentences at your level.</p>",
     "<h3>Leia no contexto</h3><p>Histórias e frases no seu nível.</p>",
     "<h3>Léela en contexto</h3><p>Historias y frases a tu nivel.</p>"),
    ("<h3>Add your own words</h3><p>From a video, a lesson or a menu.</p>",
     "<h3>Adicione suas palavras</h3><p>De um vídeo, de uma aula ou de um cardápio.</p>",
     "<h3>Agrega tus propias palabras</h3><p>De un video, una clase o un menú.</p>"),
    ("<h3>Lock screen widget</h3><p>A new word through the day.</p>",
     "<h3>Widget na tela de bloqueio</h3><p>Uma palavra nova ao longo do dia.</p>",
     "<h3>Widget en la pantalla de bloqueo</h3><p>Una palabra nueva a lo largo del día.</p>"),
    # Kito
    ("A chat with Kito the fox in Spanish, with a correction under the learner's message",
     "Uma conversa em espanhol com o Kito, a raposa, com uma correção embaixo da mensagem do aluno",
     "Un chat en español con Kito, el zorro, con una corrección debajo del mensaje del estudiante"),
    ("Meet Kito", "Conheça o Kito", "Conoce a Kito"),
    ("Practise talking with Kito the fox", "Pratique conversação com o Kito, a raposa", "Practica conversación con Kito, el zorro"),
    ("Chat or call in the language you're learning",
     "Converse por chat ou por chamada no idioma que você está aprendendo",
     "Chatea o llámalo en el idioma que estás aprendiendo"),
    ("He fixes your mistakes as you go", "Ele corrige seus erros durante a conversa", "Corrige tus errores sobre la marcha"),
    ("Roleplays: order a coffee, check in at the airport",
     "Simulações: pedir um café, fazer check-in no aeroporto",
     "Juegos de rol: pedir un café, hacer el check-in en el aeropuerto"),
    ("Tap any message to see what it means", "Toque em qualquer mensagem pra ver o significado", "Toca cualquier mensaje para ver qué significa"),
    # plans
    ('<p class="eyebrow">Free vs Pro</p>', '<p class="eyebrow">Grátis e Pro</p>', '<p class="eyebrow">Gratis y Pro</p>'),
    ("Free gets you a long way", "Com o grátis você já vai longe", "Con el plan gratis llegas lejos"),
    ("<h3>Free<small>No account needed</small></h3>",
     "<h3>Grátis<small>Sem precisar de conta</small></h3>",
     "<h3>Gratis<small>Sin necesidad de cuenta</small></h3>"),
    ("Every deck in all 56 languages", "Todos os decks nos 56 idiomas", "Todos los mazos en los 56 idiomas"),
    ("<li><div>50 flashcards a day</div></li>", "<li><div>50 flashcards por dia</div></li>", "<li><div>50 flashcards al día</div></li>"),
    ("Spaced repetition, streaks and quizzes", "Repetição espaçada, sequências e quizzes", "Repetición espaciada, rachas y quizzes"),
    ("<li><div>Your own words</div></li>", "<li><div>Suas próprias palavras</div></li>", "<li><div>Tus propias palabras</div></li>"),
    ("<small>For when you're hooked</small>", "<small>Pra quando você pegar o ritmo</small>", "<small>Para cuando ya no quieras parar</small>"),
    ("<li><div>Unlimited swiping</div></li>", "<li><div>Flashcards sem limite</div></li>", "<li><div>Flashcards sin límite</div></li>"),
    ("<li><div>Natural-sounding voices</div></li>", "<li><div>Vozes com som natural</div></li>", "<li><div>Voces de sonido natural</div></li>"),
    ("Any word in three real sentences", "Qualquer palavra em três frases reais", "Cualquier palabra en tres frases reales"),
    ("Custom decks on any topic", "Decks personalizados sobre qualquer assunto", "Mazos personalizados sobre cualquier tema"),
    # languages
    ('<p class="eyebrow">56 languages</p>', '<p class="eyebrow">56 idiomas</p>', '<p class="eyebrow">56 idiomas</p>'),
    ("<h2>Pick yours</h2>", "<h2>Escolha o seu</h2>", "<h2>Elige el tuyo</h2>"),
    ("All 56 languages and word lists", "Os 56 idiomas e as listas de palavras (em inglês)", "Los 56 idiomas y sus listas de palabras (en inglés)"),
    ("How the flashcards work", "Como os flashcards funcionam (em inglês)", "Cómo funcionan los flashcards (en inglés)"),
    ("Vocab Swiper vs Quizlet", "Vocab Swiper e Quizlet (em inglês)", "Vocab Swiper y Quizlet (en inglés)"),
    ('<li><a href="privacy/">Privacy</a></li>', '<li><a href="privacy/">Privacidade (em inglês)</a></li>', '<li><a href="privacy/">Privacidad (en inglés)</a></li>'),
    # FAQ heading (the questions themselves are in FAQ below)
    ("<h2>Questions</h2>", "<h2>Dúvidas</h2>", "<h2>Preguntas</h2>"),
    # final
    ('alt="Vocab Swiper app icon"', 'alt="Ícone do app Vocab Swiper"', 'alt="Ícono de la app Vocab Swiper"'),
    ("Learn your first word in a minute", "Aprenda sua primeira palavra em um minuto", "Aprende tu primera palabra en un minuto"),
    ("<p>Free on iPhone and Android.</p>", "<p>Grátis no iPhone e no Android.</p>", "<p>Gratis en iPhone y Android.</p>"),
    ("Free to download · Pro unlocks premium voices and more",
     "Grátis pra baixar · O Pro libera vozes premium e mais",
     "Descarga gratis · Pro desbloquea voces premium y más"),
    # footer
    ('aria-label="Languages"><b>Learn a language</b>', 'aria-label="Idiomas"><b>Aprenda um idioma</b>', 'aria-label="Idiomas"><b>Aprende un idioma</b>'),
    ('<a href="flashcards/">Flashcard app</a>', '<a href="flashcards/">App de flashcards</a>', '<a href="flashcards/">App de flashcards</a>'),
    ('<a href="learn/">Languages</a>', '<a href="learn/">Idiomas</a>', '<a href="learn/">Idiomas</a>'),
    ('<a href="privacy/">Privacy</a> &nbsp;', '<a href="privacy/">Privacidade</a> &nbsp;', '<a href="privacy/">Privacidad</a> &nbsp;'),
    ('<a href="terms/">Terms</a>', '<a href="terms/">Termos</a>', '<a href="terms/">Términos</a>'),
    ('<a href="support/">Support</a>', '<a href="support/">Suporte</a>', '<a href="support/">Soporte</a>'),
    ('<a href="affiliates/">Earn with us</a>', '<a href="affiliates/">Ganhe com a gente</a>', '<a href="affiliates/">Gana con nosotros</a>'),
    # script
    ("inDeck ? 'In deck' : 'Add'", "inDeck ? 'No deck' : 'Salvar'", "inDeck ? 'En tu mazo' : 'Guardar'"),
    ("textContent = 'Saved'", "textContent = 'Salva'", "textContent = 'Guardada'"),
]

FAQ = {
    "pt": [
        ("Dá pra aprender inglês com o Vocab Swiper?",
         "Sim. O feed tem vídeos curtos e longos em inglês, feitos por quem fala inglês de verdade. Toque em qualquer palavra da legenda pra ver o significado em português, "
         "ouvir a pronúncia e salvar. As palavras salvas voltam como flashcards, do nível A1 ao C2."),
        ("Dá mesmo pra aprender um idioma assistindo a vídeos curtos?",
         "Vídeos curtos dão treino de escuta na velocidade natural, com as palavras que as pessoas usam no dia a dia. "
         "O Vocab Swiper acrescenta legendas que você toca palavra por palavra, e toda palavra que você salva vira um flashcard que volta até você saber."),
        ("Como funcionam as legendas que dá pra tocar?",
         "As legendas passam na parte de baixo de cada vídeo: cada palavra acende quando é falada e a tradução aparece logo abaixo. "
         "Toque em uma palavra e o vídeo pausa pra mostrar o significado. Mais um toque e ela entra no seu deck."),
        ("Quais idiomas eu posso aprender?",
         "Os decks de flashcards cobrem cinquenta e seis idiomas, entre eles inglês, japonês, coreano, chinês, espanhol, francês, alemão, italiano, russo, árabe e hindi. "
         'O feed de vídeos cobre mais de trinta deles. <a href="learn/">Veja todos os idiomas e suas palavras (em inglês) →</a>'),
        ("O Vocab Swiper é grátis?",
         "Sim. É grátis pra baixar no iPhone e no Android, e todos os decks, a repetição espaçada, as sequências e os quizzes são gratuitos. "
         "No plano grátis, são 50 flashcards por dia. A assinatura Pro, opcional, libera flashcards sem limite, vozes com som natural, "
         "frases de exemplo e leituras com IA sem limite e decks personalizados por assunto."),
        ("O que ele tem de diferente de outros apps de idiomas?",
         "O Vocab Swiper parte de vídeos feitos por falantes nativos e depois usa flashcards com repetição espaçada FSRS pra que as palavras fiquem. "
         'Vem de um app de flashcards? <a href="compare/quizlet-alternative/">Veja a comparação com o Quizlet (em inglês) →</a>'),
        ("Funciona offline?",
         "Os decks de flashcards e as suas revisões ficam no celular, então dá pra estudar até no avião. "
         "Vídeos, frases de exemplo com IA e vozes premium precisam de conexão."),
    ],
    "es": [
        ("¿Puedo aprender inglés con Vocab Swiper?",
         "Sí. El feed tiene videos cortos y largos en inglés, hechos por personas que hablan inglés de verdad. Toca cualquier palabra de los subtítulos para ver su significado en español, "
         "escuchar cómo se dice y guardarla. Las palabras guardadas vuelven como flashcards, del nivel A1 al C2."),
        ("¿De verdad se puede aprender un idioma viendo videos cortos?",
         "Los videos cortos te dan práctica de escucha a velocidad natural, con las palabras que la gente usa todos los días. "
         "Vocab Swiper agrega subtítulos que puedes tocar palabra por palabra, y cada palabra que guardas pasa a flashcards que vuelven hasta que te la sabes."),
        ("¿Cómo funcionan los subtítulos que se pueden tocar?",
         "Los subtítulos pasan por la parte de abajo de cada video: cada palabra se ilumina cuando se dice y la traducción aparece debajo. "
         "Toca una palabra y el video se pausa para mostrar qué significa. Con un toque más, se agrega a tu mazo."),
        ("¿Qué idiomas puedo aprender?",
         "Los mazos de flashcards cubren cincuenta y seis idiomas, entre ellos inglés, japonés, coreano, chino, francés, alemán, italiano, portugués, ruso, árabe e hindi. "
         'El feed de videos cubre más de treinta de ellos. <a href="learn/">Mira todos los idiomas y sus palabras (en inglés) →</a>'),
        ("¿Vocab Swiper es gratis?",
         "Sí. Se descarga gratis en iPhone y Android, y todos los mazos, la repetición espaciada, las rachas y los quizzes son gratuitos. "
         "Con el plan gratis tienes 50 flashcards al día. La suscripción Pro, opcional, agrega flashcards sin límite, voces de sonido natural, "
         "frases de ejemplo y lecturas con IA sin límite, y mazos personalizados por tema."),
        ("¿En qué se diferencia de otras apps de idiomas?",
         "Vocab Swiper parte de videos hechos por hablantes nativos y después usa flashcards con repetición espaciada FSRS para que las palabras se te queden. "
         '¿Vienes de una app de flashcards? <a href="compare/quizlet-alternative/">Mira la comparación con Quizlet (en inglés) →</a>'),
        ("¿Funciona sin conexión?",
         "Los mazos de flashcards y tus repasos se guardan en tu teléfono, así que puedes estudiar hasta en un avión. "
         "Los videos, las frases de ejemplo con IA y las voces premium necesitan conexión."),
    ],
}

LD_DESC = {
    "pt": "Um app pra aprender inglês com vídeos de verdade: toque na palavra que você não sabe pra ver o significado em português e lembre dela com flashcards de deslizar e repetição espaçada FSRS. Também ensina outros 55 idiomas.",
    "es": "Una app para aprender inglés con videos reales: toca la palabra que no sabes para ver su significado en español y recuérdala con flashcards que deslizas y repetición espaciada FSRS. También enseña otros 55 idiomas.",
}
NAMES_EN = ("Albanian Amharic Arabic Armenian Bengali Bulgarian Chinese Croatian Czech Danish Dutch Estonian Filipino Finnish "
            "French Georgian German Greek Gujarati Hebrew Hindi Hungarian Icelandic Indonesian Irish Italian Japanese Korean "
            "Latvian Lithuanian Malay Marathi Māori Norwegian Persian Polish Portuguese Punjabi Romanian Russian Samoan Serbian "
            "Slovak Slovenian Spanish Swahili Swedish Tamil Thai Turkish Ukrainian Urdu Vietnamese Welsh Yoruba Zulu").split()
NAMES = {
    "pt": ("Albanês Amárico Árabe Armênio Bengali Búlgaro Chinês Croata Tcheco Dinamarquês Holandês Estoniano Filipino Finlandês "
           "Francês Georgiano Alemão Grego Guzerate Hebraico Hindi Húngaro Islandês Indonésio Irlandês Italiano Japonês Coreano "
           "Letão Lituano Malaio Marata Maori Norueguês Persa Polonês Português Punjabi Romeno Russo Samoano Sérvio "
           "Eslovaco Esloveno Espanhol Suaíli Sueco Tâmil Tailandês Turco Ucraniano Urdu Vietnamita Galês Iorubá Zulu").split(),
    "es": ("Albanés Amárico Árabe Armenio Bengalí Búlgaro Chino Croata Checo Danés Neerlandés Estonio Filipino Finés "
           "Francés Georgiano Alemán Griego Guyaratí Hebreo Hindi Húngaro Islandés Indonesio Irlandés Italiano Japonés Coreano "
           "Letón Lituano Malayo Maratí Maorí Noruego Persa Polaco Portugués Panyabí Rumano Ruso Samoano Serbio "
           "Eslovaco Esloveno Español Suajili Sueco Tamil Tailandés Turco Ucraniano Urdu Vietnamita Galés Yoruba Zulú").split(),
}

# ---- the English clip that leads both pages ---------------------------------------------------
# Nick DiGiovanni, "I Ate EVERY Italian Street Food" (zF2wnJsvBLg), a short in the app's English
# feed. Line times are YouTube's own caption times; each word's time is spread across its line by
# length. demo/gb.jpg is a frame from the app's store capture. There is no demo/gb.mp4 yet (it
# would have to be cut from the video), so until there is, the page shows the still and keeps
# time for the captions itself, as it already does when a clip's file fails to load.
EN_CLIP_ID, EN_CLIP_BY, EN_FROM, EN_TO = "zF2wnJsvBLg", "Nick DiGiovanni", 2.0, 10.9
# (start, end, Portuguese line, Spanish line, [(word, pt, es)]); a trailing * = already in the deck
EN_LINES = [
    (2.11, 4.20, "No café da manhã, peguei um cappuccino e um cornetto.",
     "En el desayuno, me tomé un capuchino y un cornetto.",
     [("For", "no, para o", "en, para el"), ("breakfast,*", "café da manhã", "desayuno"), ("I", "eu", "yo"),
      ("grabbed", "peguei", "me tomé, agarré"), ("a", "um", "un"), ("cappuccino", "cappuccino", "capuchino"),
      ("and*", "e", "y"), ("a", "um", "un"), ("cornetto.", "croissant italiano", "cruasán italiano")]),
    (4.28, 6.29, "Depois passei por esta laranjeira, então peguei uma,",
     "Luego pasé junto a este naranjo, así que tomé una,",
     [("Then", "depois", "luego"), ("I", "eu", "yo"), ("passed", "passei", "pasé"), ("by", "por", "junto a"),
      ("this*", "este, esta", "este, esta"), ("orange*", "laranja", "naranja"), ("tree,*", "árvore", "árbol"),
      ("so", "então", "así que"), ("I", "eu", "yo"), ("picked", "colhi", "corté, arranqué"), ("one,", "uma", "una")]),
    (6.38, 8.06, "mas ela parecia meio estranha por dentro,",
     "pero se veía un poco rara por dentro,",
     [("but*", "mas", "pero"), ("it", "ela (a laranja)", "ella (la naranja)"), ("looked", "parecia", "se veía"),
      ("a", "um", "un"), ("little", "pouco", "poco"), ("weird", "estranho", "raro"), ("on", "em", "en"),
      ("the", "o, a", "el, la"), ("inside,", "parte de dentro", "parte de adentro")]),
    (8.14, 10.93, "então continuei andando e achei este lugar pra tomar suco de romã fresco,",
     "así que seguí caminando y encontré este lugar para tomar jugo de granada fresco,",
     [("so", "então", "así que"), ("I", "eu", "yo"), ("kept", "continuei", "seguí"), ("walking*", "andando", "caminando"),
      ("and", "e", "y"), ("found*", "achei", "encontré"), ("this", "este", "este"), ("place*", "lugar", "lugar"),
      ("to", "pra", "para"), ("get", "pegar, tomar", "conseguir, tomar"), ("fresh*", "fresco", "fresco"),
      ("pomegranate", "romã", "granada"), ("juice,*", "suco", "jugo")]),
]

# Campaign tags on the store buttons, so installs from these pages show up in App Store Connect
# (Analytics > Acquisition > Campaigns) and in the Play install referrer. Apple only counts `ct`
# when the link also carries `pt=<provider id>`: put the provider id in APPLE_PT when it is known.
APPLE_PT = ""
STORE_TAGS = {"pt": "ptbr", "es": "es"}


def en_clip(k):
    i = 0 if k == "pt" else 1
    lines = []
    for a, b, tr_pt, tr_es, words in EN_LINES:
        total = sum(len(w[0]) + 1 for w in words)
        at, w_out = 0, []
        for w in words:
            w_out.append([w[0], round(a + (b - a) * at / total, 2), w[1 + i]])
            at += len(w[0]) + 1
        lines.append("    {tr:" + json.dumps((tr_pt, tr_es)[i], ensure_ascii=False) + ", w:"
                     + json.dumps(w_out, ensure_ascii=False) + "}")
    name = ("Inglês", "Inglés")[i]
    return (f"  {{flag:'gb', name:{json.dumps(name, ensure_ascii=False)}, spaced:true, id:'{EN_CLIP_ID}', "
            f"by:{json.dumps(EN_CLIP_BY)}, from:{EN_FROM}, to:{EN_TO},\n"
            f"   c:['#E9B872','#B5793A','#3A2A1C'], lines:[\n" + ",\n".join(lines) + "]},\n")


def tag_stores(s, k):
    tag = STORE_TAGS[k]
    apple = "https://apps.apple.com/app/id6782795150"
    play = "https://play.google.com/store/apps/details?id=com.stratelabs.vocab"
    if apple not in s or play not in s:
        raise SystemExit("homepage changed: store links not found")
    pt = f"pt={APPLE_PT}&" if APPLE_PT else ""
    s = s.replace(f'"{apple}"', f'"{apple}?{pt}ct=web-{tag}&mt=8"')
    s = s.replace(f'"{play}"', f'"{play}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')
    return s


# ---- the caption demo: line translations and word meanings --------------------------------
# The Spanish page drops the Spanish clip (its visitors already speak it), so it has no
# translations for those lines.
LINES = {
    "I want you to tell me three sources of energy.": ("Quero que você me diga três fontes de energia.", None),
    "Three sources of energy. Uh, you got me there.": ("Três fontes de energia. Ih, agora você me pegou.", None),
    "And what's that, so fast?": ("E o que é isso, assim tão rápido?", None),
    "Tell me three sources of energy.": ("Me diga três fontes de energia.", None),
    "Five of the newest street food picks in Kawagoe.": ("Cinco novidades de comida de rua em Kawagoe.", "Cinco novedades de comida callejera en Kawagoe."),
    "First, a place that only just opened": ("Primeiro, um lugar que acabou de abrir", "Primero, un lugar que acaba de abrir"),
    "with crêpes that are a hit all over Japan.": ("com crepes que são sucesso no Japão inteiro.", "con crepas que son un éxito en todo Japón."),
    '"Crêpe and Espresso and".': ('"Crêpe and Espresso and".', '"Crêpe and Espresso and".'),
    "The one you can only get in Kawagoe…": ("Aquele que você só encontra em Kawagoe…", "La que solo consigues en Kawagoe…"),
    "And at home, my parents speak English to each other.": ("E em casa, meus pais falam inglês entre eles.", "Y en casa, mis padres hablan inglés entre ellos."),
    "We speak French between brothers and sisters.": ("Entre irmãos e irmãs, a gente fala francês.", "Entre hermanos y hermanas hablamos francés."),
    "We speak Swedish to my mum.": ("Com a minha mãe, a gente fala sueco.", "Con mi mamá hablamos sueco."),
    "We don't speak to my dad.": ("Com o meu pai, a gente não fala.", "Con mi papá no hablamos."),
    "What nagging do you hate hearing at Chuseok?": ("Que cobrança você detesta ouvir no Chuseok?", "¿Qué sermón detestas escuchar en Chuseok?"),
    "Are you dating? When will you get a boyfriend?": ("Tá namorando? Quando vai arranjar um namorado?", "¿Estás saliendo con alguien? ¿Cuándo vas a conseguir novio?"),
    "Got a girlfriend yet?": ("Já arranjou namorada?", "¿Ya tienes novia?"),
    "When are you going to date?": ("Quando você vai namorar?", "¿Cuándo vas a tener pareja?"),
    "As you can see, people here are so hot": ("Como dá pra ver, o pessoal aqui está com tanto calor", "Como ven, la gente aquí tiene tanto calor"),
    'that they\'ve started speaking "sweaty German".': ('que começou a falar "alemão suado".', 'que empezó a hablar "alemán sudado".'),
    "What else do you call a heatwave?": ("De que outro jeito se chama uma onda de calor?", "¿De qué otra forma se le dice a una ola de calor?"),
    "No idea.": ("Sei lá.", "Ni idea."),
}

# English meaning -> (Portuguese, Spanish)
MEAN = {
    "I": ("eu", None), "I want": ("eu quero", None), "that": ("que", "que"), "you": ("você", None), "me": ("me", None),
    'tell (after "quiero que")': ('diga (depois de "quiero que")', None), "three": ("três", None),
    "sources": ("fontes", None), "of": ("de", None), "energy": ("energia", None), "uh": ("é…", None),
    "me, myself": ("me", None), "I got burned": ("me queimei", None), "there": ("aí", None), "and": ("e", "y"),
    "what": ("o que", None), "is": ("é", "está"), "so": ("tão", "tan"), "fast": ("rápido", None), "tell me": ("me diga", None),
    "Kawagoe, a town near Tokyo": ("Kawagoe, cidade perto de Tóquio", "Kawagoe, una ciudad cerca de Tokio"),
    "newest": ("mais novo", "lo más nuevo"),
    "eating as you walk around": ("comer enquanto passeia", "comer mientras paseas"),
    "recommended": ("recomendado", "recomendado"), "five picks": ("cinco escolhas", "cinco opciones"),
    "first of all": ("primeiro", "primero"), "recently": ("recentemente", "hace poco"), "opened": ("abriu", "abrió"),
    "only just (casual)": ("acabou de (informal)", "recién (informal)"),
    "all over Japan": ("no Japão inteiro", "en todo Japón"), "hugely popular": ("super popular", "muy popular"),
    "crêpes": ("crepes", "crepas"), "can eat": ("dá pra comer", "se puede comer"), "crêpe and": ("crepe e", "crepa y"),
    "espresso and": ("espresso e", "espresso y"), "in Kawagoe": ("em Kawagoe", "en Kawagoe"),
    "only (with a negative)": ("só (com negação)", "solo (con negación)"),
    "can't eat": ("não dá pra comer", "no se puede comer"), "the one that": ("aquele que", "el que"),
    "my": ("meus", "mis"), "parents": ("pais", "padres"), "at home": ("em casa", "en casa"), "they": ("eles", "ellos"),
    "speak": ("fala", "hablamos"), "English": ("inglês", "inglés"), "between": ("entre", "entre"), "them": ("eles", "ellos"),
    "us": ("nós", "nosotros"), "we (everyday)": ("a gente", "nosotros (coloquial)"), "French": ("francês", "francés"),
    "brothers": ("irmãos", "hermanos"), "sisters": ("irmãs", "hermanas"), "Swedish": ("sueco", "sueco"),
    "to": ("com", "con"), "mother": ("mãe", "madre"), "not": ("não", "no"), "father": ("pai", "padre"),
    "Chuseok, the harvest holiday": ("Chuseok, o feriado da colheita", "Chuseok, la fiesta de la cosecha"),
    "at the time of": ("na época de", "en la época de"), "hearing": ("ouvir", "escuchar"),
    "hated, unwanted": ("que você detesta", "que detestas"), "nagging": ("cobrança", "sermón"),
    "if there is": ("se existe", "si hay"), "are you dating?": ("tá namorando?", "¿estás saliendo con alguien?"),
    "boyfriend": ("namorado", "novio"), "when": ("quando", "cuándo"), "will you make": ("vai arranjar", "vas a conseguir"),
    "girlfriend": ("namorada", "novia"), "got one?": ("arranjou?", "¿ya tienes?"), "dating": ("namoro", "salir con alguien"),
    "will you do": ("vai fazer", "vas a hacer"), "as": ("como", "como"),
    "you (formal)": ("o senhor, a senhora", "usted"), "see": ("vê", "ve"), "the": ("as", "las"),
    "people": ("pessoas", "personas"), "here": ("aqui", "aquí"), "hot": ("com calor", "con calor"),
    "start": ("começam", "empiezan"),
    "a pun: schwitzen (to sweat) + Swiss German": ("trocadilho: schwitzen (suar) + alemão suíço", "juego de palabras: schwitzen (sudar) + alemán suizo"),
    "how": ("como", "cómo"), "calls": ("chama", "llama"), "one, you": ("a gente, se", "uno, se"), "a": ("uma", "una"),
    "heatwave": ("onda de calor", "ola de calor"), "else": ("mais", "más"), "no": ("nenhuma", "ninguna"), "idea": ("ideia", "idea"),
}
# Where one English meaning stands for different words: (word, English) -> (Portuguese, Spanish)
MEAN_AT = {
    ("eso", "that"): ("isso", None), ("ist", "is"): ("está", "está"),
    ("parlent", "speak"): ("falam", "hablan"), ("ma", "my"): ("minha", "mi"), ("mon", "my"): ("meu", "mi"),
    ("zu", "to"): ("a", "a"),
}

Q = r"""('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""


def js_str(lit):
    """The value of a JavaScript string literal as written in the page."""
    body = lit[1:-1]
    return re.sub(r"\\(.)", r"\1", body)


def loose(s):
    return r"\s+".join(re.escape(p) for p in s.split())


def demo(block, k):
    i = 0 if k == "pt" else 1

    def line(m):
        en = js_str(m.group(1))
        out = LINES[en][i]
        if out is None:
            raise SystemExit(f"no {k} translation for demo line: {en}")
        return "tr:" + json.dumps(out, ensure_ascii=False)

    def word(m):
        raw, when, en = js_str(m.group(1)), m.group(2), js_str(m.group(3))
        key = (raw.rstrip("*").strip(".,?!¿¡ "), en)
        out = (MEAN_AT.get(key) or MEAN.get(en) or (None, None))[i]
        if out is None:
            raise SystemExit(f"no {k} meaning for demo word {raw!r}: {en}")
        return f"[{m.group(1)},{when},{json.dumps(out, ensure_ascii=False)}"

    block = re.sub(r"tr:" + Q, line, block)
    block = re.sub(r"\[" + Q + r",\s*([\d.]+),\s*" + Q, word, block)
    names = dict(zip(NAMES_EN, NAMES[k]))
    return re.sub(r"name:'([A-Za-z]+)'", lambda m: "name:" + json.dumps(names[m.group(1)], ensure_ascii=False), block)


def build(k):
    loc = LOCALES[k]
    i = 1 if k == "pt" else 2
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

    # the caption demo
    a, z = s.index("const CLIPS = ["), s.index("];\nconst still")
    block = s[a:z]
    if k == "es":
        x, y = block.index("  {flag:'es'"), block.index("  {flag:'jp'")
        block = block[:x] + block[y:]
    block = demo(block, k)
    head = "const CLIPS = [\n"
    block = head + en_clip(k) + block[len(head):]
    s = s[:a] + block + s[z:]
    for old, new in (('src="flags/es.svg" alt=""><span id="pill-name">', 'src="flags/gb.svg" alt=""><span id="pill-name">'),
                     ('<link rel="preload" as="image" href="https://i.ytimg.com/vi/PLqhm6F2fKc/maxresdefault.jpg" fetchpriority="high">',
                      '<link rel="preload" as="image" href="demo/gb.jpg" fetchpriority="high">')):
        if old not in s:
            raise SystemExit("homepage changed, not found: " + old)
        s = s.replace(old, new)
    s = tag_stores(s, k)

    # the text
    for row in TEXT:
        pat = loose(row[0])
        if not re.search(pat, s):
            raise SystemExit("homepage changed, English text not found: " + row[0])
        s = re.sub(pat, lambda m: row[i], s)

    # the questions, in the page and in the structured data
    faq = "\n".join(f'    <details>\n      <summary>{q}</summary>\n      <div class="a">{a_}</div>\n    </details>' for q, a_ in FAQ[k])
    m = re.search(r'    <details>.*</details>(?=\s*</div>\s*</section>\s*<!-- =+ final)', s, re.S)
    if not m:
        raise SystemExit("homepage changed: FAQ block not found")
    s = s[:m.start()] + faq + s[m.end():]

    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    ld = json.loads(m.group(2))
    ld[0]["description"] = LD_DESC[k]
    ld[0]["inLanguage"] = loc["code"]
    ld[0]["url"] = f"{SITE}/{loc['path']}"
    ld = [ld[0], {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": loc["code"], "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s*<a .*?</a>", "", a_)}}
        for q, a_ in FAQ[k]]}]
    s = s[:m.start(2)] + "\n" + json.dumps(ld, ensure_ascii=False, indent=1) + "\n" + s[m.end(2):]

    # language names: the twelve cards and the footer list
    names = dict(zip(NAMES_EN, NAMES[k]))
    s = re.sub(r"<span>([A-Za-zā]+)<small>", lambda m: f"<span>{names.get(m.group(1), m.group(1))}<small>", s)
    s = re.sub(r'(<a href="learn/[a-z]+/">)([A-Za-zā]+)(</a>)', lambda m: m.group(1) + names.get(m.group(2), m.group(2)) + m.group(3), s)

    # head: language, address
    s = s.replace('<html lang="en">', f'<html lang="{loc["code"]}">', 1)
    s = s.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{SITE}/{loc["path"]}">', 1)
    s = s.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{SITE}/{loc["path"]}">', 1)

    # this page lives one folder down
    s = re.sub(r'\b(href|src)="(?!https?:|#|/|\.|mailto:|data:)', r'\1="../', s)
    s = s.replace("`flags/${", "`../flags/${").replace("`demo/${", "`../demo/${")
    s = s.replace('href="./" hreflang="en"', 'href="../" hreflang="en"')
    s = s.replace('href="../pt-br/" hreflang="pt-BR"', 'href="./" hreflang="pt-BR"' if k == "pt" else 'href="../pt-br/" hreflang="pt-BR"')
    s = s.replace('href="../es/" hreflang="es-419"', 'href="./" hreflang="es-419"' if k == "es" else 'href="../es/" hreflang="es-419"')

    # the English lessons for this language (_tools/english_pages.py), first in the guides list
    hub = {"pt": "Listas de inglês: palavras, phrasal verbs e erros comuns",
           "es": "Listas de inglés: palabras, phrasal verbs y errores comunes"}[k]
    if '<ul class="guides">' not in s:
        raise SystemExit("homepage changed: guides list not found")
    s = s.replace('<ul class="guides">', f'<ul class="guides">\n      <li><a href="ingles/">{hub}</a></li>', 1)

    left = [w for w in ("Learn a language", "Tap any", "Free on", "Get it on") if w in re.sub(r"<script.*?</script>", "", s, flags=re.S)]
    if left:
        raise SystemExit(f"{k}: English left on the page: {left}")

    out = os.path.join(ROOT, loc["path"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(s)
    print("wrote", loc["path"] + "index.html")


if __name__ == "__main__":
    for k in LOCALES:
        build(k)
