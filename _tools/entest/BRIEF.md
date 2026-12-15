# Brief: translate the English vocabulary test page into one language

Vocab Swiper is a vocabulary app. vocabswiper.com has a free English vocabulary level test for people
learning English, already live in Portuguese and Japanese. You are making the page for one more native
language by writing ONE file: `_tools/entest/<lang>.json` (this folder). Do not edit any other file.

Folder: <the site checkout>
Python: python3

## Read first
- `_tools/entest/en.json`: the English source. Same keys, same order, same structure in your file.
- `_tools/entest/pt.json` and `_tools/entest/ja.json`: two finished languages, to see the result.
  Japanese shows how to adapt (its own exam table, its own game, an optional `h1_html` with `<br>`).
- `_tools/entest/words.json`: the 277 test words: level, English word, `sense` (the meaning to
  translate) and the Portuguese and Japanese meanings already used, to pin the sense down.

## What to write
Copy the structure of en.json and fill it for your language:

1. Top keys: use the `lang`, `hreflang`, `dir`, `path`, `group`, `locale` values given in your task
   exactly. `home` = "Home" in your language. `crumb` = short name of the page. If your task gives a
   `hub` value, include `"hub": "<value>"` (only Spanish has one).
2. All page text (`title` … `levels`, `s`): translate en.json into natural, plain, friendly web copy in
   your language, the way a good local site writes it. Adapt so it reads natively; do not translate
   word for word.
   - `title`: 60 characters or fewer, the phrase people in your language actually search for
     (e.g. "English vocabulary test" in your language). `desc`: 155 characters or fewer.
   - Keep every fact and number from en.json. Write numbers with your language's normal digit
     grouping (the `group` value). Do not add facts, statistics, exams or claims that are not in en.json.
   - `s`: keep every `{placeholder}` exactly as in en.json (`{level}`, `{n}`, `{next}`, `{pct}`, `{total}`,
     `{i}`, `{s}`, `{d}`, `{time}`) and the `<b>` tags where en.json has them. No other HTML anywhere
     except `<b>` in `how` and `s`.
   - `levels`: [label, what you can do, exam equivalents]. Use the exam list from en.json unless your
     task gives another one. Translate "Beginner" etc. with the usual CEFR level names in your language.
   - FAQ question 6 ("why leave out words that look like my language"): rewrite it so it is true for
     your language: cognates, loanwords written in your script, or international words. Give one or two
     real examples from your language.
   - `game_h`, `game_sub`: retitle to fit your game (see 4).
   - `credit`: translate; keep the author names and paper titles in English.
   - `loc.badge`: the official localized store badge wording in your language, split as the English is
     split (small line / big line): `["Download on the App Store", "<full aria label>"],
     ["DOWNLOAD ON THE", "<small upper line>"], ["Get it on Google Play", "<full aria label>"],
     ["GET IT ON", "<small upper line>"]`. Keep the left side exactly as written. `loc.foot`: translate the
     right side of each pair. `loc.get`: short "Get the app" button text.
   - `more_h`, `more_all`, `game_more`: "" unless your task says otherwise.
3. `words`: an object with ALL 277 English words from words.json as keys, each with the meaning in your
   language for that `sense`, short (dictionary form, 1 to 3 words, at most 25 characters), the way a
   bilingual dictionary would give it. Rules:
   - Write `"-"` to leave a word out when a learner could answer it without knowing English: the word in
     your language looks or sounds nearly the same (cognates like "expert" / "experto"), or the normal
     word in your language is an English loanword written in your script (like カメラ for "camera").
     Also `"-"` when your language has no clean short equivalent.
   - Within one level, no two words may have the same meaning text. If two would, make them precise
     (e.g. add a short clarifier in brackets) or leave one out.
   - Each level must keep at least 24 words that are not "-". C2 is the tightest: check it.
   - Never write the English word itself as the meaning.
4. `game`: 12 items `[sentence in your language, [natural correct English, tempting wrong English], why]`.
   The correct English always goes first in the pair (the page shuffles them). Theme it on the English
   traps that speakers of YOUR language actually fall into:
   - false friends (words that look alike but mean something else) where your language has them,
   - otherwise common English mistakes or local English made-up words typical for your speakers.
   The wrong option must be a real, typical mistake; the right option must be clearly natural English.
   Both options are full sentences of similar length. `why` = one or two short plain sentences in your
   language explaining the trap. Everything must be accurate: if you are not sure an item is right,
   use a different one.

## Style rules (apply to every line)
- Plain, direct statements. Never write contrast pairs in the shape "X, not Y" or "it's not X, it's Y",
  and no hype lines like "here's the twist" or "the secret is". No em dashes.
- Use the informal "you" that local consumer apps use in your language, unless that would sound wrong.
- The brand stays "Vocab Swiper". CEFR level names stay A1, A2, B1, B2, C1, C2.

## Check and finish
Run until it prints `<lang>: OK`:

    cd <the site checkout> && python3 _tools/english_test_pages.py --check <lang>

Then reply with: the title you chose, how many words per level you kept, the 12 game items in one line
each (English options only), and anything you were unsure of. Keep it short.
