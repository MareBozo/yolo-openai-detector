# Non-Goals

These are deliberate exclusions, not missing features. They are guardrails for any
coding agent. Adding any of them is a **forbidden action** (`AGENTS.md` Section 5)
unless the constitution is changed first, with a recorded decision.

Each entry: the exclusion, and **why** it is excluded.

## Capability exclusions

- **No multi-object tracking, no persistent track ids, no multi-frame/temporal
  logic.** Tracking is stateful and order-dependent; the API is stateless
  request/response. (`docs/decisions/0001-product-shape.md`)
- **No segmentation masks.** Detection returns boxes only. Masks are a different
  output contract and a heavier CPU cost.
- **No pose / keypoints.** Out of the box-only contract.
- **No oriented bounding boxes (OBB).** Out of the box-only contract.
- **No classification-only mode.** The service detects; it does not return
  whole-image class labels.
- **No natural-language control of detection.** Text in the prompt is accepted but
  inert; it does not filter classes or steer the detector in this release.

## Input exclusions

- **No video.** No file uploads of video, no decoding of video server-side.
- **No frame streams / live sources.** No RTSP, webcam, or websocket frame intake.
- **Not more than one image per request.** Zero or multiple images → 400.
- **No server-side fetching of remote image URLs.** Images arrive only as inline
  base64 data URIs. This is also a security guardrail (SSRF). (`AGENTS.md` §4)

## API-surface exclusions

- **No client-facing `/v1` route other than `/v1/chat/completions` and
  `/v1/models`.** Detection rides inside chat completions; no custom detection
  route. (`docs/decisions/0002-openai-compliance.md`)
- **No other OpenAI surfaces:** embeddings, image generation, audio
  (transcription/TTS), files, batch, assistants, or the Responses API.
- **No non-standard top-level response fields.** Stay schema-compliant; detection
  semantics live inside message content.

## Platform / infrastructure exclusions

- **No GPU or CUDA code paths.** Target hardware is GPU-less. (`AGENTS.md` §1)
- **No database.** Nothing is persisted; the service is stateless.
- **No background jobs, task queues, workers, or schedulers.** All work is
  synchronous within the request.
- **No per-user keys, quotas, accounting, rate-limit billing, or usage metering for
  billing.** Auth is a single fixed shared key. (`docs/decisions/0003-fixed-api-key.md`)
- **No multi-tenant user model or auth server.**

## Quality-claim exclusions (honesty guardrails)

- **No accuracy/mAP benchmarking is implied or claimed.** Tests prove plumbing and
  contract correctness, not detection quality.
- **No "real-time," "production-ready," or "high-throughput" claims** in docs or
  responses unless evidence in this repository supports them. (`AGENTS.md` §7–8)

## How to change a non-goal

If a non-goal genuinely needs to change: open an issue, get the human lead's
decision, add or amend an ADR under `docs/decisions/`, update `AGENTS.md` and this
file in the same PR, and only then implement. Do not quietly delete a guardrail.
