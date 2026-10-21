#!/usr/bin/env python3
"""Run an experiment with a self-contained reproducibility record.

Example:
  python scripts/run_versioned_experiment.py \
    --name dense_bm25_v2 --config config/base_config.yaml \
    --data dataset/decision_bridge_hotpotqa_v1.jsonl \
    --index tmp/flashrag_index/wiki18 \
    --seed 2024 -- \
    python scripts/run_decision_bridge_dense_bm25_rerank_probe.py \
      --output-dir '{run_dir}'

The literal ``{run_dir}`` is replaced with a newly-created, timestamped output
directory under ``experiments/``.  This wrapper records the working-tree patch
instead of requiring a clean Git tree, so unfinished code can still be traced.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import platform
import subprocess
import shutil
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
LARGE_FILE_HASH_LIMIT = 256 * 1024 * 1024


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_name(value: str) -> str:
    cleaned = "".join(char if char.isalnum() or char in "-_." else "_" for char in value)
    return cleaned.strip("._") or "experiment"


def run_git(*args: str) -> tuple[int, str]:
    result = subprocess.run(
        ["git", *args], cwd=REPO_ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    return result.returncode, result.stdout


def file_fingerprint(raw_path: str, hash_large: bool = False) -> dict[str, Any]:
    path = Path(raw_path).expanduser()
    if not path.is_absolute():
        path = (REPO_ROOT / path).resolve()
    record: dict[str, Any] = {"path": str(path), "exists": path.exists()}
    if path.is_file():
        stat = path.stat()
        record.update(
            {
                "kind": "file",
                "bytes": stat.st_size,
                "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
            }
        )
        if stat.st_size > LARGE_FILE_HASH_LIMIT and not hash_large:
            record.update(
                {
                    "sha256": None,
                    "hash_status": "omitted_large_file",
                    "hash_limit_bytes": LARGE_FILE_HASH_LIMIT,
                }
            )
            return record
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        record.update({"sha256": digest.hexdigest(), "hash_status": "computed"})
    elif path.is_dir():
        stat = path.stat()
        record.update({"kind": "directory", "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat()})
    return record


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def snapshot_source(run_dir: Path) -> dict[str, Any]:
    details: dict[str, Any] = {}
    for label, args in {
        "head": ("rev-parse", "HEAD"),
        "branch": ("branch", "--show-current"),
        "status": ("status", "--short", "--untracked-files=normal"),
    }.items():
        code, text = run_git(*args)
        details[label] = text.strip()

    # Limit the binary diff to paths Git has already identified as modified.
    # Running ``git diff --binary HEAD`` without pathspecs can stream enormous
    # locally-present assets in a research worktree before an experiment starts.
    code, names = run_git("diff", "--name-only", "HEAD")
    changed_paths = [name for name in names.splitlines() if name]
    if changed_paths:
        code, text = run_git("diff", "--binary", "HEAD", "--", *changed_paths)
    else:
        code, text = 0, ""
    details["tracked_diff"] = {"available": code == 0, "paths": changed_paths}
    (run_dir / "source_changes.patch").write_text(text, encoding="utf-8")

    untracked = "\n".join(
        line[3:] for line in details["status"].splitlines() if line.startswith("?? ")
    )
    details["untracked"] = untracked
    (run_dir / "untracked_files.txt").write_text(untracked, encoding="utf-8")
    return details


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Short experiment label; a UTC timestamp is appended.")
    parser.add_argument("--out-root", default="experiments", help="Output root, relative to repository root by default.")
    parser.add_argument("--description", default="")
    parser.add_argument("--config", action="append", default=[], help="Configuration file to fingerprint (repeatable).")
    parser.add_argument("--data", action="append", default=[], help="Dataset or manifest to fingerprint (repeatable).")
    parser.add_argument("--index", action="append", default=[], help="Index file/directory to record (repeatable).")
    parser.add_argument("--seed", type=int, help="Random seed, if applicable.")
    parser.add_argument("--source", action="append", default=[],
                        help="Snapshot a source file, including untracked files (repeatable).")
    parser.add_argument(
        "--hash-large-inputs",
        action="store_true",
        help="Compute SHA-256 for inputs over 256 MiB; use only when the one-time cost is intended.",
    )
    parser.add_argument("command", nargs=argparse.REMAINDER, help="Command after --; use {run_dir} for its output directory.")
    args = parser.parse_args()
    if args.command and args.command[0] == "--":
        args.command = args.command[1:]
    if not args.command:
        parser.error("provide the experiment command after --")
    return args


def main() -> int:
    args = parse_args()
    out_root = Path(args.out_root)
    if not out_root.is_absolute():
        out_root = REPO_ROOT / out_root
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
    run_dir = out_root / f"{safe_name(args.name)}_{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    command = [item.replace("{run_dir}", str(run_dir)) for item in args.command]

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "status": "running",
        "name": args.name,
        "description": args.description,
        "started_at_utc": utc_now(),
        "repository_root": str(REPO_ROOT),
        "command": command,
        "seed": args.seed,
        "environment": {"python": sys.version, "platform": platform.platform(), "cwd": os.getcwd()},
        "inputs": {
            "configs": [file_fingerprint(value, args.hash_large_inputs) for value in args.config],
            "datasets": [file_fingerprint(value, args.hash_large_inputs) for value in args.data],
            "indexes": [file_fingerprint(value, args.hash_large_inputs) for value in args.index],
        },
        "git": snapshot_source(run_dir),
    }
    manifest["source_snapshots"] = []
    for raw in args.source:
        source = (REPO_ROOT / raw).resolve()
        relative = source.relative_to(REPO_ROOT)
        destination = run_dir / "source_snapshot" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        manifest["source_snapshots"].append(file_fingerprint(str(source)))
    write_json(run_dir / "manifest.json", manifest)

    with (run_dir / "stdout_stderr.log").open("w", encoding="utf-8") as log:
        log.write("$ " + subprocess.list2cmdline(command) + "\n\n")
        log.flush()
        completed = subprocess.run(command, cwd=REPO_ROOT, stdout=log, stderr=subprocess.STDOUT)

    manifest["status"] = "completed" if completed.returncode == 0 else "failed"
    manifest["return_code"] = completed.returncode
    manifest["finished_at_utc"] = utc_now()
    write_json(run_dir / "manifest.json", manifest)
    print(json.dumps({"run_dir": str(run_dir), "status": manifest["status"]}, ensure_ascii=False))
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
