# Development

## Architecture

- `ui/`: PySide6 悬浮窗、详情卡片、设置页。
- `detectors/`: 状态检测 provider。
- `services/`: 开机自启、Codex 启动/聚焦、Usage 显示。
- `config/`: JSON 配置读写。
- `utils/`: 路径和日志。

## Detector Priority

1. Codex 进程不存在：程序退出或显示离线。
2. 手动状态覆盖自动检测。
3. 运行中优先于失败、成功、空闲。
4. 无明确状态时显示空闲。

## Privacy

本地 session provider 只保留事件结构字段，例如 `type`、`payload.type`、`status`、`name`，不返回会话正文。

## Adding a Provider

实现 `DetectorProvider.detect(settings)` 并返回 `ProviderResult`。然后在 `DetectorManager` 中注册 provider。
