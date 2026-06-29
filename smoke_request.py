# ADR 0001 — Product shape: single-image detection, stateless

- **Status:** Accepted
- **Date:** 2026-06-29

## Context

The need is object detection on GPU-less machines, reachable over a network by
OpenAI-style clients with one shared credential. "Object tracking" was discussed,
but tracking is stateful and order-dependent, while the desired API (OpenAI
Chat Completions) is stateless request/response.

## Decision

The first release is **single-shot, per-image object detection**, fully stateless.
Output is bounding boxes only: label, class id, score, box. Exactly one image per
request. No tracking, ids, multi-frame logic, segmentation, pose, or oriented
boxes.

## Consequences

- Clean mapping onto a stateless API; no session or stream concept needed.
- Tracking, if ever required, is a separate future product decision (new ADR),
  not a quiet feature add.
- Postprocessing is simple, especially with an NMS-free model.
