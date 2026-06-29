# Architecture

This note is the durable architectural decision record for the service. It is
binding; `AGENTS.md` Section 3 summarizes it.

## 1. Goal and shape

A synchronous HTTP service that runs single-image object detection on CPU and
exposes it through the OpenAI Chat Completions API. One process, one model loaded
in memory, no external state stores.

## 2. Components

```
                         ┌──────────────────────────────────────────┐
 OpenAI client  ──HTTP──▶│  FastAPI app (src/app/main.py)            │
 (unmodified SDK)        │                                            │
                         │  ┌───────────┐   ┌────────────────────┐   │
                         │  │  auth     │──▶│  api routers        │   │
                         │  │  bearer   │   │  - chat_completions │   │
                         │  └───────────┘   │  - models           │   │
                         │                  │  - health/ready     │   │
                         │                  └─────────┬──────────┘   │
                         │                            │              │
                         │  ┌──────────┐   ┌──────────▼──────────┐   │
                         │  │ images   │──▶│  detection engine    │   │
                         │  │ decode/  │   │  (ONNX Runtime, CPU) │   │
                         │  │ validate │   │  preprocess→infer→   │   │
                         │  └──────────┘   │  postprocess         │   │
                         │                 └──────────┬───────────┘   │
                         │                            │               │
                         │                  ┌─────────▼──────────┐    │
                         │                  │ schemas (Pydantic) │    │
                         │                  │ OpenAI + detection │    │
                         │                  └────────────────────┘    │
                         └──────────────────────────────────────────┘
                                            │
                                   models/<weights>.onnx
                                   (loaded once at startup)
```

- **`src/app/main.py`** — application factory and lifespan. On startup it loads the
  ONNX model and runs one warmup inference, then flips readiness to true. On
  shutdown it releases the session.
- **`src/app/config.py`** — typed settings from environment (pydantic-settings).
  Validates at construction and **fails closed** if no API key is set.
- **`src/app/auth/bearer.py`** — a FastAPI dependency that extracts the bearer
  token and compares it to the configured key in constant time.
- **`src/app/api/chat_completions.py`** — the detection endpoint, dressed as
  `POST /v1/chat/completions`.
- **`src/app/api/models.py`** — `GET /v1/models`.
- **`src/app/api/health.py`** — `GET /health` and `GET /ready`.
- **`src/app/images/decode.py`** — parse the `data:` URI, validate MIME type, byte
  size and pixel bounds, decode to an array; reject remote URLs and extra images.
- **`src/app/detection/preprocess.py`** — letterbox/resize and tensor layout.
- **`src/app/detection/engine.py`** — ONNX Runtime session management, warmup, and
  the inference call. Selects the CPU provider (or OpenVINO on x86 when configured).
- **`src/app/detection/postprocess.py`** — convert raw model output into detections.
  YOLO26 is NMS-free/end-to-end, so postprocessing is primarily decoding,
  confidence thresholding, and coordinate rescaling back to original image space.
- **`src/app/schemas/openai.py`** — request/response Pydantic models matching the
  OpenAI envelope.
- **`src/app/schemas/detection.py`** — the detection payload placed inside message
  content.

## 3. Request lifecycle (`POST /v1/chat/completions`)

1. **Auth.** Validate `Authorization: Bearer <key>` in constant time → 401 (OpenAI
   error shape) on failure.
2. **Parse.** Validate the body against the OpenAI request schema. Extract the
   single `image_url`. Zero or multiple images → 400. A non-data-URI (e.g. an
   `http(s)://` URL) → 400.
3. **Model resolution.** Map the `model` field to a loaded weights id. Unknown
   model → 404 (`model_not_found`).
4. **Image intake.** Decode and validate the base64 payload (type, byte size,
   pixel bound). Failures → 400.
5. **Inference.** Preprocess → ONNX Runtime CPU inference → postprocess to
   detections, applying the confidence threshold and `max_detections` cap.
6. **Respond.** Serialize detections to JSON, place that JSON string in
   `choices[0].message.content`, attach a `usage` object per policy, and return a
   standard `chat.completion`. If `stream: true`, emit one chunk then `[DONE]`.

## 4. Concurrency on CPU

CPU inference is the bottleneck, not request parsing. The design assumption:

- A single Uvicorn worker holds one ONNX Runtime session.
- ONNX Runtime intra-op / inter-op thread counts are configurable
  (`ONNXRUNTIME_INTRA_OP_THREADS`, `ONNXRUNTIME_INTER_OP_THREADS`).
- Concurrent inference requests are bounded by a semaphore (`MAX_CONCURRENCY`) so
  that a burst cannot oversubscribe the CPU and collapse latency for everyone.
  Requests beyond the bound wait briefly; if the wait would be excessive, return a
  503 in OpenAI error shape rather than queueing unboundedly.
- Inference runs in a worker thread (e.g. `run_in_threadpool`) so the event loop
  stays responsive for `/health` and `/ready`.

Horizontal scaling is "run more containers behind a load balancer," each pointing
its readiness probe at `/ready`. There is no shared state to coordinate.

## 5. Error taxonomy

All errors use the OpenAI envelope:
`{"error": {"message", "type", "param", "code"}}`.

| Condition | HTTP | `type` | `code` |
|---|---|---|---|
| Missing/invalid bearer key | 401 | `invalid_request_error` | `invalid_api_key` |
| Body fails schema validation | 400 | `invalid_request_error` | `invalid_request` |
| Zero or multiple images | 400 | `invalid_request_error` | `invalid_image` |
| Remote image URL supplied | 400 | `invalid_request_error` | `image_url_not_allowed` |
| Malformed base64 / undecodable | 400 | `invalid_request_error` | `invalid_image` |
| Image too large (bytes/pixels) | 400 | `invalid_request_error` | `image_too_large` |
| Unknown `model` | 404 | `invalid_request_error` | `model_not_found` |
| Over concurrency capacity | 503 | `server_error` | `overloaded` |
| Model not ready | 503 | `server_error` | `model_not_ready` |
| Unexpected internal failure | 500 | `server_error` | `internal_error` |

The exact `code` strings are part of the contract documented in
`docs/api-compatibility.md`; keep the two in sync.

## 6. Configuration surface

See `.env.example` for the full list with defaults. Key items:

- `API_KEY` — required; no default; absence ⇒ refuse to start.
- `MODEL_DIR`, `DEFAULT_MODEL` — where ONNX weights live and which id is default.
- `INFERENCE_PROVIDER` — `onnxruntime` (default) or `openvino`.
- `MAX_IMAGE_BYTES`, `MAX_IMAGE_PIXELS` — input guards.
- `DEFAULT_CONFIDENCE`, `MAX_DETECTIONS` — detection defaults/caps.
- `MAX_CONCURRENCY`, `ONNXRUNTIME_INTRA_OP_THREADS`, `ONNXRUNTIME_INTER_OP_THREADS`.
- `HOST`, `PORT`, `LOG_LEVEL`.

## 7. Test strategy

Tests are evidence, not decoration. The suite mirrors the layers above.

- **Unit, fast, no model:** config fail-closed, auth comparison, image validation
  branches, postprocess decoding against a small synthetic raw-output fixture,
  response/usage shaping.
- **Integration, with a tiny ONNX model fixture:** end-to-end
  `POST /v1/chat/completions` returning a compliant response; `/ready` transitions
  503 → 200 after warmup; `/v1/models` listing.
- **Contract:** responses validate against the OpenAI response schema; error bodies
  validate against the OpenAI error schema.

Report results with the passed/failed/skipped/not-run/blocked/out-of-scope
distinction required by `AGENTS.md` Section 7. A skipped test is unknown, not
green. Accuracy benchmarking of the detector is explicitly **out of scope**; tests
prove plumbing and contract correctness, not mAP.

## 8. What this architecture deliberately omits

No database, cache, queue, broker, scheduler, or session store. No auth server or
user model. No GPU path. No remote image fetching. These omissions are the point;
adding any of them is a forbidden action under `AGENTS.md` Section 5 unless the
constitution is changed first.
