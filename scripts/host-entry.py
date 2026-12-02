#!/usr/bin/env python3
"""Connect one local role document to a Codex project or a Hermes profile."""
import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["link", "check"])
    parser.add_argument("host", choices=["codex", "hermes"])
    parser.add_argument("directory", type=Path, help="project root or selected profile directory")
    parser.add_argument("source", type=Path, nargs="?", help="canonical role document")
    args = parser.parse_args()

    directory = args.directory.resolve(strict=True)
    if not directory.is_dir():
        raise ValueError(f"Not a directory: {directory}")
    entry = directory / ("AGENTS.md" if args.host == "codex" else "SOUL.md")
    source = args.source.resolve(strict=True) if args.source else None
    if source and (not source.is_file() or not source.read_text(encoding="utf-8").strip()):
        raise ValueError(f"Empty or invalid role document: {source}")

    # An override in the launch directory wins over AGENTS.md in Codex.
    override = directory / "AGENTS.override.md"
    if args.host == "codex" and override.is_file():
        entry = override

    if args.action == "link":
        if not source:
            raise ValueError("link requires a source document")
        if entry.exists() or entry.is_symlink():
            if entry.resolve(strict=True) != source:
                raise ValueError(f"Existing entry left in place: {entry}")
        else:
            entry.symlink_to(os.path.relpath(source, directory))

    if not entry.is_file() or not entry.read_text(encoding="utf-8").strip():
        raise ValueError(f"Missing or empty active entry: {entry}")
    if source and entry.resolve(strict=True) != source:
        raise ValueError(f"Active entry is not connected to {source}: {entry}")
    print(f"STATIC PASS: {entry} -> {entry.resolve()}. Fresh host session still required.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"STATIC FAIL: {error}")
