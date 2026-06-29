# Build Sequence (Work Orders)

The repository is initialized with governance, docs, and scaffold stubs committed
directly to `main`. **Everything after initialization is a pull request.** Build in
the order below; each step is one reviewable PR with its own acceptance criteria.
Follow the work-order discipline and the report format in `AGENTS.md` (Sections 6,
7, 9).

Each PR must: start from fresh `main`, touch only related files, add the listed
tests, update the listed docs, and end with the required report.

---

## PR-1 — Skeleton boots; config fails closed; health/ready

**Goal.** The app starts, serves `/health` and `/ready`, and refuses to start with
no API key. No detection yet.

**Scope.** `src/app/config.py` (pydantic-settings; `API_KEY` required, no default),
`src/app/main.py` (app factory + lifespan placeholder), `src/app/api/health.py`.
A readiness flag that is `false` until a (future) model load; for this PR `/ready`
may report not-ready until PR-4 wires real warmup.

**Non-goals.** No auth on `/v1` yet, no model, no inference.

**Tests.** Config raises/exits when `API_KEY` is unset; `/health` → 200; `/ready`
→ 503 while not ready; app constructs without error when configured.

**Docs.** None beyond truthful README status.

**Acceptance.** `make run` serves; `make test` green for the above; `make docker-build`
succeeds.

---

## PR-2 — Fixed-key bearer auth on `/v1`

**Goal.** Protect `/v1/*` with the single fixed key, constant-time compared, OpenAI
error shape on failure.

**Scope.** `src/app/auth/bearer.py` (dependency using `hmac.compare_digest`), wire
it onto the `/v1` routers (even if those routers are still stubs).

**Non-goals.** No per-user keys; no auth on `/health` or `/ready`.

**Tests.** Missing header → 401; malformed header → 401; wrong key → 401; correct
key → passes; all 401 bodies match the OpenAI error envelope (`invalid_api_key`).

**Docs.** Confirm `docs/api-compatibility.md` error section matches.

**Acceptance.** Auth tests green; key never appears in logs or error bodies.

---

## PR-3 — Image intake and validation

**Goal.** Parse and validate the inbound image: base64 data URI only.

**Scope.** `src/app/images/decode.py` — parse `data:` URI, check MIME type
(jpeg/png/webp), enforce `MAX_IMAGE_BYTES` and `MAX_IMAGE_PIXELS`, decode to a
NumPy array via Pillow; reject `http(s)://` URLs and multiple/zero images.

**Non-goals.** No inference; no remote fetching ever.

**Tests.** Valid data URI decodes; malformed base64 → 400; oversize bytes → 400;
over-pixel-bound → 400; non-image / unsupported type → 400; remote URL → 400
(`image_url_not_allowed`); zero or multiple images → 400 (`invalid_image`).

**Docs.** Keep `docs/api-compatibility.md` request table and
`docs/architecture.md` error table consistent.

**Acceptance.** All validation branches covered and green.

---

## PR-4 — Detection engine (ONNX Runtime) + warmup wires `/ready`

**Goal.** Load the ONNX model, warm it up, run inference, and convert raw output to
detections. `/ready` becomes 200 only after successful warmup.

**Scope.** `src/app/detection/engine.py` (session, provider selection, warmup,
inference), `preprocess.py` (letterbox/resize, layout), `postprocess.py` (decode
YOLO26 NMS-free output, confidence threshold, rescale to original pixels, `xyxy`).
Wire warmup into `main.py` lifespan and the readiness flag.

**Non-goals.** No HTTP detection endpoint yet (PR-5); no GPU path.

**Tests.** Postprocess turns a small synthetic raw-output fixture into the expected
boxes (sanity, not mAP); engine warms up against a tiny ONNX fixture model;
`/ready` transitions 503 → 200 after warmup.

**Docs.** `docs/model-management.md` reflects the actual class-map and tensor wiring
chosen.

**Acceptance.** Engine + postprocess tests green; `/ready` reflects real warmup.

---

## PR-5 — `POST /v1/chat/completions`

**Goal.** The detection endpoint, OpenAI-compliant in and out.

**Scope.** `src/app/schemas/openai.py` (request/response models),
`src/app/schemas/detection.py` (payload), `src/app/api/chat_completions.py` (orchestrate
auth → parse → resolve model → decode → infer → respond). Build a standard
`chat.completion` with detection JSON in `choices[0].message.content`. Honor
`response_format`. Accept-and-ignore unsupported params. Apply `confidence`,
`max_detections`, `classes` extensions. Compute `usage` per policy. Unknown model →
404. Run inference off the event loop with a concurrency bound (`MAX_CONCURRENCY`),
returning `503 overloaded` past capacity.

**Non-goals.** No streaming yet (PR-7); no extra routes.

**Tests.** Compliant request → compliant `chat.completion`; `response_format:
json_object` → parseable JSON content; `usage` present and follows policy; ignored
params do not error; unknown `model` → 404 (`model_not_found`); over-capacity →
503 (`overloaded`); response validates against the OpenAI response schema.

**Docs.** `docs/api-reference.md` examples match the real payload;
`docs/api-compatibility.md` matrix matches behavior.

**Acceptance.** End-to-end detection works through the OpenAI surface; contract
tests green.

---

## PR-6 — `GET /v1/models`

**Goal.** List loadable model ids in the OpenAI list shape.

**Scope.** `src/app/api/models.py`; discover weights in `MODEL_DIR`; map filenames
to ids; ensure ids match what `chat/completions` accepts.

**Tests.** Returns `{"object":"list","data":[...]}`; ids correspond to loadable
weights; consistent with the `model` field handling in PR-5.

**Docs.** `docs/api-reference.md` models section.

**Acceptance.** Models endpoint green and consistent with model resolution.

---

## PR-7 — Streaming (`stream: true`)

**Goal.** Minimal valid SSE: one content chunk then `data: [DONE]`.

**Scope.** Streaming branch in `chat_completions.py`; emit a single
`chat.completion.chunk` with the full detection JSON in `delta.content`, then a
terminal chunk with `finish_reason: stop`, then `[DONE]`.

**Tests.** `stream: true` yields SSE framing; first chunk carries the JSON; stream
terminates with `[DONE]`; an OpenAI streaming client can consume it.

**Docs.** `docs/api-compatibility.md` streaming section matches.

**Acceptance.** Streaming consumable by a stock OpenAI client.

---

## PR-8 — Deployment hardening & runbook finalization

**Goal.** Make the container production-shaped (for its scope) and the runbook true.

**Scope.** Finalize `Dockerfile` (non-root, slim), `docker-compose.yml` healthcheck
on `/ready` with adequate `start_period`, thread/concurrency env wiring, structured
logging that never emits the key or raw images. Validate `docs/deployment.md`
against reality.

**Tests.** Healthcheck script hits `/ready`; a smoke test (`scripts/smoke_request.py`)
runs against the running container; logs are checked to be secret-free.

**Docs.** `docs/deployment.md`, `README.md` quick start verified end to end.

**Acceptance.** `make docker-up` yields a service that passes its healthcheck and
serves a real detection via the OpenAI SDK.

---

## After PR-8

Candidate follow-ups (each its own ADR + PR, none assumed): OpenVINO path
hardening, additional input MIME types, per-class confidence, structured request
logging/metrics (note: metrics are currently out of scope — see `docs/non-goals.md`).
Do not start these without a recorded decision.
