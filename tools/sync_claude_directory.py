#!/usr/bin/env python3
"""Refresh claude-directory/ from the repository root, then check it.

claude-directory/ is the folder submitted to the Claude plugin directory.
It must hold only the Claude Code plugin (manifest, icon, .mcp.json, skills)
so that the Codex plugin config and the install docs, which read the
XNURTA_TOKEN environment variable, stay outside the submitted folder.

Usage:
    python tools/sync_claude_directory.py          # copy, then check
    python tools/sync_claude_directory.py --check  # check only (exit 1 if out of date)
"""
import argparse
import filecmp
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "claude-directory"

# (source relative to ROOT, destination relative to DEST)
COPIES = [
    (".claude-plugin/plugin.json", ".claude-plugin/plugin.json"),
    (".claude-plugin/icon.png", ".claude-plugin/icon.png"),
    (".mcp.json", ".mcp.json"),
    ("skills", "skills"),
]
# Files in DEST that are not copied from ROOT.
OWN_FILES = {"README.md"}

ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml",
                    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
UNVERIFIED_TEXT_LIMIT = 500 * 1024
CREDENTIAL_PATTERNS = [
    re.compile(r"XNURTA_TOKEN"),
    re.compile(r"bearer_token_env_var"),
    re.compile(r"\$\{?[A-Z][A-Z0-9_]*(TOKEN|KEY|SECRET)\b"),
]


def copy_all() -> None:
    for src_rel, dst_rel in COPIES:
        src, dst = ROOT / src_rel, DEST / dst_rel
        if dst.exists():
            shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    # Remove anything in DEST that no longer comes from ROOT.
    expected = {Path(d).parts[0] for _, d in COPIES} | OWN_FILES
    for item in DEST.iterdir():
        if item.name not in expected:
            shutil.rmtree(item) if item.is_dir() else item.unlink()


def out_of_date() -> list:
    stale = []
    for src_rel, dst_rel in COPIES:
        src, dst = ROOT / src_rel, DEST / dst_rel
        if not dst.exists():
            stale.append(dst_rel)
        elif src.is_dir():
            cmp = filecmp.dircmp(src, dst)
            stack = [cmp]
            while stack:
                c = stack.pop()
                if c.left_only or c.right_only or c.diff_files or c.funny_files:
                    stale.append(dst_rel)
                    break
                stack.extend(c.subdirs.values())
        elif not filecmp.cmp(src, dst, shallow=False):
            stale.append(dst_rel)
    return stale


def check() -> int:
    errors, warnings = [], []
    text_bytes = 0
    for path in sorted(DEST.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(DEST).as_posix()
        suffix = path.suffix.lower()
        if suffix not in IMAGE_SUFFIXES:
            text_bytes += path.stat().st_size
        if suffix not in ALLOWED_SUFFIXES:
            warnings.append(f"file type accepted only from Verified organizations: {rel}")
        if suffix in IMAGE_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for pattern in CREDENTIAL_PATTERNS:
            for m in pattern.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                errors.append(f"possible credential reference {m.group(0)!r}: {rel}:{line}")
        for m in re.finditer(r"\]\(([^)#]+)\)", text):
            target = m.group(1).strip()
            if "://" in target or target.startswith("mailto:"):
                continue
            resolved = (path.parent / target).resolve()
            if DEST.resolve() not in resolved.parents and resolved != DEST.resolve():
                errors.append(f"link leaves the submitted folder: {rel} -> {target}")

    if text_bytes > UNVERIFIED_TEXT_LIMIT:
        warnings.append(
            f"text files total {text_bytes / 1024:.0f} KiB; over the 500 KiB limit "
            "that applies until the organization is Verified")

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="only check; fail if claude-directory/ is out of date")
    args = parser.parse_args()
    if args.check:
        stale = out_of_date()
        if stale:
            print("ERROR claude-directory/ is out of date: " + ", ".join(stale))
            print("Run: python tools/sync_claude_directory.py")
            return 1
    else:
        copy_all()
        print("claude-directory/ refreshed from the repository root")
    return check()


if __name__ == "__main__":
    sys.exit(main())
