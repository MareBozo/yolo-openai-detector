"""Pydantic models matching the OpenAI Chat Completions envelope.

Responsibility: define request models (messages with text/image_url content parts,
model, response_format, stream, the accepted-and-ignored sampling fields, and the
extension fields confidence/max_detections/classes) and response models
(chat.completion, choices, message, usage, and the streaming chat.completion.chunk).
Plus the OpenAI error envelope {"error": {message, type, param, code}}.

Shapes MUST match docs/api-compatibility.md and docs/api-reference.md exactly.
Detections live inside `choices[0].message.content` as a JSON string, never as new
top-level fields.

Implemented in: PR-5. See docs/build-sequence.md.
"""

from __future__ import annotations

# PR-5: define ChatCompletionRequest, ChatCompletionResponse, Choice, Message,
# Usage, ChatCompletionChunk, and ErrorEnvelope here.
