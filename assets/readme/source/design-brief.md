# README 视觉系统说明

## 项目故事
- 受众：需要按自身职级产出清晰、能拿结果的职场汇报 PPT 的一线员工、组长、项目负责人、部门经理与 CEO。
- 一句话价值：按五级岗位对号入座，用「对事 + 对人」框架磨透大纲与上屏稿，内置公司模板打造与原生可编辑 PPTX／离线 HTML 双交付端口及演讲建议稿。
- 主证据：内置默认中性 HTML 模板实样（`html-proof.png`，第 4 页对事＋对人双维度）与内置默认原生可编辑 PPTX 模板实样（`editable-proof.png`，第 7 页里程碑状态与方案拍板）。
- 第一步行动：克隆仓库运行 `python3 scripts/ppt_engine.py preflight` 或基于内置默认模板一键试跑，亦或直接安装至 AI 助手 skills 目录调用 `$workplace-report-slides`。

## 视觉规范
- 沿用「邵聊职场AI」开源系列家族视觉：纸白 `#FAFBFD`、卡片白 `#FFFFFF`、细边线 `#DDE3F0`、轻蓝选中 `#EEF1FD`、主文字 `#181C27`、次级文字 `#5B6478`、知觉蓝 `#2537B8`、深蓝 `#162473`、校验绿 `#16724D`。
- 标志性母题：纯二色几何切分 `R` 品牌标、人工确认蓝框关卡、建筑标尺角标与真实双形态 PPT 实样叠加。

## 资产清单
- `assets/branding/report-mark.svg` / `report-mark-white.svg` / `report-mark.png`（512×512）
- `assets/readme/hero.png`：`2400 × 1360` Hybrid 合成首图（`python3 assets/readme/source/render_hero.py` 一键重渲）
- `assets/readme/workflow.svg`：`1200 × 452` 六阶段工作流纯 SVG
- `assets/readme/role-matrix.svg`：`1200 × 368` 五级岗位对号入座图谱纯 SVG
- `assets/readme/section-workflow.svg`、`section-roles.svg`、`section-templates.svg`、`section-install.svg`：`1200 × 124` 章节横幅
