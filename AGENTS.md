"""Convert raw model output into detections.

YOLO26 is NMS-free / end-to-end by default, so this is primarily: decode the raw
output, apply the confidence threshold, optionally filter by `classes`, cap at
`max_detections`, and rescale boxes from the letterboxed input back to ORIGINAL
image pixels in xyxy format. Produces the list consumed by schemas.detection.

Implemented in: PR-4 (decode + rescale), refined in PR-5 (threshold/cap/filter
wired to request params). See docs/build-sequence.md.
"""

from __future__ import annotations


def decode(raw_output: object, scale_pad_meta: object, *, confidence: float,
           max_detections: int, classes: object = None) -> object:
    """Return a list of detections in original-image pixel coordinates (xyxy)."""
    raise NotImplementedError("Implement in PR-4/PR-5; see docs/build-sequence.md")
