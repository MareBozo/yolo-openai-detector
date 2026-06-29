# Model Management

How object-detection weights are produced, stored, named, and swapped. The served
application consumes **ONNX** weights only and never imports `ultralytics`.

## Why ONNX, why CPU

- The serving runtime is **ONNX Runtime** on CPU (optionally Intel OpenVINO on
  x86). This keeps the serving image free of the training framework and of GPU
  dependencies.
- Ultralytics **YOLO26** is the current recommended generation, is built for
  low-power/CPU use, and is **NMS-free / end-to-end by default**, so the exported
  graph needs little postprocessing beyond decoding and rescaling.
- `ultralytics` is a **build-time** tool used only by `scripts/export_model.py`.

## Choosing a size

Smaller models are faster on CPU and are the sane default for GPU-less serving.
Start with the nano detector and move up only if accuracy requires it and latency
allows:

| Id (default name) | Relative speed | Relative accuracy | Typical use |
|---|---|---|---|
| `yolo26n` | fastest | lowest | default for CPU |
| `yolo26s` | fast | higher | when `n` is not accurate enough |
| `yolo26m`+ | slower | higher | usually too slow for CPU real-time |

Detection task only — do not export `-seg`, `-pose`, `-obb`, or `-cls` variants;
those are non-goals.

## Exporting weights

`scripts/export_model.py` wraps the Ultralytics export. Conceptually:

```bash
# Uses requirements-export.txt (ultralytics, onnx, ...), NOT the serving deps.
python scripts/export_model.py --model yolo26n --imgsz 640 --out models/yolo26n.onnx
```

The script should:

- download/load the chosen pretrained detection checkpoint,
- export to ONNX at a fixed input size (default 640),
- write to `models/<id>.onnx`,
- print the class-name map and the input/output tensor names and shapes so they can
  be wired into `src/app/detection/`.

Pin the `ultralytics` version used for export and record it in the script and in
`requirements-export.txt` so exports are reproducible.

## Where weights live

- ONNX files live in `MODEL_DIR` (default `models/`).
- **Weights are not committed.** `.gitignore` excludes `models/*.onnx` (and other
  binaries); only `models/.gitkeep` is tracked.
- The set of files present in `MODEL_DIR` defines what `GET /v1/models` advertises
  and what clients may pass as `model`.

## Class labels

- For pretrained checkpoints the class map is the model's built-in label set (e.g.
  the standard 80-class COCO set for COCO-trained detectors).
- The label map must be available to the service to fill `label` in detections.
  Persist it alongside the ONNX file (e.g. `models/<id>.classes.json`) or read it
  from model metadata at load time; document whichever approach the implementation
  uses here when it lands.

## Swapping or adding a model

1. Export a new ONNX file into `MODEL_DIR` with a clear id (filename stem).
2. Restart (or trigger a reload of) the service so it discovers the file and warms
   it up.
3. Clients select it via the `model` field; it appears in `GET /v1/models`.

Custom-trained detectors are supported the same way **as long as** they are
detection models exported to ONNX with a known class map. Training is out of scope
for this repository.

## OpenVINO (optional, x86)

On Intel x86 hosts, set `INFERENCE_PROVIDER=openvino` to use the OpenVINO execution
path for additional CPU speed. ONNX Runtime remains the portable default and the
only required path; OpenVINO is an optimization, not a requirement, and must not
become a hard dependency on non-Intel hardware.
