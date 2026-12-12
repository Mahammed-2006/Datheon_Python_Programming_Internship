#!/usr/bin/env python3
"""
Autonomous Desktop Directory Organizer
Organizes cluttered directories by file extension into categorized subfolders.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Default extension mapping to category directories
EXTENSION_MAP: Dict[str, List[str]] = {
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt",
        ".xls", ".xlsx", ".ppt", ".pptx", ".csv", ".epub"
    ],
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
        ".webp", ".tiff", ".ico", ".raw", ".psd"
    ],
    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv",
        ".webm", ".m4v", ".3gp"
    ],
    "Archives": [
        ".zip", ".tar", ".gz", ".7z", ".rar", ".bz2",
        ".xz", ".iso", ".tgz"
    ],
    "Code": [
        ".py", ".js", ".ts", ".html", ".css", ".cpp", ".c",
        ".h", ".hpp", ".java", ".json", ".xml", ".sh", ".bat",
        ".ps1", ".sql", ".php", ".rb", ".go", ".rs", ".md", ".yaml", ".yml"
    ],
    "Audio": [
        ".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"
    ]
}


def build_reverse_mapping(ext_map: Dict[str, List[str]]) -> Dict[str, str]:
    """Create a dictionary mapping lowercased file extensions to category names."""
    reverse_map = {}
    for category, extensions in ext_map.items():
        for ext in extensions:
            reverse_map[ext.lower()] = category
    return reverse_map


def get_unique_target_path(target_dir: Path, filename: str) -> Path:
    """
    Generate a unique target file path if a file with the same name already exists.
    e.g., document.pdf -> document_1.pdf -> document_2.pdf
    """
    target_path = target_dir / filename
    if not target_path.exists():
        return target_path

    stem = target_path.stem
    suffix = target_path.suffix
    counter = 1

    while True:
        new_filename = f"{stem}_{counter}{suffix}"
        new_path = target_dir / new_filename
        if not new_path.exists():
            return new_path
        counter += 1


def organize_directory(
    target_folder: str,
    dry_run: bool = False,
    include_others: bool = True
) -> Tuple[int, Dict[str, int], List[str]]:
    """
    Scans the target directory and moves files into dynamic category folders.

    :param target_folder: Path of directory to organize.
    :param dry_run: If True, simulates operations without moving files.
    :param include_others: If True, moves unmapped file extensions to 'Others'.
    :return: Tuple of (total_moved, category_counts, log_messages)
    """
    folder_path = Path(target_folder).resolve()

    if not folder_path.exists():
        raise FileNotFoundError(f"Target directory '{target_folder}' does not exist.")
    if not folder_path.is_dir():
        raise NotADirectoryError(f"Target path '{target_folder}' is not a directory.")

    ext_to_category = build_reverse_mapping(EXTENSION_MAP)
    categories = set(EXTENSION_MAP.keys())
    if include_others:
        categories.add("Others")

    category_counts: Dict[str, int] = {cat: 0 for cat in categories}
    logs: List[str] = []
    total_moved = 0
    total_skipped = 0

    # Scan directory entries using os.scandir for efficiency
    try:
        entries = list(os.scandir(folder_path))
    except PermissionError as pe:
        raise PermissionError(f"Permission denied accessing directory '{folder_path}': {pe}")

    for entry in entries:
        # Ignore directories (including category subfolders) and hidden/system files
        if entry.is_dir(follow_symlinks=False) or entry.name.startswith("."):
            continue

        file_path = Path(entry.path)
        ext = file_path.suffix.lower()

        # Determine category
        category = ext_to_category.get(ext)
        if not category:
            if include_others and ext:
                category = "Others"
            else:
                logs.append(f"Skipped (Unmapped/No extension): {entry.name}")
                total_skipped += 1
                continue

        # Target category directory path
        cat_dir = folder_path / category

        try:
            # Create category directory dynamically if not dry run
            if not dry_run:
                cat_dir.mkdir(exist_ok=True)

            # Determine safe destination path handling collisions
            dest_path = get_unique_target_path(cat_dir, entry.name)

            if dry_run:
                logs.append(f"[DRY-RUN] Move '{entry.name}' -> '{category}/{dest_path.name}'")
            else:
                shutil.move(entry.path, str(dest_path))
                logs.append(f"Moved '{entry.name}' -> '{category}/{dest_path.name}'")

            category_counts[category] += 1
            total_moved += 1

        except PermissionError as pe:
            logs.append(f"ERROR: Permission denied moving '{entry.name}': {pe}")
        except FileExistsError as fe:
            logs.append(f"ERROR: Collision moving '{entry.name}': {fe}")
        except OSError as oe:
            logs.append(f"ERROR: OS error moving '{entry.name}': {oe}")

    return total_moved, category_counts, logs


def print_summary(
    folder_path: str,
    total_moved: int,
    category_counts: Dict[str, int],
    logs: List[str],
    dry_run: bool = False
):
    """Prints a formatted execution report."""
    mode_str = " (DRY RUN - PREVIEW ONLY)" if dry_run else ""
    print("\n" + "=" * 60)
    print(f"       DIRECTORY ORGANIZER EXECUTION REPORT{mode_str}")
    print("=" * 60)
    print(f"Target Directory: {Path(folder_path).resolve()}")
    print("-" * 60)
    print("Detailed Log:")
    for log_item in logs:
        print(f"  • {log_item}")

    if not logs:
        print("  • No files needed organizing.")

    print("-" * 60)
    print("Relocation Summary by Category:")
    for cat, count in category_counts.items():
        if count > 0:
            print(f"  • {cat:<12}: {count} file(s)")

    print("-" * 60)
    print(f"Total Files Relocated: {total_moved}")
    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Autonomous desktop directory organizer script."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=None,
        help="Path to the directory you want to organize."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate the organization process without moving files."
    )
    parser.add_argument(
        "--no-others",
        action="store_true",
        help="Do not move unmapped files to an 'Others' folder."
    )

    args = parser.parse_args()

    target_dir = args.directory

    if not target_dir:
        print("--- Autonomous Directory Organizer ---")
        target_dir = input("Enter directory path to organize (e.g. C:/Users/.../Downloads or .): ").strip()
        if not target_dir:
            print("No directory path provided. Exiting.")
            sys.exit(0)

    try:
        total_moved, category_counts, logs = organize_directory(
            target_folder=target_dir,
            dry_run=args.dry_run,
            include_others=not args.no_others
        )
        print_summary(
            folder_path=target_dir,
            total_moved=total_moved,
            category_counts=category_counts,
            logs=logs,
            dry_run=args.dry_run
        )
    except Exception as e:
        print(f"\nExecution Failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
