"""Audit checksum hypotheses on authorized local saves; research only."""

import argparse
import hashlib
import zlib
from pathlib import Path
from struct import unpack

from h3lens.parser.container import DEFAULT_LIMIT
from h3lens.parser.errors import SaveError
from h3lens.parser.research_container import decode_research_container


def checksum_flags(raw: bytes, decoded: bytes) -> tuple[bool, ...]:
    """Compare trailer checksum against a fixed set of hypotheses."""
    stored = unpack("<I", raw[-8:-4])[0]
    payload = raw[10:-8]
    crc = zlib.crc32(decoded)
    return (
        stored == crc,
        stored == zlib.crc32(payload),
        stored == zlib.adler32(decoded),
        stored == (crc ^ 0xFFFFFFFF),
        stored == zlib.crc32(decoded, 0xFFFFFFFF),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    if not args.directory.is_dir():
        parser.error("Expected a directory")
    paths = sorted(
        path
        for path in args.directory.iterdir()
        if path.is_file() and path.suffix.lower() in {".gm1", ".gm2"}
    )
    if not paths:
        parser.error("No save samples found")
    fingerprints: dict[int, set[bytes]] = {}
    totals = [0] * 5
    accepted = unchanged = errors = 0
    for path in paths:
        try:
            with path.open("rb") as stream:
                raw = stream.read(DEFAULT_LIMIT + 1)
            if len(raw) > DEFAULT_LIMIT:
                errors += 1
                continue
            before = hashlib.sha256(raw).digest()
            container = decode_research_container(raw)
            with path.open("rb") as stream:
                after = hashlib.file_digest(stream, "sha256").digest()
            if before != after:
                errors += 1
                continue
            unchanged += 1
            flags = checksum_flags(raw, container.data)
            totals = [a + int(b) for a, b in zip(totals, flags, strict=True)]
            stored = unpack("<I", raw[-8:-4])[0]
            fingerprints.setdefault(stored, set()).add(
                hashlib.sha256(container.data).digest()
            )
            accepted += 1
        except (OSError, SaveError):
            errors += 1
    print(f"Samples: {len(paths)}")
    print(f"Accepted: {accepted}")
    for label, count in zip(
        (
            "Decoded CRC32",
            "Compressed payload CRC32",
            "Decoded Adler32",
            "Inverted decoded CRC32",
            "Seeded decoded CRC32",
        ),
        totals,
        strict=True,
    ):
        print(f"{label} matches: {count}")
    shared = sum(len(values) > 1 for values in fingerprints.values())
    print(f"Stored checksums shared by distinct decoded inputs: {shared}")
    print(f"Unchanged inputs: {unchanged}")
    print(f"Errors: {errors}")
    print("Research diagnostics only; export is not authorized.")
    return int(errors > 0 or accepted != len(paths))


if __name__ == "__main__":
    raise SystemExit(main())
