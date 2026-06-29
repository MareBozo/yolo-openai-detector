#!/usr/bin/env python3
"""Smoke test: call the local service with an ordinary OpenAI client.

Demonstrates the core promise — a stock OpenAI SDK talks to this service by changing
only base_url and api_key, and reads detections out of the standard response.

Usage:
    export API_KEY=...            # the same key the server is configured with
    python scripts/smoke_request.py path/to/image.jpg
    python scripts/smoke_request.py path/to/image.jpg --base-url http://127.0.0.1:8000/v1 --model yolo26n

Requires the 'openai' package (pip install openai). The server must be running and
/ready must return 200.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
from pathlib import Path


def build_data_uri(image_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(image_path))
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        mime = "image/jpeg"
    payload = base64.b64encode(image_path.read_bytes()).decode()
    return f"data:{mime};base64,{payload}"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Send one detection request via the OpenAI SDK.")
    p.add_argument("image", type=Path, help="Path to an image file.")
    p.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    p.add_argument("--model", default="yolo26n")
    p.add_argument("--confidence", type=float, default=None, help="Optional extension param.")
    p.add_argument("--max-detections", type=int, default=None, help="Optional extension param.")
    args = p.parse_args(argv)

    api_key = os.environ.get("API_KEY")
    if not api_key:
        sys.stderr.write("Set API_KEY in the environment (the server's fixed key).\n")
        return 2
    if not args.image.exists():
        sys.stderr.write(f"No such image: {args.image}\n")
        return 2

    try:
        from openai import OpenAI
    except ImportError:
        sys.stderr.write("Install the client: pip install openai\n")
        return 2

    client = OpenAI(base_url=args.base_url, api_key=api_key)

    extra_body: dict[str, object] = {}
    if args.confidence is not None:
        extra_body["confidence"] = args.confidence
    if args.max_detections is not None:
        extra_body["max_detections"] = args.max_detections

    resp = client.chat.completions.create(
        model=args.model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "Detect objects."},
                {"type": "image_url", "image_url": {"url": build_data_uri(args.image)}},
            ],
        }],
        response_format={"type": "json_object"},
        extra_body=extra_body or None,
    )

    content = resp.choices[0].message.content or "{}"
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        print("Non-JSON content returned:\n", content)
        return 1

    detections = parsed.get("detections", [])
    print(f"model={resp.model}  detections={len(detections)}  usage={resp.usage}")
    print(json.dumps(parsed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
