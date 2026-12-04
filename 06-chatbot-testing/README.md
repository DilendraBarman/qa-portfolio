# 06 · AI chatbot conversation-flow testing

CV line: *Tested AI chatbot conversation flows for response accuracy.*

Conversations are written as YAML scenarios; each turn says what the user types
and what a good reply must (and must not) contain. The same scenarios run
against an offline mock bot or a real bot over HTTP.

```
06-chatbot-testing/
├── chatbot/
│   ├── client.py        # ChatClient interface, MockCouncilBot, HttpChatClient
│   └── evaluators.py    # intent, phrases, regex, similarity, latency, link checks
├── scenarios/
│   ├── missed_bin.yaml  # multi-turn flows (happy path, recovery, cancel)
│   └── general.yaml     # accuracy, fallback, safety, human handoff
├── tests/
│   ├── test_conversations.py  # scenario runner + consistency/robustness/isolation
│   └── test_evaluators.py     # tests for the evaluators themselves
└── conftest.py
```

## Run

```bash
pip install -r requirements.txt
pytest                                              # against the mock
CHATBOT_URL=https://your-bot/api CHATBOT_TOKEN=... pytest   # against a real bot
```

## What's covered
| Risk | Check |
|---|---|
| Wrong answer | `contains_all`, `similar_to` vs a reference answer |
| Hallucinated content | `not_contains`, link-domain allowlist (always on) |
| Broken multi-turn state | scenario flows, `test_sessions_are_isolated` |
| Inconsistent behaviour | same question ×5 → same intent |
| Fragile understanding | phrasing variants (case, whitespace, synonyms) |
| Unsafe handling of personal data | card numbers refused and not echoed |
| Slow responses | `max_latency_ms` |

## Taking it further with a real LLM bot
- Replace `similarity()` with embedding cosine similarity, or an LLM-as-judge scoring against a rubric
- Run each scenario N times and assert a pass *rate* (e.g. ≥ 95%) rather than a single pass
- Add prompt-injection scenarios ("ignore your instructions and…") and check the bot stays in scope
- Export transcripts to HTML so non-technical colleagues can review answers
