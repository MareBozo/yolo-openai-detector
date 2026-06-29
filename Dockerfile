"""POST /v1/chat/completions contract. PR-5 (and PR-7 streaming). See docs/build-sequence.md."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.skip(reason="scaffold: implement in PR-5 / PR-7")


def test_compliant_request_returns_chat_completion() -> None:
    """A valid request returns a schema-compliant chat.completion object."""


def test_detections_are_json_in_message_content() -> None:
    """choices[0].message.content parses to the detection payload schema."""


def test_response_format_json_object_yields_parseable_json() -> None:
    """response_format {"type":"json_object"} produces strictly parseable content."""


def test_usage_object_present_and_follows_policy() -> None:
    """usage is present; values follow the documented nominal policy (never silently 0)."""


def test_unsupported_params_are_ignored_not_errored() -> None:
    """temperature/top_p/n/tools/etc. are accepted and ignored, never error."""


def test_unknown_model_returns_404() -> None:
    """An unknown model id returns 404 model_not_found in OpenAI error shape."""


def test_over_capacity_returns_503_overloaded() -> None:
    """Beyond MAX_CONCURRENCY the endpoint returns 503 overloaded."""


def test_extension_params_applied() -> None:
    """confidence / max_detections / classes (via extra_body) affect results."""


def test_streaming_emits_single_chunk_then_done() -> None:
    """stream:true yields one content chunk then data: [DONE] (PR-7)."""
