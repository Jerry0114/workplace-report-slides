# 更新日志

## v2.1.0（2026-12-06）

- **全面重做内置双套默认模板，对标高水准 B 端路演视觉体系**：
  - 主色调升级为自媒体品牌色 **知觉蓝（`#2537B8`）+ 深知觉蓝（`#162473`）+ 纯白留白画布（`#FFFFFF`）**，取消厚重框线堆砌，内容页改用纵横细分隔线、浅冰蓝结论条与深蓝高对比锚点卡；
  - 新配四幕脱敏城市视觉底图（白昼上海陆家嘴封面 → 纯白上海线稿目录 → 蓝调暮色北京 CBD 章节 → 静谧上海滨江夜景结尾），无任何第三方企业私有标志或水印；
  - 模板范本升级为 **10 页项目负责人真实汇报案例**（「客户线上开通提效与自动审核专项」：含 8–11 月开通完成率柱线组合图、6 步合并 3 步三栏对比、自动审核 10% 试点双方案拍板、专职测试瓶颈「对人」专页及四阶段推进边界）；
  - 离线 HTML 默认模板同步支持 `chart`（柱线组合图）与 `case`（三栏高对比复盘）两类新版式及状态胶囊，`set_theme.py` 与 `ppt_engine.py` 新增 `cobalt` 预设及 `agenda` 目录底图自动同步能力；
  - 同步刷新 `sample-default-report.pptx`、`docs/preview-templates.png` 与 `assets/readme/hero.png`。

## v2.0.0（2026-12-06）

- **植入完整职场汇报方法论总纲**（`references/principles.md`）：正面解答做 PPT 的本质、反对跳过思考的“一键生成”、强调版式与内容共振、确立「对事 + 对人」双维度与对事／对团队／对自我三层思考，汇总 7 大隐形避坑红线与 AI 时代人机分工（把省下来的排版时间投入演讲准备）。
- **升级为完整五级岗位对号入座体系**（`references/role-methods.md` + `references/roles/*.md`）：独立覆盖**基础员工、细分岗位组长、项目负责人、部门经理、CEO** 五档框架，明确侧重点、骨架结构、观点高度与细节颗粒度。
- **自主内置双格式执行端口与模板构建引擎**（`engine/` + `scripts/ppt_engine.py` + `scripts/export_image_pptx.py`）：
  - 支持免 LibreOffice 直接解包用户公司 `.pptx` 模板，输出原生可编辑 `.pptx` 或同步到离线 HTML；
  - 支持无模板时按公司品牌信息经四标签建表与三道门禁打造可复用、可扩展的公司模板包（`references/template-builder-guide.md`）；
  - 零第三方标识，全面兼容 Python 3.9+。
- **内置两套完全脱敏的中性默认试用模板**：
  - 原生可编辑默认模板包 `assets/templates/default-editable/`（8 页核心职场页型 + 可双击试用的 `sample-default-report.pptx`）；
  - 离线 HTML 默认汇报模板 `assets/starter/`（升级至 10 种职场版式，含「对事＋对人」双栏、红黄绿状态矩阵与分阶段路线图，自带 9 页开箱示例）。
- **GitHub 开源主页与品牌标识升级**：新增 `assets/branding/` 专属标识、`assets/readme/` 定制 Hybrid Hero 图、五步流程 SVG、五级岗位图谱 SVG 与章节横幅，同步补齐 `ABOUT.md`、`CONTRIBUTING.md` 与 `docs/preview-templates.png`。

## v1.4.0 及早期版本

- 建立资料盘点、大纲整理、上屏展示稿、三种 HTML 模板模式、Playwright 边界检查与独立演讲建议稿基础流程。
