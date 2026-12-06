# 模板工程锁定规范（spec_lock.md）

1. 画布尺寸统一锁定 `viewBox="0 0 1280 720"`（16:9 宽屏，严禁混用其他比例）。
2. 所有 SVG 属性遵循原生 DrawingML 转换安全子集：
   - 禁用 `rgba()`，透明度一律使用 `fill-opacity` / `stroke-opacity`。
   - 禁用 `<style>`、`class`、`<foreignObject>`、`<textPath>`、`@font-face`、`<animate*>`、`<script>`、`<symbol>`+`<use>`、`<g opacity>`。
   - 禁止 `<use data-icon="...">`，简明图形直接使用内联 `<path>` / `<circle>` / `<rect>`。
3. 字体与字号锁定：`font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif"`，全部可见文本 `font-size >= 20`。
4. 目录页 `02_directory.svg` 保留独立可编辑分组 `directory-item-1` ~ `directory-item-4`。
5. 四类叙事页底图 `cover-visual.png`、`directory-clean-visual.png`、`chapter-visual.png`、`closing-visual.png` 不包含任何烘培文字、数字或伪标志。
6. 导出原生 PPTX 默认采用 `-a none -t none`（零动画、零转场）。
