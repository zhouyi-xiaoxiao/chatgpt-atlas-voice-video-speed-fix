# Atlas extension matrix

This matrix reflects the captured Atlas profile used for this fix.

| Extension | Why it matters | Evidence from the captured Atlas profile | Recommended action |
| --- | --- | --- | --- |
| Immersive Translate | Injects at `document_start` on broad page matches if enabled. | Imported, but `active_bit=false` and `disable_reasons=[1,2]` in `Secure Preferences`. | If you ever re-enable it, add `https://chatgpt.com/*`, `https://chat.openai.com/*`, `https://chat.com/*`, and `https://auth.openai.com/*` to its exclusion list. |
| Adobe Acrobat | Ships a dedicated `https://chatgpt.com/*` content script if enabled. | Imported, but `active_bit=false` and `disable_reasons=[1,2]` in `Secure Preferences`. | If you re-enable it, set site access to specific sites and leave `chatgpt.com` out. |
| ExpressKeys | Password managers often inject into forms and editable controls. | Imported, but inactive in the captured profile. | Only isolate it if ChatGPT voice still fails after the audio-input fix. |
| iCloud Passwords | Can inject into form-related surfaces on some Chromium builds. | Imported, but inactive in the captured profile. | Same as above: isolate only if needed. |
| Zotero Connector | Less likely than translation/PDF tools, but still a page-script candidate. | Imported, but inactive in the captured profile. | Same as above: isolate only if needed. |
| ChatGPT Search | Targets `*.chatgpt.com` when enabled. | Imported, but inactive in the captured profile. | Leave disabled for Atlas unless you explicitly need it there. |

Bottom line: on this machine, the extensions looked suspicious at first, but the captured Atlas profile did not show them as active. The strongest concrete local signal was the saved audio-input ranking, which preferred `C2422HE` ahead of the built-in microphone even though macOS itself had `MacBook Pro Microphone` as the default input device.
