#!/usr/bin/env python3
"""Generate rogue-c3.rb from the EXACT source tar.gz staged for Release.

The source URL matches the Release attachment, not GitHub's automatic source
archive. The Formula is not automatically published to homebrew-game.
"""
import argparse
import hashlib
from pathlib import Path
import re

REPOSITORY = "leopard-gecko/rogue_clone_iii_jec"
TEMPLATE = Path(__file__).resolve().parent.parent / "homebrew/templates/rogue-c3.rb.in"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    if not re.fullmatch(r"v[0-9]+", args.tag, flags=re.ASCII):
        parser.error("Tag must be v followed by decimal digits")
    release_number = f"{int(args.tag[1:]):03d}"
    # Keep the tag spelling in the URL; only Homebrew version is zero-padded.
    source_name = "rogue-clone-iii-src.tar.gz"
    if args.source.name != source_name:
        parser.error(f"Expected source name {source_name}, got {args.source.name}")
    if not args.source.is_file() or args.source.stat().st_size == 0:
        parser.error("Source tar.gz is missing or empty")

    sha = hashlib.sha256()
    with args.source.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)

    values = {
        "@SOURCE_URL@": (f"https://github.com/{REPOSITORY}/releases/download/"
                        f"{args.tag}/{source_name}"),
        "@VERSION@": f"clone-iii.jec.{release_number}",
        "@SHA256@": sha.hexdigest(),
    }
    content = TEMPLATE.read_text(encoding="utf-8")
    for marker, value in values.items():
        if content.count(marker) != 1:
            raise ValueError(f"Expected exactly one {marker} in the Formula template")
        content = content.replace(marker, value)
    if re.search(r"@[A-Z_]+@", content):
        raise ValueError("Unresolved Formula placeholder")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / "rogue-c3.rb"
    output.write_text(content, encoding="utf-8")
    print(f"Created {output}")
    print(f"Source SHA-256: {sha.hexdigest()}")
    print("Publish the draft Release before updating homebrew-game.")


if __name__ == "__main__":
    main()
