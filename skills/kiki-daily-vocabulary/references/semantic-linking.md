# Semantic Linking

Use this file when grouping words by meaning and when deciding which already-recorded words should appear alongside a due review word.

## Goal

Help Kiki review not only the due word itself, but also already-learned words with similar meanings so she can build stronger semantic connections.

## Category Rule

Assign each word a compact `semantic_category` that is useful for review, such as:

- emotion
- movement
- food
- animal
- color
- size
- school
- daily action
- family
- weather

Use one primary category unless the user explicitly wants richer tagging.

## Synonym Rule

Store a word in `synonyms` when:

- the meanings are the same or nearly interchangeable in Kiki-level usage
- the related word is already present in the vocabulary ledger

Examples:

- `happy` -> `glad`
- `big` -> `large`

## Near-Synonym Rule

Store a word in `near_synonyms` when:

- the meanings are close but not fully interchangeable
- comparing them would help Kiki learn nuance
- the related word is already present in the vocabulary ledger

Examples:

- `look` -> `watch`
- `speak` -> `talk`
- `big` -> `huge`

## Review Output Rule

When a word becomes due for review:

1. Output the due word first.
2. Add already-recorded `synonyms`.
3. Add already-recorded `near_synonyms`.
4. Add one short contrast tip if near-synonyms might confuse Kiki.

Example:

```text
happy | adj. | 开心的 | due today
Synonyms already learned: glad
Near-synonyms already learned: excited
Contrast tip: glad is calm happiness, excited is stronger and more energetic.
```

## Safety Rule

- Do not invent a large synonym family just to fill space.
- Prefer words Kiki has already learned.
- If no recorded similar words exist, review the due word alone.
- Exception: if the user explicitly wants missing synonyms to be fetched online, follow [online-synonym-sourcing.md](./online-synonym-sourcing.md) and add one suitable synonym to the ledger.
