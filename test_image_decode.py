"""GET /v1/models — list loadable model ids in the OpenAI list shape.

Bearer-authenticated. One entry per ONNX file discovered in MODEL_DIR; ids must
match what /v1/chat/completions accepts in its `model` field.

Implemented in: PR-6. See docs/api-compatibility.md and docs/api-reference.md.
"""

from __future__ import annotations

# PR-6: define `router = APIRouter()` with GET /v1/models behind the bearer dep.
