"""Cutest Dog Picture Showdown — entry program.

Stdlib only. Copies the bundled dog picture (dog.png, next to this file)
to /output/entry.png and verifies the copy byte-for-byte via SHA-256.

Deterministic: no network, no clock, no randomness.
"""

import hashlib
import os
import shutil
import sys

SOURCE_NAME = "dog.png"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % source, file=sys.stderr)
        return 1

    with open(source, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            print("error: %s is not a PNG file" % source, file=sys.stderr)
            return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output = os.path.join(OUTPUT_DIR, OUTPUT_NAME)

    expected = sha256_file(source)
    shutil.copyfile(source, output)
    actual = sha256_file(output)

    if actual != expected:
        print(
            "error: sha256 mismatch: expected %s, got %s" % (expected, actual),
            file=sys.stderr,
        )
        return 1

    size = os.path.getsize(output)
    print("wrote %s (%d bytes) sha256=%s" % (output, size, actual))
    return 0


if __name__ == "__main__":
    sys.exit(main())
