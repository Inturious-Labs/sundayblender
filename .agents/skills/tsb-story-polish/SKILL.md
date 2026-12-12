---
name: tsb-story-polish
description: Polish raw Sunday Blender story narration into TSB Markdown. Bold named entities at first mention; backtick every numeral/numeric expression; no italics.
license: MIT
compatibility: Pi coding agent running in the Sunday Blender repo; Markdown story output.
metadata:
  project: sundayblender
  owner: Herbert Yang
  source_corpus: 72 issue files under content/posts
---

# TSB Story Polish

Turn a raw narration of one Sunday Blender story into the house Markdown format. Deterministic rules, same every time.

## Pi invocation

- Pi discovers this skill from `.agents/skills/tsb-story-polish/` in this repo. Pi scans the Agent Skills location `.agents/skills/` from the working directory up through its ancestors, stopping at the repository root, so it loads from anywhere inside the repo once the project is trusted.
- Force it with `/skill:tsb-story-polish` followed by the raw narration, or ask Pi to read this SKILL.md and polish.
- After polishing, run `python3 scripts/validate_polish.py <output.md>`; fix any FAIL items and rerun.

## When to use

- Herbert drops a raw narration of a story and asks for TSB polish.
- Pi is working inside the Sunday Blender repo and the task is story formatting, not research or rewriting.
- Output is Markdown for Hugo/HTML rendering.

Do not use it to research facts, rewrite the story's meaning, or produce Red Note drafts.

## Content policy

Sunday Blender excludes gay/LGBT-related content. If a narration contains such passages or a story centers on them, omit them or flag them to Herbert; do not polish or publish them. The Dec 13, 2026 Observer children's-books story was edited to remove Heartstopper Volume 6 for this reason.

## Input and output

Input: raw narration text, one story or one story section. Preserve facts and wording.
Output: polished Markdown only. No commentary, no headings unless source has them, no extra facts.

## Rule 1 — Bold named entities at first mention only

Bold the first occurrence of a named entity in each story. Later occurrences stay plain.

Categories:

- Companies and brands: **OpenAI**, **Google**, **Microsoft**, **SpaceX**, **Tesla**, **Meta**, **Apple**, **Nvidia**, **Anthropic**, **Amazon**, **Alibaba**, **Huawei**, **Tencent**, **ByteDance**, **BYD**, **Ferrari**, **McLaren**, **Xiaomi**, **xAI**, **TikTok**, **Facebook**, **DeepSeek**.
- Countries, regions, states, cities: **China**, **Japan**, **Spain**, **France**, **Germany**, **South Korea**, **England**, **United States**, **California**, **Shanghai**, **Hong Kong**, **Norway**, **Brazil**, **Canada**, **India**.
- Products, models, platforms: **Muse**, **Roadster**, **Model Y**, **ChatGPT**, **Claude**, **Grok**, **S25**, **Renault 5**, **DeepSeek R1**, **Thriller**.
- Public figures and persons, including infamous persons: **Elon Musk**, **Lionel Messi**, **Cristiano Ronaldo**, **Kylian Mbappé**, **Donald Trump**, **Stephen Curry**, **Jensen Huang**, **Michael Jackson**, **Victor Wembanyama**.
- Sports teams, clubs, competitions: **Real Madrid**, **Barcelona**, **Bayern Munich**, **Manchester City**, **Arsenal**, **Liverpool**, **PSG**, **World Cup**, **Champions League**, **2026 World Cup**, **San Antonio Spurs**, **New Orleans Pelicans**, **NBA**.
- Organizations, institutions, awards, events: **NASA**, **European Union**, **Billboard Hot 100**, **Masters**, **CinemaCon**, **UTMB World Series**, **Guinness World Records**.
- Places, landmarks, museums: **Louvre Museum**, **Museum of Modern Art**, **Kennedy Space Center**, **Sacramento County**, **Benares**.
- Creative works and titles: **The Odyssey**, **Ne Zha 2**, **Dark Knight**, **We Are the World**, **“Billie Jean”**.

Do not bold:

- Generic nouns, adjectives, verbs, pronouns, prepositions, conjunctions.
- Common words and markup artifacts (stray `,` or `and` bold spans).
- Bare numbers or numeric expressions — those use backticks.
- Punctuation, headings, labels, section names.
- Dates/times/years as standalone numerals — those use backticks.

Entity rules:

- Bold the full entity phrase: **United States**, **2026 World Cup**, **Real Madrid**, not a fragment.
- Preserve exact capitalization, accents, punctuation, hyphens and spacing.
- If a named entity contains digits (**Renault 5**, **S25**, **2026 World Cup**), bold the whole entity; do not separately backtick its digits.
- Bold once per story. Repeated mentions stay plain even across paragraphs of the same story.
- Never bold inside a backticked numeric expression.

## Rule 2 — Backtick every numeral and numeric expression

Wrap every numeral/numeric expression in backticks: integers, decimals, percentages, currency amounts, scores, measurements, ranges, fractions, dates/years/times, counts.

Examples:

- `140,000`
- `580`
- `25%`
- `$320 billion`
- `3-0`
- `4-1`
- `October 29, 2025`
- `2028`
- `6'4"`
- `48.91 km/h`
- `2,500`
- `105-qubit`

Rules:

- Preserve commas, currency symbols, units, decimals, hyphens and range notation inside backticks.
- Backtick standalone numerals, including dates, years, times, scores, measurements.
- Do not backtick numerals embedded in a bolded named entity: **2026 World Cup**, **Renault 5**, **S25** stay bold.
- Do not backtick email addresses, labels like [`Soccer`], words such as `one gigawatt` or `nine`, or nonnumeric text. Backticks only for numerals/numeric expressions.
- Do not bold a bare number. Numerals get backticks, not bold.

## Rule 3 — Italics

Do not introduce italics. Herbert rarely uses them; canonical format is bold entities plus backticked numerals. Leave source italics untouched only if they already exist.

## Rule 4 — Preserve the story

- Keep paragraph order, sentence wording and facts unchanged.
- Do not add facts, opinions, links or commentary.
- Do not rewrite for style beyond bold/backtick formatting.
- Keep quoted titles and names as written; apply formatting inside quotes only where entity/number rules require it.

## Deterministic procedure

1. Read the raw narration and split into story paragraphs.
2. Scan left to right for named entities.
3. Classify candidates into the bold categories above.
4. Bold only first occurrence per entity per story; skip later occurrences.
5. Scan for numeric expressions; wrap each in backticks unless embedded in a bolded entity.
6. Do not bold bare numerals; do not add italics.
7. Run `scripts/validate_polish.py`; fix FAIL items; rerun until PASS.

## Self-check

1. Bold spans contain only named entities from the categories above.
2. Each entity bolded once per story, at first mention; later mentions plain.
3. No bare number bolded; every numeral/numeric expression backticked.
4. No numeral inside a bolded entity separately backticked.
5. No italics added.
6. Entity strings preserve exact capitalization, punctuation and accents.
7. Output Markdown only; facts and paragraph order unchanged.

## Corpus evidence and canonical corrections

The 72 existing issues show Herbert's human style and inconsistencies:

- 72 files; 71 contain bold spans (6,894 total); 48 contain backtick spans (1,862 total).
- 50 of 72 files repeat bold for the same entity (241 repeated spans) — canonical rule: first mention only.
- 1,387 bold spans contain digits; many are named entities with digits, some are bare numbers — canonical rule: bare numerals are backticked, never bolded.
- 44 nonnumeric backticks exist (email, sports labels like [`Soccer`], words like `one gigawatt`, `nine`) — canonical rule: backticks only for numerals/numeric expressions.

Representative corpus example (2026-09-27):

**Meta**, the company behind **Facebook**, **Instagram** and **WhatsApp**, released **Muse**. More than `140,000` home batteries across **California** worked together; **Tesla** and **Sunrun** told **Tesla Powerwalls** to send power, supplying `580` megawatts for **Sacramento County**.

Recent Pi work (2026-11-29 draft) matches the style: **Jensen Huang**, **Nvidia**, **ChatGPT**, **Sequoia**, **Shaun Maguire**, **Elon Musk**, **Steve Jobs**, **Apple**, `$115.8 billion`, `31%`; **Victor Wembanyama**, **San Antonio Spurs**, **New Orleans Pelicans**, `50`, `114-91`, `7-foot-4`; **Michael Jackson**, **Thriller**, **Quincy Jones**, **Guinness World Records**, `37`, `67 million`.

## Edge cases

- Entity with digits: bold whole entity; do not backtick its digits.
- Entity mentioned twice: bold first, plain second.
- Numeric range/score: backtick whole expression (`3-0`, `4-1`, `20K–100K`).
- Date/time: backtick standalone (`October 29, 2025`, `1920`, `41 minutes`).
- Currency: backtick with symbol/unit (`$320 billion`, `€88 million`).
- Measurement: backtick with unit (`48.91 km/h`, `6'4"`, `258-kilometer`).
- Product/model with digits: bold as entity (`Renault 5`, `S25`, `ChatGPT-4o`).
- Infamous person: bold first mention, same as any public figure.
- Generic word that looks important: do not bold; only named entities qualify.

## Output template

Return polished story as Markdown. Example shape:

```
**Meta**, the company behind **Facebook**, **Instagram** and **WhatsApp**, released **Muse**, an AI agent that does tasks instead of just answering questions. It launched in the US on `September 8` for adults `18` and older.
```

No commentary before or after the story unless Herbert asks for notes.
