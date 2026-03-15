# ChatGPT Atlas voice-input fix + HTML5 video speed compatibility

[中文说明](./README.md)

This repository fixes two things at the same time:

1. It makes ChatGPT voice input on `chatgpt.com` more reliable inside `ChatGPT Atlas`.
2. It keeps HTML5 video speed control available on normal sites without injecting anything into ChatGPT or other OpenAI pages.

## What the local audit found

- Atlas app version: `1.2026.63.9`
- `chatgpt.com` microphone permission was already set to allow
- The Atlas app bundle already had microphone entitlement
- The imported suspicious extensions mostly appeared as imported-but-inactive in the captured Atlas profile
- The strongest concrete local mismatch was Atlas's saved audio-input ranking:
  - `C2422HE (413c:c00b)`
  - `MacBook Pro Microphone (Built-in)`
  - `iPhone Microphone`
  - `Microsoft Teams Audio Device (Virtual)`
- macOS itself still reported `MacBook Pro Microphone` as the default input device

So the most actionable fix on this machine was not "delete all extensions". It was to correct Atlas's own preferred input order first.

## Quick fix

Quit Atlas first, then run:

```bash
cd /Users/ae23069/chatgpt-atlas-voice-video-speed-fix
python3 scripts/atlas_audit.py
osascript -e 'quit app "ChatGPT Atlas"'
python3 scripts/atlas_fix_audio_priority.py
open -a "ChatGPT Atlas"
```

The fix script will:

- detect the most likely active Atlas profile
- back up the original `Preferences`
- move `MacBook Pro Microphone (Built-in)` to the top of Atlas's audio-input ranking
- avoid editing `Secure Preferences`

Preview-only mode:

```bash
python3 scripts/atlas_fix_audio_priority.py --dry-run
```

## Rollback

### Roll back the Atlas audio-priority fix

1. Quit Atlas
2. Copy the newest `Preferences.backup.*.json` back over `Preferences`
3. Reopen Atlas

Example:

```bash
cp "/Users/ae23069/Library/Application Support/com.openai.atlas/browser-data/host/user-NX0gb1Ma6rzrYbVOJd0QqARI__70137ebb-105d-472a-be7f-0f7dabfb0e42/Preferences.backup.20260315-230615.json" "/Users/ae23069/Library/Application Support/com.openai.atlas/browser-data/host/user-NX0gb1Ma6rzrYbVOJd0QqARI__70137ebb-105d-472a-be7f-0f7dabfb0e42/Preferences"
```

### Roll back the video-speed userscript

- disable the script in Tampermonkey
- or delete it entirely
- if you added site exclusions in extensions, remove the `chatgpt.com` exclusions to restore the previous behavior

## Verification order

1. Open `https://chatgpt.com/`
2. Check that the voice button is visible
3. Start voice input and verify that recording begins and speech becomes text
4. Only if voice still fails, continue with extension isolation:
   - `Immersive Translate`
   - `Adobe Acrobat`
   - `ExpressKeys`
   - `iCloud Passwords`
   - `Zotero Connector`

## If you re-enable imported extensions later

### Immersive Translate

Add these URLs to its exclusion list:

- `https://chatgpt.com/*`
- `https://chat.openai.com/*`
- `https://chat.com/*`
- `https://auth.openai.com/*`

Keep translation, injected UI, floating buttons, and input-box rewriting off for those pages.

### Adobe Acrobat

Do not disable it globally. The safer path is:

1. open Atlas extensions
2. find Adobe Acrobat
3. set site access to `On specific sites`
4. keep only the sites where you actually want Acrobat helpers
5. make sure `chatgpt.com` is not included

## HTML5 video speed userscript

The old clue came from an older `HTML5 Video Playing Tools` userscript stored in Chrome `Profile 2`, but this repository ships a rewritten lightweight version instead of reusing the heavy original.

- File: [`userscript/atlas-safe-html5-video-speed.user.js`](./userscript/atlas-safe-html5-video-speed.user.js)
- Scope: normal pages with HTML5 `video`
- Default exclusions:
  - `chatgpt.com`
  - `*.chatgpt.com`
  - `chat.openai.com`
  - `chat.com`
  - `auth.openai.com`
  - `*.openai.com`

### Features

- `]` increases speed by `0.1`
- `[` decreases speed by `0.1`
- `\` resets to `1.0x`
- remembers the last playback speed
- ignores `input`, `textarea`, and `contenteditable`
- scans open Shadow DOM for `video`

### Install

1. Install Tampermonkey in Atlas or another Chromium browser
2. Open the userscript:
   - [raw install link](https://raw.githubusercontent.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix/main/userscript/atlas-safe-html5-video-speed.user.js)
3. Enable it
4. Test on normal video pages

## Helper files

- [`scripts/atlas_audit.py`](./scripts/atlas_audit.py): prints the Atlas version, mic permission, input ranking, and suspicious extension state
- [`scripts/atlas_fix_audio_priority.py`](./scripts/atlas_fix_audio_priority.py): backs up and fixes Atlas audio-input priority
- [`docs/extension-matrix.md`](./docs/extension-matrix.md): extension risk matrix
- [`docs/screenshot-checklist.md`](./docs/screenshot-checklist.md): screenshot checklist

## Clean-profile comparison

If voice still fails after the audio-priority fix, create a clean Atlas profile with no extensions and test the same ChatGPT account there:

- clean profile works, old profile fails: likely profile pollution or extension conflict
- clean profile also fails: likely an Atlas compatibility regression on the current build

## Known limits

- In the captured Atlas profile, the suspicious extensions did not appear active, so extension conflict is a secondary risk here rather than the strongest direct finding
- Chromium protects `Secure Preferences`, and this repository intentionally does not patch it directly
- If you want an external microphone instead of the built-in one, pass your own device name:

```bash
python3 scripts/atlas_fix_audio_priority.py --device "Your device name"
```

## Public URL

- GitHub repository: [zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix](https://github.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix)
