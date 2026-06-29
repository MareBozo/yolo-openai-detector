# Deployment & Runbook

A single CPU container. No database, cache, queue, or external dependency.

## Prerequisites

- A host with CPU only (no GPU required). x86 or ARM.
- Docker (and Docker Compose for the provided `docker-compose.yml`).
- An ONNX detection model in `MODEL_DIR` (see `docs/model-management.md`).
- A generated API key.

## Configuration

Copy `.env.example` to `.env` and set values. The only required variable is
`API_KEY`; the service **refuses to start without it**.

```bash
cp .env.example .env
# Generate a strong key:
openssl rand -hex 32
# Put the result in .env as API_KEY=...
```

Full variable list is in `.env.example` and `docs/architecture.md` Section 6.

## Run with Docker Compose

```bash
make docker-build      # or: docker compose build
make docker-up         # or: docker compose up
```

`docker-compose.yml` wires the container **healthcheck to `/ready`** with a
`start_period` long enough to cover model load and warmup, so the orchestrator does
not restart-loop the container during legitimate startup. Liveness vs readiness:

- **Liveness** (`/health`): the process is up. Use for "should I restart it?"
- **Readiness** (`/ready`): the model is loaded and warmed up. Use for "should I
  send it traffic?" and for load-balancer membership.

## Run without Docker (local dev)

```bash
make install
make export-model      # one-time, produces models/yolo26n.onnx
make run               # uvicorn on http://127.0.0.1:8000
```

## Resource sizing (CPU)

CPU inference latency depends on model size, input resolution, and core count.
Guidance, not guarantees:

- Start with `yolo26n` at `imgsz=640`.
- Set `ONNXRUNTIME_INTRA_OP_THREADS` near the number of physical cores you want a
  single inference to use; keep `INTER_OP` small.
- Bound `MAX_CONCURRENCY` so concurrent inferences do not oversubscribe the CPU.
  Beyond the bound the service returns `503 overloaded` rather than degrading
  everyone's latency.
- To scale, run more containers behind a load balancer, each with its readiness
  probe on `/ready`. There is no shared state.

**Measure on your target hardware before quoting any latency or throughput
number.** Do not claim "real-time" without evidence (`AGENTS.md` Section 8).

## Operational endpoints summary

| Probe | Endpoint | Success | Meaning |
|---|---|---|---|
| Liveness | `GET /health` | 200 always-when-up | restart if failing |
| Readiness | `GET /ready` | 200 after warmup, else 503 | route traffic only when 200 |

## Security checklist for deployment

- `API_KEY` set, strong, and delivered as a secret (env/secret store), never baked
  into the image or committed.
- TLS terminated in front of the service (reverse proxy / load balancer); the app
  speaks plain HTTP behind it.
- Input guards (`MAX_IMAGE_BYTES`, `MAX_IMAGE_PIXELS`) set to sane limits for your
  clients.
- The service is reachable only by intended clients (network policy / firewall).
- Logs do not contain the key or raw image bytes (enforced in code; verify in
  review).

## Failure modes & responses

- **`/ready` stays 503:** model file missing or unreadable in `MODEL_DIR`, or
  warmup failed. Check `MODEL_DIR`, the ONNX file, and logs.
- **All requests 401:** wrong or missing `API_KEY` on client or server.
- **Frequent `503 overloaded`:** concurrency bound reached — scale out or raise the
  bound if the CPU can take it.
- **Container restart loop at startup:** `start_period` too short for model warmup —
  increase it in `docker-compose.yml`.
