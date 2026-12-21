# MYVISTO · VISTO 魔都教育说

可复用的内容工作流技能库，按「公告原文 → 小红书图文」沉淀。
当前收录 1 个技能：`notice-to-xhs-cards`（教育公告 → 小红书图文）。

## notice-to-xhs-cards（公告 → 小红书图文）

输入一份教育局公告链接，自动完成「抓原文 → 写文案 → 拆 6 页卡片 → 三次核对 → 合规审查 → 生成一键发布页」。

### 产出清单

- **6 张配图卡片**：1242×1660（3:4），带「VISTO 魔都教育说」标识
- **3 个标题备选**：结果前置，均 ≤ 20 字，主推 + 2 个备选
- **正文**：1000 字内，家长分享口吻（钩子 + 3—5 个模块 + 总结 + 低门槛互动）
- **核对与审查**：三轮图文 ↔ 公告原文核对表、8 项合规审查
- **隐私处理**：电话 / 证件号掩码（全文无 7 位以上连续数字）
- **发布页 HTML**：单文件，3 个标题各自可复制、正文＋话题一键复制、配图一键保存

## 快速开始

### 安装技能

**方式 A：源码目录（推荐，在仓库根目录执行）**

```bash
mkdir -p ~/.codebuddy/skills
cp -r MYVISTO/notice-to-xhs-cards ~/.codebuddy/skills/
```

**方式 B：打包文件**

`MYVISTO/dist/notice-to-xhs-cards.skill` 是已校验、已打包的技能包，压缩包内已带 `notice-to-xhs-cards/` 顶层目录，直接解压到技能目录即可：

```bash
mkdir -p ~/.codebuddy/skills
unzip -q MYVISTO/dist/notice-to-xhs-cards.skill -d ~/.codebuddy/skills/
```

也可以在 WorkBuddy / CodeBuddy 的「技能管理 → 导入技能」中选择 `.skill` 文件（视版本支持）。

安装后重新打开会话（或执行 `/reload-plugins`）。

### 触发方式

直接发公告链接并说：

> 这份公告帮我做小红书图文

或者明确指定技能：

> 用 notice-to-xhs-cards，把这份公告做成小红书图文：https://...

完整流程见 `notice-to-xhs-cards/SKILL.md`。

## 文件结构

```
仓库根目录
├── .gitignore
├── LICENSE                          # 仅 myvisto 仓库提供
└── MYVISTO/
    ├── README.md
    ├── dist/
    │   └── notice-to-xhs-cards.skill    # 已打包技能，可直接安装
    └── notice-to-xhs-cards/
        ├── SKILL.md                     # 触发条件与 S0–S6 流程
        ├── scripts/
        │   ├── render_cards.py          # JSON → 6 页卡片 PNG（1242×1660）
        │   ├── preflight.py             # 字数、违禁词、号码、元数据自检
        │   └── build_publish_html.py    # 文案 md + 配图 → 一键发布页 HTML
        ├── references/
        │   ├── design-system.md         # 版式、色板、页型字段
        │   └── copy-compliance.md       # 标题公式、家长口吻、合规清单
        └── assets/
            └── example_cards.json       # 完整示例（寒假转学 6 页）
```

## 配图色板

| 用途 | 色值 |
|---|---|
| 页面底色 | `#F2F6FB` 冷调雾白 |
| 主文字 | `#14273D` 深墨蓝 |
| 主色（标题 / 品牌 / 日期块） | `#1C4E80` 藏蓝 |
| 强调色（序号 / 红线 / 高亮块） | `#EE5A34` 珊瑚橙 |
| 标题高亮下划线 | `#FFCE4F` 暖黄 |
| 卡片描边 | `#DEE8F3` |
| 提示条底 / 边 | `#FFF1EA` / `#FFD7C8` |

## 更新记录

**2026-12-21 · v2026.12.21**
- 配色从暖米＋墨绿＋砖红改为冷调雾白＋藏蓝＋珊瑚橙，配图与发布页同步
- 发布页配图按钮由「复制图片」改为「保存图片」，直接保存原图
- 发布页标题区改为 3 个备选、各自带复制按钮，文案与脚本同步
- `preflight.py` 修复来源 URL 中 8 位日期串被误判为连续数字的问题
- 补充 `.gitignore` 与本 README 的使用说明

## 许可

以 myvisto 仓库 `LICENSE` 为准。
