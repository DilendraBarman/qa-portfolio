import pytest

from chatbot.client import client_from_env


@pytest.fixture
def chat_client():
    """Mock by default; set CHATBOT_URL (and CHATBOT_TOKEN) to test a real bot."""
    return client_from_env()


@pytest.fixture(scope="session")
def allowed_domains():
    return ["example-council.gov.uk", "gov.uk"]
