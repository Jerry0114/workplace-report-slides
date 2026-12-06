<p align="center">
  <img src="assets/readme/hero.png" width="100%" alt="邵聊职场AI · Workplace Report Slides：按基础员工到 CEO 五级岗位对号入座，用对事加对人框架磨透大纲与上屏稿，支持原生可编辑 PPTX 与离线 HTML 双形态交付及独立演讲建议稿。右侧为内置默认模板真实渲染实样。">
</p>

# Workplace → Slides

**把零散工作资料变成能拿结果的职场汇报：按五级岗位对号入座，用「对事 + 对人」框架磨透大纲与上屏稿，再通过内置自主引擎交付原生可编辑 PPTX、离线 HTML 与独立演讲建议稿。**

面向一线员工、细分岗位组长、项目负责人、部门经理与 CEO 的开源 AI Skill。先解决**站在什么职级讲、框架怎么搭、细节放到哪一层**，再让版式与内容共振，把 AI 省下来的排版时间投入到前期业务思考与后期演讲准备上。

[五步汇报工作流](#五步汇报工作流) · [五级岗位对号入座](#五级岗位对号入座) · [模板打造与双格式交付](#模板打造与双格式交付) · [安装 Skill](#安装-skill) · [更新日志](CHANGELOG.md)

<a id="五步汇报工作流"></a>
<p align="center">
  <img src="assets/readme/section-workflow.svg" width="100%" alt="01 五步汇报工作流：核心方法论先立住、两次人工确认、三轨验收交付">
</p>

市面上多数 PPT 工具只教排版美化，或者跳过思考“一键生成”一堆正确废话。本 Skill 脱胎于多年一线职场从基础岗、组长、项目负责人到部门管理与经营汇报的几百份实战沉淀，核心主张只有四条：

- **讲清结果高于追版式**：做汇报 PPT 的核心不是版型多炫，而是把事情讲清楚、把结果讲出来，获得上级和团队认可、争取资源，让领导看到你的成长、能力和结果。
- **严防岗位错配（只升维半格）**：不能用 CEO 模板给基础员工或组长汇报（能力、视角与信息半径没到，强行拔高一追问就露馅），也不能把管理汇报写成执行流水账。
- **「对事 + 对人」双维度 + 三层思考**：贯穿管理层级的核心框架，既讲目标、主导成果、数据与解法，也讲团队分工、效率、协作好坏与人员盘点／扩张收缩，并体现对事、对团队、对自我的思考与规划。
- **两次人工确认 + 三轨验收 + 独立演讲稿**：先人机多轮磨透逐页大纲与上屏内容，再进入自主引擎生成；交付前执行**内容回读 + 实际看图 + 技术结构**三轨验收，并输出按职级校准口吻的独立演讲建议稿与防追问备答。

<p align="center">
  <img src="assets/readme/workflow.svg" width="100%" alt="五步工作流：01 核对与定职级、02 人工确认大纲门禁、03 人工确认上屏内容门禁、04 模板与双端生成、05 三轨验收与独立演讲稿，底部附核心方法铁律。">
</p>

<details>
<summary>查看内置知觉蓝路演双套默认模板真实渲染实样（离线 HTML ＋ 原生可编辑 PPTX）</summary>

![内置知觉蓝 #2537B8 双套汇报模板真实渲染实样：上海陆家嘴白昼知觉蓝封面、8–11 月开通完成率柱线组合图、自动审核 10% 试点拍板对比页及对人专项测试瓶颈页](docs/preview-templates.png)

</details>

完整认知总纲与 7 大隐形避坑红线见 [职场汇报 PPT 的本质与核心方法论](references/principles.md)；全部底层原生 PPTX 与模板解析脚本均自主内置于 `engine/`，零第三方品牌依赖。

<a id="五级岗位对号入座"></a>
<p align="center">
  <img src="assets/readme/section-roles.svg" width="100%" alt="02 五级岗位对号入座：基础岗到 CEO 独立框架，严格区分对事与对人">
</p>

同样一份业务事实，放在不同职级的 PPT 里，**侧重点、框架顺序、观点高度和细节深浅**完全不同。使用本 Skill 时先按当前身份对号入座，智能体会按需加载对应独立指南：

<p align="center">
  <img src="assets/readme/role-matrix.svg" width="100%" alt="五级岗位对号入座图谱：L1 基础员工、L2 细分岗位组长、L3 项目负责人、L4 部门经理、L5 CEO 一号位，呈现各职级对事骨架、对人维度与细节边界。">
</p>

| 岗位层级 | 核心侧重点与「对事 + 对人」骨架 | 细节粒度红线 | 独立指南 |
| :--- | :--- | :--- | :--- |
| **基础员工** | 踏实讲清负责模块交付、真实产物与排障经过；上下游配合与个人复盘成长 | 区分个人与团队功劳；严禁套 CEO 模板空谈公司战略 | [基础员工](references/roles/individual-contributor.md) |
| **细分岗位组长** | 按细分业务线条盘点组员分工、结果与效率；成员成长与内部协作机制；体现自身带组、积极性与晋升措施 | 聚合统计＋真实作品，转译专业黑话，不平铺琐碎流水 | [细分岗位组长](references/roles/function-team-lead.md) |
| **项目负责人** | 垂直聚焦单一项目，**「事」与「人」严格分开**：事讲目标／进度红黄绿／阶段成果／带选项拍板；人讲多岗位效率、协作好坏两面与分阶段人员规划 | 留状态灯、量化偏差、依赖接口人与方案代价对比；折叠非关键路径杂项 | [项目负责人](references/roles/project-lead.md) |
| **部门经理** | **对事与对人双维度**：对事讲部门角色、多业务线主导与配合占比（**主导项重点讲**）、先分项目再回部门整体；对人必讲团队架构、效率、人员盘点（**每人有定位**）与人力规划 | 去岗位化归并，常规维护收成一行基线；不直接拼贴下属周报 | [部门经理](references/roles/department-manager.md) |
| **CEO / 一号位** | **首页基调页**先摆公司整体增长与各业务核心创收数据；**总结＋规划**两大章（可分可合）按业务拆目标／增长／问题解法；对人讲团队**扩张还是收缩** | 留经营总账、结构对比、拐点实证与风险敞口；砍单组日常与执行清单 | [CEO](references/roles/ceo.md) |

同一项业务改版在五级岗位里的写法对照与三步组合选型，见 [五级岗位汇报方法总览](references/role-methods.md)。

<a id="模板打造与双格式交付"></a>
<p align="center">
  <img src="assets/readme/section-templates.svg" width="100%" alt="03 模板打造与双格式交付：有模板免软解包、无模板打造母版、内置双默认模板">
</p>

确认上屏内容后，执行生成端口同时支持**三种模板路线**与**两种交付形态**（可二选一，也可双格式同源交付）：

| 场景 | 内置能力与执行路径 | 详细指南 |
| :--- | :--- | :--- |
| **1. 你已有公司 PPT 模板** | 用 `ppt_engine.py import-template` **免 LibreOffice 直接解包 `.pptx`**，提取主题色、字体、母版分层与底图；可直接输出**原生可编辑 `.pptx`**，也可同步到**离线 HTML／PNG／图片型 `.pptx`** | [模板决策指南](references/templates.md) |
| **2. 你没有公司模板（想打造一套）** | 提供公司名、Logo、品牌色、官网或参考风格，按**四标签输入状态表（`[事实]`/`[建议]`/`[决策]`/`[缺失]`）+ 三道门禁**打造可复用、可扩展（目录 ≥ 3 独立模块）的公司品牌模板包，过双审计并一键同步 HTML 主题 | [公司模板打造满血指南](references/template-builder-guide.md) |
| **3. 首次试用或时间紧快出** | 直接启用本 Skill 内置的**两套知觉蓝 `#2537B8` B 端路演级默认模板（上海／北京四幕城市底图，零第三方企业私有标识）**：<br>• **默认原生可编辑模板包**：[default-editable/](assets/templates/default-editable/design_spec.md)（10 页项目负责人实战范本：城市封面、线稿目录、柱线趋势图、前后对比、试点拍板与「对人」专页，附可双击改字的 [sample-default-report.pptx](assets/templates/default-editable/sample-default-report.pptx)）<br>• **默认离线 HTML 模板**：[starter/](assets/starter/index.html)（升级至 12 种职场版式，含同源 10 页开箱可播实战示例） | [原生可编辑指南](references/editable-pptx-guide.md) · [双端口交付与验收](references/production.md) |

### 一键试跑体验（Python 3.9+）

```bash
git clone https://github.com/Jerry0114/workplace-report-slides.git
cd workplace-report-slides

# 0. 安装可编辑 PPTX 依赖（Pillow / python-pptx / lxml）并运行全端口预检
pip install -r scripts/requirements-core.txt
python3 scripts/ppt_engine.py preflight

# 1. 试跑端口一：基于内置知觉蓝路演默认模板，一键生成 10 页原生可编辑 .pptx 并结构校验
python3 scripts/ppt_engine.py init-editable try-report --dir ./output --use-default-template --seed-slides
python3 scripts/ppt_engine.py quality-project ./output/try-report_*
python3 scripts/ppt_engine.py finalize ./output/try-report_*
python3 scripts/ppt_engine.py export-pptx ./output/try-report_* --no-notes
python3 scripts/ppt_engine.py verify-pptx ./output/try-report_*/exports/*.pptx

# 2. 试跑端口二：一键初始化 12 版式知觉蓝离线 HTML 汇报（浏览器直接打开 ./try-html/index.html）
python3 scripts/init_deck.py ./try-html
```

<a id="安装-skill"></a>
<p align="center">
  <img src="assets/readme/section-install.svg" width="100%" alt="04 安装 Skill 与常用命令：兼容 Codex、Antigravity、Claude Code 等助手，开箱试跑">
</p>

### 安装方式

将本仓库完整目录放入你的 AI 助手 skills 目录，并保持文件夹名为 `workplace-report-slides`（保留 `SKILL.md`、`agents/`、`assets/`、`engine/`、`references/`、`scripts/`），重启会话即可识别：

- **Codex**：`~/.codex/skills/workplace-report-slides/`
- **Antigravity**：`~/.gemini/config/skills/workplace-report-slides/` 或项目内 `.agents/skills/workplace-report-slides/`
- **Claude Code / Cursor / WorkBuddy**：按对应客户端的本地 Skill 目录放置并启用

安装后直接说出你的**岗位角色、听众、模板情况、交付格式与时长**：

> 使用 `$workplace-report-slides`。我是部门经理，准备向公司高管做季度工作汇报，约 10 分钟。原始资料在 `./materials`，公司模板是 `./company.pptx`。请先按部门经理的「对事 + 对人」框架帮我多轮磨出大纲和上屏展示稿；确认后基于公司模板交付原生可编辑 `.pptx` 和独立演讲建议稿。

> 使用 `$workplace-report-slides`。我是项目负责人，要向发起人做里程碑汇报，目前没有公司 PPT 模板，这是公司 Logo 和官网链接。请先按项目负责人框架（事与人严格分开）帮我整理大纲和上屏稿，再帮我打造一套可复用的公司模板，输出离线 HTML 和可编辑 `.pptx` 以及演讲建议稿。

### 常用命令速查

```bash
# 免 LibreOffice 解析用户公司 .pptx 模板（输出 manifest/summary/assets/分层与平铺 SVG）
python3 scripts/ppt_engine.py import-template /path/to/company.pptx -o ./imported-tpl

# 无公司模板：初始化打造公司专属模板工作区并执行双审计
python3 scripts/ppt_engine.py init-template my-company-tpl --dir ./company-templates --format ppt169
python3 scripts/ppt_engine.py quality-template ./company-templates/my-company-tpl_*/template_output --format ppt169
python3 scripts/ppt_engine.py audit-template ./company-templates/my-company-tpl_*/template_output --format ppt169 --min-font-size 16

# 将导入或新打造的公司模板一键同步为离线 HTML 品牌主题
python3 scripts/ppt_engine.py sync-html-theme ./try-html --from-template ./imported-tpl --mode use --hide-footer

# HTML 浏览器自动检查、导出 1080p / 4K PNG（需 Node 18+ 与 Playwright/Chromium）
node scripts/render.mjs ./try-html --check
node scripts/render.mjs ./try-html --4k --out ./try-html/exports/png-4k

# 零第三方依赖封装 16:9 原字节无损图片型 .pptx 并回读校验
python3 scripts/export_image_pptx.py ./try-html/exports/png-4k --out ./try-html/exports/汇报终稿.pptx
```

---

## 目录结构

```text
workplace-report-slides/
├── SKILL.md                             # AI Skill 总入口（工作流、岗位路由与执行底线）
├── README.md                            # 项目主页说明
├── LICENSE                              # MIT 开源许可
├── CHANGELOG.md                         # 版本更新日志
├── CONTRIBUTING.md                      # 贡献与脱敏规范
├── agents/openai.yaml                   # 跨助手展示元数据
├── assets/
│   ├── branding/                        # 品牌标识套装（report-mark.svg / white / 512px PNG）
│   ├── readme/                          # 定制 Hero 图、五步流程 SVG、五级岗位图谱与章节横幅
│   ├── templates/default-editable/      # 内置知觉蓝路演风原生可编辑 PPTX 模板包（10 页＋样例 .pptx）
│   ├── starter/                         # 内置知觉蓝 12 版式离线 HTML 汇报模板（含 10 页实战示例）
│   └── examples/                        # 大纲、上屏展示稿与独立演讲建议稿对照示例
├── engine/                              # 自主内置原生 SVG↔DrawingML PPTX 与模板解析引擎
├── references/                          # 方法论总纲、五级岗位独立指南与全流程执行手册
├── scripts/                             # ppt_engine.py、export_image_pptx.py、init_deck/set_theme/render
└── docs/                                # 内置双默认模板真实渲染实样图
```

---

## 适用边界与隐私提醒

- **关于自动校验**：`verify-pptx`、`quality-project` 与 `render.mjs --check` 负责检查结构、语法、安全区与溢出，但不能替代业务事实核对与人工看图审验；交付前务必完成**内容回读 + 实图审阅 + 技术校验**三轨验收。
- **关于环境降级**：Python 3.9+（配合 `Pillow`、`python-pptx`、`lxml`）即可完整运行原生可编辑 `.pptx`、模板解包、公司模板打造与图片型 `.pptx` 封装；无 Node／Playwright 时离线 HTML 仍可正常交付并在本机浏览器打开。
- **关于商业保密**：原始财务表、客户名单、员工真实人效盘点与会议纪要属于敏感资料。`.gitignore` 默认忽略工作产物与导出目录，公开分享或提交代码前请务必确认已完成像素级与文本级脱敏。

---

## 作者与交流

本项目由 **老邵** 维护。15 年设计经验 × 10 年一线业务实战，目前在金融科技公司负责产品、设计与测试团队，一线带队落地 AI 工作流。

- **公众号 / 视频号 / 小红书 / 抖音**：搜索 **「邵聊职场AI」**，持续更新本 Skill 的迭代日志、更多细分行业与岗位的汇报实战拆解，以及更多职场人真正用得上的 AI 工作流与开源 Skill。
- **使用交流与问题反馈**：欢迎在 GitHub 提交 Issue / PR，或添加独立工作微信 `shao_thinklab`（可备注“职场汇报PPT”）交流落地卡点与后续岗位模板需求。
- 完整维护者信息与同系列作品见 [references/ABOUT.md](references/ABOUT.md)。

---

## 开发与许可

修改文档、模板或脚本后，运行预检与默认模板审计确保零回归：

```bash
python3 scripts/ppt_engine.py preflight
python3 scripts/ppt_engine.py audit-template assets/templates/default-editable --format ppt169 --min-font-size 16
```

提交 PR 前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。本项目采用 [MIT](LICENSE) 开源许可。
