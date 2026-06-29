"""Parse and validate the inbound image.

Responsibility: accept ONLY a base64 data URI (data:image/<type>;base64,<...>),
validate the MIME type (jpeg/png/webp), enforce MAX_IMAGE_BYTES and
MAX_IMAGE_PIXELS (decompression-bomb guard), and decode to a NumPy array via
Pillow. REJECT http(s):// URLs (no server-side fetching; SSRF guard) and reject
zero or multiple images. All failures raise the OpenAI error envelope with HTTP 400
and the appropriate code (invalid_image / image_url_not_allowed / image_too_large;
see docs/architecture.md Section 5).

Implemented in: PR-3. See docs/build-sequence.md.
"""

from __future__ import annotations


def decode_data_uri(url: str, *, max_bytes: int, max_pixels: int) -> object:
    """Validate and decode a base64 data URI to an image array; raise 400 on failure.

    Must reject remote URLs outright (no network fetch ever).
    """
    raise NotImplementedError("Implement in PR-3; see docs/build-sequence.md")
