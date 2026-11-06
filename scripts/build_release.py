#!/usr/bin/env python3
"""
Build a clean DabBot release package into ./RELEASE/

Usage (from repo root):
    python scripts/build_release.py

The RELEASE/ directory is gitignored. Re-running this script clears and rebuilds it.
Secrets (.env), runtime data, tests, and developer docs are never packaged.
"""
from __future__ import annotations

import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "RELEASE"

# Files required for a runnable / installable release (flat layout, like stable).
RELEASE_FILES = [
    "VERSION",
    "bot.py",
    "installer.py",
    "starter.bat",
    "requirements.txt",
    "persona.txt",
    ".env.example",
    "commands.md",
    "LICENSE",
    "README.md",
]


def read_revision() -> str:
    version_path = ROOT / "VERSION"
    if not version_path.is_file():
        raise SystemExit(f"[ERROR] Missing {version_path}")
    rev = version_path.read_text(encoding="utf-8").strip()
    if not rev.isdigit():
        raise SystemExit(f"[ERROR] VERSION must be an integer, got: {rev!r}")
    return rev


def reset_release_dir() -> None:
    if RELEASE_DIR.exists():
        shutil.rmtree(RELEASE_DIR)
    RELEASE_DIR.mkdir(parents=True)


def copy_payload() -> list[str]:
    copied: list[str] = []
    missing: list[str] = []
    for name in RELEASE_FILES:
        src = ROOT / name
        if not src.is_file():
            missing.append(name)
            continue
        shutil.copy2(src, RELEASE_DIR / name)
        copied.append(name)
    if missing:
        raise SystemExit("[ERROR] Missing required release files:\n  - " + "\n  - ".join(missing))
    return copied


def write_manifest(revision: str, copied: list[str]) -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        f"# DabBot Release — Revision {revision}",
        "",
        f"Built: {stamp}",
        f"Source: `{ROOT}`",
        "",
        "## Contents",
        "",
    ]
    for name in copied:
        lines.append(f"- `{name}`")
    lines.extend(
        [
            "",
            "## Install",
            "",
            "1. Copy this folder wherever you want to run the bot.",
            "2. `python installer.py` (or `pip install -r requirements.txt`).",
            "3. Copy `.env.example` to `.env` and fill in secrets.",
            "4. Launch with `python bot.py` or `starter.bat` (Windows).",
            "",
            "## Not included (by design)",
            "",
            "- `.env` / secrets",
            "- `journal.txt`, `macros.json`, `log.txt` (created at install/runtime)",
            "- `tests/`, `docs/`, development scripts, virtualenvs",
            "",
        ]
    )
    (RELEASE_DIR / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    revision = read_revision()
    print("=" * 54)
    print(f"  DabBot release builder — Revision {revision}")
    print("=" * 54)
    print(f"Output: {RELEASE_DIR}")

    reset_release_dir()
    copied = copy_payload()
    write_manifest(revision, copied)

    print(f"\nPacked {len(copied)} files + MANIFEST.md")
    for name in copied:
        print(f"  [OK] {name}")
    print("  [OK] MANIFEST.md")
    print("\nDone. RELEASE/ is ready (gitignored).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
