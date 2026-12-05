# 执行生成端口：双交付形态、三轨验收与交付

前期大纲与 [上屏展示稿](on-screen-content.md) 全部确认、并且通过 [模板决策与公司品牌模板打造指南](templates.md) 锁定模板路线（沿用公司模板／打造公司新模板／优化已有模板）之后，正式进入**执行生成端口**。

## 1. 根据场景选择输出端口（支持二选一或同时交付）

| 输出端口 | 产出物 | 最适合的场景 | 核心命令入口 |
| --- | --- | --- | --- |
| **端口 1：原生可编辑 `.pptx`** | 原生 DrawingML 可编辑 `.pptx`（文字、形状、表格、目录项均可点击修改，默认无动画无转场） | 会前／会后领导或同事需要在 PowerPoint / WPS 里直接改字、增删页、二次复用；或公司要求上交可编辑 PPT 源文件 | `python3 scripts/ppt_engine.py`（详读 [原生可编辑 PPTX 生成指南](editable-pptx-guide.md)） |
| **端口 2：离线 HTML（+ 逐页 PNG + 图片型 `.pptx`）** | 离线 `index.html` 演示包 + `1920×1080` / 4K 逐页 PNG + 原字节无损图片型 `.pptx` | 追求极致排版精度、复杂截图／样机零跑版、跨电脑免装字体直接放映；或既要网页演示又要交给会务直接播放的 4K PPT | `init_deck.py` + `set_theme.py` + `render.mjs` + `export_image_pptx.py` |

> **两种端口共享同一份确认后的上屏展示稿和同一套公司模板**：如果用户既想要网页／4K 高保真放映版本，又想要可编辑版本，或者同一套公司模板既用于 HTML 又用于原生 PPTX，先用 `ppt_engine.py` 锁定模板，再通过 `sync-html-theme` 同步到 HTML 工程，两条线保持品牌视觉与文案完全一致。

---

## 2. 端口 1：原生可编辑 `.pptx` 快速执行链路

完整规范与 SVG 绘制要求见 [原生可编辑 PPTX 生成指南](editable-pptx-guide.md)。标准命令流：

```sh
# 1. 有公司模板先免 LibreOffice 解包；无模板则先按 templates.md 打造公司模板包
python3 scripts/ppt_engine.py import-template company-template.pptx -o ./imported-tpl

# 2. 初始化原生可编辑项目并挂载公司模板
python3 scripts/ppt_engine.py init-editable q4-report --dir ./output --from-template ./imported-tpl
python3 scripts/ppt_engine.py analyze-images ./output/q4-report_*

# 3. 按确认后的上屏稿逐页写入 svg_output/ 后，质检 → 后处理 → 导出 → 结构校验
python3 scripts/ppt_engine.py quality-project ./output/q4-report_*
python3 scripts/ppt_engine.py finalize ./output/q4-report_*
python3 scripts/ppt_engine.py export-pptx ./output/q4-report_* --no-notes
python3 scripts/ppt_engine.py verify-pptx ./output/q4-report_*/exports/*.pptx
```

---

## 3. 端口 2：离线 HTML + 逐页 PNG + 图片型 `.pptx` 执行链路

```sh
# 1. 初始化离线 HTML 演示工程
python3 scripts/init_deck.py DECK

# 2. 直接沿用内置中性默认主题，或接入公司模板／自定义品牌色：
# python3 scripts/ppt_engine.py sync-html-theme DECK --from-template ./imported-tpl --mode use --hide-footer
# python3 scripts/set_theme.py DECK --mode use --content-background clean-content.png --cover-background clean-cover.png
# python3 scripts/set_theme.py DECK --mode generate --preset neutral --logo logo.png --accent '#2E6B62'

# 3. 写入确认后的上屏内容（deck.js + overrides.css），再运行浏览器检查与逐页导出
node scripts/render.mjs DECK --check
node scripts/render.mjs DECK --out DECK/exports/png
# 需要 4K 高清图时加 --4k：
# node scripts/render.mjs DECK --4k --out DECK/exports/png-4k

# 4. 如需直接放映的图片型 .pptx（16:9 原字节无损、无备注、无动画转场并自动回读校验）
python3 scripts/export_image_pptx.py DECK/exports/png --out DECK/exports/汇报终稿.pptx
```

### HTML 页面实现纪律

- **固定画布与静态完整可见**：内置 HTML 源画布为 `1920×1080`，由播放器壳等比适配窗口（`--4k` 仅提高 2 倍像素密度）。汇报放映或导出图片／PPT 时，**每页必须是一张静态完整可见的独立幻灯片**——禁止自行添加隐藏 tab、折叠面板或需要点击才展开的正文（真实 App 截图自带界面元素原样保留）。
- **页型服务于内容而非反过来**：`deck.js` 维护 `slides` 唯一顺序与 `id`、`kind`、`title`；内置默认 HTML 模板已开箱支持 10 种职场版式（`cover`、`agenda`、`section`、`summary`、`dual` 对事＋对人、`evidence`、`comparison`、`matrix` 红黄绿状态矩阵、`roadmap` 分阶段路线图、`actions`、`closing`，均支持 `takeaway` 页底结论条），遇到更复杂结构时优先通过 `overrides.css` 调整或扩展渲染分支，不让核心业务表达迁就有限的预设框。
- **真实证据与脱敏底线**：核心产品界面完整全景优先、保比例、**绝不用 AI 重画真实业务界面、数字或人像**；涉及脱敏时落到实际像素与源码（JS、DOM、SVG、alt、aria），不混入原始资料、CSV、历史废图或含内部备注的工作稿。

---

## 4. 交付前必须完成“三轨验收”

**硬性原则：任何自动化脚本报通过（`exit 0`）只证明没有基础语法或边界故障，绝不等于业务事实正确或视觉审美合格。** 无论走端口 1 还是端口 2，交付前必须独立完成三轨验收：

### 轨道 A：内容回读核验（守住事实与岗位边界）

把最终成品的全部上屏文字与已确认的上屏工作稿逐页核对：
- 核对每一处关键数字、单位、同比／环比基准、日期和五种状态（计划／开发／上线／试点／全量），确认排版未改写业务含义、未漏否定词、未把预期写成实绩；
- 核对是否守住所选职级边界（例如 CEO 首页是否摆出基本盘与核心创收数据、部门经理主导项目是否突出且含对人盘点、项目负责人“事”与“人”是否清晰分开、组长／基础员工是否落地到具体线条与真实产物）；
- 核对是否存在残留占位符、示例数据、未脱敏字段或跨页重复。

### 轨道 B：实际看图视觉验收（亲自审阅渲染画面）

打开导出的逐页图片与整套总览（可编辑 PPTX 在有转换工具时转图检查），重点看最密集页、最长标题、多图并排页、表格页和自定义底图页：

| 检查项 | 通过标准 | 常见漏项 |
| --- | --- | --- |
| **第一眼重心与阅读顺序** | 3 秒看清结论标题、主证据与页底含义，层级分明 | 所有卡片同权重、重点被装饰或配图抢走 |
| **图文对应与可读性** | 图注紧贴对应图片，投影下正文、表格末行和坐标轴清晰可读 | 截图缩太小看不清、狭长列频繁断行或出现孤字 |
| **设备／截图完整性** | 真实界面完整等比、无拉伸裁切、并排截图视觉等高对齐 | 透明留边导致实际不等高、顶部标题或状态栏被裁 |
| **安全区与对比度** | 标题不压 Logo 和分隔线，页底不压底栏，文字与底图对比清晰 | 套用公司底图后浅色字消失、导语压过页眉线 |
| **整稿节奏** | 连续页面有版式变化，全稿松紧有度，不像 Word 文档翻页 | 连续多页结构雷同，或删模块后留下大片空洞 |

发现任何问题直接修复源文件并重新生成受影响页面，不把未修复的半成品交给用户。

### 轨道 C：技术与交付边界检查

- **端口 1（原生可编辑 `.pptx`）**：`quality-project` 0 error、`verify-pptx` 确认包含原生 `p:txBody`／`p:sp` 对象且无未授权动画／转场。
- **端口 2（离线 HTML / PNG / 图片型 `.pptx`）**：`render.mjs --check` 零溢出、零越界、零缺图、零外部网络请求；实测键盘翻页、总览、窄视口缩放与全屏；导出图片型 `.pptx` 时 `export_image_pptx.py` 原字节回读校验通过；确认离线目录移动或解压后可独立打开。
- **环境降级诚实告知**：若当前机器缺少浏览器（Node／Playwright）或 Office／LibreOffice 渲染器，照常交付已完成且通过当前可用校验的 HTML 或原生可编辑 `.pptx`，并如实标明未在本地完成的截图审验步骤，绝不假称已完成看图验收。

## 5. 同步交付独立演讲建议稿

最终页序与成品确认后，同步更新或生成 [独立演讲建议稿](speaker-guide.md)，交付时向用户一次性说明：产出路径、采用模板与交付形态、实际完成的验证项，以及仍需用户关注的真实待确认事项。
