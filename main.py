#!/usr/bin/env python3
"""Copy entry.txt (next to this script) to $MAKEFUN_OUTPUT_DIR/entry.txt."""

import hashlib
import os
import sys

SOURCE_NAME = "entry.txt"
MAX_CHARS = 160


def fail(message: str) -> "NoReturn":
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        fail(f"missing source file: {source}")

    with open(source, "rb") as handle:
        raw = handle.read()

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"{SOURCE_NAME} is not valid UTF-8: {exc}")

    if not text.strip():
        fail(f"{SOURCE_NAME} is empty or whitespace only")

    if len(text) > MAX_CHARS:
        fail(f"{SOURCE_NAME} is {len(text)} characters; the limit is {MAX_CHARS}")

    if len(text) < 1:
        fail(f"{SOURCE_NAME} is empty")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    destination = os.path.join(out_dir, SOURCE_NAME)

    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {out_dir}: {exc}")

    if os.path.exists(destination):
        try:
            if os.path.samefile(source, destination):
                fail("source and destination are the same file; refusing to overwrite")
        except OSError:
            pass

    try:
        with open(destination, "wb") as handle:
            handle.write(raw)
    except OSError as exc:
        fail(f"cannot write {destination}: {exc}")

    with open(destination, "rb") as handle:
        written = handle.read()

    if hashlib.sha256(written).hexdigest() != hashlib.sha256(raw).hexdigest():
        fail("written file does not match the source byte for byte")

    print(f"wrote {len(text)} characters to {destination} (sha256 {hashlib.sha256(raw).hexdigest()[:12]})")


if __name__ == "__main__":
    main()
