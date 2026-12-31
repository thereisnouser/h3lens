"""Check authorized local samples without exporting game state."""

import argparse
import hashlib
from pathlib import Path

from h3lens.parser.errors import SaveError
from h3lens.parser.research_container import read_research_container
from h3lens.parser.snapshot import decode_candidate_snapshot


def digest(path: Path) -> bytes:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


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
    decoded = crc_matches = snapshots = unchanged = 0
    io_errors = 0
    for path in paths:
        try:
            before = digest(path)
        except OSError:
            io_errors += 1
            continue
        try:
            container = read_research_container(path)
            decoded += 1
            crc_matches += int(container.crc_matches)
            decode_candidate_snapshot(container.data)
            snapshots += 1
        except SaveError:
            pass
        except OSError:
            io_errors += 1
        try:
            unchanged += int(before == digest(path))
        except OSError:
            io_errors += 1
    print(f"Samples: {len(paths)}")
    print(f"Research containers: {decoded}")
    print(f"CRC matches: {crc_matches}")
    print(f"Candidate snapshots: {snapshots}")
    print(f"Unchanged inputs: {unchanged}")
    print(f"I/O errors: {io_errors}")
    print("Research diagnostics only; export is not authorized.")
    return int(io_errors > 0 or snapshots != len(paths) or unchanged != len(paths))


if __name__ == "__main__":
    raise SystemExit(main())
