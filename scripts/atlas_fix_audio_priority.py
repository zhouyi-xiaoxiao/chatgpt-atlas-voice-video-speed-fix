#!/usr/bin/env python3
"""Backup Atlas Preferences and move a preferred input device to the top."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ATLAS_HOST = Path.home() / "Library/Application Support/com.openai.atlas/browser-data/host"
DEFAULT_DEVICE = "MacBook Pro Microphone (Built-in)"


def atlas_running() -> bool:
    result = subprocess.run(
        ["pgrep", "-f", "/Applications/ChatGPT Atlas.app/Contents/MacOS/ChatGPT Atlas"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def find_profile(explicit_profile: str | None) -> Path:
    if explicit_profile:
        prefs_path = Path(explicit_profile).expanduser().resolve()
        if prefs_path.name != "Preferences":
            prefs_path = prefs_path / "Preferences"
        if not prefs_path.exists():
            raise FileNotFoundError(f"Preferences file not found: {prefs_path}")
        return prefs_path

    candidates: list[tuple[int, float, Path]] = []
    for prefs_path in ATLAS_HOST.glob("*/Preferences"):
        try:
            data = load_json(prefs_path)
        except Exception:
            continue

        mic_entries = (
            data.get("profile", {})
            .get("content_settings", {})
            .get("exceptions", {})
            .get("media_stream_mic", {})
        )
        ranking = data.get("media", {}).get("audio_input", {}).get("user_preference_ranking", [])
        score = 0
        if any("chatgpt.com" in key for key in mic_entries):
            score += 10
        if ranking:
            score += 1
        candidates.append((score, prefs_path.stat().st_mtime, prefs_path))

    if not candidates:
        raise FileNotFoundError(f"No Atlas Preferences file found under {ATLAS_HOST}")

    candidates.sort(reverse=True)
    return candidates[0][2]


def choose_device_name(ranking: list[str], requested: str) -> str:
    requested_folded = requested.casefold()

    for item in ranking:
        item_folded = item.casefold()
        if item_folded == requested_folded or requested_folded in item_folded:
            return item

    return requested


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--device",
        default=DEFAULT_DEVICE,
        help=f"Preferred audio input to move to the top. Default: {DEFAULT_DEVICE!r}",
    )
    parser.add_argument(
        "--profile",
        help="Path to Atlas profile directory or directly to the Preferences file.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the change without writing it.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow editing even if Atlas currently appears to be running.",
    )
    args = parser.parse_args()

    if atlas_running() and not args.force:
        print("Atlas is currently running. Quit the app first, then rerun this script.", file=sys.stderr)
        return 2

    prefs_path = find_profile(args.profile)
    data = load_json(prefs_path)

    media = data.setdefault("media", {})
    audio_input = media.setdefault("audio_input", {})
    ranking = list(audio_input.get("user_preference_ranking", []))
    chosen_device = choose_device_name(ranking, args.device)
    new_ranking = [chosen_device] + [item for item in ranking if item != chosen_device]

    if ranking == new_ranking:
        print(f"No change needed. {chosen_device!r} is already first.")
        print(f"Preferences: {prefs_path}")
        return 0

    print(f"Preferences: {prefs_path}")
    print("Old ranking:")
    for item in ranking:
      print(f"  - {item}")
    print("New ranking:")
    for item in new_ranking:
      print(f"  - {item}")

    if args.dry_run:
        return 0

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = prefs_path.with_name(f"Preferences.backup.{timestamp}.json")
    shutil.copy2(prefs_path, backup_path)

    audio_input["user_preference_ranking"] = new_ranking
    with prefs_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, separators=(",", ":"))

    print(f"Backup written to: {backup_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
