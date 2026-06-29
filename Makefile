"""Detection engine + postprocessing. PR-4. See docs/build-sequence.md."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.skip(reason="scaffold: implement in PR-4")


def test_postprocess_decodes_known_raw_output() -> None:
    """A synthetic raw output decodes to the expected boxes (sanity, not mAP)."""


def test_boxes_rescaled_to_original_pixels_xyxy() -> None:
    """Boxes map from letterboxed input back to original-image xyxy pixels."""


def test_confidence_threshold_filters() -> None:
    """Detections below the confidence threshold are dropped."""


def test_max_detections_caps_results() -> None:
    """No more than max_detections boxes are returned."""


def test_engine_warmup_succeeds_on_fixture_model() -> None:
    """The engine warms up against a tiny ONNX fixture model."""
