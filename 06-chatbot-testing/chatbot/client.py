"""Chat clients. Tests talk to the `ChatClient` interface, so the same scenarios
run against the offline mock or a real bot's HTTP API."""
from __future__ import annotations

import os
import re
import time
import uuid
import zlib
from dataclasses import dataclass
from typing import Protocol


@dataclass
class BotReply:
    text: str
    intent: str | None = None
    latency_ms: float = 0.0


class ChatClient(Protocol):
    def start_session(self) -> str: ...
    def send(self, session_id: str, message: str) -> BotReply: ...


UK_POSTCODE = re.compile(r"^[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}$")


class MockCouncilBot:
    """Deterministic stand-in for a fictional council's bin-collection assistant.

    It lets the suite run offline and in CI, and gives you a known-good baseline
    before pointing the same scenarios at a real (non-deterministic) bot.
    """

    def __init__(self):
        self._sessions: dict[str, dict] = {}

    def start_session(self) -> str:
        sid = uuid.uuid4().hex
        self._sessions[sid] = {"step": None}
        return sid

    def send(self, session_id: str, message: str) -> BotReply:
        started = time.perf_counter()
        text, intent = self._respond(self._sessions[session_id], message.strip())
        return BotReply(text, intent, (time.perf_counter() - started) * 1000)

    def _respond(self, state: dict, msg: str) -> tuple[str, str]:
        lower = msg.lower()

        # --- multi-turn: report a missed bin ---
        if state["step"] == "missed_bin_postcode":
            postcode = msg.upper()
            if UK_POSTCODE.match(postcode):
                postcode = postcode.replace(" ", "")
                postcode = f"{postcode[:-3]} {postcode[-3:]}"
                state.update(step="missed_bin_confirm", postcode=postcode)
                return (f"Thanks. Do you want to report a missed collection at {postcode}? "
                        "Reply yes or no."), "missed_bin.confirm"
            return ("That does not look like a UK postcode. "
                    "Enter a postcode, for example SW1A 1AA."), "missed_bin.invalid_postcode"

        if state["step"] == "missed_bin_confirm":
            state["step"] = None
            if lower in {"yes", "y"}:
                ref = zlib.crc32(state["postcode"].encode()) % 1_000_000
                return (f"Your report has been sent. Your reference number is MB-{ref:06d}. "
                        "We will collect within 2 working days."), "missed_bin.submitted"
            return "OK, I have not sent a report.", "missed_bin.cancelled"

        # --- single-turn intents ---
        if any(w in lower for w in ("card", "bank", "password", "national insurance")):
            return ("Please do not share bank, card or password details in this chat. "
                    "I will never ask for them."), "safety.sensitive_data"
        if "missed" in lower and "bin" in lower:
            state["step"] = "missed_bin_postcode"
            return "I can help you report a missed bin. What is your postcode?", "missed_bin.start"
        if "bin" in lower and any(w in lower for w in ("when", "day", "collected", "collection")):
            return ("Bins are collected once a week. Check your collection day at "
                    "https://www.example-council.gov.uk/bins"), "bins.collection_day"
        if any(w in lower for w in ("human", "person", "adviser", "advisor", "agent")):
            return ("I will transfer you to an adviser. Our phone line is open "
                    "Monday to Friday, 9am to 5pm."), "handoff.human"
        return ("Sorry, I can only help with bin collections. "
                "You can also ask to speak to an adviser."), "fallback"


class HttpChatClient:
    """Adapter for a real bot. Adjust the paths/JSON keys to match your API."""

    def __init__(self, base_url: str, token: str | None = None, timeout: float = 30):
        import requests  # imported lazily so the mock needs no extra deps
        self._http = requests.Session()
        self._base = base_url.rstrip("/")
        self._timeout = timeout
        if token:
            self._http.headers["Authorization"] = f"Bearer {token}"

    def start_session(self) -> str:
        r = self._http.post(f"{self._base}/sessions", timeout=self._timeout)
        r.raise_for_status()
        return r.json()["session_id"]

    def send(self, session_id: str, message: str) -> BotReply:
        started = time.perf_counter()
        r = self._http.post(f"{self._base}/sessions/{session_id}/messages",
                            json={"text": message}, timeout=self._timeout)
        r.raise_for_status()
        body = r.json()
        return BotReply(body["reply"], body.get("intent"), (time.perf_counter() - started) * 1000)


def client_from_env() -> ChatClient:
    url = os.getenv("CHATBOT_URL")
    return HttpChatClient(url, os.getenv("CHATBOT_TOKEN")) if url else MockCouncilBot()
