# ChatGPT Atlas 语音输入修复 + 网页视频倍速兼容

[English guide](./README.en.md)

这个仓库解决两件事:

1. 让 `ChatGPT Atlas` 里的 `chatgpt.com` 更稳定地恢复语音输入。
2. 保留普通网页上的 HTML5 视频倍速能力，而且明确不去碰 ChatGPT / OpenAI 页面。

## 这次本机排查到的关键信息

- Atlas 应用版本: `1.2026.63.9`
- Atlas 已有 `chatgpt.com` 麦克风站点权限: `Allow`
- Atlas 应用本身带有麦克风权限 entitlement
- 当前抓到的 Atlas profile 里，怀疑的导入扩展大多是“已导入但未激活”
- 最强的本地异常信号不是站点权限，而是 Atlas 自己保存的音频输入优先级:
  - `C2422HE (413c:c00b)`
  - `MacBook Pro Microphone (Built-in)`
  - `iPhone Microphone`
  - `Microsoft Teams Audio Device (Virtual)`
- 与此同时，macOS 系统默认输入设备是 `MacBook Pro Microphone`

这意味着: 这台机器上，最值得先修的不是“强行删扩展”，而是 Atlas 很可能把录音优先落到了不合适的输入设备上。

## 快速修复

先退出 Atlas，然后运行:

```bash
cd /Users/ae23069/chatgpt-atlas-voice-video-speed-fix
python3 scripts/atlas_audit.py
osascript -e 'quit app "ChatGPT Atlas"'
python3 scripts/atlas_fix_audio_priority.py
open -a "ChatGPT Atlas"
```

这个修复脚本会:

- 自动找到最像“当前在用”的 Atlas profile
- 备份原始 `Preferences`
- 把 `MacBook Pro Microphone (Built-in)` 移到 Atlas 音频输入优先级第一位
- 不修改带完整性校验的 `Secure Preferences`

如果你想先预览不落盘:

```bash
python3 scripts/atlas_fix_audio_priority.py --dry-run
```

## 回滚

### 回滚 Atlas 音频优先级修复

1. 退出 Atlas
2. 把最新的 `Preferences.backup.*.json` 覆盖回 `Preferences`
3. 重新打开 Atlas

示例:

```bash
cp "/Users/ae23069/Library/Application Support/com.openai.atlas/browser-data/host/user-NX0gb1Ma6rzrYbVOJd0QqARI__70137ebb-105d-472a-be7f-0f7dabfb0e42/Preferences.backup.20260315-230615.json" "/Users/ae23069/Library/Application Support/com.openai.atlas/browser-data/host/user-NX0gb1Ma6rzrYbVOJd0QqARI__70137ebb-105d-472a-be7f-0f7dabfb0e42/Preferences"
```

### 回滚视频倍速脚本

- 在 Tampermonkey 里禁用这个脚本
- 或者直接删除这个脚本
- 如果你做过扩展站点排除，把 `chatgpt.com` 从排除名单里移除即可恢复原状

## 验证顺序

1. 打开 `https://chatgpt.com/`
2. 确认语音按钮可见
3. 点一下语音输入，观察是否能开始录音并转成文字
4. 如果仍异常，再做扩展隔离:
   - `Immersive Translate`
   - `Adobe Acrobat`
   - `ExpressKeys`
   - `iCloud Passwords`
   - `Zotero Connector`

扩展排查顺序这样安排，是因为这几类扩展最容易碰输入框、页面注入和浮层。

## 如果以后重新启用扩展

### Immersive Translate

把这些 URL 加到它的排除名单里:

- `https://chatgpt.com/*`
- `https://chat.openai.com/*`
- `https://chat.com/*`
- `https://auth.openai.com/*`

目标是同时关掉:

- 自动翻译
- 页面注入
- 浮球
- 输入框改写

### Adobe Acrobat

不要全局禁用它。更稳的做法是:

1. 打开 Atlas 扩展管理页
2. 找到 Adobe Acrobat
3. 把 Site access 改成 `On specific sites`
4. 只保留你真要它工作的站点
5. 明确不要包含 `chatgpt.com`

## HTML5 视频倍速方案

旧方案线索来自 Chrome `Profile 2` 里的 `HTML5 Video Playing Tools` userscript，但这个仓库没有直接搬旧脚本，而是重写成了更轻、更可控的版本:

- 文件: [`userscript/atlas-safe-html5-video-speed.user.js`](./userscript/atlas-safe-html5-video-speed.user.js)
- 作用范围: 普通网页 HTML5 `video`
- 默认排除:
  - `chatgpt.com`
  - `*.chatgpt.com`
  - `chat.openai.com`
  - `chat.com`
  - `auth.openai.com`
  - `*.openai.com`

### 功能

- `]` 加速 `+0.1`
- `[` 减速 `-0.1`
- `\` 恢复 `1.0x`
- 记住上次倍速
- 忽略 `input` / `textarea` / `contenteditable`
- 支持 open Shadow DOM 里的 `video`

### 安装

1. 在 Atlas 或 Chrome 里安装 Tampermonkey
2. 打开脚本文件:
   - [raw install link](https://raw.githubusercontent.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix/main/userscript/atlas-safe-html5-video-speed.user.js)
3. 确认脚本已启用
4. 到普通视频网页测试

## 仓库里的辅助文件

- [`scripts/atlas_audit.py`](./scripts/atlas_audit.py): 打印 Atlas 版本、麦克风权限、音频输入优先级、可疑扩展状态
- [`scripts/atlas_fix_audio_priority.py`](./scripts/atlas_fix_audio_priority.py): 备份并修复 Atlas 音频输入优先级
- [`docs/extension-matrix.md`](./docs/extension-matrix.md): 扩展风险矩阵
- [`docs/screenshot-checklist.md`](./docs/screenshot-checklist.md): 截图清单

## 干净 profile 对照

如果修完音频优先级后语音还是不正常，建议再做一次 Atlas 干净 profile 对照:

1. 新建一个没有扩展的新 Atlas profile
2. 登录同一个 ChatGPT 账号
3. 只测试 `chatgpt.com` 语音输入

判断方式:

- 干净 profile 正常，旧 profile 异常: 更像 profile 污染或扩展冲突
- 干净 profile 也异常: 更像 Atlas 当前版本兼容性问题

## 已知限制

- 这次抓到的 Atlas profile 里，怀疑扩展并没有显示为 active，所以“扩展冲突”目前更像二级风险，不是一级结论
- `Secure Preferences` 带 Chromium 完整性保护，这个仓库刻意不去硬改它
- 如果你依赖外接麦克风而不是内建麦克风，请在运行修复脚本时改成你自己的设备名:

```bash
python3 scripts/atlas_fix_audio_priority.py --device "你的设备名"
```

## 公开地址

- GitHub repository: [zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix](https://github.com/zhouyi-xiaoxiao/chatgpt-atlas-voice-video-speed-fix)
