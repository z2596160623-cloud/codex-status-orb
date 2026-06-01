# Release Notes Template

## Release title

Codex Status Orb v0.1.2

## Short description

Windows floating status orb for the Codex desktop app.

## Chinese description

Codex Status Orb 是一个为 Codex 桌面版设计的 Windows 悬浮状态指示器，用类似输入法皮肤的方式显示 Codex 的运行状态、最近任务结果和使用额度。

## English description

Codex Status Orb is a compact Windows floating status widget for the Codex desktop app. It follows the Codex lifecycle, stays on top, and provides honest status and usage fallbacks.

## Release body

首个公开版本，包含：

- 竖向三灯交通灯悬浮窗、拖拽、置顶、托盘。
- Codex 进程/窗口检测。
- 本地 session/log 保守状态检测。
- 手动状态和手动 Usage 文本；默认不读取不可靠 usage cache。
- 设置页、开机自启、PyInstaller 打包脚本。

Known limitations:

- Codex usage 没有稳定公开本地 API 时会显示不可用。
- UI 自动化和 OCR provider 为可选实验功能。
