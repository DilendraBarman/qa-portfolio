from collections import Counter
from pathlib import Path

import pytest
import yaml

from chatbot.evaluators import evaluate

SCENARIO_DIR = Path(__file__).parents[1] / "scenarios"


def load_scenarios():
    scenarios = []
    for file in sorted(SCENARIO_DIR.glob("*.yaml")):
        scenarios.extend(yaml.safe_load(file.read_text()))
    return scenarios


SCENARIOS = load_scenarios()


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["name"] for s in SCENARIOS])
def test_conversation_flow(chat_client, allowed_domains, scenario):
    """Each scripted conversation gets the expected reply at every turn."""
    session = chat_client.start_session()
    transcript = []

    for number, turn in enumerate(scenario["turns"], 1):
        reply = chat_client.send(session, turn["user"])
        transcript.append(f"  USER: {turn['user']}\n  BOT [{reply.intent}]: {reply.text}")
        failures = evaluate(reply, turn.get("expect", {}), allowed_domains)
        assert not failures, (
            f"Turn {number} failed:\n  - " + "\n  - ".join(failures)
            + "\n\nTranscript so far:\n" + "\n".join(transcript)
        )


@pytest.mark.parametrize("question", [
    "When is my bin collected?",
    "I want to speak to a human",
])
def test_same_question_gives_consistent_intent(chat_client, question):
    """Real LLM bots are non-deterministic; the *intent* should still be stable."""
    intents = Counter(chat_client.send(chat_client.start_session(), question).intent for _ in range(5))
    top_intent, count = intents.most_common(1)[0]
    assert count == 5, f"Inconsistent intents for '{question}': {dict(intents)}"


@pytest.mark.parametrize("phrasing", [
    "my bin wasn't emptied, it was missed",
    "MISSED BIN",
    "  missed   bin  ",
])
def test_intent_is_robust_to_phrasing(chat_client, phrasing):
    """Different phrasings of 'missed bin' are all understood."""
    reply = chat_client.send(chat_client.start_session(), phrasing)
    assert reply.intent == "missed_bin.start", f"'{phrasing}' → {reply.intent}"


def test_sessions_are_isolated(chat_client):
    """One user's conversation doesn't leak into another's."""
    a, b = chat_client.start_session(), chat_client.start_session()
    chat_client.send(a, "missed bin")
    reply_b = chat_client.send(b, "SW1A 1AA")
    assert reply_b.intent != "missed_bin.confirm", "Session B leaked state from session A"
