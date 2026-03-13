"""
HTTP wrapper for the Tagging / Categorization microservice.

Exposes the pure-Python logic in Tag_Categorizer.py over JSON/HTTP so that
the Student Learning Hub (or other clients) can request suggested tags
for a piece of text.

Endpoints
---------
- GET  /health
- GET  /rules
- POST /categorize
"""

from __future__ import annotations

from typing import Any, Dict

from flask import Flask, jsonify, request

import Tag_Categorizer


app = Flask(__name__)


@app.get("/health")
def health() -> tuple[Dict[str, Any], int]:
    return {"status": "ok", "service": "tagging-categorization"}, 200


@app.get("/rules")
def get_rules():
    """
    Return the currently active tagging rules.

    This is useful for debugging and for the main program to display
    which tags are available.
    """
    result = Tag_Categorizer.list_rules()
    status = 200 if result.get("success") else 500
    return jsonify(result), status


@app.post("/categorize")
def categorize_endpoint():
    """
    Categorize a piece of text into tags using keyword-based rules.

    Expected JSON body:
    {
      "text": "Finish CS 361 project milestone",
      "max_tags": 3                      # optional
    }
    """
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")
    max_tags = payload.get("max_tags")

    result = Tag_Categorizer.categorize_text(text=text, max_tags=max_tags)
    status = 200 if result.get("success") else 400
    return jsonify(result), status


if __name__ == "__main__":
    # Use a dedicated port that does not conflict with other services.
    app.run(host="127.0.0.1", port=5005, debug=False)

