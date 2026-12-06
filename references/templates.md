# 模板决策与公司品牌模板打造指南

模板和版式的唯一使命，是**配合已确认的上屏内容，把观点、证据和阅读顺序清晰托出来，形成内容与版式的共振**。

上屏展示稿确认完毕、进入生成端口前，根据用户手头的模板情况，明确选择三条路线之一：

- **路线 A｜已有公司模板**：用户提供公司 `.pptx`/`.potx`/`.pdf`、空白母版底图或现有 HTML 模板 → 直接解析沿用，同时支持输出**原生可编辑 `.pptx`** 或 **离线 HTML（+ 逐页 PNG + 图片型 `.pptx`）**。
- **路线 B｜没有模板，按品牌打造一套公司专属模板**：用户提供公司名称、Logo、品牌主色、官网链接、品牌手册或风格参考 → 内置流程打造一套**可复用、可扩展的公司品牌模板包**（原生可编辑 SVG/PPTX 模板 + 同步生成 HTML 品牌主题），本次汇报直接复用，以后每次汇报也能继续沿用；若时间紧只需本次临时成稿，也可先用内置中性主题快速起步。
- **路线 C｜优化已有公司模板**：保留原公司 Logo、主色与识别元素，集中改善字级、安全区、对比度与信息密度，并给新旧对比预览。

> 无论选哪条路线，先运行预检确认当前环境可用能力：
> `python3 scripts/ppt_engine.py preflight`

---

## 路线 A：基于用户现有公司模板直接输出

### A1. 用户提供了公司 `.pptx` 模板（最常见）

使用内置引擎直接解包解析，**无需安装 LibreOffice 或 PowerPoint**，即可提取画布尺寸、主题色、字体、母版／版式分层、已有图片／Logo 资产和每页结构：

```sh
python3 scripts/ppt_engine.py import-template /path/to/company-template.pptx -o ./company-template-imported
```

运行后得到：
- `manifest.json` & `summary.md`：模板尺寸、主题色、字体、母版／版式／页型清单与素材映射；
- `assets/`：提取出的可复用品牌背景、Logo、装饰素材；
- `svg/` 与 `svg-flat/`：母版／版式分层 SVG 及单页完整预览 SVG。

随后按用户期望的交付形态进入对应生成端口：
1. **输出原生可编辑 `.pptx`**（推荐给后续需在 PowerPoint／WPS 中继续手动微调的场景）：  
   执行 `python3 scripts/ppt_engine.py init-editable <项目名> --from-template ./company-template-imported`，严格保留其品牌页眉页脚、主题色、字体与安全区，逐页填入确认好的上屏内容并导出可编辑 `.pptx`（完整操作见 [原生可编辑 PPTX 生成指南](editable-pptx-guide.md)）。
2. **输出离线 HTML（+ 逐页 PNG + 图片型 `.pptx`）**（推荐给零跑版放映与高密度截图展示的场景）：  
   - 若系统装有 LibreOffice + Poppler，可直接用 `set_theme.py` 指定母版空白页切底图：
     ```sh
     python3 scripts/set_theme.py DECK --mode use --template-pptx company-template.pptx --cover-page 1 --content-page 3 --hide-footer
     ```
   - 若无 LibreOffice，使用上一步提取出的底图与主题色直接一键同步到 HTML 工程：
     ```sh
     python3 scripts/ppt_engine.py sync-html-theme DECK --from-template ./company-template-imported --mode use --hide-footer
     ```

### A2. 用户提供了空白底图、PDF 或已有 HTML 模板

- **空白母版底图（PNG／JPEG）**：通过 `set_theme.py --mode use --cover-background ... --content-background ...` 导入 HTML 工程，或放入可编辑项目的 `images/` 作为底层背景，严格遵守原图安全区与品牌区，绝不重画、遮挡或裁切。
- **PDF 模板**：用 `set_theme.py --mode use --template-pdf company.pdf --cover-page 1 --content-page 2`（需 Poppler）切出高分底图。
- **已有 HTML 模板**：直接沿用其 CSS、网格、画布和品牌骨架，不破坏原有结构。

---

## 路线 B：没有模板——按品牌信息打造一套公司专属模板

当用户没有现成公司模板时，先询问用户希望**“完整打造一套以后可反复复用的公司专属模板”**，还是**“先用内置品牌／中性主题快速出本次汇报”**。

### B1. 完整打造一套公司专属模板包（可复用资产）

**进入本路线时，务必读取完整满血操作手册：[公司专属 PPT 模板打造满血指南](template-builder-guide.md)。**

核心流程速览（含三道门禁与双审计）：

1. **六类参考资料采集与四标签建表**：从官网、品牌手册、历史 PPTX、SVG、参考图和文字中提取真实 Logo、色值与视觉依据，逐项标明 `[事实]`、`[建议]`、`[决策]`、`[缺失]`（存在 `[缺失]` 时阻断生图，集中询问一次）；确认复刻模式（`standard` / `fidelity` / `mirror` 冲突说明）。
2. **初始化工作区与双简报确认**：执行 `python3 scripts/ppt_engine.py init-template <公司模板名> --dir ./company-templates --format ppt169` 与 `import-sources`，集中确认模板基础简报与四类叙事页关键视觉简报，输出 `[TEMPLATE_BRIEF_CONFIRMED]` 与 `[KEY_VISUAL_BRIEF_CONFIRMED]`。
3. **独立生成四类干净底图与方向稿确认**：为封面、目录、章节、结尾分别用独立提示词先出低成本方向稿 → 用户确认后再精修最终版（严禁底图带文字、伪 Logo 或固定目录节点，严禁四分镜拼图或单图调色复用），落盘至 `template_output/images/` 并记录 `image_prompts.md`，输出 `[KEY_VISUAL_DRAFT_CONFIRMED]`。
4. **生成可扩展模板页型并执行双审计**：按模板包交付契约输出 `design_spec.md`（带标准 YAML 元数据）、`spec_lock.md` 与封面／可扩展目录（≥ 3 个独立 `<g id="directory-item-N">` 模块）／章节／内容／结尾 SVG，通过：
   ```sh
   python3 scripts/ppt_engine.py quality-template ./company-templates/<项目>/template_output --format ppt169
   python3 scripts/ppt_engine.py audit-template ./company-templates/<项目>/template_output --format ppt169 --min-font-size 16
   ```
5. **样例验证并直接衔接本次汇报**：
   - 原生可编辑路径：用 `template_output` 作为 `--from-template` 初始化项目、验证可编辑 `.pptx` 并承接本次汇报；
   - 离线 HTML 路径：一行同步品牌主色、Logo 与底图到 HTML 工程：
     ```sh
     python3 scripts/ppt_engine.py sync-html-theme DECK --from-template ./company-templates/<项目>/template_output --mode generate
     ```

### B2. 开箱试用默认知觉蓝模板（无需从零建模板时）

本技能已内置两套对标 B 端外部路演水准、完全脱敏的**知觉蓝（`#2537B8` + `#162473`）默认职场模板**，搭配上海陆家嘴与北京 CBD 四幕城市光影底图，内置「客户线上开通提效与自动审核专项（项目负责人 8 分钟复盘）」10 页实战示范内容，不带任何第三方企业私有标识：

- **默认原生可编辑 PPTX 模板包**：位于 [assets/templates/default-editable/](../assets/templates/default-editable/design_spec.md)（10 页完整实战页型，涵盖城市封面、线稿目录、柱线趋势图、前后对比、试运行双方案拍板、对人团队瓶颈与四阶段路线图，内附已验证可双击改字的 `sample-default-report.pptx`）。一键起步：
  ```sh
  python3 scripts/ppt_engine.py init-editable <项目名> --dir ./output --use-default-template --seed-slides
  ```
- **默认离线 HTML 汇报模板**：位于 [assets/starter/](../assets/starter/index.html)（支持 12 种职场版式，含同源 10 页开箱可播实战示例）。支持 `cobalt`/`neutral`（默认知觉蓝）、`slate`、`teal`、`sand` 五套预设，叠加用户 Logo 与主色即可定制：
  ```sh
  python3 scripts/init_deck.py DECK
  python3 scripts/set_theme.py DECK --mode generate --preset cobalt --logo logo.png --accent '#2537B8'
  ```

**按职级沟通气质选色调参考**：
- 高层经营／决策汇报（CEO、部门经理向上）：稳重克制、高留白、强结论与大数字层级；
- 项目推进／数据分析（项目负责人、复盘）：清晰状态灯（红／黄／绿克制点缀）、强表格与时间轴可读性；
- 岗位交付／产物展示（细分岗位组长、基础员工）：干净浅底托出真实截图与改版对比，不让花哨底纹抢夺产物焦点。

---

## 路线 C：优化已有模板

先基于实图诊断原模板的具体问题（例如标题太宽压 Logo、文字与深色底图对比度低、安全区过窄、页面堆成 Word 墙），再沿用其 Logo、品牌色与识别元素，集中改善**层级、留白、字号、安全区和信息密度**。

- HTML 路线通过 `python3 scripts/set_theme.py OPTIMIZED_COPY --mode optimize` 在副本上调整，并用 `overrides.css` 精细适配原模板安全区；
- 原生可编辑路线通过 `import-template` 解包原 `.pptx` 后，在新模板副本上重排安全区与字级层级；
- 交付前把原版与优化版的**同一页真实内容**并排给用户确认改善效果。

## 铺开整稿前的代表页三联预检

无论走路线 A、B 还是 C，在生成整份汇报的全部页面前，先用当前汇报的真实内容试排三页代表页：
1. **封面页**（验证品牌调性、Logo 比例与主副标题间距）；
2. **1 页代表正文页**（验证标题、核心证据、安全区与阅读顺序）；
3. **全稿信息最密集的 1 页**（验证字级可读性、对齐与容量边界）。

三页验收通过后，再进入 [执行生成端口](production.md) 批量完成全稿。
