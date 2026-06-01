# Troubleshooting

## Orb 启动后立刻退出

默认开启“随 Codex 关闭自动退出”。请先启动 Codex 桌面版，或在设置中关闭该选项。

## 检测不到 Codex

打开设置，确认进程名包含：

```text
Codex.exe, codex.exe
```

如果你的 Codex 安装路径特殊，请填写 Codex 可执行文件路径。

## Usage 一直不可用

这是预期降级行为。Codex Status Orb 不使用未确认的公开额度 API，也不会伪造额度。你可以手动填写额度文本，或打开官方 Usage 页面查看。

## 开机自启失败

开机自启写入当前用户注册表：

```text
HKCU\Software\Microsoft\Windows\CurrentVersion\Run
```

如果企业策略禁止写入，请手动创建启动项。
