#!/usr/bin/env python3
"""Export an Ultralytics YOLO26 *detection* model to ONNX for CPU serving.

This is a BUILD-TIME tool. It uses the export-only dependencies
(requirements-export.txt: ultralytics, onnx, ...). The served application never
imports ultralytics. See docs/model-management.md and ADR 0004.

Usage:
    python scripts/export_model.py --model yolo26n --imgsz 640 --out models/yolo26n.onnx

It downloads/loads the pretrained detection checkpoint, exports to ONNX at a fixed
input size, writes the file, and prints the class-name map plus the ONNX input/output
tensor names so they can be wired into src/app/detection/.

Only detection models are in scope. Do NOT export -seg / -pose / -obb / -cls
variants (those are non-goals; see docs/non-goals.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Export YOLO26 detection weights to ONNX.")
    p.add_argument("--model", default="yolo26n",
                   help="Ultralytics model name or .pt path (detection only). Default: yolo26n")
    p.add_argument("--imgsz", type=int, default=640, help="Square input size. Default: 640")
    p.add_argument("--out", default="models/yolo26n.onnx", help="Output ONNX path.")
    p.add_argument("--opset", type=int, default=None, help="Optional ONNX opset override.")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        from ultralytics import YOLO  # build-time dependency
    except ImportError:
        sys.stderr.write(
            "ultralytics is not installed. Install export deps first:\n"
            "    pip install -r requirements-export.txt\n"
        )
        return 2

    model = YOLO(args.model)

    task = getattr(model, "task", None)
    if task and task != "detect":
        sys.stderr.write(
            f"Refusing to export task={task!r}; only 'detect' is in scope "
            f"(see docs/non-goals.md).\n"
        )
        return 2

    export_kwargs: dict[str, object] = {"format": "onnx", "imgsz": args.imgsz}
    if args.opset is not None:
        export_kwargs["opset"] = args.opset

    produced = Path(model.export(**export_kwargs))

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if produced.resolve() != out_path.resolve():
        produced.replace(out_path)

    # Persist the class map next to the weights so the service can label detections.
    names = getattr(model, "names", None)
    if names:
        classes_path = out_path.with_suffix(".classes.json")
        classes_path.write_text(json.dumps(names, indent=2, ensure_ascii=False))
        print(f"Wrote class map: {classes_path} ({len(names)} classes)")

    print(f"Exported ONNX model: {out_path}")
    _print_io_tensors(out_path)
    return 0


def _print_io_tensors(onnx_path: Path) -> None:
    """Best-effort print of ONNX input/output tensor names and shapes."""
    try:
        import onnx
    except ImportError:
        print("(install 'onnx' to print tensor names)")
        return
    m = onnx.load(str(onnx_path))

    def shape_of(t: object) -> list[object]:
        dims = []
        for d in t.type.tensor_type.shape.dim:  # type: ignore[attr-defined]
            dims.append(d.dim_value if d.HasField("dim_value") else (d.dim_param or "?"))
        return dims

    print("Inputs:")
    for t in m.graph.input:
        print(f"  {t.name}: {shape_of(t)}")
    print("Outputs:")
    for t in m.graph.output:
        print(f"  {t.name}: {shape_of(t)}")


if __name__ == "__main__":
    raise SystemExit(main())
