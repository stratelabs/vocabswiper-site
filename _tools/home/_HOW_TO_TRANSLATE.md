# Translating the homepage (_tools/home/<k>.json)

Each homepage is the English index.html with its text swapped. `pt.json` (Brazilian Portuguese) and `es.json`
(Latin American Spanish) are finished examples; copy their structure and keep their meaning.

The pages are for people who speak your language and want to **learn English**. So, like pt.json:
- the title, description, social title and the hero say "learn English with real videos" and "tap the word you
  don't know to see what it means in <your language>";
- "Free · 56 languages · No account needed" becomes "Free · No ads · No account needed";
- the demo's first clip is English, so `<span id="pill-name">Spanish</span>` becomes the word for English;
- links to pages that are only in English get "(in English)" in your language, as pt does with "(em inglês)";
- the first FAQ question is "Can I learn English with Vocab Swiper?", as in pt.json.

## Fields
- `k`, `code`, `path`, `dir`, `endonym`, `store_tag`, `own_clip`: from the table you were given.
- `english`: the word for the English language (the name on the first demo clip).
- `caption_en`: `true`. The "tappable captions" example on your page becomes an English sentence. Because of that,
  `text` uses these four English keys **in place of** pt.json's French-example rows:
  - `aria-label="Example captions: an English sentence with a word looked up"` (replaces the `a French sentence` row)
  - `<b>baker</b><span>baker</span>` → `<b>baker</b><span>MEANING OF baker IN YOUR LANGUAGE</span>` (replaces `<b>boulanger</b><span>baker</span>`)
  - `aria-hidden="true">Add</button>` (same as pt)
  - `I've been a baker for ten years.` → its translation (same key as pt)
- `text`: every other `[English, translation]` row in pt.json, same English keys, same order. Keep any HTML tags
  and attributes exactly; translate only the words. Two rows are JavaScript strings in single quotes
  (`inDeck ? 'In deck' : 'Add'` and `textContent = 'Saved'`): your words there must not contain the `'`
  character (write ’ instead).
- `faq`: 7 `[question, answer]` pairs, as in pt.json. Keep the two `<a href="...">` links and their targets.
  Keep the facts exactly: 56 languages, more than 30 with videos, 100 flashcards a day on the free plan,
  FSRS spaced repetition, levels A1 to C2.
- `ld_desc`: one sentence describing the app, as in pt.json.
- `names`: all 56 language names, English → your language (the keys are pt.json's keys).
- `en_lines`: the 4 lines of the English clip. For each, `tr` is its translation, and `w` lists every English word
  **exactly as given** (same spelling, punctuation and `*`) with its meaning in your language, as in pt.json:
  1. "For breakfast, I grabbed a cappuccino and a cornetto."
  2. "Then I passed by this orange tree, so I picked one,"
  3. "but it looked a little weird on the inside,"
  4. "so I kept walking and found this place to get fresh pomegranate juice,"
- `lines`: the translation of each line of the other demo clips. The keys are pt.json's `lines` keys. Leave out
  the lines of your own language's clip if `own_clip` is set (es.json leaves out the Spanish clip's lines).
- `mean`: the meaning in your language of each word in the other clips. The keys are pt.json's `mean` keys: each
  key is the English meaning of a Spanish, Japanese, French, Korean or German word in a clip. Give the
  meaning in your language, short, like pt.json.
- `mean_at`: the same 6 `[word, English meaning, your meaning]` rows as pt.json.

## Style
Plain and friendly, the way a good app in your language talks. Use the "you" that apps in your language use, and
keep it the same everywhere. No em dashes, no exclamation marks, no hype, no "X, not Y" contrast sentences. Add no
numbers, prices, user counts or promises. Right-to-left languages: write arrows as ← where the English has →.

## Check
From the site folder run `python3 _tools/home_l10n.py <k>`. It stops and names the problem (English text not
found, a missing line or meaning, a script that no longer parses, English left on the page). Fix and rerun until
it prints `wrote <path>index.html`.
