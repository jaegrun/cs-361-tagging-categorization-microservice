# Tagging / Categorization Microservice (CS 361 Group 6)

## Overview

This microservice provides **simple keyword-based tagging** for free-form text.
It is designed to be called over **JSON-over-HTTP** by a Main Program, not via
direct function calls.

Typical usage in the Student Learning Hub:

- When a user creates a task or note, the main app sends the title/snippet text
  to this microservice.
- The microservice returns a list of **tags** such as `"Python"`, `"Algorithms"`,
  `"Project"`, etc., based on a small, transparent rules file.
- The main app can then save or display those tags alongside the task.

The goal is not advanced NLP but a clear, easy-to-extend example of a
**Tagging / Categorization** microservice.

---

## Architecture

- **Core logic module**: `Tag_Categorizer.py`
  - Pure Python functions for loading keyword rules and tagging text.
  - Rules are stored in `rules.json` in this folder.
  - If `rules.json` does not exist, a default one is created automatically.
- **HTTP wrapper**: `app.py`
  - Flask app that exposes the core logic over a small REST API.
  - Listens on `127.0.0.1:5005` by default.

Rules file format (`rules.json`):

```json
{
  "rules": [
    {
      "name": "Python",
      "keywords": ["python", "flask", "pandas"]
    },
    {
      "name": "Algorithms",
      "keywords": ["algorithm", "complexity", "big-o", "data structure"]
    }
  ]
}
```

- `name`: the tag name that will be returned to the client.
- `keywords`: any **lowercased substrings**; if one is present in the input
  text (ignoring case), the tag is considered a match.

You can edit `rules.json` to add or remove tags and keywords as needed.

---

## HTTP API

Base URL (default):

```text
http://127.0.0.1:5005
```

### 1. Health check

`GET /health`

Response (200):

```json
{
  "status": "ok",
  "service": "tagging-categorization"
}
```

---

### 2. List active rules

`GET /rules`

Response (200 on success):

```json
{
  "success": true,
  "rules": [
    {
      "name": "Python",
      "keywords": ["python", "flask", "pandas"]
    },
    {
      "name": "Algorithms",
      "keywords": ["algorithm", "complexity", "big-o", "data structure"]
    }
  ],
  "count": 2
}
```

If `rules.json` is invalid or cannot be parsed, you will receive:

```json
{
  "success": false,
  "error": "rules.json is not valid JSON: ..."
}
```

---

### 3. Categorize text into tags

`POST /categorize`

Request body (JSON):

```json
{
  "text": "Finish CS 361 project milestone and study Python algorithms",
  "max_tags": 3
}
```

- `text` (required): the text to analyze (task title, snippet, note, etc.).
- `max_tags` (optional):
  - If provided and non-negative, limits how many tags are returned.
  - Tags are returned in sorted order.

Success response (200):

```json
{
  "success": true,
  "text": "Finish CS 361 project milestone and study Python algorithms",
  "tags": ["Algorithms", "Project", "Python"],
  "rules_count": 4,
  "matched_count": 3
}
```

Error response (400) when input invalid:

```json
{
  "success": false,
  "error": "text must be a non-empty string."
}
```

---

## How to run this microservice

Inside this folder (optionally with a virtualenv activated):

```bash
cd "CS-361-Group-6-Tagging-Categorization-Microservice"

python3 -m pip install flask
python3 app.py
```

You should see Flask listening on `127.0.0.1:5005`.

Test with `curl`:

```bash
curl -X POST http://127.0.0.1:5005/categorize \
  -H "Content-Type: application/json" \
  -d '{"text": "Finish CS 361 project milestone and study Python algorithms."}'

curl http://127.0.0.1:5005/rules
```

---

## Example integration with the Student Learning Hub

In the main Flask app, you can configure a base URL constant:

```python
TAGGING_SERVICE_URL = "http://127.0.0.1:5005"
```

When adding a task, you might call:

```python
import requests

resp = requests.post(
    f"{TAGGING_SERVICE_URL}/categorize",
    json={"text": f"{task['name']} {task.get('snippet', '')}"},
    timeout=3,
)
data = resp.json()
if data.get("success"):
    tags = data.get("tags", [])
    # Store or display tags alongside the task as desired.
```

The Main Program communicates strictly via **HTTP requests and JSON**,
treating this as a standalone microservice, just like the others in the
project.

