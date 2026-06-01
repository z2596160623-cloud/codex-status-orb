# Codex Status Orb

一个为 Codex 桌面版设计的 Windows 悬浮状态指示器，用类似输入法皮肤的方式显示 Codex 的运行状态、任务结果和使用额度。

Codex Status Orb is a compact Windows floating status widget for the Codex desktop app. It stays on top, follows the Codex app lifecycle, and surfaces task status without pretending that undocumented usage data is always available.

> Status lights: yellow flashing means running, green steady means the latest task completed, red/yellow alternating means failure or user action needed, and no bright lamp means Codex is open but idle.

## Features

- 小巧精致的透明圆角悬浮窗，支持拖拽、置顶、位置记忆和托盘。
- Codex 进程/窗口检测：默认识别 `Codex.exe` 与 `codex.exe`，可在设置中修改。
- 自动随 Codex 关闭而退出，可在设置中关闭这个行为。
- 状态检测 provider 架构：进程、窗口、本地 session、日志、UI 自动化、OCR 都可独立扩展。
- 右键菜单：打开 Codex、刷新状态、手动状态、查看日志、设置、隐藏到托盘、开机自启、退出。
- Usage 显示遵循真实数据原则：可读则显示，不可读则显示“额度读取不可用”，并支持手动填写。
- PyInstaller 打包脚本和 GitHub Actions 工作流。

## Screenshot

截图占位：发布前请在 `docs/images/` 中添加悬浮窗、详情卡片和设置页截图。

## Install

```powershell
git clone https://github.com/z2596160623-cloud/codex-status-orb.git
cd codex-status-orb
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

如果你的系统没有 `py` 启动器，也可以使用 `python -m venv .venv`。请先从 Python 官网安装 Python 3.10+。

## Run

```powershell
codex-status-orb
```

或者：

```powershell
python -m codex_status_orb
```

如果希望它等待 Codex 启动并自动拉起悬浮窗，可以运行 watcher：

```powershell
pythonw -m codex_status_orb --watch
```

设置页里的“开机自启”会注册 watcher 模式。

## Build EXE

```powershell
.\scripts\build.ps1
```

生成物位于 `dist\CodexStatusOrb\CodexStatusOrb.exe`。

## Configuration

设置文件默认保存到：

```text
%APPDATA%\Codex Status Orb\settings.json
```

可配置项包括 Codex 进程名、窗口标题关键词、检测间隔、开机自启、置顶、透明效果、Usage 显示、UI 自动化/OCR、悬浮窗大小、主题、状态颜色、日志路径和随 Codex 关闭自动退出。

## Usage Limits

Codex Status Orb 不伪造剩余额度。当前 Codex 的真实额度请以官方 Codex usage dashboard 为准。本项目会：

- 优先显示用户手动填写的额度/刷新时间。
- 不读取非官方、不稳定或可能过期的本地缓存。
- 无稳定来源时显示“额度读取不可用”。
- 允许点击打开 Codex usage dashboard。

## Roadmap

- 更精细的本地任务状态解析。
- 可选 Windows OCR provider。
- 多主题和状态动画编辑器。
- 自动截图生成 README 图片。
- 安装器和签名发布流程。

## GitHub Topics

`codex`, `openai-codex`, `windows`, `desktop-widget`, `pyside6`, `python`, `status-monitor`, `floating-widget`

## Star

如果这个小工具让 Codex 的状态更容易被看见，欢迎 Star。它会帮助更多 Windows 用户发现并改进这个项目。

## License

MIT
