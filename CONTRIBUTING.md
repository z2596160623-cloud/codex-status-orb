# Contributing

感谢你愿意改进 Codex Status Orb。

## Development

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev,automation,ocr]"
pytest
```

## Principles

- 不伪造 Codex usage 数据。
- 检测逻辑必须可关闭、低 CPU、可降级。
- 默认不读取或展示用户会话正文。
- Windows 行为需要有异常处理和用户可见的降级说明。

## Pull Requests

- 保持改动聚焦。
- 为检测逻辑、配置迁移或状态优先级改动添加测试。
- UI 改动请附截图。
