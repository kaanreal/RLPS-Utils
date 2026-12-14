"""Build or verify the RCP executable delta from explicit, reviewable byte patches.

The source is patches.json. No game executable is distributed or required to build
the delta. Pass --stock for optional verification against a legal local executable.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DELTA = ROOT / "deltas" / "Rayman Legends.exe.delta"
SPEC = HERE / "patches.json"


def patch_bytes(groups):
    result = {}
    for group, chunks in groups.items():
        for chunk in chunks:
            offset = int(chunk["offset"], 16)
            data = bytes.fromhex(chunk["data"])
            if offset < 0 or not data:
                raise ValueError(f"Invalid patch chunk in {group}")
            for address, value in enumerate(data, offset):
                if address in result:
                    raise ValueError(f"Overlapping patches at {address:#x}")
                result[address] = value
    return result


def encode_delta(patches):
    chunks = []
    for address, value in sorted(patches.items()):
        if chunks and address == chunks[-1][0] + len(chunks[-1][1]):
            chunks[-1][1].append(value)
        else:
            chunks.append((address, bytearray([value])))
    return b"DELTA\0" + struct.pack("<q", len(chunks)) + b"".join(
        struct.pack("<qq", offset, len(data)) + data for offset, data in chunks
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify committed delta without modifying it")
    parser.add_argument("--stock", type=Path, help="Optional original Ubisoft Connect executable to verify")
    args = parser.parse_args()
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    patches = patch_bytes(spec["patches"])
    delta = encode_delta(patches)
    if args.stock:
        original = args.stock.read_bytes()
        if hashlib.sha256(original).hexdigest() != spec["target_sha256"]:
            parser.error("Unsupported executable: SHA-256 does not match the tested Ubisoft Connect build")
        if max(patches) >= len(original):
            parser.error("Patch extends past the original executable")
    if args.check:
        if DELTA.read_bytes() != delta:
            parser.error("Committed delta does not match patches.json")
        print("Verified committed delta.")
    else:
        DELTA.write_bytes(delta)
        print("Built", DELTA.name)
    print("SHA-256:", hashlib.sha256(delta).hexdigest())


if __name__ == "__main__":
    main()
