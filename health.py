"""The detection payload placed inside the assistant message content.

Canonical schema for what clients parse out of choices[0].message.content:

    {
      "detections": [
        {"label": "person", "class_id": 0, "score": 0.94,
         "bbox": {"x1": .., "y1": .., "x2": .., "y2": ..}}
      ],
      "image": {"width": <int>, "height": <int>},
      "model": "<model id>"
    }

bbox is ABSOLUTE PIXELS in the original image space, format xyxy (top-left,
bottom-right), origin top-left. score in [0,1]. If field names or box format change
here, update docs/api-reference.md in the same PR.

Implemented in: PR-5. See docs/build-sequence.md.
"""

from __future__ import annotations

# PR-5: define BBox, Detection, ImageInfo, DetectionPayload here.
