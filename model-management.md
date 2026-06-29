# OpenAI Compatibility Matrix

This document is the **contract** for how the service behaves relative to the
OpenAI Chat Completions API. When request/response handling changes, this file
changes with it (`AGENTS.md` Section 8).

## Principle

OpenAI has no object-detection endpoint. Compatibility means: the service speaks
`POST /v1/chat/completions` (plus `GET /v1/models`) with shapes that match
OpenAI's, and an **unmodified OpenAI client** can call it by changing only
`base_url` and `api_key`. Detections are delivered inside the standard response —
in `choices[0].message.content` — never in invented top-level fields.

## Endpoints implemented

| OpenAI endpoint | Implemented | Notes |
|---|---|---|
| `POST /v1/chat/completions` | Yes | Carries the detection workload |
| `GET /v1/models` | Yes | Lists available YOLO model ids |
| Everything else (embeddings, images, audio, files, batch, assistants, responses) | No | Out of scope; see `docs/non-goals.md` |

## Request fields — `POST /v1/chat/completions`

Legend: **Used** = affects behavior · **Accepted-ignored** = permitted, no effect,
never errors · **Extension** = non-standard field this service understands ·
**Rejected** = causes a 4xx.

| Field | Status | Behavior |
|---|---|---|
| `model` | **Used** | Selects the loaded weights. Unknown id → 404 `model_not_found`. Must be one of `GET /v1/models`. |
| `messages` | **Used** | Must contain exactly one `image_url` content part across the user message(s). |
| `messages[].content[].type:"image_url"` | **Used** | The image source. |
| `image_url.url` | **Used** | Must be a `data:image/...;base64,...` URI. `http(s)://` URLs are **Rejected** (400 `image_url_not_allowed`). |
| `image_url.detail` | **Accepted-ignored** | No tiling is performed. |
| `messages[].content[].type:"text"` | **Accepted-ignored** | Text instructions do not change detection in this release (natural-language class filtering is a non-goal). |
| `response_format` | **Used** | `{"type":"json_object"}` and `{"type":"json_schema", ...}` cause the content to be strict JSON. Absent ⇒ content is still JSON (the detection payload) for consistency. |
| `stream` | **Used** | `true` ⇒ Server-Sent Events: one chunk then `[DONE]` (see Streaming). |
| `temperature`, `top_p`, `n`, `stop`, `presence_penalty`, `frequency_penalty`, `logit_bias`, `logprobs`, `top_logprobs`, `seed`, `max_tokens`, `max_completion_tokens`, `tools`, `tool_choice`, `functions`, `function_call`, `user`, `metadata` | **Accepted-ignored** | Permitted for drop-in compatibility; they do not alter detection and never cause an error. |
| `confidence` (extension) | **Extension** | Float in `[0,1]`. Score threshold for this request. Defaults to `DEFAULT_CONFIDENCE`. |
| `max_detections` (extension) | **Extension** | Integer cap on returned boxes. Defaults to `MAX_DETECTIONS`. |
| `classes` (extension) | **Extension** | Array of class ids or names to keep; others dropped. Default: all classes. |

**Passing extension fields with the OpenAI SDK.** The official SDKs forward unknown
parameters via `extra_body`:

```python
client.chat.completions.create(
    model="yolo26n",
    messages=[...],
    response_format={"type": "json_object"},
    extra_body={"confidence": 0.4, "max_detections": 100, "classes": ["person", "car"]},
)
```

Extensions are optional; a stock client that never sets them works unchanged.

## Response — non-streaming

A standard `chat.completion` object:

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "created": 1751200000,
  "model": "yolo26n",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "{\"detections\":[...],\"image\":{\"width\":1280,\"height\":720},\"model\":\"yolo26n\"}"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 85, "completion_tokens": 42, "total_tokens": 127 }
}
```

`content` is a JSON **string** (as OpenAI requires `content` to be a string). Parse
it to obtain the detection payload defined in `docs/api-reference.md` and
`src/app/schemas/detection.py`.

## Response — streaming (`stream: true`)

Server-Sent Events. Minimal but valid:

```
data: {"id":"chatcmpl-...","object":"chat.completion.chunk","created":1751200000,"model":"yolo26n","choices":[{"index":0,"delta":{"role":"assistant","content":"{...detections json...}"},"finish_reason":null}]}

data: {"id":"chatcmpl-...","object":"chat.completion.chunk","created":1751200000,"model":"yolo26n","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}

data: [DONE]

```

The full detection JSON is delivered in a single content delta. The service does
not stream partial detections. This is sufficient for OpenAI streaming clients,
which accumulate deltas and stop on `[DONE]`.

## Usage policy (nominal / heuristic — not billing-grade)

A detector has no natural notion of text tokens, but OpenAI clients expect a
`usage` object. The policy is **documented and nominal**, never silently zero:

- `prompt_tokens` = a fixed nominal image cost, configurable via
  `USAGE_PROMPT_TOKENS` (default `85`, echoing OpenAI's low-detail image cost as a
  familiar constant).
- `completion_tokens` = an approximate token count of the serialized detection
  JSON (heuristic, ~`len(content) / 4`).
- `total_tokens` = `prompt_tokens + completion_tokens`.

These numbers exist for client compatibility and rough observability. They are
**not** a billing or accounting signal and must be documented as such wherever they
surface.

## `GET /v1/models`

```json
{
  "object": "list",
  "data": [
    { "id": "yolo26n", "object": "model", "created": 1751200000, "owned_by": "local" }
  ]
}
```

One entry per loadable weights file in `MODEL_DIR`. Ids are the model names clients
pass in `model`.

## Errors

OpenAI error envelope, always:

```json
{ "error": { "message": "human-readable", "type": "invalid_request_error", "param": "messages", "code": "invalid_image" } }
```

The status/type/code table is in `docs/architecture.md` Section 5. Keep that table
and this document consistent.

## Compatibility caveats (state these plainly to users)

- The model field selects a **detector**, not a chat model; text generation is not
  performed.
- `usage` is nominal (see above).
- Only one image per request is supported.
- `tools`/function-calling fields are accepted but inert; the service does not call
  tools.
- Streaming returns the whole result in one chunk.

These caveats are not bugs; they are the consequence of mapping a detection
workload onto a chat API, and they must be documented rather than hidden.
