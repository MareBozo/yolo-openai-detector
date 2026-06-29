# ADR 0004 — CPU inference: YOLO26 → ONNX → ONNX Runtime

- **Status:** Accepted
- **Date:** 2026-06-29

## Context

Target hardware has no GPU. The model family should be current, CPU-friendly, and
simple to serve. (Verified June 2026: Ultralytics YOLO26 is the current
recommended generation, released Jan 2026, built for low-power/CPU use, and
NMS-free/end-to-end by default.)

## Decision

Use **Ultralytics YOLO26 detection** weights exported to **ONNX**, served on CPU
via **ONNX Runtime**. Intel **OpenVINO** is an optional execution path on x86.
`ultralytics` is a **build-time** dependency used only by `scripts/export_model.py`;
the served application does not import it and depends only on `requirements.txt`.
Default size is `yolo26n` for CPU latency.

## Consequences

- Serving image is lean and free of the training framework and GPU libraries.
- NMS-free output simplifies postprocessing (decode + threshold + rescale).
- Dependency versions must be pinned in the first implementation PR.
- OpenVINO must remain optional and must not become a hard dependency on non-Intel
  hardware.
- Reduces, but does not by itself resolve, the AGPL question — see ADR 0005.
