#!/usr/bin/env python3
"""Maintain Kiki's vocabulary ledger and due reviews."""

from __future__ import annotations

import argparse
import csv
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import requests
from bs4 import BeautifulSoup

FIELDNAMES = [
    "word",
    "meaning",
    "part_of_speech",
    "english_definition",
    "semantic_category",
    "synonyms",
    "near_synonyms",
    "memory_hook",
    "example",
    "synonym_source",
    "synonym_source_url",
    "synonym_added_date",
    "details_source",
    "details_source_url",
    "first_recorded_date",
    "last_practiced_date",
    "next_review_date",
    "review_stage",
    "status",
    "error_type",
    "source",
]

REVIEW_INTERVALS = {
    0: 1,
    1: 2,
    2: 4,
    3: 7,
    4: 15,
    5: 30,
}

CATEGORY_WORDS = {
    "emotion": {"happy", "glad", "sad", "angry", "excited", "afraid", "calm"},
    "movement": {"run", "walk", "jump", "skip", "move", "climb", "swim"},
    "food": {"apple", "banana", "bread", "rice", "milk", "egg", "cake"},
    "animal": {"dog", "cat", "bird", "fish", "rabbit", "tiger", "lion"},
    "color": {"red", "blue", "green", "yellow", "black", "white", "pink"},
    "size": {"big", "small", "large", "tiny", "huge", "short", "tall"},
    "school": {"book", "pen", "pencil", "teacher", "desk", "school", "class"},
    "daily action": {"eat", "drink", "sleep", "wash", "read", "write", "play"},
    "family": {"mother", "father", "mom", "dad", "sister", "brother", "family"},
    "weather": {"sunny", "rainy", "cloudy", "windy", "snowy", "hot", "cold"},
}

USER_AGENT = "kiki-daily-vocabulary/1.0"


@dataclass
class EntryInput:
    word: str
    meaning: str = ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Manage a vocabulary ledger for Kiki.")
    parser.add_argument(
        "--ledger",
        required=True,
        help="Path to the CSV ledger file.",
    )
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="Session date in YYYY-MM-DD format. Defaults to today.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    record_parser = subparsers.add_parser("record", help="Record newly entered words.")
    record_parser.add_argument(
        "--entry",
        action="append",
        required=True,
        help="Vocabulary entry as word or word=meaning. Repeat for multiple words.",
    )
    record_parser.add_argument(
        "--source",
        default="channel_text",
        choices=["channel_text", "photo", "manual"],
        help="How the words were provided.",
    )
    record_parser.add_argument(
        "--fetch-synonyms",
        action="store_true",
        help="Fetch one online synonym when a word has none.",
    )

    due_parser = subparsers.add_parser("due", help="List due review words.")
    due_parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Optional cap on the number of due words returned.",
    )

    export_parser = subparsers.add_parser("export", help="Render due reviews for downstream delivery.")
    export_parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Optional cap on the number of due words returned.",
    )
    export_parser.add_argument(
        "--format",
        default="markdown",
        choices=["json", "markdown", "email", "jira"],
        help="Output format for the review bundle.",
    )
    export_parser.add_argument(
        "--title",
        default="Kiki Vocabulary Review",
        help="Bundle title used by markdown, email, or Jira formats.",
    )

    review_parser = subparsers.add_parser("review", help="Update review results.")
    review_parser.add_argument(
        "--result",
        action="append",
        required=True,
        help="Review result as word=good|hard|forgot. Repeat for multiple words.",
    )

    return parser.parse_args()


def parse_iso_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def ensure_ledger(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()


def load_ledger(path: Path) -> List[Dict[str, str]]:
    ensure_ledger(path)
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = []
        for row in reader:
            normalized = {field: (row.get(field, "") or "").strip() for field in FIELDNAMES}
            rows.append(normalized)
        return rows


def save_ledger(path: Path, rows: List[Dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def parse_entry(raw: str) -> EntryInput:
    if "=" in raw:
        word, meaning = raw.split("=", 1)
        return EntryInput(word=normalize_word(word), meaning=meaning.strip())
    return EntryInput(word=normalize_word(raw))


def parse_result(raw: str) -> tuple[str, str]:
    if "=" not in raw:
        raise ValueError(f"Invalid result '{raw}'. Expected word=good|hard|forgot.")
    word, outcome = raw.split("=", 1)
    word = normalize_word(word)
    outcome = outcome.strip().lower()
    if outcome not in {"good", "hard", "forgot"}:
        raise ValueError(f"Invalid outcome '{outcome}' for word '{word}'.")
    return word, outcome


def normalize_word(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip()).lower()


def parse_list_field(value: str) -> List[str]:
    if not value.strip():
        return []
    return [item.strip() for item in value.split(";") if item.strip()]


def format_list_field(values: Iterable[str]) -> str:
    deduped = []
    seen = set()
    for value in values:
        item = normalize_word(value)
        if item and item not in seen:
            deduped.append(item)
            seen.add(item)
    return ";".join(deduped)


def infer_semantic_category(word: str) -> str:
    for category, words in CATEGORY_WORDS.items():
        if word in words:
            return category
    return ""


def build_memory_hook(word: str, row: Dict[str, str]) -> str:
    category = row.get("semantic_category", "")
    definition = row.get("english_definition", "")
    example = row.get("example", "")

    if category == "movement":
        return f"Imagine acting out '{word}' with your whole body."
    if category == "emotion":
        return f"Picture a face that shows what '{word}' feels like."
    if category == "food":
        return f"Imagine holding or tasting '{word}' in real life."
    if definition:
        return f"Remember '{word}' as: {definition.split('.')[0].strip()}."
    if example:
        return f"Use the sentence with '{word}' to picture the situation."
    return f"Say '{word}' out loud and connect it to one strong image."


def preferred_part_of_speech(word: str) -> Optional[str]:
    category = infer_semantic_category(word)
    if category == "emotion":
        return "adjective"
    if category in {"movement", "daily action"}:
        return "verb"
    if category in {"food", "animal", "school", "family", "weather", "color", "size"}:
        return "noun"
    return None


def calculate_next_review(current_date: date, stage: int) -> date:
    interval = REVIEW_INTERVALS.get(max(0, min(stage, max(REVIEW_INTERVALS))), 30)
    return current_date + timedelta(days=interval)


def get_row_map(rows: List[Dict[str, str]]) -> Dict[str, Dict[str, str]]:
    return {normalize_word(row["word"]): row for row in rows if row.get("word")}


def fetch_synonym(word: str) -> Optional[Dict[str, str]]:
    return fetch_synonym_from_merriam(word) or fetch_synonym_from_datamuse(word)


def fetch_word_details(word: str) -> Optional[Dict[str, str]]:
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    response = requests.get(url, timeout=20, headers={"User-Agent": USER_AGENT})
    if response.status_code != 200:
        return None

    data = response.json()
    if not isinstance(data, list) or not data:
        return None

    meanings = data[0].get("meanings") or []
    preferred = preferred_part_of_speech(word)

    if preferred:
        ordered_meanings = sorted(
            meanings,
            key=lambda item: 0 if (item.get("partOfSpeech") or "").strip().lower() == preferred else 1,
        )
    else:
        ordered_meanings = meanings
    for meaning in ordered_meanings:
        part_of_speech = (meaning.get("partOfSpeech") or "").strip()
        definitions = meaning.get("definitions") or []
        if not definitions:
            continue
        definition = (definitions[0].get("definition") or "").strip()
        example = (definitions[0].get("example") or "").strip()
        if part_of_speech or definition or example:
            return {
                "part_of_speech": part_of_speech,
                "english_definition": definition,
                "example": example,
                "details_source": "Free Dictionary API",
                "details_source_url": url,
            }
    return None


def fetch_synonym_from_merriam(word: str) -> Optional[Dict[str, str]]:
    url = f"https://www.merriam-webster.com/thesaurus/{word}"
    response = requests.get(url, timeout=20, headers={"User-Agent": USER_AGENT})
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})
    if not meta:
        return None

    content = meta.get("content", "")
    match = re.search(r"Synonyms for .*?: (.*?); Antonyms", content)
    if not match:
        return None

    for candidate in match.group(1).split(","):
        synonym = normalize_word(candidate)
        if is_valid_synonym(word, synonym):
            return {
                "word": synonym,
                "source": "Merriam-Webster Thesaurus",
                "url": url,
            }
    return None


def fetch_synonym_from_datamuse(word: str) -> Optional[Dict[str, str]]:
    url = "https://api.datamuse.com/words"
    response = requests.get(
        url,
        params={"rel_syn": word, "max": 10},
        timeout=20,
        headers={"User-Agent": USER_AGENT},
    )
    if response.status_code != 200:
        return None
    data = response.json()
    for item in data:
        synonym = normalize_word(item.get("word", ""))
        if is_valid_synonym(word, synonym):
            return {
                "word": synonym,
                "source": "Datamuse API",
                "url": f"{url}?rel_syn={word}&max=10",
            }
    return None


def is_valid_synonym(original: str, candidate: str) -> bool:
    if not candidate or candidate == original:
        return False
    if " " in candidate or "-" in candidate:
        return False
    if not re.fullmatch(r"[a-zA-Z]+", candidate):
        return False
    if len(candidate) <= 1:
        return False
    return True


def link_related_words(row: Dict[str, str], row_map: Dict[str, Dict[str, str]]) -> None:
    existing_synonyms = parse_list_field(row.get("synonyms", ""))
    existing_near = parse_list_field(row.get("near_synonyms", ""))
    category = row.get("semantic_category", "")

    for other_word, other_row in row_map.items():
        if other_word == row["word"]:
            continue
        if category and other_row.get("semantic_category") == category and other_word not in existing_near:
            existing_near.append(other_word)

        other_synonyms = parse_list_field(other_row.get("synonyms", ""))
        if row["word"] in other_synonyms and other_word not in existing_synonyms:
            existing_synonyms.append(other_word)

    row["synonyms"] = format_list_field(existing_synonyms)
    row["near_synonyms"] = format_list_field(existing_near)


def ensure_row_defaults(row: Dict[str, str]) -> Dict[str, str]:
    for field in FIELDNAMES:
        row.setdefault(field, "")
    return row


def handle_record(args: argparse.Namespace) -> int:
    session_date = parse_iso_date(args.date)
    ledger_path = Path(args.ledger)
    rows = load_ledger(ledger_path)
    row_map = get_row_map(rows)
    created = []
    updated = []

    for entry in [parse_entry(raw) for raw in args.entry]:
        if not entry.word:
            continue

        row = row_map.get(entry.word)
        if row is None:
            row = ensure_row_defaults({field: "" for field in FIELDNAMES})
            row["word"] = entry.word
            row["first_recorded_date"] = session_date.isoformat()
            row["last_practiced_date"] = ""
            row["next_review_date"] = calculate_next_review(session_date, 0).isoformat()
            row["review_stage"] = "0"
            row["status"] = "new"
            row["source"] = args.source
            row["semantic_category"] = infer_semantic_category(entry.word)
            rows.append(row)
            row_map[entry.word] = row
            created.append(entry.word)
        else:
            updated.append(entry.word)
            if not row.get("semantic_category"):
                row["semantic_category"] = infer_semantic_category(entry.word)

        if entry.meaning and not row.get("meaning"):
            row["meaning"] = entry.meaning
        if args.source:
            row["source"] = args.source

        if not row.get("part_of_speech") or not row.get("english_definition") or not row.get("example"):
            details = fetch_word_details(entry.word)
            if details:
                if details.get("part_of_speech") and not row.get("part_of_speech"):
                    row["part_of_speech"] = details["part_of_speech"]
                if details.get("english_definition") and not row.get("english_definition"):
                    row["english_definition"] = details["english_definition"]
                if details.get("example") and not row.get("example"):
                    row["example"] = details["example"]
                row["details_source"] = details["details_source"]
                row["details_source_url"] = details["details_source_url"]

        if args.fetch_synonyms and not row.get("synonyms"):
            synonym_data = fetch_synonym(entry.word)
            if synonym_data:
                row["synonyms"] = synonym_data["word"]
                row["synonym_source"] = synonym_data["source"]
                row["synonym_source_url"] = synonym_data["url"]
                row["synonym_added_date"] = session_date.isoformat()

        if not row.get("memory_hook"):
            row["memory_hook"] = build_memory_hook(entry.word, row)

    row_map = get_row_map(rows)
    for row in rows:
        link_related_words(row, row_map)

    save_ledger(ledger_path, rows)
    print(json.dumps(
        {
            "ledger": str(ledger_path),
            "date": session_date.isoformat(),
            "created": created,
            "updated": updated,
            "total_words": len(rows),
        },
        ensure_ascii=False,
        indent=2,
    ))
    return 0


def build_due_payload(rows: List[Dict[str, str]], session_date: date, limit: int = 0) -> List[Dict[str, object]]:
    due_items = []
    for row in rows:
        next_review = row.get("next_review_date", "")
        if not next_review:
            continue
        try:
            next_review_date = parse_iso_date(next_review)
        except ValueError:
            continue
        if next_review_date > session_date:
            continue

        due_items.append(
            {
                "word": row["word"],
                "meaning": row.get("meaning", ""),
                "part_of_speech": row.get("part_of_speech", ""),
                "english_definition": row.get("english_definition", ""),
                "semantic_category": row.get("semantic_category", ""),
                "first_recorded_date": row.get("first_recorded_date", ""),
                "next_review_date": next_review,
                "review_stage": row.get("review_stage", "0"),
                "synonyms": parse_list_field(row.get("synonyms", "")),
                "near_synonyms": parse_list_field(row.get("near_synonyms", "")),
                "memory_hook": row.get("memory_hook", ""),
                "example": row.get("example", ""),
            }
        )

    due_items.sort(
        key=lambda item: (
            item["next_review_date"],
            item["review_stage"],
            item["word"],
        )
    )
    if limit > 0:
        return due_items[:limit]
    return due_items


def handle_due(args: argparse.Namespace) -> int:
    session_date = parse_iso_date(args.date)
    rows = load_ledger(Path(args.ledger))
    payload = {
        "date": session_date.isoformat(),
        "due_reviews": build_due_payload(rows, session_date, args.limit),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def render_markdown(title: str, payload: Dict[str, object]) -> str:
    lines = [f"# {title}", "", f"Date: {payload['date']}", ""]
    due_reviews = payload["due_reviews"]
    if not due_reviews:
        lines.append("No due review words today.")
        return "\n".join(lines)

    for item in due_reviews:
        lines.append(f"## {item['word']}")
        lines.append(f"- Meaning: {item['meaning'] or '(not set)'}")
        lines.append(f"- Part of speech: {item['part_of_speech'] or '(not set)'}")
        lines.append(f"- English definition: {item['english_definition'] or '(not set)'}")
        lines.append(f"- Category: {item['semantic_category'] or '(not set)'}")
        lines.append(f"- First recorded: {item['first_recorded_date'] or '(not set)'}")
        lines.append(f"- Due date: {item['next_review_date']}")
        lines.append(f"- Review stage: {item['review_stage']}")
        lines.append(f"- Synonyms: {', '.join(item['synonyms']) if item['synonyms'] else '(none)'}")
        lines.append(
            f"- Near-synonyms: {', '.join(item['near_synonyms']) if item['near_synonyms'] else '(none)'}"
        )
        lines.append(f"- Memory Hook: {item['memory_hook'] or '(not set)'}")
        lines.append(f"- Example: {item['example'] or '(not set)'}")
        lines.append("")
    return "\n".join(lines).rstrip()


def render_email(title: str, payload: Dict[str, object]) -> str:
    lines = [
        f"Subject: {title} - {payload['date']}",
        "",
        f"Date: {payload['date']}",
        "",
    ]
    due_reviews = payload["due_reviews"]
    if not due_reviews:
        lines.append("No due review words today.")
        return "\n".join(lines)

    lines.append("Due review words:")
    for item in due_reviews:
        synonym_text = ", ".join(item["synonyms"]) if item["synonyms"] else "(none)"
        near_text = ", ".join(item["near_synonyms"]) if item["near_synonyms"] else "(none)"
        lines.append("")
        lines.append(f"Word: {item['word']}")
        lines.append(f"Part of Speech: {item['part_of_speech'] or 'not set'}")
        lines.append(f"English Meaning: {item['english_definition'] or 'not set'}")
        lines.append(f"Synonyms: {synonym_text}")
        lines.append(f"Near-Synonyms: {near_text}")
        lines.append(f"Memory Hook: {item['memory_hook'] or 'not set'}")
        lines.append(f"Example: {item['example'] or 'not set'}")
    return "\n".join(lines)


def render_jira(title: str, payload: Dict[str, object]) -> str:
    lines = [
        f"Summary: {title} - {payload['date']}",
        "Issue Type: Task",
        "",
        "Description:",
        f"Vocabulary review due on {payload['date']}.",
        "",
    ]
    due_reviews = payload["due_reviews"]
    if not due_reviews:
        lines.append("* No due review words today.")
        return "\n".join(lines)

    for item in due_reviews:
        lines.append(f"* *{item['word']}* - {item['meaning'] or 'meaning not set'}")
        lines.append(f"  * Part of speech: {item['part_of_speech'] or 'not set'}")
        lines.append(f"  * English definition: {item['english_definition'] or 'not set'}")
        lines.append(f"  * Due date: {item['next_review_date']}")
        lines.append(f"  * Review stage: {item['review_stage']}")
        if item["synonyms"]:
            lines.append(f"  * Synonyms already learned: {', '.join(item['synonyms'])}")
        if item["near_synonyms"]:
            lines.append(f"  * Near-synonyms already learned: {', '.join(item['near_synonyms'])}")
        lines.append(f"  * Memory Hook: {item['memory_hook'] or 'not set'}")
        lines.append(f"  * Example: {item['example'] or 'not set'}")
    return "\n".join(lines)


def handle_export(args: argparse.Namespace) -> int:
    session_date = parse_iso_date(args.date)
    rows = load_ledger(Path(args.ledger))
    payload = {
        "date": session_date.isoformat(),
        "due_reviews": build_due_payload(rows, session_date, args.limit),
    }
    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    if args.format == "markdown":
        print(render_markdown(args.title, payload))
        return 0
    if args.format == "email":
        print(render_email(args.title, payload))
        return 0
    if args.format == "jira":
        print(render_jira(args.title, payload))
        return 0
    raise ValueError(f"Unsupported export format: {args.format}")


def handle_review(args: argparse.Namespace) -> int:
    session_date = parse_iso_date(args.date)
    ledger_path = Path(args.ledger)
    rows = load_ledger(ledger_path)
    row_map = get_row_map(rows)
    updated = []

    for raw in args.result:
        word, outcome = parse_result(raw)
        row = row_map.get(word)
        if row is None:
            raise ValueError(f"Word '{word}' not found in ledger.")

        stage = int(row.get("review_stage", "0") or "0")
        if outcome == "good":
            stage = min(stage + 1, max(REVIEW_INTERVALS))
            row["status"] = "mastered" if stage >= 5 else "shaky"
            row["error_type"] = ""
            next_review = calculate_next_review(session_date, stage)
        elif outcome == "hard":
            row["status"] = "shaky"
            next_review = session_date + timedelta(days=1)
        else:
            stage = 0 if stage <= 1 else 1
            row["status"] = "shaky"
            row["error_type"] = row.get("error_type") or "meaning"
            next_review = session_date + timedelta(days=1)

        row["review_stage"] = str(stage)
        row["last_practiced_date"] = session_date.isoformat()
        row["next_review_date"] = next_review.isoformat()
        updated.append(
            {
                "word": word,
                "outcome": outcome,
                "review_stage": row["review_stage"],
                "next_review_date": row["next_review_date"],
            }
        )

    save_ledger(ledger_path, rows)
    print(json.dumps({"date": session_date.isoformat(), "updated": updated}, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    args = parse_args()
    try:
        if args.command == "record":
            return handle_record(args)
        if args.command == "due":
            return handle_due(args)
        if args.command == "export":
            return handle_export(args)
        if args.command == "review":
            return handle_review(args)
        raise ValueError(f"Unsupported command: {args.command}")
    except Exception as exc:  # pragma: no cover - CLI safety net
        print(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
