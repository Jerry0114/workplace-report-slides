# 原生可编辑 PPTX 生成与验证指南

当用户明确需要**拿到 PowerPoint / WPS 里可以点击修改文字、调整形状、增删条目的原生可编辑 `.pptx`**（无论基于用户自有公司 `.pptx` 模板，还是基于刚打造的公司专属模板，或是无模板直接生成），在上屏展示稿确认后进入本端口执行。

本端口由自主内置引擎 `engine/`（SVG → 原生 DrawingML 转换引擎）与统一入口 `scripts/ppt_engine.py` 驱动，**完全自主可控、零第三方标识，不依赖外部单独安装其他 PPT 技能**。

> 编写具体 SVG 页面前，按需查阅内置底层语法与版式规范：
> - [SVG 执行基础规范](../engine/references/executor-base.md)
> - [通用画布与设计标准](../engine/references/shared-standards.md)
> - [图片比例与图文布局规范](../engine/references/image-layout-spec.md)
> - [内置默认可编辑模板包规范](../assets/templates/default-editable/design_spec.md)

---

## 1. 准备项目工作区（承接上屏展示稿与模板）

先确认环境依赖（`Pillow`、`python-pptx`、`lxml`）：

```sh
python3 scripts/ppt_engine.py preflight
```

根据模板情况初始化可编辑 PPTX 项目工作区：

```sh
# 场景 1：直接试用内置知觉蓝路演级可编辑模板包（10 页项目负责人实战页型，开箱即跑）
python3 scripts/ppt_engine.py init-editable <项目名> --dir ./output --use-default-template --seed-slides

# 场景 2：基于用户提供的公司 .pptx 模板（先解包导入，免 LibreOffice）
python3 scripts/ppt_engine.py import-template /path/to/company.pptx -o ./imported-tpl
python3 scripts/ppt_engine.py init-editable <项目名> --dir ./output --format ppt169 --from-template ./imported-tpl

# 场景 3：基于刚才打造好的公司专属模板包
python3 scripts/ppt_engine.py init-editable <项目名> --dir ./output --format ppt169 --from-template ./company-templates/<模板项目>/template_output
```

把本次汇报需要用到的真实截图、图表原图或补充素材放进 `<项目目录>/images/`，并运行图片比例分析（避免后续强行拉伸变形）：

```sh
python3 scripts/ppt_engine.py analyze-images <项目目录>
```

---

## 2. 锁定规范并按上屏展示稿逐页生成 SVG

在 `<项目目录>/` 中写入简明 `design_spec.md` 与 `spec_lock.md`（锁定画布 `0 0 1280 720`、主色／辅色／正文灰、字体体系、最小字号 ≥ 16px、安全区边界与品牌页眉页脚位置）。

严格按照已确认的 [上屏展示稿](on-screen-content.md)（只取“实际上屏”与“素材与展示方案”两栏，工作稿来源 ID 与内部备注不入正文），在 `<项目目录>/svg_output/` 下按页序逐页生成 `01_cover.svg`、`02_xxx.svg` ……

### 原生可编辑 SVG 必须遵守的硬规则

1. **画布与命名**：16:9 画布统一 `viewBox="0 0 1280 720"`，文件按两位数顺序命名（`01_*.svg`、`02_*.svg`）。
2. **模板资产保留与分层**：
   - 用户自有模板或新打造模板的背景图／母版底图铺在最底层 `<image>`，严格遵守原安全区，不遮挡 Logo、标题红线或底部品牌栏；
   - 所有标题、副标题、结论要点、目录项、表格文字、图表标签、页码和状态徽章**必须使用原生 SVG `<text>`、`<rect>`、`<line>`、`<path>` 绘制**，转换后在 PowerPoint 中才能逐项点选编辑；
   - 严禁把整页渲染成一张大 PNG 再嵌进 SVG 冒充“可编辑 PPTX”。
3. **文字可读性与不溢出**：
   - 正文推荐 `16–20px`，标题 `28–36px`，封面／章节大字 `48–72px`，常规正文可见文字不低于 `14–16px`；
   - 所有多行文字显式用 `<tspan>` 控制换行与行距，禁用不被 DrawingML 兼容的 `<foreignObject>`；
   - 复杂渐变背景可烘焙为干净底图 PNG 嵌入底层，上层文字与色块保持纯矢量原生可编辑。
4. **真实截图保真**：插入产品界面或真实案例截图时严格遵守原图宽高比，使用 `preserveAspectRatio` 等比放置，**绝不用 AI 或矢量重绘真实产品界面、数字或人像**。
5. **内容共振与双维度体现**：延续前文确认的职级框架——例如 CEO 首页基调页大数字居视觉中心、项目负责人“事”与“人”独立分节、部门经理主导项目重点给足版面、组长与基础员工真实产物优先展示。

---

## 3. 质量校验、后处理与无动画导出

全部页面写入 `svg_output/` 后，依次执行标准化质检与导出流水线：

```sh
# 1. SVG 规范与语法质量校验（必须 0 error）
python3 scripts/ppt_engine.py quality-project <项目目录>

# 2. 若需附带页面备注（可选；默认推荐交付独立 Markdown 演讲建议稿）
# python3 scripts/ppt_engine.py split-notes <项目目录>

# 3. 执行后处理（生成 svg_final/：规范图像引用、扁平化 tspan、兼容处理）
python3 scripts/ppt_engine.py finalize <项目目录>

# 4. 导出原生可编辑 DrawingML PPTX（默认关闭全部播放动画与页面转场：-a none -t none）
python3 scripts/ppt_engine.py export-pptx <项目目录> --no-notes

# 5. 校验导出的 PPTX 原生可编辑对象结构（验证 p:txBody / p:sp / p:pic 及无动画转场）
python3 scripts/ppt_engine.py verify-pptx <项目目录>/exports/<生成文件名>.pptx
```

> 默认不启用播放动画和页面转场，仅在用户明确要求动画时才传入 `--animation` / `--transition`。若用户明确要求把演讲稿同步写入 PPT 备注栏，去掉 `--no-notes` 并先运行 `split-notes`。

---

## 4. 导出后的真实审验（不可跳过）

`verify-pptx` 通过仅代表 OOXML 结构合法、包含原生可编辑文本和形状且无多余动画，**不能代替内容和视觉审验**：

1. **内容回读**：逐页抽查或用脚本提取 `.pptx` 文本，对照已确认的上屏展示稿核对关键数字、单位、五种状态、岗位主次与脱敏字段。
2. **渲染看图**：若当前环境装有 LibreOffice（`soffice --headless --convert-to pdf` + `pdftoppm` 或 `PyMuPDF`），将 `.pptx` 转为逐页图片亲眼审阅字号断行、对齐、截图清晰度与底图对比度；若当前环境无 Office／LibreOffice 渲染器，向用户明确说明已通过 SVG 质检与 OOXML 原生对象校验，并提醒在 PowerPoint／WPS 中快速翻阅复核中文字体回退效果。
3. **可编辑确认**：在 PowerPoint 或 WPS 中打开后，每一页的标题、正文、卡片、表格、目录项均可直接点击选中、改字、挪位和增删。
