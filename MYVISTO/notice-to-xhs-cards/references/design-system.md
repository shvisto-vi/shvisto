# 版式与渲染

## 尺寸与缩放

- 基准画布 1080 宽（所有 px 按 1080 写），输出默认 **1242×1660**（小红书 3:4）。
- 缩放方式：`body { width:1080px; height:1660/(1242/1080); transform:scale(1242/1080) }`。改尺寸只改 `meta.width/height`，版式同比缩放，不会拉伸。
- 其他可用尺寸：`1080×1440`、`1080×1440` 同比例；不要用正方形或 9:16，信息卡会被判低质。

## 颜色

| 用途 | 色值 |
|---|---|
| 页面底色 | `#F2F6FB`（冷调雾白） |
| 主墨色 | `#14273D`（深墨蓝，不用纯黑） |
| 品牌藏蓝 | `#1C4E80`（标题、页脚品牌、日期块） |
| 强调珊瑚 | `#EE5A34`（标题色块、序号、红线） |
| 暖黄高亮 | `#FFCE4F`（标题下划线高亮 `hl`） |
| 卡片底 | `#FFFFFF` |
| 卡片描边 | `#DEE8F3` |
| 提示条底/边 | `#FFF1EA` / `#FFD7C8` |
| 辅助灰字 | `#73879D` / `#8092A6` |
| 顶部装饰圆 | 柔和天蓝渐变 `#E6F1FE → #BCD8FA` |

配色逻辑：米色打底，绿＝可信/正文，红＝限制/重点，黄＝高亮。**不要多色**，三色封顶。

## 字体

- 黑体：`'Noto Sans CJK SC'`；数字/章节序号可用 `'Noto Serif CJK SC'` 提质感。
- 基准字号（1080 宽）：封面主标 168px；内页标题 76px；卡片标题 37–42px；正文 29–31px；提示条 30px；页脚 23px。
- 内页正文字号低于 27px 手机上就吃力了，宁可拆页。

## 六种页型（对应 `scripts/render_cards.py`）

| type | 用途 | 关键字段 |
|---|---|---|
| `cover` | 第 1 页 | `badge`、`kicker`、`title`（三行）、`date{label,main,sep,end,tip}`、`points`（4 个） |
| `list` | 编号清单（4 条左右） | `items[{n,head,body}]`、`warn` |
| `cards` | 两张对照卡 | `cards[{tag,tag_style,bullets[]}]`，`tag_style` 取 `""/"o"/"y"` |
| `materials` | 材料分摞 | `rows[{idx,head,body}]`、`endnote` |
| `rules` | 4 条硬规则 | `rules[{n,text,strong,sub}]`、`warn` |
| `timeline` | 时间轴 3 节点 | `items[{date,head,body,red}]`、`warn` |

通用字段：`kicker`（左上"01 资格自查"）、`note`（灰字副题）、`title`、`slug`（输出文件名后缀）。
`title` 写法：`[[文本, 样式], ...]` 用 `""` 衔接，`\n` 换行；样式：内页 `hl` / `green` / `red`，封面 `green` / `red`（红色是斜切色块）。字段内容允许内联 HTML（`<b>`、`<br>`）。

`meta`：`brand_logo`（如 VISTO）、`brand_name`（如 魔都教育说）、`source`（如 来源：金山区教育局公告）、`prefix`（输出文件名前缀）、`width`/`height`。品牌留空则自动隐藏品牌位（封面右上、内页右上和页脚）。

## 版式落位

- 封面：顶部 badge + 一句 kicker（品牌胶囊在右上）→ 3 行大标题 → 绿色日期块（左竖排标签、中间大数字、右下小字）→ 4 个看点胶囊（2×2）→ 页脚。
- 内页：左上 kicker＋红色短线＋灰字副题，右上品牌小标；标题；主体；底部页脚（左品牌 / 中来源 / 右 `0X/0Y`）。
- 页脚左右 78px、底 52px；主体左右边距 78px、上边距 84px。
- 每页信息量：list ≤4 条（每条标题≤12 字＋说明≤26 字）；cards 2 张卡、每卡 ≤4 条；rules 4 条；timeline 3 节点。超了就拆页。

## 渲染

```bash
python scripts/render_cards.py cards.json --out /workspace        # PNG
python scripts/render_cards.py cards.json --out /workspace --jpg  # PNG + JPG
```

产物：`{prefix}_01_{slug}.png` …，PNG 不带任何附加块，JPG 不带 EXIF。Chromium 优先用 Playwright 自带，失败回退 `/usr/bin/chromium --no-sandbox`。

## 常见坑（都踩过）

1. **CSS 没套模板**：生成 HTML 忘了包 `<style>{css}</style>`，截出来是白底黑字默认样式。出图后必须 **ViewImage 看一眼**。
2. **emoji 变方框**：📌 在 Chromium 里缺字，用 ⚠ / ☎ 或纯文字。看到方框就换。
3. **封面色块溢出**：`l3` 色块字号 168 时 4–5 个字刚好；超过 5 字换行或缩字。
4. **日期块挤压**：`tip` 最多两行，每行 ≤6 字。
5. **长文案顶到页脚**：先把提醒条改为 2 行以内，或拆页，别缩字号到 27px 以下。
6. **改字不重出图**：文案改了图没改 = 图文不一致，核对必挂。
7. **页码/品牌错位**：用脚本内的 `page_no/total_pages`，别手工改文本。
