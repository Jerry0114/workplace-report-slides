# 贡献指南

欢迎为 `workplace-report-slides` 提交 Issue、改进建议或 Pull Request（例如新增某类细分专业岗位的汇报细化示例、优化原生可编辑 SVG 版式或完善跨平台脚本兼容）。

## 提交前必检清单

1. **严守脱敏边界**：绝不在仓库中提交真实公司内部财务数据、客户清单、真实员工姓名／人效评价、公司专有 Logo 或品牌色、本机绝对路径（如 `/Users/...`）以及任何 API Key／凭证。所有示例必须使用虚构数据与中性视觉。
2. **保持方法论口径一致**：文档与示例保持冷静、务实的专业表达，避免空洞套话；新增或修改岗位指南时遵循「对事 + 对人」与严防岗位错配原则。
3. **验证内置脚本与默认模板**：
   ```bash
   python3 scripts/ppt_engine.py preflight
   python3 scripts/ppt_engine.py audit-template assets/templates/default-editable --format ppt169 --min-font-size 16
   ```
4. **视觉资产规范**：修改 `assets/readme/source/hero-layout.svg` 后，运行 `python3 assets/readme/source/render_hero.py` 重新合成 `assets/readme/hero.png` 并亲眼检查中文字号、对比度与边缘留白。
