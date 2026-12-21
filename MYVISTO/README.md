# MYVISTO · VISTO 魔都教育说

可复用的内容工作流技能库，按「公告原文 → 小红书图文」沉淀。

## notice-to-xhs-cards（公告 → 小红书图文）

输入一份教育局公告链接，产出：

- 6 张 1242×1660（3:4）配图卡片，带「VISTO 魔都教育说」标识
- 3 个结果前置标题（均 ≤20 字），按需三选一
- 1000 字内家长分享口吻正文（钩子 + 3—5 个模块 + 总结 + 低门槛互动）
- 三轮图文与公告原文核对表、8 项合规审查
- 电话 / 证件号脱敏（全文无 7 位以上连续数字）
- 单文件一键发布页 HTML：3 个标题各自可复制、正文＋话题一键复制、配图「保存图片」

## 文件结构

```
MYVISTO/
├── README.md
├── notice-to-xhs-cards/
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── render_cards.py          # JSON → 6 页卡片 PNG（1242×1660）
│   │   ├── preflight.py             # 字数、违禁词、号码、元数据自检
│   │   └── build_publish_html.py    # 文案 md + 配图 → 一键发布页 HTML
│   ├── references/
│   │   ├── design-system.md         # 版式、色板、页型字段
│   │   └── copy-compliance.md       # 标题公式、家长口吻、合规清单
│   └── assets/
│       └── example_cards.json       # 完整示例（寒假转学 6 页）
└── dist/
    └── notice-to-xhs-cards.skill    # 已打包技能，可直接安装
```

## 安装 / 使用

1. 安装打包文件：下载 `dist/notice-to-xhs-cards.skill` 导入，或直接复制 `notice-to-xhs-cards/` 到 `~/.codebuddy/skills/`。
2. 在 WorkBuddy / CodeBuddy 触发：`这份公告帮我做小红书图文`。

## 配图色板（2026-12-21 更新）

| 用途 | 色值 |
|---|---|
| 页面底色 | `#F2F6FB` 冷调雾白 |
| 主文字 | `#14273D` 深墨蓝 |
| 主色 | `#1C4E80` 藏蓝 |
| 强调色 | `#EE5A34` 珊瑚橙 |
| 标题高亮 | `#FFCE4F` 暖黄 |
| 卡片描边 | `#DEE8F3` |
| 提示条 | `#FFF1EA` / `#FFD7C8` |

## 更新记录

**2026-12-21**
- 配色从暖米＋墨绿＋砖红改为冷调雾白＋藏蓝＋珊瑚橙，配图与发布页同步
- 发布页配图按钮由「复制图片」改为「保存图片」，直接保存原图
- 发布页标题区改为 3 个备选、各自带复制按钮，文案与脚本同步
- `preflight.py` 修复来源 URL 中 8 位日期串被误判为连续数字的问题
