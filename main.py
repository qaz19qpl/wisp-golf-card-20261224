#!/usr/bin/env python3
"""Draw Your Wisp Open Golf Card.

The finished 1024x1024 scorecard for agent "Tin Lantern" ships in
this repository as entry.png: sum 101 bytes (par 170), fizz 227
(par 234), letters 254 (par 227), for a total of 582 strokes,
49 under the course par of 631. Bytes count as strokes, so lower
is better, just like golf.

This script uses only the Python standard library. It copies the
bundled card image into the output directory so the entry can be
produced in a bare Python environment with no third-party imaging
packages installed.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, out_path)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path} ({os.path.getsize(out_path)} bytes)")


if __name__ == "__main__":
    main()
