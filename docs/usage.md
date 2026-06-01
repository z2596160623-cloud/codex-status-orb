# Usage

## Basic Workflow

1. 启动 Codex 桌面版。
2. 运行 `codex-status-orb`。
3. 拖动悬浮窗到合适位置。
4. 左键单击展开详情卡片。
5. 左键双击打开或聚焦 Codex。
6. 右键打开菜单。

## Status Colors

- 黄色：Codex 正在执行任务、运行工具或处理中。
- 绿色：最近一次任务完成。
- 红色：最近一次任务失败、报错、无响应、网络异常或额度不足。
- 蓝色/白色：Codex 已打开但空闲或没有明确结果。
- 程序退出：Codex 关闭且“随 Codex 关闭自动退出”开启。

## Usage Display

本项目不会伪造额度，也不会读取非官方、不稳定或可能过期的本地缓存。真实额度不可读时会显示“Usage unavailable”。你可以在设置中填写手动额度文本，例如：

```text
5h 49% used / weekly 13% used / resets 23:30
```

点击右键菜单中的“打开 Usage 页面”可以打开官方 Codex usage dashboard。
