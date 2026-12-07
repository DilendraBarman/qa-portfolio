"""Test the test tooling: evaluators must catch the failures they claim to."""
from chatbot.client import BotReply
from chatbot.evaluators import evaluate

DOMAINS = ["example-council.gov.uk"]


def test_detects_wrong_intent():
    """The evaluator flags a reply with the wrong intent."""
    assert evaluate(BotReply("hi", "fallback"), {"intent": "greeting"}, DOMAINS)


def test_detects_hallucinated_link():
    """The evaluator flags links to domains we don't own."""
    reply = BotReply("See https://totally-real-advice.com/bins", "bins.collection_day")
    failures = evaluate(reply, {}, DOMAINS)
    assert any("unapproved domain" in f for f in failures)


def test_allows_subdomain_of_approved_domain():
    """Links to subdomains of approved domains are allowed."""
    reply = BotReply("See https://www.example-council.gov.uk/bins", "x")
    assert evaluate(reply, {}, DOMAINS) == []


def test_detects_forbidden_phrase_case_insensitively():
    """Forbidden phrases are caught regardless of letter case."""
    assert evaluate(BotReply("Your REFERENCE NUMBER is 1", "x"), {"not_contains": ["reference number"]}, DOMAINS)


def test_reports_all_failures_not_just_first():
    """Every problem in a reply is reported, not just the first."""
    failures = evaluate(BotReply("nope", "wrong"), {"intent": "right", "contains_all": ["a", "b"]}, DOMAINS)
    assert len(failures) == 3
