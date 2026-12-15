#!/usr/bin/env python3
"""English vocabulary level tests for Portuguese and Japanese speakers.

    /pt-br/ingles/teste-de-vocabulario/   "teste de vocabulário em inglês", "qual é o meu nível de inglês"
    /ja/eigo/tango-test/                  "英単語テスト", "英語 語彙力 テスト"

36 multiple-choice questions, 6 per CEFR level, A1 to C2, scored like the JLPT test (wrong guesses
cost a third of a right answer, and a level that is clearly out of reach ends the test). Around the
test, each page has a text that blurs the words above your level, a level explorer, facts on how
many words you need, a false-friends game, a time-to-next-level calculator, study tips and an FAQ.
The page script is learn/entest.js and the styles learn/entest.css.

Words come from WORDS below: a hand-picked pool per level, each with a meaning in Portuguese and in
Japanese, checked against the app's English deck (decks/words_en_en.json) so a word's level here is
its level in the app. "-" leaves a word out of that language's test: look-alikes such as
"unanimous" / "unânime" for Portuguese, and katakana loanwords such as "camera" / カメラ for
Japanese, since you can answer those without having learned them.

    python3 _tools/english_test_pages.py     # writes the two pages
    python3 _tools/learn_pages.py            # also calls this, and lists the pages in the sitemap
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
PATHS = {"pt": "pt-br/ingles/teste-de-vocabulario/", "ja": "ja/eigo/tango-test/"}
HREFLANG = {"pt": "pt-BR", "ja": "ja"}

# level word|Portuguese|Japanese
WORDS = """A1 day|dia|日
A1 home|casa|家
A1 money|dinheiro|お金
A1 face|rosto|顔
A1 girl|menina|女の子
A1 daughter|filha|娘
A1 happy|feliz|幸せな
A1 young|jovem|若い
A1 far|longe|遠い
A1 believe|acreditar|信じる
A1 understand|entender|理解する
A1 give|dar|与える
A1 come|vir|来る
A1 hold|segurar|持つ
A1 love|amar|愛する
A1 talk|conversar|話す
A1 put|colocar|置く
A1 always|sempre|いつも
A1 today|hoje|今日
A1 name|nome|名前
A1 job|emprego|仕事
A1 end|fim|終わり
A1 alone|sozinho|一人で
A1 three|três|三
A1 dead|morto|死んだ
A1 door|porta|-
A1 mom|mãe|お母さん
A1 night|noite|夜
A1 eat|comer|食べる
A1 water|água|水
A1 friend|amigo|友達
A1 sleep|dormir|眠る
A1 tomorrow|amanhã|明日
A1 week|semana|週
A1 hand|mão|手
A1 morning|manhã|朝
A1 child|criança|子ども
A1 never|nunca|一度も〜ない
A1 old|velho|古い
A2 buy|comprar|買う
A2 eye|olho|目
A2 book|livro|本
A2 box|caixa|箱
A2 grow|crescer|育つ
A2 plane|avião|飛行機
A2 smoke|fumaça|煙
A2 kitchen|cozinha|台所
A2 straight|reto|まっすぐな
A2 joke|piada|冗談
A2 hungry|com fome|お腹がすいた
A2 bird|pássaro|鳥
A2 address|endereço|住所
A2 nose|nariz|鼻
A2 heavy|pesado|重い
A2 birthday|aniversário|誕生日
A2 cold|frio|寒い
A2 pull|puxar|引く
A2 wild|selvagem|野生の
A2 sky|céu|空
A2 star|estrela|星
A2 eight|oito|八
A2 taste|sabor|味
A2 careful|cuidadoso|注意深い
A2 lock|trancar|鍵をかける
A2 gift|presente|贈り物
A2 usually|normalmente|ふだんは
A2 build|construir|建てる
A2 allow|permitir|許す
A2 search|procurar|探す
A2 round|redondo|丸い
A2 wind|vento|風
A2 dirty|sujo|汚い
A2 busy|ocupado|忙しい
A2 tired|cansado|疲れた
A2 angry|bravo|怒った
A2 river|rio|川
A2 sell|vender|売る
A2 wear|vestir|着る
A2 throw|jogar|投げる
A2 lose|perder|失う
A2 proud|orgulhoso|誇りに思う
A2 steal|roubar|盗む
B1 borrow|pegar emprestado|借りる
B1 cheap|barato|安い
B1 shoulder|ombro|肩
B1 neighbor|vizinho|隣人
B1 hill|morro|丘
B1 forest|floresta|森
B1 weather|tempo (clima)|天気
B1 hug|abraçar|抱きしめる
B1 rat|rato|ネズミ
B1 disease|doença|病気
B1 grateful|grato|感謝している
B1 ear|orelha|耳
B1 earn|ganhar (dinheiro)|稼ぐ
B1 holiday|feriado|休日
B1 billion|-|十億
B1 painful|doloroso|痛い
B1 refuse|recusar|断る
B1 stairs|escada|階段
B1 flag|bandeira|旗
B1 nephew|sobrinho|甥
B1 treasure|tesouro|宝物
B1 knight|cavaleiro|騎士
B1 coward|covarde|臆病者
B1 scary|assustador|怖い
B1 deaf|surdo|耳が聞こえない
B1 fox|raposa|キツネ
B1 apology|pedido de desculpas|謝罪
B1 invite|convidar|招待する
B1 disgusting|nojento|気持ち悪い
B1 hopefully|tomara que|うまくいけば
B1 expert|especialista|専門家
B1 loving|carinhoso|愛情深い
B1 mighty|poderoso|強大な
B1 shy|tímido|恥ずかしがりの
B1 wallet|carteira|財布
B1 thief|ladrão|泥棒
B1 pocket|bolso|-
B1 prisoner|-|囚人
B1 actor|-|俳優
B1 palace|-|宮殿
B1 explanation|-|説明
B1 solution|-|解決策
B1 genius|-|天才
B1 attitude|-|態度
B1 bike|bicicleta|自転車
B1 wound|ferida|傷
B1 bless|abençoar|祝福する
B1 sweat|suor|汗
B1 stubborn|teimoso|頑固な
B1 cliff|penhasco|崖
B1 bury|enterrar|埋める
B2 lazy|preguiçoso|怠けた
B2 weigh|pesar|重さを量る
B2 crow|corvo|カラス
B2 endless|interminável|果てしない
B2 unemployed|desempregado|無職の
B2 homemade|caseiro|手作りの
B2 eagle|águia|ワシ
B2 grandson|neto|孫
B2 carpet|tapete|じゅうたん
B2 countless|incontável|数えきれない
B2 predict|prever|予測する
B2 pine|pinheiro|松
B2 lamb|cordeiro|子羊
B2 blink|piscar|まばたきする
B2 backwards|para trás|後ろ向きに
B2 unlucky|azarado|運の悪い
B2 alike|parecido|似ている
B2 thread|linha (de costura)|糸
B2 drown|afogar-se|溺れる
B2 harvest|colheita|収穫
B2 greed|ganância|強欲
B2 clumsy|desajeitado|不器用な
B2 whisper|sussurrar|ささやく
B2 swallow|engolir|飲み込む
B2 carpenter|-|大工
B2 marble|-|大理石
B2 philosophy|-|哲学
B2 structure|-|構造
B2 method|-|方法
B2 broom|vassoura|ほうき
B2 ceiling|teto|天井
B2 cough|tosse|せき
B2 crawl|rastejar|はう
B2 frog|sapo|カエル
B2 gossip|fofoca|うわさ話
B2 kettle|chaleira|やかん
B2 scissors|tesoura|はさみ
B2 sleeve|manga (da roupa)|袖
B2 spider|aranha|クモ
B2 stain|mancha|しみ
B2 stare|encarar|じっと見る
B2 swamp|pântano|沼
B2 wheat|trigo|小麦
B2 sneaky|sorrateiro|こそこそした
B2 harsh|severo|厳しい
B2 donkey|burro|ロバ
B2 sailor|marinheiro|船乗り
B2 orphan|-|孤児
B2 tidy|arrumado|片付いた
B2 numb|dormente|しびれた
B2 spill|derramar|こぼす
B2 sidewalk|calçada|歩道
B2 pencil|lápis|鉛筆
B2 shepherd|pastor|羊飼い
B2 insect|-|昆虫
C1 altercation|bate-boca|口論
C1 tumble|-|転倒
C1 firearm|arma de fogo|銃器
C1 cuddle|aconchegar|抱きしめる
C1 pup|filhote|子犬
C1 spokesman|porta-voz|広報担当者
C1 shaky|trêmulo|ぐらぐらする
C1 annoy|irritar|いらいらさせる
C1 deranged|perturbado|錯乱した
C1 stale|amanhecido (pão)|新鮮でない
C1 uproar|alvoroço|大騒ぎ
C1 sesame|gergelim|ゴマ
C1 preposterous|absurdo|ばかげた
C1 unavoidable|inevitável|避けられない
C1 unworthy|indigno|値しない
C1 ignite|acender|点火する
C1 takeoff|decolagem|離陸
C1 wilt|murchar|しおれる
C1 sparrow|pardal|スズメ
C1 damp|úmido|湿った
C1 seeker|buscador|探し求める人
C1 haystack|palheiro|干し草の山
C1 grumpy|rabugento|不機嫌な
C1 plump|gordinho|ふっくらした
C1 apron|avental|-
C1 serenity|-|落ち着き
C1 sermon|-|説教
C1 revive|-|復活させる
C1 etiquette|-|作法
C1 unanimous|-|全会一致の
C1 monarchy|-|君主制
C1 persecution|-|迫害
C1 sneeze|espirrar|くしゃみをする
C1 rust|ferrugem|さび
C1 pebble|pedrinha|小石
C1 twig|graveto|小枝
C1 cockroach|barata|ゴキブリ
C1 stingy|pão-duro|けちな
C1 greasy|gorduroso|脂っこい
C1 nibble|mordiscar|少しずつかじる
C1 picky|fresco (pra comer)|好みにうるさい
C1 wasp|vespa|ハチ
C1 vinegar|-|酢
C1 famished|faminto|腹ぺこの
C1 outskirts|arredores|郊外
C1 sideways|de lado|横向きに
C1 hardship|dificuldade|苦難
C1 boredom|tédio|退屈
C1 bleak|sombrio|希望のない
C1 soak|encharcar|浸す
C2 surmount|superar|克服する
C2 stub|toco|切れ端
C2 cleave|rachar|割る
C2 regrettable|lamentável|遺憾な
C2 irate|-|激怒した
C2 disbelief|descrença|信じられない気持ち
C2 snuggle|aninhar-se|寄り添う
C2 commoner|plebeu|平民
C2 scorching|escaldante|焼けつくような
C2 affluent|abastado|裕福な
C2 overjoyed|radiante|大喜びの
C2 burrow|toca|巣穴
C2 fondness|carinho|好意
C2 acquittal|absolvição|無罪判決
C2 reprimand|-|叱責
C2 bleachers|arquibancada|観覧席
C2 measly|mísero|ほんのわずかな
C2 spineless|covarde|意気地のない
C2 unforgiving|implacável|容赦ない
C2 venomous|-|毒のある
C2 revoke|-|取り消す
C2 prolong|-|延長する
C2 discord|-|不和
C2 sedentary|-|座りがちの
C2 apathy|-|無関心
C2 metamorphosis|-|変態
C2 eavesdrop|bisbilhotar|盗み聞きする
C2 locksmith|chaveiro|鍵屋
C2 shipwreck|naufrágio|難破
C2 sawdust|serragem|おがくず
C2 soot|fuligem|すす
C2 shudder|estremecer|身震いする
C2 aloof|distante|よそよそしい
C2 grovel|bajular|ぺこぺこする
C2 squirm|contorcer-se|もじもじする
C2 shears|tesourão|大ばさみ
C2 firefly|vaga-lume|ホタル
C2 pigsty|chiqueiro|豚小屋
C2 sickle|foice|鎌"""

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


def pools(level):
    """{lang: {level: [[word, meaning], ...]}}; stops the build if a word's level differs from the deck's."""
    out = {"pt": {L: [] for L in LEVELS}, "ja": {L: [] for L in LEVELS}}
    bad = []
    for line in WORDS.strip().splitlines():
        L, rest = line.split(" ", 1)
        w, pt, ja = rest.split("|")
        if level.get(w) != LEVELS.index(L):
            bad.append(f"{w}: {L} here, {LEVELS[level[w]] if w in level else 'missing'} in the deck")
        for k, g in (("pt", pt), ("ja", ja)):
            if g != "-":
                out[k][L].append([w, g])
    if bad:
        raise SystemExit("words out of step with the deck:\n  " + "\n  ".join(bad))
    for k in out:
        for L in LEVELS:
            glosses = [g for _, g in out[k][L]]
            dup = {g for g in glosses if glosses.count(g) > 1}
            if dup or len(glosses) < 24:
                raise SystemExit(f"{k} {L}: {len(glosses)} words, repeated meanings {dup}")
    return out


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


# ---------------------------------------------------------------- page text

T = {}

T["pt"] = dict(
    locale="pt-BR",
    title="Teste de vocabulário em inglês grátis: descubra seu nível",
    desc="36 perguntas, 4 minutos, sem cadastro. Descubra seu nível de inglês (A1 a C2), quantas palavras você sabe e "
         "quanto tempo falta pro próximo nível.",
    crumbs='<a href="../../">Início</a> / <a href="../">Inglês</a> / Teste de vocabulário',
    crumb_names=("Vocab Swiper", "Inglês", "Teste de vocabulário"), crumb_urls=("pt-br/", "pt-br/ingles/"),
    h1="Teste de vocabulário em inglês: qual é o seu nível?",
    lede="Descubra em uns 4 minutos seu nível de inglês (A1 a C2) e quantas palavras você já sabe. Depois veja as palavras "
         "que errou, o que dá pra fazer no seu nível e quanto tempo falta pro próximo.",
    chips=["36 perguntas", "Uns 4 minutos", "A1 a C2", "Grátis, sem cadastro"],
    how_h="Como funciona",
    how=["Você vê uma palavra em inglês e escolhe o significado entre quatro opções.",
         "Começa fácil e vai ficando difícil: 6 palavras por nível, do A1 ao C2.",
         "Não sabe? Toque em <b>Não sei</b>. Chutar e errar abaixa sua nota.",
         "O teste termina sozinho quando os níveis ficam difíceis demais."],
    note="Este teste mede só vocabulário. Provas como IELTS e Cambridge também avaliam gramática, leitura, escuta e fala, "
         "então use o resultado como guia pras palavras que você deve estudar agora.",
    text_h="Como um texto em inglês fica no seu nível",
    text_sub="As palavras acima do nível escolhido ficam borradas. Toque numa palavra borrada pra ver qual é e ouvir a pronúncia.",
    text_note="Mesmo no A1 você reconhece boa parte das palavras, porque elas aparecem em toda frase. As palavras que dão "
              "sentido ao texto, como attic, grief e gratitude, chegam nos níveis mais altos.",
    levels_h="Os 6 níveis do inglês, de A1 a C2",
    levels_sub="Toque num nível pra ver o que você consegue fazer nele, quantas palavras ele tem e algumas pra testar agora.",
    many_h="Quantas palavras em inglês você precisa saber?",
    facts=[("51%", "das palavras que aparecem em filmes e séries são uma das 406 palavras do nível A1, como you, the, have e go.",
            "Frequências de palavras usadas no Vocab Swiper"),
           ("8 a 9 mil", "famílias de palavras pra ler um livro sem dicionário, entendendo 98% das palavras. Pra filmes e "
            "conversas, 6 a 7 mil.", "Nation (2006)"),
           ("42 mil", "palavras é o que um americano de 20 anos conhece, em média. Pra ser fluente, você precisa de bem menos.",
            "Brysbaert e outros (2016)"),
           ("20×", "Pra chegar ao C1 você precisa de 20 vezes mais palavras do que no A1. Só do B1 ao B2 são 2.306 palavras "
            "novas, por isso essa fase parece tão longa.", "Baralho de inglês do Vocab Swiper")],
    cum_h="Palavras pra chegar a cada nível, somando os anteriores",
    cum_note="Contagem do baralho de inglês do Vocab Swiper. Cada nível inclui todas as palavras dos níveis abaixo.",
    game_h="Falsos cognatos: você cai nessa?",
    game_sub="Palavras que parecem português e querem dizer outra coisa. Escolha o jeito certo de dizer a frase em inglês.",
    game_more='<a href="../falsos-cognatos-em-ingles/">Mais falsos cognatos, com frases de exemplo →</a>',
    calc_h="Quanto tempo até o próximo nível?",
    calc_from="Meu nível agora", calc_to="Quero chegar ao", calc_day="Palavras novas por dia",
    calc_note="A conta usa só palavras novas. Revisar as antigas também leva tempo, e é a revisão que faz elas ficarem na memória.",
    tips_h="Como aprender palavras sem esquecer",
    tips_sub="O que as pesquisas sobre memória mostram, em 4 passos.",
    tips=[("Tente lembrar antes de ver a resposta",
           "Puxar a palavra da memória fixa mais do que reler a lista. É por isso que flashcards funcionam.",
           "Roediger e Karpicke (2006)"),
          ("Revise pouco antes de esquecer",
           "A gente esquece rápido nos primeiros dias. Cada revisão na hora certa faz a palavra durar mais. Isso se chama "
           "repetição espaçada.", "Ebbinghaus (1885)"),
          ("Pouco todo dia",
           "10 palavras por dia rendem mais do que 70 no domingo. Estudar espalhado ao longo dos dias funciona melhor do que "
           "estudar tudo de uma vez.", "Cepeda e outros (2006)"),
          ("Ouça a palavra de verdade",
           "Ouvir a palavra numa frase, num vídeo ou numa série mostra como ela é usada e dá um gancho pra lembrar.", "")],
    cta_h="Aprenda as palavras do seu nível no Vocab Swiper",
    cta_p="Mais de 10 mil palavras em inglês do A1 ao C2, cada uma com áudio e significado em português. Você desliza pra "
          "revisar, e o app traz cada palavra de volta pouco antes de você esquecer. Grátis pra começar.",
    faq_h="Perguntas frequentes",
    faq=[("Como descobrir meu nível de inglês?",
          "Faça o teste acima. Ele mostra palavras do A1 ao C2 e termina quando os níveis ficam difíceis demais. Em uns 4 "
          "minutos você vê seu nível de vocabulário e quantas palavras sabe. Pra uma nota oficial, com gramática, leitura e "
          "conversação, você precisa de uma prova como IELTS ou os exames Cambridge."),
         ("Quantas palavras em inglês eu preciso saber?",
          "Umas 1.100 pras conversas básicas do dia a dia (A2), umas 2.600 pra se virar numa viagem e entender séries com "
          "legenda (B1) e umas 4.900 pra conversar com nativos com conforto (B2). Pra ler livros sem dicionário, as "
          "pesquisas falam em 8 a 9 mil famílias de palavras."),
         ("O que significam A1, A2, B1, B2, C1 e C2?",
          "São os níveis do Quadro Europeu Comum de Referência para Línguas (CEFR), usado no mundo todo pra descrever o "
          "nível em um idioma. A1 e A2 são o nível básico, B1 e B2 o intermediário (usuário independente) e C1 e C2 o "
          "avançado."),
         ("Quanto tempo leva pra subir de nível?",
          "Depende de quantas palavras novas você aprende por dia. Do B1 ao B2 são 2.306 palavras novas: com 10 por dia, "
          "uns 8 meses. Use a calculadora acima pra fazer a conta do seu nível."),
         ("Esse teste substitui o IELTS ou o TOEFL?",
          "Não. Ele mede só vocabulário, e as provas oficiais também avaliam gramática, leitura, escuta e fala. As "
          "equivalências com IELTS e Cambridge que aparecem no resultado servem só como referência."),
         ("Por que o teste não usa palavras parecidas com o português?",
          "Palavras como unanimous (unânime) ou metamorphosis (metamorfose) você acerta sem nunca ter estudado. Isso é "
          "ótimo pra quem fala português, porque milhares de palavras em inglês vêm do latim. Só que elas não mostram o "
          "que você aprendeu, então ficaram de fora do teste."),
         ("O teste é grátis?",
          "Sim, sem cadastro e sem limite. Faça quantas vezes quiser: as palavras mudam a cada vez.")],
    credit="Níveis e contagens: baralho de inglês do Vocab Swiper (níveis CEFR por frequência de uso, revisados à mão). "
           "Equivalências de IELTS e Cambridge pelas tabelas do Cambridge English. Pesquisas citadas: Nation (2006), How "
           "large a vocabulary is needed for reading and listening?; Brysbaert, Stevens, Mandera e Keuleers (2016), How many "
           "words do we know?; Roediger e Karpicke (2006); Cepeda e outros (2006); Ebbinghaus (1885).",
    more_h="Mais listas de inglês", more_all="Todas as listas de inglês →",
    levels=[("Iniciante", "Você entende e usa frases bem simples: se apresentar, dizer de onde é, pedir um café, entender números e preços.", []),
            ("Básico", "Você se vira no dia a dia: fazer compras, pedir informação, falar da sua rotina, do trabalho e da família.", ["Cambridge A2 Key"]),
            ("Intermediário", "Você viaja sozinho, conta o que aconteceu, dá sua opinião e entende o principal de séries com legenda em inglês.", ["IELTS 4.0–5.0", "Cambridge B1 Preliminary"]),
            ("Intermediário avançado", "Você conversa com nativos sem muito esforço, acompanha notícias e séries sem legenda em português e consegue trabalhar em inglês.", ["IELTS 5.5–6.5", "Cambridge B2 First"]),
            ("Avançado", "Você usa o inglês no trabalho e na faculdade, entende quase todos os filmes sem legenda e se expressa com naturalidade.", ["IELTS 7.0–8.0", "Cambridge C1 Advanced"]),
            ("Proficiente", "Você entende praticamente tudo, inclusive piadas, ironia e textos técnicos, quase como um nativo.", ["IELTS 8.5–9.0", "Cambridge C2 Proficiency"])],
    s=dict(hear="Ouvir", start="Começar o teste", ask="O que significa?", dontknow="Não sei", qlevel="Nível {level}",
           kbd="No computador: teclas 1 a 4 pra responder e 0 pra “Não sei”.",
           your_result="Seu resultado", pre="Pré-A1", pre_label="Primeiros passos",
           known="Cerca de {n} palavras em inglês",
           line_next="Seu vocabulário está no nível {level}. O próximo passo é o {next}.",
           line_top="Seu vocabulário está no nível mais alto, o {level}.",
           line_none="Comece pelo A1: as palavras mais usadas do inglês.",
           missed_h="Palavras pra revisar ({n})", missed_none="Você não errou nem pulou nenhuma palavra.",
           next_h="Próximas palavras pra aprender ({level})", tap_hint="Toque numa palavra pra ver o significado.",
           share="Compartilhar resultado", again="Fazer de novo", copied="Link copiado",
           share_text="Meu vocabulário em inglês deu {level} (cerca de {n} palavras) no teste grátis do Vocab Swiper. E o seu?",
           share_none="Fiz o teste grátis de vocabulário em inglês do Vocab Swiper. Qual é o seu nível?",
           last="Seu último resultado: {level} (cerca de {n} palavras). Faça de novo: as palavras mudam a cada vez.",
           jump_text="Veja um texto no seu nível ↓", jump_calc="Quanto tempo até o próximo nível? ↓",
           rcta="Estude as palavras do {level} no app, com áudio, significado em português e revisão na hora certa.",
           text_line="No nível <b>{level}</b>, você reconhece <b>{pct}%</b> das palavras deste texto.",
           lv_count="<b>{n}</b> palavras novas neste nível · <b>{total}</b> somando os anteriores",
           lv_words="Palavras do {level}", more_words="Outras palavras",
           g_ask="Como se diz em inglês?", g_n="Pergunta {i} de {n}", g_score="{s} acertos", g_ok="Isso!",
           g_bad="Não foi dessa vez.", g_next="Próxima", g_final_btn="Ver resultado", g_final="Você acertou {s} de {n}.",
           g_v4="Nenhum falso cognato te pega.", g_v3="Muito bom. Só uns poucos te enganaram.",
           g_v2="Esses enganam muita gente. Vale revisar.", g_v1="Agora você conhece as armadilhas. Tente de novo.",
           g_again="Jogar de novo",
           pre_calc="Começando do zero", per_day_v="{n} por dia",
           calc_out="Faltam <b>{n}</b> palavras até o {level}. Com {d} palavras novas por dia, são <b>{time}</b>.",
           calc_done="Escolha um nível acima do seu.", days="{n} dias", months="uns {n} meses", years="uns {n} anos"),
    game=[("Eu pretendo viajar em julho.", ["I intend to travel in July.", "I pretend to travel in July."],
           "Pretend quer dizer fingir. Pra “pretender”, use intend ou plan to."),
          ("Atualmente eu moro em Recife.", ["Currently, I live in Recife.", "Actually, I live in Recife."],
           "Actually quer dizer “na verdade”. “Atualmente” é currently ou nowadays."),
          ("Meus parentes vêm pro Natal.", ["My relatives are coming for Christmas.", "My parents are coming for Christmas."],
           "Parents são só o pai e a mãe. Os outros parentes são relatives."),
          ("Comprei esse livro numa livraria.", ["I bought this book at a bookstore.", "I bought this book at a library."],
           "Library é biblioteca. Livraria é bookstore (ou bookshop, no inglês britânico)."),
          ("Puxe a porta.", ["Pull the door.", "Push the door."],
           "Push quer dizer empurrar. Puxar é pull."),
          ("Que tecido lindo!", ["What a beautiful fabric!", "What a beautiful factory!"],
           "Fabric é tecido mesmo. Fábrica, em inglês, é factory."),
          ("Eu assisti à aula ontem.", ["I attended the class yesterday.", "I assisted the class yesterday."],
           "Attend é comparecer, assistir a uma aula ou evento. Assist quer dizer ajudar."),
          ("Ela é muito sensível.", ["She's very sensitive.", "She's very sensible."],
           "Sensible quer dizer sensato, com bom senso. Sensível é sensitive."),
          ("Ele teve um prejuízo enorme.", ["He had a huge loss.", "He had a huge prejudice."],
           "Prejudice é preconceito. Prejuízo é loss (ou damage)."),
          ("Minha irmã está no colégio.", ["My sister is in high school.", "My sister is in college."],
           "College é faculdade. O colégio, no ensino médio, é high school."),
          ("Eventualmente eu como fora.", ["Sometimes I eat out.", "Eventually I eat out."],
           "Eventually quer dizer “no fim das contas”, depois de um tempo. “Eventualmente” é sometimes ou once in a while."),
          ("Vou fazer um lanche.", ["I'm going to have a snack.", "I'm going to have lunch."],
           "Lunch é almoço. Lanche é snack.")],
    loc=dict(code="pt-BR", store_tag="ptbr", get="Baixar o app",
             badge=(("Download on the App Store", "Baixar na App Store"), ("DOWNLOAD ON THE", "BAIXAR NA"),
                    ("Get it on Google Play", "Disponível no Google Play"), ("GET IT ON", "DISPONÍVEL NO")),
             foot=(("Flashcard app", "App de flashcards"), ("Languages", "Idiomas"), ("Privacy", "Privacidade"),
                   ("Support", "Suporte"))),
)

T["ja"] = dict(
    locale="ja-JP",
    title="無料の英単語テスト：あなたの語彙レベルは？（CEFR・英検・TOEICの目安つき）",
    desc="4択の英単語テスト36問（約4分・登録不要）で、あなたの語彙レベル（CEFR A1〜C2）と知っている単語数がわかります。"
         "英検・TOEICの目安、間違えた単語の復習、次のレベルまでの日数計算つき。",
    crumbs='<a href="../../../">ホーム</a> / 英単語テスト',
    crumb_names=("Vocab Swiper", "英単語テスト"), crumb_urls=("",),
    h1="英単語テスト：あなたの語彙レベルは？", h1_html="英単語テスト：<br>あなたの語彙レベルは？",
    lede="約4分で、英語の語彙レベル（CEFR A1〜C2）と知っている単語数の目安がわかります。英検・TOEICの目安、"
         "間違えた単語の復習、次のレベルまでの日数もチェックできます。",
    chips=["36問", "約4分", "CEFR A1〜C2", "無料・登録不要"],
    how_h="テストのしくみ",
    how=["英単語を見て、4つの中から正しい意味を選びます。",
         "やさしい単語から始まり、だんだん難しくなります（各レベル6問、A1〜C2）。",
         "わからないときは<b>わからない</b>を押してください。当てずっぽうで間違えると点数が下がります。",
         "難しすぎるレベルに来たら、テストはそこで終わります。"],
    note="このテストは語彙だけを測ります。英検やTOEICは文法・読解・リスニングなども測るので、結果は「次に覚えるべき単語」の"
         "目安として使ってください。",
    text_h="あなたのレベルだと、英文はこう見える",
    text_sub="選んだレベルより上の単語はぼかしてあります。ぼかした単語をタップすると、単語と発音がわかります。",
    text_note="A1でも多くの単語がわかるのは、どの文にも出てくる基本語だからです。文章の意味を決める単語"
              "（attic, grief, gratitude など）は、上のレベルで出てきます。",
    levels_h="英語のレベル6段階（A1〜C2）",
    levels_sub="レベルをタップすると、そのレベルでできること、単語数、単語の例が見られます。",
    many_h="英単語はいくつ覚えればいい？",
    facts=[("51%", "映画やドラマに出てくる単語の半分以上は、A1の406語（you, the, have, go など）のどれかです。",
            "Vocab Swiperの単語頻度データで計算"),
           ("8,000〜9,000", "洋書を辞書なしで読む（単語の98%がわかる）のに必要な語族の数。映画や会話なら6,000〜7,000。",
            "Nation (2006)"),
           ("4,000〜5,000", "小学校から高校までに学校で習う英単語の数。このテストではB1とB2のあいだにあたります。",
            "文部科学省 学習指導要領"),
           ("42,000", "20歳のアメリカ人が知っている単語の平均。流暢に話すのに、ここまでは必要ありません。",
            "Brysbaert ほか (2016)")],
    cum_h="各レベルに必要な単語数（下のレベルの単語を含む）",
    cum_note="Vocab Swiperの英単語デッキの単語数です。上のレベルほど、新しく覚える単語が一気に増えます。"
             "B1からB2へは2,306語、B2からC1へは3,162語です。",
    game_h="和製英語クイズ：その英語、通じる？",
    game_sub="日本では英語のつもりで使っているのに、英語圏では通じない、または意味が変わる言葉があります。自然な英語を選んでください。",
    game_more="",
    calc_h="次のレベルまで、あとどれくらい？",
    calc_from="今のレベル", calc_to="目標", calc_day="1日に覚える新しい単語",
    calc_note="新しい単語だけで計算しています。覚えた単語の復習にも時間がかかりますが、記憶に残るのは復習のおかげです。",
    tips_h="忘れない英単語の覚え方",
    tips_sub="記憶の研究からわかっていること、4つ。",
    tips=[("答えを見る前に思い出す",
           "リストを読み返すより、思い出そうとするほうが記憶に残ります。単語カードが効くのはこのためです。",
           "Roediger & Karpicke (2006)"),
          ("忘れる直前に復習する",
           "人は最初の数日で一気に忘れます。ちょうどいいタイミングで復習するたびに、長く覚えていられるようになります。"
           "これを間隔反復といいます。", "エビングハウス (1885)"),
          ("毎日少しずつ",
           "日曜日にまとめて70語より、毎日10語のほうが身につきます。一度に詰め込むより、間隔をあけて学ぶほうが効果的です。",
           "Cepeda ほか (2006)"),
          ("本物の英語で出会う",
           "文や動画の中で単語を聞くと、使い方がわかり、思い出すきっかけにもなります。", "")],
    cta_h="あなたのレベルの単語を、Vocab Swiperで",
    cta_p="A1〜C2の英単語1万語以上。どの単語にも音声と日本語の意味がついています。スワイプで復習でき、"
          "忘れそうなタイミングでアプリが単語を出してくれます。無料で始められます。",
    faq_h="よくある質問",
    faq=[("自分の英語レベルを知るには？",
          "上のテストを受けてみてください。A1〜C2の単語が出題され、難しすぎるレベルに来たら終わります。約4分で語彙レベルと"
          "知っている単語数の目安がわかります。文法や会話も含めた公式な結果が必要なら、英検やTOEIC、IELTSなどの試験を"
          "受けてください。"),
         ("英検だと何級くらい？",
          "文部科学省の対照表では、A1が3級、A2が準2級、B1が2級、B2が準1級、C1が1級にあたります。このテストは語彙だけを"
          "測るので、あくまで目安です。"),
         ("英単語はいくつ覚えればいい？",
          "日常会話の基本なら約1,100語（A2）、旅行や英語字幕つきのドラマなら約2,600語（B1）、ネイティブと無理なく話すなら"
          "約4,900語（B2）が目安です。洋書を辞書なしで読むには、8,000〜9,000語族が必要という研究があります。"),
         ("CEFRとは？",
          "ヨーロッパ言語共通参照枠（CEFR）は、外国語のレベルをA1〜C2の6段階で表す国際的な基準です。A1・A2が基礎段階、"
          "B1・B2が自立した言語使用者、C1・C2が熟達した言語使用者とされています。"),
         ("TOEICの点数との関係は？",
          "ETSの公表値では、TOEIC L&Rで550点以上がB1、785点以上がB2、945点以上がC1の目安です。"),
         ("なぜカタカナ語（camera など）は出ないの？",
          "「camera＝カメラ」のように、音で答えがわかってしまうからです。カタカナ語は日本人にとって心強い味方ですが、"
          "和製英語には注意が必要です（上のクイズで確認できます）。"),
         ("無料ですか？",
          "はい、登録不要で何度でも受けられます。毎回ちがう単語が出ます。")],
    credit="レベルと単語数：Vocab Swiperの英単語デッキ（使用頻度にもとづくCEFRレベル、手作業で確認）。英検とCEFRの対応は"
           "文部科学省「各資格・検定試験とCEFRとの対照表」、TOEIC L&RはETSの公表値、IELTSはCambridge Englishの対照表による"
           "目安です。引用した研究：Nation (2006)、Brysbaert, Stevens, Mandera & Keuleers (2016)、Roediger & Karpicke (2006)、"
           "Cepeda ほか (2006)、Ebbinghaus (1885)。",
    more_h="", more_all="",
    levels=[("入門", "自己紹介や買い物など、ごく簡単なやりとりができます。ゆっくり話してもらえれば、身近な表現がわかります。",
             ["英検 3級", "TOEIC L&R 120〜"]),
            ("初級", "買い物や道案内、仕事の簡単な話など、日常のよくある場面で短い会話ができます。",
             ["英検 準2級", "TOEIC L&R 225〜"]),
            ("中級", "一人で海外旅行ができます。経験や意見を簡単に説明でき、英語字幕があれば海外ドラマの大筋がわかります。",
             ["英検 2級", "TOEIC L&R 550〜", "IELTS 4.0〜5.0"]),
            ("中上級", "ネイティブとそれほど苦労せずに会話でき、ニュースや日本語字幕なしのドラマもかなり理解できます。",
             ["英検 準1級", "TOEIC L&R 785〜", "IELTS 5.5〜6.5"]),
            ("上級", "仕事や大学で英語を使いこなせます。映画も字幕なしでほとんどわかります。",
             ["英検 1級", "TOEIC L&R 945〜", "IELTS 7.0〜8.0"]),
            ("最上級", "冗談や皮肉、専門的な文章まで、ほぼすべて理解できます。", ["IELTS 8.5〜9.0"])],
    s=dict(hear="発音を聞く", start="テストを始める", ask="意味は？", dontknow="わからない", qlevel="レベル {level}",
           kbd="パソコンでは 1〜4 のキーで回答、0 で「わからない」。",
           your_result="あなたの結果", pre="A1未満", pre_label="これから",
           known="知っている英単語：約{n}語",
           line_next="あなたの語彙は{level}レベルです。次の目標は{next}です。",
           line_top="あなたの語彙は最上級の{level}レベルです。",
           line_none="まずはA1から。英語でいちばんよく使われる単語です。",
           missed_h="復習する単語（{n}）", missed_none="間違えた単語も、わからなかった単語もありません。",
           next_h="次に覚える単語（{level}）", tap_hint="単語をタップすると意味が表示されます。",
           share="結果をシェア", again="もう一度", copied="リンクをコピーしました",
           share_text="英単語テストの結果は{level}（約{n}語）でした。あなたは？",
           share_none="Vocab Swiperの無料英単語テストをやってみました。あなたのレベルは？",
           last="前回の結果：{level}（約{n}語）。毎回ちがう単語が出るので、もう一度どうぞ。",
           jump_text="あなたのレベルで英文がどう見えるか ↓", jump_calc="次のレベルまでの日数を計算 ↓",
           rcta="{level}の単語をアプリで覚えよう。音声と日本語の意味つきで、忘れる前に復習できます。",
           text_line="<b>{level}</b>レベルでは、この文章の単語の<b>{pct}%</b>がわかります。",
           lv_count="このレベルの新しい単語 <b>{n}</b>語 ・ 累計 <b>{total}</b>語",
           lv_words="{level}の単語", more_words="ほかの単語",
           g_ask="英語で言うと？", g_n="{i} / {n}問", g_score="正解 {s}", g_ok="正解！", g_bad="残念！",
           g_next="次へ", g_final_btn="結果を見る", g_final="{n}問中{s}問正解！",
           g_v4="和製英語マスターです。", g_v3="かなり詳しいですね。",
           g_v2="間違えやすいものばかりです。もう一度確認を。", g_v1="これで落とし穴がわかりました。もう一度挑戦！",
           g_again="もう一度",
           pre_calc="ゼロから", per_day_v="1日{n}語",
           calc_out="{level}まであと<b>{n}</b>語。1日{d}語なら<b>{time}</b>です。",
           calc_done="今より上のレベルを選んでください。", days="{n}日", months="約{n}か月", years="約{n}年"),
    game=[("マンションに住んでいます。", ["I live in an apartment.", "I live in a mansion."],
           "mansion は「大豪邸」。日本のマンションは apartment（アメリカ）や flat（イギリス）、分譲なら condo です。"),
          ("お店にクレームを言った。", ["I complained to the store.", "I made a claim to the store."],
           "claim は「主張する」。苦情は complaint、苦情を言うは complain です。"),
          ("彼女はスマートだね。（細いという意味で）", ["She's slim.", "She's smart."],
           "smart は「頭がいい」。細いは slim や slender です。"),
          ("コンセントはどこ？", ["Where's the outlet?", "Where's the consent?"],
           "consent は「同意」。コンセントは outlet（アメリカ）や socket（イギリス）です。"),
          ("ノートパソコンを買った。", ["I bought a laptop.", "I bought a note PC."],
           "note PC は通じません。ふつうは laptop です。notebook は紙のノートのこと。"),
          ("サインください！（有名人に）", ["Can I have your autograph?", "Can I have your sign?"],
           "有名人のサインは autograph、書類の署名は signature。sign は「看板・標識」や「署名する」です。"),
          ("今日はテンション高いね。", ["You're really excited today.", "Your tension is high today."],
           "tension は「緊張・張りつめた状態」。気分が上がっているなら excited や in a great mood です。"),
          ("ガソリンスタンドに寄ろう。", ["Let's stop at a gas station.", "Let's stop at a gasoline stand."],
           "アメリカでは gas station、イギリスでは petrol station です。"),
          ("フライドポテトください。", ["Fries, please.", "Fried potato, please."],
           "アメリカでは (French) fries、イギリスでは chips です。"),
          ("ペットボトルの水を買った。", ["I bought a plastic bottle of water.", "I bought a pet bottle of water."],
           "pet bottle は通じません。plastic bottle と言います。"),
          ("シャーペン貸して。", ["Can I borrow your mechanical pencil?", "Can I borrow your sharp pen?"],
           "シャープペンシルは mechanical pencil（イギリスでは propelling pencil）です。"),
          ("彼はナイーブだ。（繊細という意味で）", ["He's sensitive.", "He's naive."],
           "naive は「世間知らず、考えが甘い」。繊細なら sensitive です。")],
    loc=dict(code="ja", store_tag="ja", get="アプリを入手",
             badge=(("Download on the App Store", "App Storeからダウンロード"), ("DOWNLOAD ON THE", "iPhone版"),
                    ("Get it on Google Play", "Google Playで手に入れよう"), ("GET IT ON", "Android版")),
             foot=(("Flashcard app", "単語帳アプリ"), ("Languages", "言語"), ("Privacy", "プライバシー"), ("Support", "サポート"))),
)


# ---------------------------------------------------------------- page

def page(k, H, pool, text, count, others):
    P = T[k]
    path = PATHS[k]
    url, up = f"{SITE}/{path}", "../../../"
    levels = [dict(name=L, count=count[L], label=P["levels"][n][0], can=P["levels"][n][1], eq=P["levels"][n][2])
              for n, L in enumerate(LEVELS)]
    cfg = dict(lang=k, locale=P["locale"], levels=levels, pool=pool[k], text=text, s=P["s"],
               game=[dict(q=q, o=o, a=0, w=w) for q, o, w in P["game"]])
    crumbs = [{"@type": "ListItem", "position": n + 1, "name": name,
               "item": f"{SITE}/{P['crumb_urls'][n]}" if n < len(P["crumb_urls"]) else url}
              for n, name in enumerate(P["crumb_names"])]
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs},
          {"@context": "https://schema.org", "@type": "Quiz", "name": P["h1"], "description": P["desc"], "url": url,
           "inLanguage": P["loc"]["code"], "about": "English vocabulary", "educationalLevel": "CEFR A1–C2",
           "isAccessibleForFree": True,
           "provider": {"@type": "Organization", "name": "Strate Labs Limited", "url": "https://stratelabs.net"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in P["faq"]]}]
    alt = "".join(f'<link rel="alternate" hreflang="{HREFLANG[kk]}" href="{SITE}/{PATHS[kk]}">' for kk in PATHS)
    extra = (alt + f'\n<link rel="stylesheet" href="{up}learn/entest.css?v=1">\n'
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
    if k == "pt":
        cum_rows = cum_rows.replace(",", ".")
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
    <div class="qword"><span id="qword" lang="en"></span><button id="qsay" class="say" type="button" aria-label="{esc(S['hear'])}"></button></div>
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
  <p class="ptext" id="ptext" lang="en"></p>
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
<script src="{up}learn/entest.js?v=1"></script>
"""
    out += H["FOOT"].format(up=up, langs="")
    return path, localise(out, P["loc"], H)


def localise(s, L, H):
    s = s.replace('<html lang="en">', f'<html lang="{L["code"]}">', 1)
    s = s.replace(">Get the app</a>", f">{L['get']}</a>")
    for en, out in L["badge"] + L["foot"]:
        s = s.replace(en, out)
    tag = L["store_tag"]
    s = s.replace(f'"{H["APP_STORE"]}"', f'"{H["APP_STORE"]}?ct=web-{tag}&mt=8"')
    s = s.replace(f'"{H["PLAY_STORE"]}"', f'"{H["PLAY_STORE"]}&referrer=utm_source%3Dweb%26utm_campaign%3D{tag}"')
    return s


def write_all(H):
    """Writes both pages; returns their paths for the sitemap."""
    level, count = load_deck()
    # The page text quotes these counts (406 A1 words, 2,306 from B1 to B2, about 1,100 / 2,600 / 4,900 in the FAQ).
    if count != {"A1": 406, "A2": 711, "B1": 1477, "B2": 2306, "C1": 3162, "C2": 2011}:
        raise SystemExit(f"the deck's level counts changed ({count}): update the numbers in T, then this check")
    pool = pools(level)
    text = tag_text(level)
    sys.path.insert(0, HERE)
    import english_pages
    pt_lessons = [(m["pt"][0], m["pt"][1]) for _, m in english_pages.LESSONS]
    paths = []
    for k in PATHS:
        path, html_ = page(k, H, pool, text, count, pt_lessons if k == "pt" else [])
        os.makedirs(os.path.join(ROOT, path), exist_ok=True)
        open(os.path.join(ROOT, path, "index.html"), "w", encoding="utf-8").write(html_)
        paths.append(path)
    return paths


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import english_pages
    print("wrote", write_all(english_pages.helpers()))
