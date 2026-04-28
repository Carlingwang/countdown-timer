# 倒计时悬浮窗 | Countdown Timer

Windows 10 胶囊形倒计时悬浮窗，毛玻璃风格，适用于 PPT 演示场景。

A capsule-shaped floating countdown timer for Windows 10 with frosted glass UI, designed for PowerPoint presentations.

## 功能 | Features

- **胶囊造型** — 左侧直线 + 右侧椭圆弧，简洁美观 | Capsule shape — straight left edge, elliptical arc right
- **毛玻璃效果** — 半透明背景，不遮挡 PPT 内容 | Frosted glass — semi-transparent, won't block PPT content
- **透明度可调** — 右键菜单调节 10%~100% 透明度 | Adjustable opacity — 10% to 100% via right-click menu
- **置顶悬浮** — 始终显示在 PPT 幻灯片之上 | Always on top — stays above PPT slideshow
- **倒计时结束提醒** — 窗口闪烁 + 声音提示 | Finish alert — window flash + sound notification
- **拖拽移动** — 左键拖动到任意位置 | Draggable — move anywhere on screen
- **快捷键** — 空格暂停/继续，R 重置，Esc 退出 | Shortcuts — Space pause/resume, R reset, Esc quit

## 使用 | Usage

### 方法一：直接运行 Python | Run with Python

```bash
pip install PyQt5
python countdown.py
```

### 方法二：打包为 EXE | Build as EXE

```bash
# Windows 上双击 build.bat，或在命令行运行：
build.bat
```

生成的 `dist/CountdownTimer.exe` 即为独立可执行文件。

The generated `dist/CountdownTimer.exe` is a standalone executable.

### 操作 | Controls

| 操作 | Action |
|------|--------|
| 左键拖拽 | Drag to move |
| 点击 ▶ / ⏸ | Start / Pause |
| 点击 ↺ | Reset |
| 双击窗口 | Set time |
| 右键菜单 | Context menu (opacity, time, exit) |
| 空格键 | Space — Pause / Resume |
| R 键 | R — Reset |
| Esc 键 | Esc — Quit |

## 截图 | Screenshot

```
┌─────────────────────────────╮
│              05:30      ▶  ↺│
╰─────────────────────────────╯
```

## 许可 | License

MIT
