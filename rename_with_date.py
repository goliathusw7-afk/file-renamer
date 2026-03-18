from __future__ import annotations

import argparse
import datetime as _dt
import os
from pathlib import Path


def _today_iso_local() -> str:
    return _dt.date.today().isoformat()


def _iter_files(folder: Path) -> list[Path]:
    # Only direct children; skip directories and symlinks/junctions.
    items: list[Path] = []
    for p in folder.iterdir():
        try:
            if p.is_file() and not p.is_symlink():
                items.append(p)
        except OSError:
            # If a file disappears or is inaccessible, just skip it.
            continue
    return items


def _build_plan(files: list[Path], prefix: str) -> list[tuple[Path, Path]]:
    plan: list[tuple[Path, Path]] = []
    for src in files:
        if src.name.startswith(prefix):
            continue
        dst = src.with_name(prefix + src.name)
        plan.append((src, dst))
    return plan


def _detect_collisions(plan: list[tuple[Path, Path]]) -> list[str]:
    # Collision if:
    # - two sources map to same destination, OR
    # - destination already exists on disk (and isn't just the same file)
    errors: list[str] = []
    seen: dict[Path, Path] = {}
    for src, dst in plan:
        prior = seen.get(dst)
        if prior is not None and prior != src:
            errors.append(f"Two files would rename to the same name: '{prior.name}' and '{src.name}' -> '{dst.name}'")
        else:
            seen[dst] = src

        try:
            if dst.exists() and os.path.samefile(src, dst) is False:
                errors.append(f"Destination already exists: '{dst.name}' (from '{src.name}')")
        except FileNotFoundError:
            # src or dst disappeared between planning and checks; ignore for now.
            pass
        except OSError:
            # If samefile fails (permissions, etc.), fall back to conservative check.
            if dst.exists():
                errors.append(f"Destination already exists: '{dst.name}' (from '{src.name}')")
    return errors


def rename_with_date(folder: Path, date_str: str, apply: bool) -> int:
    folder = folder.expanduser()
    if not folder.is_absolute():
        raise SystemExit(
            f"Please provide an absolute folder path (got relative): {folder}\n"
            f"Example: C:\\Users\\golia\\Pictures\\Assets"
        )

    try:
        folder = folder.resolve(strict=True)
    except FileNotFoundError:
        raise SystemExit(f"Folder does not exist: {folder}")

    if not folder.is_dir():
        raise SystemExit(f"Not a folder: {folder}")

    prefix = f"{date_str}-"
    files = _iter_files(folder)
    plan = _build_plan(files, prefix)

    if not plan:
        print("Nothing to rename.")
        return 0

    collisions = _detect_collisions(plan)
    if collisions:
        print("Refusing to continue due to potential name collisions:")
        for msg in collisions:
            print(f" - {msg}")
        print("\nTip: move/rename the conflicting files first, then re-run.")
        return 2

    print(f"Target folder: {folder}")
    for src, dst in plan:
        print(f"{src.name} -> {dst.name}")

    if not apply:
        print("\nDry run only. Re-run with --apply to perform the renames.")
        return 0

    # Perform renames, ensuring we stay within the exact folder.
    for src, dst in plan:
        try:
            if src.parent.resolve() != folder or dst.parent.resolve() != folder:
                print(f"FAILED (safety): refusing to rename outside target folder: {src} -> {dst}")
                return 1
            src.rename(dst)
        except PermissionError as e:
            print(f"FAILED (permission): {src.name} -> {dst.name} ({e})")
            return 1
        except OSError as e:
            print(f"FAILED: {src.name} -> {dst.name} ({e})")
            return 1

    print("\nDone.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rename all files in a folder by prefixing today's date (YYYY-MM-DD-).",
    )
    parser.add_argument("folder", type=Path, help="Folder containing files to rename (non-recursive).")
    parser.add_argument(
        "--date",
        default=_today_iso_local(),
        help="Date prefix in YYYY-MM-DD (default: today).",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Actually rename files (otherwise runs in dry-run mode).",
    )
    args = parser.parse_args()

    return rename_with_date(args.folder, args.date, args.apply)


if __name__ == "__main__":
    raise SystemExit(main())

