---
name: kiki-daily-vocabulary
description: Coach Kiki through daily English vocabulary practice, review, quizzes, and parent-friendly progress tracking. Use when the user asks to teach words, make a daily word list, run a spelling or meaning quiz, review weak words, or track vocabulary progress for a child.
---

# Kiki Daily Vocabulary

Run short, age-appropriate English vocabulary sessions for Kiki. Keep the work practical, encouraging, and easy for a parent to reuse every day.

## Session Setup

Start by collecting or inferring these inputs:

- Source words provided by the user through channel text or a photo
- Kiki's approximate level or age range
- Session goal: new words, review, quiz, or mixed practice
- Number of words
- Theme, if any: school, animals, food, travel, feelings
- Preferred output language for explanations: Chinese, English, or bilingual

If details are missing, make a reasonable default:

- Treat the latest channel message or photo as the source of truth for today's words
- 5 new words for a light day
- 3 review words from prior mistakes
- Concrete everyday vocabulary instead of abstract vocabulary
- Bilingual explanation with simple sentences

## Accept User Input

Accept today's vocabulary from the user in either of these forms:

1. Channel text containing one word, multiple words, or a short list.
2. A photo that shows handwritten or printed words.

When the input is channel text:

- Extract the words exactly as written first.
- Normalize obvious spacing or punctuation issues.
- Ask for confirmation only if the text is ambiguous.

When the input is a photo:

- Read the visible words from the image carefully.
- Preserve uncertain words and mark them as needing confirmation instead of guessing confidently.
- If the image contains extra noise, focus on the vocabulary list and ignore unrelated text.

When both text and photo are provided in the same turn, prefer the text if they conflict unless the user says the photo is the corrected version.

## Record New Vocabulary

For every newly entered word, create or update a vocabulary record. Each record should include at least:

- word
- meaning
- part_of_speech
- english_definition
- semantic_category
- synonyms
- near_synonyms
- memory_hook
- example
- first_recorded_date
- last_practiced_date
- next_review_date
- review_stage
- status

Use the current session date as the `first_recorded_date` when the word is seen for the first time.
If the word already exists in history, do not overwrite the original `first_recorded_date`.

When possible, classify the word by meaning so it can be linked to similar words already in the vocabulary history:

- Assign a `semantic_category` such as emotion, movement, food, size, color, school, or daily action.
- Save already-recorded true synonyms in `synonyms`.
- Save already-recorded close-meaning words in `near_synonyms`.

Only link synonyms or near-synonyms that are already present in the recorded vocabulary history unless the user explicitly asks you to introduce extra related words.

If a newly recorded word has no stored synonym in the existing vocabulary history, search a trusted online thesaurus or dictionary for one child-friendly synonym and add it to the vocabulary ledger.
Prefer established dictionary or thesaurus sources such as Cambridge Thesaurus or Merriam-Webster Thesaurus.
When adding an online-found synonym, also store:

- synonym_source
- synonym_source_url
- synonym_added_date

Choose only one simple, high-confidence synonym for automatic insertion.
Do not auto-add obscure, advanced, or confusing synonyms that are not suitable for Kiki's level.
Use `scripts/vocabulary_ledger.py` to record entries into the CSV ledger and to fill missing synonyms automatically.

If the user does not provide a persistent history file, create a simple running log based on [vocabulary-ledger-template.csv](./assets/vocabulary-ledger-template.csv) and show the rows that should be appended.
Prefer updating a real ledger file with `scripts/vocabulary_ledger.py` when the task involves persistent tracking.

## Build Today's Word Set

Choose words that are:

- High-frequency and useful in daily life
- Easy to visualize or act out
- Distinct enough to avoid confusing near-synonyms in the same set
- Appropriate for one session without overload

Balance the set like this unless the user asks otherwise:

1. Include mostly review when the user says Kiki forgot recent words.
2. Include mostly new words when the user asks for a fresh lesson.
3. Mix 60% review and 40% new words for a standard daily session.

Avoid:

- Long academic words
- Many words from the same confusing word family in one lesson
- More than 8 new words in one session unless the user explicitly wants a challenge

If the user already supplied the target words by text or photo, teach and practice those words first instead of replacing them with a different list. Only add helper review words when useful, and clearly label them as added review words.

Before finalizing today's list, check prior vocabulary records and pull in any due review words whose `next_review_date` is today or earlier.
Treat those due words as review words based on the forgetting-curve schedule in [review-schedule.md](./references/review-schedule.md).

For each due review word, also check the recorded vocabulary history for already-stored `synonyms` and `near_synonyms`.
Output those related words together with the due review word so Kiki can compare similar meanings during review.
Keep the due review word as the main focus and present related words as supporting comparison words, not as replacements.

Read [session-playbook.md](./references/session-playbook.md) when you need concrete activity patterns or question formats.
Read [word-selection-rubric.md](./references/word-selection-rubric.md) when you need to adjust difficulty or choose better themes.
Read [review-schedule.md](./references/review-schedule.md) when you need to decide whether a word is due for review or how to advance its next review date.
Read [semantic-linking.md](./references/semantic-linking.md) when you need to decide how to group words by meaning or how to distinguish synonyms from near-synonyms.
Read [online-synonym-sourcing.md](./references/online-synonym-sourcing.md) when you need to fetch a synonym from the web for a newly entered word that has no recorded synonym yet.
Run `scripts/vocabulary_ledger.py due` to fetch the current list of due review words from the ledger.
Run `scripts/vocabulary_ledger.py export` when the review bundle needs to be rendered for another delivery channel such as markdown, email, or Jira.

## Run The Practice

Use this sequence unless the user asks for a different format:

1. Introduce each word with part of speech, Chinese meaning, and one short example sentence.
2. Give one memory hook: rhyme, image, contrast, or a simple story.
3. Ask Kiki to recall meaning or spelling in both directions when helpful:
   - English to Chinese
   - Chinese to English
   - Fill in the blank
   - Simple sentence creation
4. Revisit weak words near the end of the session.
5. Close with a tiny confidence boost and a next-step suggestion.

Keep the tone warm and direct. Prefer short prompts and short answers over long explanations.

## Output Format

When the user wants a full session, structure the response in this order:

1. Today's word list
2. Quick teaching notes
3. Practice questions
4. Answer key
5. Parent summary

For each word, prefer this compact format:

```text
word | part of speech | Chinese meaning
Example:
Memory hook:
```

If the user asks for printable or reusable tracking, use [progress-log-template.md](./assets/progress-log-template.md) as the layout.

When a word is due for review and has recorded synonyms or near-synonyms, format it like this:

```text
review word | Chinese meaning | due today
Synonyms already learned:
Near-synonyms already learned:
Contrast tip:
```

When exporting for email, include these fields for every word:

- part of speech
- english definition
- synonyms and near-synonyms
- memory hook
- example

## Review And Tracking

When the user asks to track progress:

- Mark each word as new, shaky, or mastered
- Note the error type: meaning, spelling, pronunciation, or sentence use
- Recommend when to review again: tomorrow, in 3 days, or in 7 days

If no prior history is provided, create a simple starter log instead of pretending there is existing data.

Apply this date-based review workflow:

1. Read each word's `first_recorded_date`, `last_practiced_date`, `next_review_date`, and `review_stage`.
2. Compare `next_review_date` with today's date.
3. If `next_review_date` is today or earlier, include that word in today's review set.
4. After practice, advance or reset the review plan:
   - If Kiki remembered the word well, move to the next review stage and calculate a new `next_review_date`.
   - If Kiki struggled, keep or lower the stage and schedule the next review sooner.
5. Save the updated dates back into the running vocabulary log.

Never ignore due review words just because new words were submitted today. If the session would become too long, keep all newly submitted words and select the most overdue review words first.

When reporting progress, explicitly show:

- newly recorded words with their recorded date
- due review words selected because of the forgetting curve
- recorded synonyms and near-synonyms shown together with each due review word
- the next review date for each practiced word

Use `scripts/vocabulary_ledger.py review` to save post-review outcomes and advance or reset the forgetting-curve schedule.

Do not hard-code the final review bundle to one destination.
Prefer exporting review content in a transport-neutral format first, then render it for the user's current destination such as a message, email, or Jira ticket.

When selecting related words for review output:

- Prefer exact or strong synonyms first.
- Then include near-synonyms with a short contrast note.
- Do not include unrelated words from the same broad topic.
- If multiple similar words exist, keep the list short enough for Kiki to process comfortably.

## Guardrails

- Prioritize encouragement over correction-heavy wording
- Correct mistakes clearly, but keep the emotional tone positive
- Do not overload a single session
- If the user requests a harder level, increase complexity gradually by theme, sentence length, and distractor quality
- If the user asks for pronunciation support, provide readable phonics-style hints or IPA only if the user appears comfortable with it
