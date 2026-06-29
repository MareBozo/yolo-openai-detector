"""Typed application settings, loaded from the environment.

Responsibility: parse and validate configuration; FAIL CLOSED when no API key is
set (the app must refuse to start). See .env.example for the full variable list and
docs/architecture.md Section 6.

Implemented in: PR-1 (docs/build-sequence.md).

Intended shape (pydantic-settings BaseSettings):

    API_KEY: str                      # REQUIRED, no default; empty => refuse to start
    MODEL_DIR: str = "models"
    DEFAULT_MODEL: str = "yolo26n"
    INFERENCE_PROVIDER: str = "onnxruntime"   # or "openvino" (x86)
    MAX_IMAGE_BYTES: int = 10_485_760
    MAX_IMAGE_PIXELS: int = 50_000_000
    DEFAULT_CONFIDENCE: float = 0.25
    MAX_DETECTIONS: int = 300
    USAGE_PROMPT_TOKENS: int = 85
    MAX_CONCURRENCY: int = 2
    ONNXRUNTIME_INTRA_OP_THREADS: int = 0
    ONNXRUNTIME_INTER_OP_THREADS: int = 1
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "info"

The loader MUST reject an empty/missing API_KEY at startup. Never log the key.
"""

from __future__ import annotations


def get_settings() -> "object":
    """Return validated settings; raise/exit if the configuration is invalid.

    Must fail closed when API_KEY is unset or empty.
    """
    raise NotImplementedError("Implement in PR-1; see docs/build-sequence.md")
