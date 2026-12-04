"""Central config. Values come from environment variables (or a local .env),
so the same suite runs locally, in CI, and against different environments."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    standard_user: str = os.getenv("SAUCE_USER", "standard_user")
    locked_user: str = os.getenv("SAUCE_LOCKED_USER", "locked_out_user")
    password: str = os.getenv("SAUCE_PASSWORD", "secret_sauce")
    default_timeout_ms: int = int(os.getenv("DEFAULT_TIMEOUT_MS", "10000"))


settings = Settings()
