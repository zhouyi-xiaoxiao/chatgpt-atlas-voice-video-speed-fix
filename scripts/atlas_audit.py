#!/usr/bin/env python3
"""Print a compact Atlas audit for voice-input debugging."""

from __future__ import annotations

import json
import plistlib
from pathlib import Path

ATLAS_APP = Path("/Applications/ChatGPT Atlas.app")
ATLAS_PLIST = ATLAS_APP / "Contents/Info.plist"
ATLAS_HOST = Path.home() / "Library/Application Support/com.openai.atlas/browser-data/host"

SUSPECT_EXTENSIONS = {
    "bpoadfkcbjbfhfodiogcnhhhpibjhbnh": "Immersive Translate",
    "efaidnbmnnnibpcajpcglclefindmkaj": "Adobe Acrobat",
    "blgcbajigpdfohpgcmbbfnphcgifjopc": "ExpressKeys",
    "pejdijmoenmkgeppbflobdenhhabjlaj": "iCloud Passwords",
    "ekhagklcjbdpajgpjgmbionohlpdbjgc": "Zotero Connector",
    "ejcfepkfckglbgocfkanmcdngdijcgld": "ChatGPT Search",
}


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def print_app_version() -> None:
    with ATLAS_PLIST.open("rb") as handle:
        plist = plistlib.load(handle)

    print("Atlas app")
    print(f"  bundle id : {plist.get('CFBundleIdentifier')}")
    print(f"  version   : {plist.get('CFBundleShortVersionString')}")
    print(f"  build     : {plist.get('CFBundleVersion')}")
    print()


def pick_profile() -> Path:
    best: tuple[int, float, Path] | None = None
    for prefs_path in ATLAS_HOST.glob("*/Preferences"):
        data = read_json(prefs_path)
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
        candidate = (score, prefs_path.stat().st_mtime, prefs_path)
        if best is None or candidate > best:
            best = candidate

    if best is None:
        raise SystemExit(f"No Atlas profile found under {ATLAS_HOST}")

    return best[2]


def print_profile_summary(prefs_path: Path) -> None:
    prefs = read_json(prefs_path)
    secure_prefs = read_json(prefs_path.with_name("Secure Preferences"))

    mic_entries = (
        prefs.get("profile", {})
        .get("content_settings", {})
        .get("exceptions", {})
        .get("media_stream_mic", {})
    )
    ranking = prefs.get("media", {}).get("audio_input", {}).get("user_preference_ranking", [])
    extensions = secure_prefs.get("extensions", {}).get("settings", {})

    print("Atlas profile")
    print(f"  path      : {prefs_path.parent}")
    print("  mic rules :")
    for key, value in mic_entries.items():
        if "chatgpt.com" in key or "openai" in key:
            print(f"    - {key} -> {value.get('setting')}")
    if not mic_entries:
        print("    - none")

    print("  audio input ranking :")
    for item in ranking:
        print(f"    - {item}")
    if not ranking:
        print("    - none")

    print("  suspect extensions :")
    for ext_id, short_name in SUSPECT_EXTENSIONS.items():
        entry = extensions.get(ext_id, {})
        manifest_name = entry.get("manifest", {}).get("name", short_name)
        active_bit = entry.get("active_bit")
        disable_reasons = entry.get("disable_reasons")
        print(
            f"    - {manifest_name}: active_bit={active_bit!r}, disable_reasons={disable_reasons!r}"
        )


def main() -> None:
    print_app_version()
    print_profile_summary(pick_profile())


if __name__ == "__main__":
    main()
