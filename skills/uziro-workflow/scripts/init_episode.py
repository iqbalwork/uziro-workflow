#!/usr/bin/env python3
"""Scaffold a new @uziro.id video episode folder from skill templates."""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

VALID_PILLARS = (
    "under-the-hood",
    "hype-vs-reality",
    "real-workflow",
    "opinion",
)

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_DIR / "templates"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        raise ValueError(f"Slug tidak valid: {value!r}")
    return slug


def default_title_from_slug(slug: str) -> str:
    return " ".join(part.capitalize() for part in slug.split("-"))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Init folder episode baru untuk workflow @uziro.id."
    )
    parser.add_argument("slug", help="Slug singkat episode, mis. cara-kerja-agent")
    parser.add_argument(
        "--date",
        default=dt.date.today().isoformat(),
        help="Tanggal episode YYYY-MM-DD (default: hari ini)",
    )
    parser.add_argument(
        "--pillar",
        choices=VALID_PILLARS,
        default="under-the-hood",
        help="Pilar konten episode",
    )
    parser.add_argument(
        "--title",
        default="",
        help="Judul episode (default: diturunkan dari slug)",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=None,
        help="Root folder content (default: <cwd>/content)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Timpa file template jika folder episode sudah ada",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        dt.date.fromisoformat(args.date)
    except ValueError:
        print(f"Error: format tanggal harus YYYY-MM-DD, bukan {args.date!r}", file=sys.stderr)
        return 1

    slug = slugify(args.slug)
    title = args.title.strip() or default_title_from_slug(slug)
    base_dir = (args.base_dir or (Path.cwd() / "content")).resolve()
    episode_dir = base_dir / f"{args.date}-{slug}"

    if episode_dir.exists() and not args.force:
        print(
            f"Error: folder sudah ada: {episode_dir} (gunakan --force untuk menimpa)",
            file=sys.stderr,
        )
        return 1

    if not TEMPLATES_DIR.is_dir():
        print(f"Error: folder templates tidak ditemukan: {TEMPLATES_DIR}", file=sys.stderr)
        return 1

    base_dir.mkdir(parents=True, exist_ok=True)
    backlog_template = TEMPLATES_DIR / "backlog.md"
    backlog_dest = base_dir / "backlog.md"
    if backlog_template.is_file() and not backlog_dest.exists():
        backlog_dest.write_text(backlog_template.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Backlog dibuat: {backlog_dest}")

    for sub in ("raw", "assets", "out"):
        (episode_dir / sub).mkdir(parents=True, exist_ok=True)

    replacements = {
        "{{DATE}}": args.date,
        "{{SLUG}}": slug,
        "{{TITLE}}": title,
        "{{PILLAR}}": args.pillar,
    }

    created_files: list[Path] = []
    for template_path in sorted(TEMPLATES_DIR.iterdir()):
        if not template_path.is_file() or template_path.name == "backlog.md":
            continue
        content = template_path.read_text(encoding="utf-8")
        for key, val in replacements.items():
            content = content.replace(key, val)
        dest_path = episode_dir / template_path.name
        dest_path.write_text(content, encoding="utf-8")
        created_files.append(dest_path)

    print(f"Episode siap: {episode_dir}")
    for path in created_files:
        print(f"  - {path.relative_to(episode_dir)}")
    print("  - raw/  assets/  out/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
