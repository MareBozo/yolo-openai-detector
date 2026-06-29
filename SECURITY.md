"""Shared pytest fixtures.

These are scaffolding. Flesh them out alongside the PRs in docs/build-sequence.md.
Tests in this suite are marked skipped until their PR implements the behavior;
honesty rule (AGENTS.md Section 7): a skipped test is UNKNOWN, not passing.
"""

from __future__ import annotations

import os

import pytest

TEST_API_KEY = "test-key-0123456789abcdef"


@pytest.fixture()
def api_key(monkeypatch: "pytest.MonkeyPatch") -> str:
    """Set a known API key in the environment for the duration of a test."""
    monkeypatch.setenv("API_KEY", TEST_API_KEY)
    return TEST_API_KEY


@pytest.fixture()
def client(api_key: str):  # noqa: ANN201 - return type is a TestClient once implemented
    """A FastAPI TestClient bound to a configured app.

    PR-1: build the app via app.main.create_app() and wrap it in starlette/fastapi
    TestClient. Until then this fixture is unused (dependent tests are skipped).
    """
    raise NotImplementedError("Provide a TestClient in PR-1; see docs/build-sequence.md")


@pytest.fixture()
def auth_headers(api_key: str) -> dict[str, str]:
    """Authorization header carrying the valid test key."""
    return {"Authorization": f"Bearer {api_key}"}


@pytest.fixture()
def tiny_data_uri() -> str:
    """A minimal valid PNG as a base64 data URI (1x1 pixel).

    PR-3 tests use real fixtures from tests/fixtures/. This inline value keeps the
    fixture import-safe without binary assets in the repo.
    """
    # 1x1 transparent PNG.
    return (
        "data:image/png;base64,"
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    )
