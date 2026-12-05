# 更新日志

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
