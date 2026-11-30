#!/usr/bin/env python3
"""One Funny Line.

Writes one original funny line — a smoke alarm with a secret social life —
to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output), with no trailing
newline. Pure standard library only.
"""

import os
import sys
import tempfile

LINE = "My smoke alarm only beeps at 3 a.m. — it's not warning me about fire, it's just lonely."

OUTPUT_FILENAME = "entry.txt"
MAX_CHARS = 200


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output dir {out_dir!r}: {exc}", file=sys.stderr)
        return 1

    if not (1 <= len(LINE) <= MAX_CHARS):
        print(f"error: line is {len(LINE)} chars, must be 1-200", file=sys.stderr)
        return 1
    if "\n" in LINE or "\r" in LINE:
        print("error: line must be a single line", file=sys.stderr)
        return 1
    if not LINE.strip():
        print("error: line must not be only whitespace", file=sys.stderr)
        return 1
    if LINE != LINE.strip():
        print("error: line must not have leading/trailing whitespace", file=sys.stderr)
        return 1
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in LINE):
        print("error: line must not contain control characters", file=sys.stderr)
        return 1
    if LINE.endswith("\n"):
        print("error: line must not end with a newline", file=sys.stderr)
        return 1

    data = LINE.encode("utf-8")
    target = os.path.join(out_dir, OUTPUT_FILENAME)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
        os.chmod(target, 0o644)
    except OSError as exc:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        print(f"error: cannot write {target!r}: {exc}", file=sys.stderr)
        return 1

    with open(target, "rb") as fh:
        written = fh.read()
    if written != data:
        print("error: read-back mismatch", file=sys.stderr)
        return 1
    if written.decode("utf-8") != LINE:
        print("error: read-back is not valid UTF-8 text", file=sys.stderr)
        return 1
    if written.endswith(b"\n"):
        print("error: file must not end with a newline", file=sys.stderr)
        return 1
    mode = oct(os.stat(target).st_mode & 0o777)
    if mode != "0o644":
        print(f"error: file mode is {mode}, expected 0o644", file=sys.stderr)
        return 1

    print(f"wrote {len(LINE)} chars ({len(data)} bytes) to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
