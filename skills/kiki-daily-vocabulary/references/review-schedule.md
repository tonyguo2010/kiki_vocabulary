# Review Schedule

Use this file when deciding whether a word should become a review word based on its recorded date and practice history.

## Default Forgetting-Curve Schedule

Use these review stages unless the user asks for a different plan:

| Stage | Meaning | Next review after |
| ----- | ------- | ----------------- |
| 0 | newly recorded | 1 day |
| 1 | first successful review | 2 days |
| 2 | second successful review | 4 days |
| 3 | third successful review | 7 days |
| 4 | fourth successful review | 15 days |
| 5 | stable word | 30 days |

## Due Rule

A word becomes a review word when:

- `next_review_date` is equal to today's date, or
- `next_review_date` is earlier than today's date.

If there is no `next_review_date` yet, calculate it from the `first_recorded_date` using stage `0`.
When a word is due, also load its already-recorded `synonyms` and `near_synonyms` so the review output can include similar meanings together.

## Update Rule After Practice

If Kiki remembers the word well:

- advance the `review_stage` by 1
- set `last_practiced_date` to today
- calculate a new `next_review_date` from the new stage

If Kiki partly remembers the word:

- keep the same `review_stage`
- set `last_practiced_date` to today
- schedule the next review in 1 to 2 days

If Kiki forgets the word:

- drop the word back to stage `0` or `1`
- set `last_practiced_date` to today
- schedule the next review for tomorrow

## Priority Rule

If there are too many due words for one session:

1. Prioritize the most overdue words first.
2. Then prioritize words with repeated mistakes.
3. Then prioritize newer words that are still below stage `3`.
