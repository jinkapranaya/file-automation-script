"""
file_organizer_complete.py
--------------------------
File Automation Script - sorts, renames, cleans, and logs file operations.
Author : Pranaya Jinka
Usage  : Run in Google Colab or any Python 3.10+ environment

HOW TO USE:
  - Set TARGET_DIR to your folder path
  - Set MODE to: "sort", "rename", "clean", or "all"
  - Set DRY_RUN = True to preview without changes
  - Run the cell!
"""

import os
import sys
import shutil
import hashlib
import logging
import datetime
from pathlib import Path
from collections import defaultdict

# ============================================================
#   USER SETTINGS  <-- change these before running
# ============================================================
TARGET_DIR = "demo_workspace"   # folder to organise
MODE       = "all"              # "sort" | "rename" | "clean" | "all"
PREFIX     = "file"             # prefix used in rename mode
DRY_RUN    = False              # True = preview only, no changes
LOG_DIR    = "logs"             # where log files are saved
# ============================================================

EXTENSION_MAP = {
    ".pdf":  "Documents/PDFs",
    ".doc":  "Documents/Word",
    ".docx": "Documents/Word",
    ".txt":  "Documents/Text",
    ".pptx": "Documents/Presentations",
    ".ppt":  "Documents/Presentations",
    ".xlsx": "Documents/Spreadsheets",
    ".xls":  "Documents/Spreadsheets",
    ".csv":  "Documents/Spreadsheets",
    ".jpg":  "Images",
    ".jpeg": "Images",
    ".png":  "Images",
    ".gif":  "Images",
    ".bmp":  "Images",
    ".svg":  "Images",
    ".webp": "Images",
    ".mp4":  "Videos",
    ".mkv":  "Videos",
    ".avi":  "Videos",
    ".mov":  "Videos",
    ".mp3":  "Audio",
    ".wav":  "Audio",
    ".flac": "Audio",
    ".aac":  "Audio",
    ".py":   "Code/Python",
    ".js":   "Code/JavaScript",
    ".html": "Code/Web",
    ".css":  "Code/Web",
    ".java": "Code/Java",
    ".cpp":  "Code/CPP",
    ".c":    "Code/C",
    ".ipynb":"Code/Notebooks",
    ".zip":  "Archives",
    ".tar":  "Archives",
    ".gz":   "Archives",
    ".rar":  "Archives",
    ".7z":   "Archives",
    ".exe":  "Executables",
    ".sh":   "Executables",
    ".bat":  "Executables",
}


# ─────────────────────────────────────────
#  LOGGING SETUP
# ─────────────────────────────────────────
def setup_logger(log_dir: Path) -> logging.Logger:
    log_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"organizer_{timestamp}.log"

    logger = logging.getLogger("FileOrganizer")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(levelname)-8s | %(message)s"))

    logger.addHandler(fh)
    logger.addHandler(ch)
    logger.info(f"Log saved to: {log_file}")
    return logger


# ─────────────────────────────────────────
#  HELPER: MD5 HASH
# ─────────────────────────────────────────
def file_hash(filepath: Path) -> str:
    hasher = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()
    except OSError as e:
        raise OSError(f"Cannot hash {filepath}: {e}") from e


# ─────────────────────────────────────────
#  OPERATION 1 - SORT
# ─────────────────────────────────────────
def sort_files(target_dir: Path, logger: logging.Logger, dry_run: bool) -> dict:
    stats = defaultdict(int)
    logger.info("=" * 55)
    logger.info("OPERATION: SORT - organising files by extension")
    logger.info("=" * 55)

    files = [f for f in target_dir.iterdir()
             if f.is_file() and f.name != "file_organizer_complete.py"]

    if not files:
        logger.warning("No files found to sort.")
        return stats

    for file in files:
        ext = file.suffix.lower()
        subfolder = EXTENSION_MAP.get(ext, "Others")
        dest_dir = target_dir / subfolder
        dest_file = dest_dir / file.name

        if dest_file.exists():
            stem, suffix = dest_file.stem, dest_file.suffix
            counter = 1
            while dest_file.exists():
                dest_file = dest_dir / f"{stem}_{counter}{suffix}"
                counter += 1

        if dry_run:
            logger.info(f"[DRY-RUN] MOVE  {file.name}  ->  {subfolder}/")
        else:
            try:
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file), str(dest_file))
                logger.info(f"MOVED  {file.name}  ->  {subfolder}/")
                stats["moved"] += 1
            except (OSError, shutil.Error) as e:
                logger.error(f"FAILED to move {file.name}: {e}")
                stats["errors"] += 1

    logger.info(f"Sort done - moved: {stats['moved']}, errors: {stats['errors']}")
    return stats


# ─────────────────────────────────────────
#  OPERATION 2 - RENAME
# ─────────────────────────────────────────
def rename_files(target_dir: Path, prefix: str, logger: logging.Logger, dry_run: bool) -> dict:
    stats = defaultdict(int)
    logger.info("=" * 55)
    logger.info(f"OPERATION: RENAME - prefix '{prefix}' + date + index")
    logger.info("=" * 55)

    files = sorted([f for f in target_dir.rglob("*") if f.is_file()])
    if not files:
        logger.warning("No files found to rename.")
        return stats

    date_stamp = datetime.datetime.now().strftime("%Y%m%d")

    for idx, file in enumerate(files, start=1):
        new_name = f"{prefix}_{date_stamp}_{idx:03d}{file.suffix.lower()}"
        new_path = file.parent / new_name

        if new_path.exists():
            logger.warning(f"SKIP - target exists: {new_name}")
            stats["skipped"] += 1
            continue

        if dry_run:
            logger.info(f"[DRY-RUN] RENAME  {file.name}  ->  {new_name}")
        else:
            try:
                file.rename(new_path)
                logger.info(f"RENAMED  {file.name}  ->  {new_name}")
                stats["renamed"] += 1
            except OSError as e:
                logger.error(f"FAILED to rename {file.name}: {e}")
                stats["errors"] += 1

    logger.info(f"Rename done - renamed: {stats['renamed']}, skipped: {stats['skipped']}, errors: {stats['errors']}")
    return stats


# ─────────────────────────────────────────
#  OPERATION 3 - CLEAN
# ─────────────────────────────────────────
def clean_files(target_dir: Path, logger: logging.Logger, dry_run: bool) -> dict:
    stats = defaultdict(int)
    logger.info("=" * 55)
    logger.info("OPERATION: CLEAN - remove duplicates and empty folders")
    logger.info("=" * 55)

    hash_map: dict = {}
    for file in target_dir.rglob("*"):
        if not file.is_file():
            continue
        try:
            h = file_hash(file)
        except OSError as e:
            logger.error(str(e))
            stats["errors"] += 1
            continue

        if h in hash_map:
            original = hash_map[h]
            if dry_run:
                logger.info(f"[DRY-RUN] DUPLICATE  {file.name}  (original: {original.name})")
            else:
                try:
                    file.unlink()
                    logger.info(f"DELETED duplicate  {file.name}  (original: {original.name})")
                    stats["duplicates_removed"] += 1
                except OSError as e:
                    logger.error(f"FAILED to delete {file.name}: {e}")
                    stats["errors"] += 1
        else:
            hash_map[h] = file

    for dirpath in sorted(target_dir.rglob("*"), reverse=True):
        if dirpath.is_dir():
            try:
                if not any(dirpath.iterdir()):
                    if dry_run:
                        logger.info(f"[DRY-RUN] REMOVE empty dir  {dirpath.name}/")
                    else:
                        dirpath.rmdir()
                        logger.info(f"REMOVED empty dir  {dirpath.name}/")
                        stats["empty_dirs_removed"] += 1
            except OSError as e:
                logger.error(f"FAILED to remove dir {dirpath}: {e}")
                stats["errors"] += 1

    logger.info(
        f"Clean done - duplicates removed: {stats['duplicates_removed']}, "
        f"empty dirs removed: {stats['empty_dirs_removed']}, errors: {stats['errors']}"
    )
    return stats


# ─────────────────────────────────────────
#  DEMO: CREATE SAMPLE FILES
# ─────────────────────────────────────────
def create_demo_files(target_dir: Path):
    target_dir.mkdir(exist_ok=True)
    samples = [
        ("photo_vacation.jpg",  b"\xff\xd8\xff" + b"\x00" * 50),
        ("screenshot.png",      b"\x89PNG" + b"\x00" * 50),
        ("report_q1.pdf",       b"%PDF-1.4 sample"),
        ("notes.txt",           b"Meeting notes\nAction items:\n- Review PR"),
        ("budget.xlsx",         b"PK\x03\x04" + b"\x00" * 30),
        ("analysis.py",         b"import pandas as pd\nprint('hello')"),
        ("model.ipynb",         b'{"cells":[],"nbformat":4}'),
        ("backup.zip",          b"PK\x03\x04" + b"\x00" * 30),
        # duplicates
        ("copy_of_notes.txt",   b"Meeting notes\nAction items:\n- Review PR"),
        ("notes_backup.txt",    b"Meeting notes\nAction items:\n- Review PR"),
        ("random_file.dat",     b"\x00\x01\x02\x03"),
    ]
    for name, content in samples:
        (target_dir / name).write_bytes(content)

    print(f"Created {len(samples)} sample files in '{target_dir}/'")
    print("\nBefore organising:")
    for f in sorted(target_dir.iterdir()):
        print(f"  {f.name}")


# ─────────────────────────────────────────
#  SHOW DIRECTORY TREE
# ─────────────────────────────────────────
def show_tree(target_dir: Path):
    print("\nAfter organising:")
    for root, dirs, files in os.walk(target_dir):
        dirs.sort()
        level = root.replace(str(target_dir), "").count(os.sep)
        indent = "  " * level
        print(f"{indent}{os.path.basename(root) or target_dir}/")
        for f in sorted(files):
            print(f"{'  ' * (level + 1)}{f}")


# ─────────────────────────────────────────
#  SUMMARY
# ─────────────────────────────────────────
def print_summary(all_stats: dict, target_dir: Path, logger: logging.Logger):
    logger.info("=" * 55)
    logger.info("SUMMARY REPORT")
    logger.info("=" * 55)
    logger.info(f"Target: {target_dir}")
    for op, stats in all_stats.items():
        logger.info(f"  [{op.upper()}]")
        for key, val in stats.items():
            logger.info(f"      {key:<25}: {val}")
    logger.info("All operations completed.")


# ─────────────────────────────────────────
#  MAIN - RUNS AUTOMATICALLY
# ─────────────────────────────────────────
def main():
    target_dir = Path(TARGET_DIR).resolve()

    # Create demo files if directory doesn't exist yet
    if not target_dir.exists():
        print("Demo folder not found - creating sample files...\n")
        create_demo_files(Path(TARGET_DIR))

    if not target_dir.is_dir():
        print(f"ERROR: Not a directory: {target_dir}")
        return

    log_dir = target_dir / LOG_DIR
    logger = setup_logger(log_dir)

    logger.info(f"Target  : {target_dir}")
    logger.info(f"Mode    : {MODE}")
    logger.info(f"Dry-run : {DRY_RUN}")
    if DRY_RUN:
        logger.info("*** DRY-RUN MODE - no files will be changed ***")

    all_stats = {}

    try:
        if MODE in ("sort", "all"):
            all_stats["sort"] = sort_files(target_dir, logger, DRY_RUN)

        if MODE in ("rename", "all"):
            all_stats["rename"] = rename_files(target_dir, PREFIX, logger, DRY_RUN)

        if MODE in ("clean", "all"):
            all_stats["clean"] = clean_files(target_dir, logger, DRY_RUN)

        print_summary(all_stats, target_dir, logger)
        show_tree(target_dir)

    except KeyboardInterrupt:
        logger.warning("Interrupted by user.")
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")


main()
