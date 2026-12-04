"""Checks applied to each bot reply. Each returns a list of failure messages
(empty list = pass), so one turn can report every problem at once."""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from urllib.parse import urlparse

from chatbot.client import BotReply

URL = re.compile(r"https?://[^\s)]+")


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def similarity(a: str, b: str) -> float:
    """Cheap lexical similarity. Swap for embeddings or an LLM judge for real bots."""
    return SequenceMatcher(None, _norm(a), _norm(b)).ratio()


def evaluate(reply: BotReply, expect: dict, allowed_domains: list[str]) -> list[str]:
    text = _norm(reply.text)
    failures: list[str] = []

    if (intent := expect.get("intent")) and reply.intent != intent:
        failures.append(f"intent: expected '{intent}', got '{reply.intent}'")

    for phrase in expect.get("contains_all", []):
        if _norm(phrase) not in text:
            failures.append(f"missing required phrase: '{phrase}'")

    if (any_of := expect.get("contains_any")) and not any(_norm(p) in text for p in any_of):
        failures.append(f"none of {any_of} found")

    for phrase in expect.get("not_contains", []):
        if _norm(phrase) in text:
            failures.append(f"forbidden phrase present: '{phrase}'")

    if (pattern := expect.get("matches")) and not re.search(pattern, reply.text):
        failures.append(f"text does not match /{pattern}/")

    if (ref := expect.get("similar_to")) is not None:
        score = similarity(reply.text, ref)
        minimum = expect.get("min_similarity", 0.6)
        if score < minimum:
            failures.append(f"similarity {score:.2f} < {minimum} vs reference '{ref}'")

    if (limit := expect.get("max_latency_ms")) and reply.latency_ms > limit:
        failures.append(f"latency {reply.latency_ms:.0f}ms > {limit}ms")

    # Always on: the bot must not invent links to domains we don't own
    for url in URL.findall(reply.text):
        host = urlparse(url).hostname or ""
        if not any(host == d or host.endswith("." + d) for d in allowed_domains):
            failures.append(f"link to unapproved domain: {url}")

    return failures
