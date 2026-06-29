# API Reference

Concrete request/response shapes for each endpoint. The compatibility rules (what
is ignored/extended) live in `docs/api-compatibility.md`; this file shows exact
payloads.

Base URL in examples: `http://127.0.0.1:8000`. All `/v1/*` routes require
`Authorization: Bearer <API_KEY>`.

---

## POST /v1/chat/completions

Runs detection on one image and returns a standard chat completion whose message
content is the detection payload as JSON.

### Request

```http
POST /v1/chat/completions HTTP/1.1
Authorization: Bearer YOUR_FIXED_KEY
Content-Type: application/json
```

```json
{
  "model": "yolo26n",
  "messages": [
    {
      "role": "user",
      "content": [
        { "type": "text", "text": "Detect objects." },
        { "type": "image_url", "image_url": { "url": "data:image/jpeg;base64,/9j/4AAQ..." } }
      ]
    }
  ],
  "response_format": { "type": "json_object" }
}
```

Optional per-request extensions (via `extra_body` in the SDK):
`confidence` (float 0–1), `max_detections` (int), `classes` (array of ids/names).

### Response `200`

```json
{
  "id": "chatcmpl-7Qd...",
  "object": "chat.completion",
  "created": 1751200000,
  "model": "yolo26n",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "{\"detections\":[{\"label\":\"person\",\"class_id\":0,\"score\":0.94,\"bbox\":{\"x1\":34.0,\"y1\":51.2,\"x2\":210.7,\"y2\":612.9}},{\"label\":\"car\",\"class_id\":2,\"score\":0.88,\"bbox\":{\"x1\":640.0,\"y1\":300.0,\"x2\":910.5,\"y2\":520.1}}],\"image\":{\"width\":1280,\"height\":720},\"model\":\"yolo26n\"}"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 85, "completion_tokens": 73, "total_tokens": 158 }
}
```

### Detection payload (the parsed `content`)

```json
{
  "detections": [
    {
      "label": "person",
      "class_id": 0,
      "score": 0.94,
      "bbox": { "x1": 34.0, "y1": 51.2, "x2": 210.7, "y2": 612.9 }
    }
  ],
  "image": { "width": 1280, "height": 720 },
  "model": "yolo26n"
}
```

- `bbox` is **absolute pixels** in the original image's coordinate space, format
  `xyxy` (top-left `x1,y1`, bottom-right `x2,y2`). Origin is the top-left corner.
- `score` is the confidence in `[0,1]`.
- `class_id` is the model's class index; `label` is its human-readable name.
- `image.width/height` are the original decoded dimensions, so clients can rescale.

The authoritative schema is `src/app/schemas/detection.py`. If the field names or
box format change there, update this section in the same PR.

### Errors

OpenAI error envelope; see `docs/architecture.md` Section 5 for the full table.
Examples:

```json
{ "error": { "message": "Missing or invalid API key.", "type": "invalid_request_error", "param": null, "code": "invalid_api_key" } }
```

```json
{ "error": { "message": "Exactly one image is required per request.", "type": "invalid_request_error", "param": "messages", "code": "invalid_image" } }
```

```json
{ "error": { "message": "Remote image URLs are not supported; send a base64 data URI.", "type": "invalid_request_error", "param": "messages", "code": "image_url_not_allowed" } }
```

---

## GET /v1/models

```http
GET /v1/models HTTP/1.1
Authorization: Bearer YOUR_FIXED_KEY
```

### Response `200`

```json
{
  "object": "list",
  "data": [
    { "id": "yolo26n", "object": "model", "created": 1751200000, "owned_by": "local" }
  ]
}
```

---

## GET /health

Liveness. No auth. Never touches the model.

```http
GET /health HTTP/1.1
```

### Response `200`

```json
{ "status": "ok" }
```

---

## GET /ready

Readiness. No auth. Returns `200` only after the model is loaded and a warmup
inference has succeeded; `503` until then.

```http
GET /ready HTTP/1.1
```

### Response `200`

```json
{ "status": "ready", "model": "yolo26n", "version": "0.1.0" }
```

### Response `503` (still warming up)

```json
{ "status": "not_ready" }
```

Point container/orchestrator readiness probes and any load balancer at `/ready`,
and the liveness probe at `/health`. See `docs/deployment.md`.
