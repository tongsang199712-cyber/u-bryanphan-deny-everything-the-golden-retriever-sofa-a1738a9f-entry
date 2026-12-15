"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Writes one editorial cartoon to /output/entry.png: a golden retriever
sitting proudly in the middle of an exploded sofa cushion, white fluff
everywhere, wearing the calm of a dog certain nothing happened.

The picture ships beside this program as entry.png. The program copies
its bytes deterministically to the output path, so two runs produce
identical bytes, and asserts the competition gate: a whole PNG, at
most 1 MiB (1,048,576 bytes) and at most 1024 by 1024 pixels.
"""

import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"IEND\xaeB`\x82"


def find_source() -> str:
    """Locate the shipped entry.png next to this program."""
    candidates = []
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        candidates.append(os.path.join(here, "entry.png"))
    except NameError:
        pass
    candidates.append(os.path.join(os.getcwd(), "entry.png"))
    candidates.append("entry.png")
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("entry.png not found beside main.py")


def check_gate(data: bytes) -> tuple[int, int]:
    """Assert the image gate; return (width, height)."""
    assert data.startswith(PNG_SIGNATURE), "output is not a PNG"
    assert 0 < len(data) <= MAX_BYTES, f"PNG size {len(data)} exceeds gate"
    # IHDR is the first PNG chunk: width and height are big-endian
    # uint32 values at byte offsets 16 and 20.
    width, height = struct.unpack(">II", data[16:24])
    assert 0 < width <= MAX_DIM, f"width {width} exceeds gate"
    assert 0 < height <= MAX_DIM, f"height {height} exceeds gate"
    # A whole PNG ends with the IEND chunk; refuse a truncated file.
    assert data.endswith(PNG_IEND), "PNG is truncated (no IEND)"
    return width, height


def main() -> int:
    source = find_source()
    with open(source, "rb") as fh:
        data = fh.read()
    width, height = check_gate(data)

    if os.path.isdir("/output"):
        out_dir = "/output"
    else:
        out_dir = os.path.join(os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    # Write via a temp file in the same directory, then rename, so the
    # output path never holds a partially written image.
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, out_path)

    with open(out_path, "rb") as fh:
        written = fh.read()
    assert written == data, "written bytes differ from source image"
    check_gate(written)
    print(f"wrote {out_path}: {len(written)} bytes, {width}x{height} PNG, gate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
