# Profile 方案集

四个 GitHub Profile 版本，数据全部来自 WakaTime。

> **当前状态**：根目录 `README.md` 已切到 **walid-style**（仿 walidbosso，114 行），统计由根 `.github/workflows/main.yml` + `scripts/update_wakatime.py` 维护（区块名 `waka`）。其余方案保留在 `profiles/` 下，原版备份在 `profiles/legacy/`。

> **居中写法已统一修正**：早期用 `<div align="center">` 包裹 Markdown 的写法，在 CommonMark 下 HTML block 会于空行处关闭，居中不可靠。现全部改为把 `align` 直接挂在 `<h1>` / `<p>` 上。

## 先看连通性：为什么不能照抄常见 profile

实测（本机，2026-11-28）：

| 域名 | 状态 | 结论 |
| --- | --- | --- |
| `github-readme-stats.vercel.app` | **HTTP 000** | 不可用 |
| `github-profile-summary-cards.vercel.app` | **HTTP 000** | 不可用 |
| `github-profile-trophy.vercel.app` | **HTTP 000** | 不可用 |
| `capsule-render.vercel.app` | **HTTP 000** | 不可用 |
| `media.tenor.com` | **HTTP 000** | 不可用（参考 profile 的分隔线 GIF 就用不了） |
| `reporoster.com` | **HTTP 000** | 不可用 |
| `img1.picmix.com` | **403** | 不可用 |
| `wakatime.com` | 200 | 可用 |
| `img.shields.io` | 200 | 可用 |
| `readme-typing-svg.demolab.com` | 200 | 可用 |
| `raw.githubusercontent.com` | 200 | 可用 |
| `user-images.githubusercontent.com` | 200 | 可用 |
| `media.giphy.com` | 200 | 可用 |
| `contrib.rocks` | 200 | 可用 |
| `moon-svg.minung.dev` | 200 | 可用 |

结论：**凡是 `.vercel.app` 的统计卡在国内都是裂图**。根目录 README 里那行被注释掉的 `github-readme-stats/api/wakatime` 正是这个原因。

所以四套方案统一走「GitHub Action 在 CI 里拉数据、直接写进 README」的路线，装饰元素全部用自绘 SVG 或已验证可用的域名。

## 四个方案

| | 内容 | 长度 | 适合 |
| --- | --- | --- | --- |
| **minimal** | 名字 + 一句话 + 3 个徽章 + 语言分布 | ~20 行 | 3 秒看完你是谁 |
| **dashboard** | 编码时长为唯一主角：语言 / 编辑器 / 项目 / 系统，SVG 彩条 | ~24 行 | 让 WakaTime 数据成为亮点 |
| **terminal** | 伪终端风格，纯文本统计 | ~20 行 | 低调、工程感 |
| **walid-style** | 仿 walidbosso 版式：通栏 banner + 打字机 + Alerts 卡片 + 六列技能表 + 折叠区 | ~114 行 | 想要完整视觉层次和装饰感 |

前三套是「做减法」路线；`walid-style` 是「做结构」路线——视觉元素甚至比原模板更多，但去掉了所有会裂图的坏链。

### walid-style 与参考版的差异

参考 `walidbosso/walidbosso` 的 490 行结构，本版做了这些替换：

| 参考版元素 | 本版处理 |
| --- | --- |
| `./images/header.png` 通栏图 | 自绘 `assets/header.svg`，raw 绝对路径引用 |
| `media.tenor.com` 分隔线 GIF | 自绘 `assets/divider.svg` |
| `github-readme-stats` 统计卡 / pin 卡 | **移除**（裂图），改为 shields.io 徽章 |
| `github-profile-summary-cards` 三张卡 | **移除**，该区块由 WakaTime 语言条替代 |
| `github-profile-trophy` 奖杯墙 | **移除** |
| `github-readme-activity-graph` | **移除** |
| `profile-3d-contrib` 3D 贡献图 | **保留**，改由 `.github/workflows/3d-contrib.yml` 自建生成 |
| 贪吃蛇贡献图 | **保留**，由 `.github/workflows/snake.yml` 推到 `output` 分支 |
| `reporoster.com` stargazers 墙 | **移除**，保留可用的 `contrib.rocks` |
| `media.tenor.com` line-divider | 换成分隔 SVG |
| typing SVG | 保留（域名可用） |
| `【﻿Ｓｋｉｌｌｓ】` 全角标题 | 保留原样式 |
| `> [!NOTE]` 等 Alerts | 保留原结构 |
| 六列技能表格 | 保留结构，内容换成 Go 后端栈 |

## 首次启用需要跑两个 workflow

`walid-style` 里有两张图是由 Action 生成的，**不跑第一次就是裂图**：

| workflow | 产物 | README 里的引用 |
| --- | --- | --- |
| `.github/workflows/snake.yml` | 贪吃蛇 SVG，推到 `output` 分支 | `raw.githubusercontent.com/TachiuLam/tachiulam/output/github-snake-darkBlue.svg` |
| `.github/workflows/3d-contrib.yml` | `profile-3d-contrib/*.svg`，提交到 master | `./profile-3d-contrib/profile-night-view.svg` |

到 Actions 页面分别 `Run workflow` 一次，之后每天定时更新。未跑之前这两处显示替代文字，其余部分不受影响。

WakaTime 统计块由根 `main.yml` 维护，`DIMENSIONS: languages`，不需要额外配置。

## 怎么用

```bash
# 切到某一套
cp profiles/dashboard/README.md README.md

# 回退到最初的原版
cp profiles/legacy/README.md README.md
cp profiles/legacy/main.yml .github/workflows/main.yml
```

切换后确认 `<!--START_SECTION:waka-->` 区块仍在——`scripts/update_wakatime.py` 依赖它定位注入点。

> ℹ️ banner 与分隔线用**相对路径**（`./assets/*.svg`）引用，因此 README 必须位于仓库根目录；改用绝对 raw 路径则切换分支时会失效。

## 注意事项

- **`SECTION_NAME` 必须与 README 区块标记一致**：
  - minimal → `waka-minimal`
  - dashboard → `waka-dash`
  - terminal → `waka-term`
  - walid-style → `waka`（与原有 `main.yml` 默认值一致，可直接替换）
- 前三个方案 SECTION_NAME 各不相同，是为了能在分支上并行试多个版本。最终只用一套时建议统一改回 `waka`。
- WakaTime 身份：`tachiulam`，UID `ccde16d6-83be-488e-a5c8-d075c88f3d2f`。最近一次渲染总时长 `1672 hrs 46 mins`。
- `BAR_STYLE: svg` 生成真正的彩色圆角条；若 GitHub sanitizer 剥离内联 SVG，改回 `text` 降级为字符条。
- **`WAKATIME_OAUTH_TOKEN` 必须是 OAuth token**；API key 是只写的，读不到统计数据（历史提交里踩过这个坑）。写回仓库用 `github.token` 即可，不需要额外 PAT。
- **walid-style 需要核对的内容**：
  - 技能表里的 `Kafka` / `NATS` / `Elasticsearch` / `Loki` 是按你的告警与日志链路推断的，没用过就删掉对应单元格（保持六列结构）。
  - 社交徽章目前只有 GitHub / WakaTime / 仓库数；LinkedIn / 邮箱 / 个人站请自行补。
  - 顶部静态文案 `WakaTime-1,672 hrs` 会随时间失真，在意的话删掉，只留官方 badge。
  - 想换 banner 配色或文案，改 `assets/header.svg` 即可（纯文本，改完提交）。
