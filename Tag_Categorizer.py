"""
Core logic for the Tagging / Categorization microservice.

This module is intentionally pure-Python and file-based so that it can be
reused or tested without running the HTTP wrapper.

High-level behavior
-------------------

- Rules live in a small JSON file (rules.json) in this folder.
- Each rule defines a tag name and a list of keywords.
- Given an input text, the service:
  - normalizes it to lowercase,
  - checks for each keyword as a simple substring,
  - returns the set of tags whose keywords are present.

The goal is not "smart" NLP, but a transparent, easy-to-explain rule system
that a CS 361 student can extend.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple


HERE = Path(__file__).resolve().parent
DEFAULT_RULES_FILE = HERE / "rules.json"


@dataclass
class TagRule:
    """Single tagging rule mapping keywords to a tag name."""

    name: str
    keywords: List[str]

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "TagRule":
        name = (raw.get("name") or "").strip()
        keywords_raw = raw.get("keywords") or []
        keywords: List[str] = []
        for kw in keywords_raw:
            if isinstance(kw, str) and kw.strip():
                keywords.append(kw.strip().lower())
        if not name or not keywords:
            raise ValueError("Invalid rule: 'name' and non-empty 'keywords' are required.")
        return cls(name=name, keywords=keywords)


def _ensure_default_rules_file(path: Path = DEFAULT_RULES_FILE) -> None:
    """
    Create a small default rules.json if it does not already exist.

    This makes the microservice self-contained for demo purposes.
    """
    if path.exists():
        return

    default_rules = {
        "rules": [
            {
                "name": "Python",
                "keywords": ["python", "flask", "pandas"],
            },
            {
                "name": "Algorithms",
                "keywords": ["algorithm", "complexity", "big-o", "data structure"],
            },
            {
                "name": "Project",
                "keywords": ["project", "milestone", "deliverable"],
            },
            {
                "name": "Exam",
                "keywords": ["exam", "midterm", "final"],
            },
        ]
    }
    path.write_text(json.dumps(default_rules, indent=2))


def load_rules(path: Path | str = DEFAULT_RULES_FILE) -> List[TagRule]:
    """
    Load tagging rules from a JSON file.

    File format:
    {
      "rules": [
        {"name": "Python", "keywords": ["python", "flask"]},
        ...
      ]
    }
    """
    rules_path = Path(path)
    _ensure_default_rules_file(rules_path)

    try:
        raw = json.loads(rules_path.read_text() or "{}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"rules.json is not valid JSON: {exc}") from exc

    rules_raw = raw.get("rules") or []
    rules: List[TagRule] = []
    for item in rules_raw:
        if not isinstance(item, dict):
            continue
        try:
            rules.append(TagRule.from_dict(item))
        except ValueError:
            # Skip invalid rules to keep the service robust.
            continue
    return rules


def categorize_text(
    text: str,
    max_tags: int | None = None,
    rules_path: Path | str = DEFAULT_RULES_FILE,
) -> Dict[str, Any]:
    """
    Categorize an arbitrary text into tags based on simple keyword rules.

    Returns a JSON-serializable dict suitable for the HTTP layer.
    """
    if not isinstance(text, str) or not text.strip():
        return {
            "success": False,
            "error": "text must be a non-empty string.",
        }

    normalized = text.lower()

    try:
        rules = load_rules(rules_path)
    except ValueError as exc:
        return {
            "success": False,
            "error": str(exc),
        }

    matched_tags: List[str] = []
    matched_rules: List[Tuple[str, List[str]]] = []

    for rule in rules:
        # A rule matches if ANY of its keywords appears as a substring.
        if any(kw in normalized for kw in rule.keywords):
            matched_tags.append(rule.name)
            matched_rules.append((rule.name, rule.keywords))

    # Apply optional limit deterministically (sorted by name for stability).
    matched_tags_sorted = sorted(set(matched_tags))
    if max_tags is not None:
        try:
            limit = int(max_tags)
        except (ValueError, TypeError):
            limit = None
        if limit is not None and limit >= 0:
            matched_tags_sorted = matched_tags_sorted[:limit]

    return {
        "success": True,
        "text": text,
        "tags": matched_tags_sorted,
        "rules_count": len(rules),
        "matched_count": len(matched_tags_sorted),
    }


def list_rules(rules_path: Path | str = DEFAULT_RULES_FILE) -> Dict[str, Any]:
    """Return a JSON-serializable view of the active rules."""
    try:
        rules = load_rules(rules_path)
    except ValueError as exc:
        return {
            "success": False,
            "error": str(exc),
        }

    return {
        "success": True,
        "rules": [
            {
                "name": r.name,
                "keywords": r.keywords,
            }
            for r in rules
        ],
        "count": len(rules),
    }

