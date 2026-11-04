import os

import pytest

# Agent construction validates that an OpenAI key is configured. Unit tests do
# not make network requests, so use a non-secret placeholder unless the caller
# supplied a real key.
os.environ.setdefault("OPENAI_API_KEY", "test-key")


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"
