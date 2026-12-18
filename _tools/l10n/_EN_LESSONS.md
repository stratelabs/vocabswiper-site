# English lessons page text ("en_lessons" in _tools/l10n/<k>.json)

The site has short English lessons for people who speak your language: a hub page (/<folder>/<hub>/) and one page
per lesson (/<folder>/<hub>/<slug>/). The lesson content itself (English words, plain-English meanings, English
example sentences) is shown as it is. Only the page text around it is in your language. The Portuguese and Spanish
versions are live: see `LOC` and `LESSONS` in `_tools/english_pages.py` for how they adapted it.

Add one block, `"en_lessons"`, to your language's existing `_tools/l10n/<k>.json`. Keep everything already in that
file exactly as it is. The English source:

```json
"en_lessons": {
  "crumbs": ["Home", "English"],
  "hub_title": "Free English lessons: words, phrases and common mistakes",
  "hub_desc": "Short English lists for <LANGUAGE> speakers: words for work and travel, phrasal verbs, idioms and common mistakes, each with example sentences.",
  "hub_h1": "English for <LANGUAGE> speakers",
  "hub_lede": "Short lists, each word with an English example sentence. Tap the speaker to hear it.",
  "hear": "Listen",
  "mean": "Meaning in plain English:",
  "wrong": "Wrong",
  "right": "Right",
  "cta_h": "Learn English with real videos",
  "cta_p": "Tap the word you don't know and see what it means in <LANGUAGE>. Every word you save comes back as a flashcard. Free, no ads and no account needed.",
  "more": "More English lists",
  "all": "All English lists →",
  "test": ["English vocabulary test", "find your level (A1 to C2) and how many words you know. 36 questions, about 4 minutes."],
  "lessons": {
    "job-interview-en": ["<slug>", "8 English words for a job interview",
      "The English words you'll hear in a job interview, like hire, skills and salary, each with an example sentence.",
      "Learn these before you walk in. Each word comes with its meaning and an example sentence."],
    "phrasal-verbs-daily-en": ["<slug>", "8 phrasal verbs you hear every day in English",
      "Wake up, give up, find out, hang out: the most common English phrasal verbs, with meanings and example sentences.",
      "A verb plus a small word makes a new meaning. These come up in every conversation."],
    "airport-en": ["<slug>", "8 English words for the airport",
      "Check in, boarding pass, gate, delay: the English you need at the airport, with example sentences.",
      "From check-in to the gate. Each word comes with a sentence you can use on your trip."],
    "ordering-food-en": ["<slug>", "8 English phrases for ordering food",
      "A table for two, menu, the bill: English phrases for ordering food in a restaurant, with examples.",
      "From arriving to paying the bill. Short phrases you can use in a restaurant today."],
    "idioms-1-en": ["<slug>", "8 English idioms and what they mean",
      "A piece of cake, break the ice and other English idioms, with their meaning and an example sentence.",
      "Expressions native speakers use all the time. Translated word for word, they make no sense."],
    "uk-vs-us-en": ["<slug>", "8 words that change between British and American English",
      "Flat or apartment, lift or elevator: words that differ in British and American English, with examples.",
      "The same thing with two names. See which one is used in the UK and which in the US."],
    "say-or-tell-en": ["<slug>", "Say or tell? 6 mistakes to stop making",
      "When to use say and when to use tell in English: 6 common mistakes, each with the right sentence.",
      "<LANGUAGE> uses one verb for both (Portuguese says “dizer”), but English uses them differently. The rule fits in one line."],
    "since-for-ago-en": ["<slug>", "Since, for or ago? 6 mistakes to fix",
      "How to use since, for and ago in English: 6 common mistakes, each with the right sentence.",
      "In <LANGUAGE> one or two words cover all three (Portuguese has “desde” and “há”). English has three words with different rules."]
  }
}
```

French only: also add `"mistakes-1-en"`: ["<slug>", "6 English mistakes French speakers make",
"I have 25 years, I am agree, depends of: the most common English mistakes of French speakers and how to fix each one.",
"They all come from translating word for word. See the wrong sentence, the right one and why."].
No other lessons.

Rules:
- Translate the text, adapted the way the Portuguese and Spanish versions are. In the say-or-tell and since-for-ago
  intros, use your own language's words in place of the Portuguese examples, and make sure the statement is true for
  your language; if it isn't, write a plain intro that is.
- Keep the English words that are the lesson's subject in English (hire, skills, salary, wake up, check in, a piece of
  cake, flat, apartment, say, tell, since, for, ago).
- Keep the counts (8, 6). Titles under about 60 characters (30 for Chinese, Japanese and Korean), descriptions under
  155 (80 for Chinese, Japanese and Korean).
- `<slug>`: lowercase a-z, 0-9 and hyphens only, romanised, at most about 6 words, the phrase people search for in your
  language (pt: palavras-em-ingles-entrevista-de-emprego, ingles-no-aeroporto, say-ou-tell, since-for-ago).
  Every slug must be different, and different from the word-list slug and the test page slug already in that folder.
- `test`: the first part is the test's name, the second is the short sentence after it (it follows a colon, so it
  starts in lower case where your language does that). Keep 36 questions and about 4 minutes.
- Right-to-left languages: write ← where the English has →.
- No em dashes, no exclamation marks, no hype, no "X, not Y" contrast sentences. Same "you" as the rest of the file.

Check: run `python3 _tools/english_pages.py`. It must print "wrote N pages" with no error. Then look at one built
lesson page and the hub page in your folder (grep the <title> and <h1>).
