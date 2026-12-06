#!/usr/bin/env python3
"""workplace-report-slides 内置 PPT 模板解析、公司模板打造与原生可编辑 PPTX 生成统一入口。"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
ENGINE_DIR = SKILL_DIR / "engine"
ENGINE_SCRIPTS = ENGINE_DIR / "scripts"
DEFAULT_EDITABLE_TEMPLATE = SKILL_DIR / "assets" / "templates" / "default-editable"

REQUIRED_ENGINE_FILES = [
    ENGINE_SCRIPTS / "project_manager.py",
    ENGINE_SCRIPTS / "pptx_template_import.py",
    ENGINE_SCRIPTS / "pptx_to_svg.py",
    ENGINE_SCRIPTS / "svg_to_pptx.py",
    ENGINE_SCRIPTS / "svg_quality_checker.py",
    ENGINE_SCRIPTS / "finalize_svg.py",
    ENGINE_SCRIPTS / "total_md_split.py",
    ENGINE_SCRIPTS / "analyze_images.py",
]
CORE_MODULES = {"Pillow": "PIL", "python-pptx": "pptx", "lxml": "lxml"}
CANVAS_VIEWBOX = {"ppt169": "0 0 1280 720", "ppt43": "0 0 960 720"}
P_NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main"}


def module_available(module_name: str) -> bool:
    try:
        return importlib.util.find_spec(module_name) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def run(command: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=False, text=True, capture_output=capture)


def command_preflight(_args: argparse.Namespace) -> int:
    errors: list[str] = []
    warnings: list[str] = []

    for path in REQUIRED_ENGINE_FILES:
        if not path.is_file():
            errors.append(f"缺少内置引擎文件：{path.relative_to(SKILL_DIR)}")
    for pkg, mod in CORE_MODULES.items():
        if not module_available(mod):
            errors.append(f"缺少 Python 包：{pkg}")

    has_node = shutil.which("node") is not None
    has_soffice = shutil.which("soffice") is not None
    has_pdftoppm = shutil.which("pdftoppm") is not None
    has_cairo = module_available("cairosvg") or module_available("svglib")

    if not has_node:
        warnings.append("未在 PATH 中检测到 node：离线 HTML 文件可正常生成，但 PNG 自动截图与浏览器检查需在有 Node + Playwright 环境下执行。")
    if not (has_soffice and has_pdftoppm):
        warnings.append("未检测到完整 LibreOffice/Poppler：导入公司 .pptx 模板至原生可编辑路径（import-template）不受影响，但 set_theme.py 的 PPTX 直接切底图模式需补装或改用已提取底图。")
    if not has_cairo:
        warnings.append("未安装 CairoSVG/svglib：原生可编辑 DrawingML PPTX 可正常导出，仅旧版 Office 备用光栅预览降级。")

    print("职场汇报 PPT 技能 · 执行生成端口预检")
    print(f"- 技能目录：{SKILL_DIR}")
    print(f"- Python：{sys.version.split()[0]}")
    print(f"- 内置原生 PPTX 与模板引擎（engine/）：{'就绪' if not any('内置引擎' in e for e in errors) else '缺失'}")
    print(f"- 内置默认可编辑模板包：{'就绪' if (DEFAULT_EDITABLE_TEMPLATE / 'design_spec.md').is_file() else '未生成'}")
    print(f"- 内置默认 HTML 模板：{'就绪' if (SKILL_DIR / 'assets' / 'starter' / 'index.html').is_file() else '缺失'}")
    print(f"- 可编辑 PPTX Python 依赖：{'就绪' if not any('Python 包' in e for e in errors) else '缺失'}")
    print(f"- HTML 浏览器检查（node）：{'已检测到' if has_node else '未检测到（HTML 仍可交付）'}")
    print(f"- PPTX→PDF 底图转换（soffice/pdftoppm）：{'就绪' if (has_soffice and has_pdftoppm) else '可选缺项'}")

    if warnings:
        print("\n提示：")
        for w in warnings:
            print(f"- {w}")
    if errors:
        print("\n错误：")
        for e in errors:
            print(f"- {e}")
        print(f"\n安装核心依赖：{sys.executable} -m pip install -r {SCRIPTS_DIR / 'requirements-core.txt'}")
        return 1

    print("\n预检通过：原生可编辑 PPTX、公司模板解析与公司模板打造端口均已就绪。")
    return 0


def command_import_template(args: argparse.Namespace) -> int:
    pptx_path = Path(args.pptx_file).expanduser().resolve()
    if not pptx_path.is_file():
        print(f"模板文件不存在：{pptx_path}", file=sys.stderr)
        return 1
    cmd = [
        sys.executable,
        str(ENGINE_SCRIPTS / "pptx_template_import.py"),
        str(pptx_path),
        "--inheritance-mode",
        args.inheritance_mode,
    ]
    if args.output:
        cmd.extend(["-o", str(Path(args.output).expanduser().resolve())])
    if args.manifest_only:
        cmd.append("--manifest-only")
    return run(cmd).returncode


def command_init_template(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(ENGINE_SCRIPTS / "project_manager.py"),
        "init",
        args.template_name,
        "--format",
        args.format,
        "--dir",
        args.dir,
    ]
    result = run(cmd, capture=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if result.returncode:
        return result.returncode

    match = re.search(r"\[OK\] Project initialized:\s*(.+)", result.stdout)
    if not match:
        print("无法从输出中解析模板工作区路径。", file=sys.stderr)
        return 1
    project_path = Path(match.group(1).strip()).expanduser().resolve()
    for folder in ("analysis", "template_output", "template_output/images", "preview"):
        (project_path / folder).mkdir(parents=True, exist_ok=True)
    brief_path = project_path / "analysis" / "brand-brief.md"
    if not brief_path.exists():
        brief_path.write_text(
            "# 公司品牌模板输入状态表与三道门禁确认\n\n"
            "> 标签说明：`[事实]` 可验证来源 ｜ `[建议]` 视觉推断待确认 ｜ `[决策]` 需用户拍板 ｜ `[缺失]` 缺依据阻断生图\n\n"
            "## 1. 模板基础简报（确认后输出 `[TEMPLATE_BRIEF_CONFIRMED]`）\n"
            "- 公司/品牌名称：\n"
            "- 模板 ID 与显示名称：\n"
            "- 官网与核心页面（或品牌手册）：\n"
            "- 适用场景与主要职级受众：\n"
            "- 画布比例：16:9（1280×720 SVG / 1920×1080 HTML）\n"
            "- 复刻模式：standard / fidelity（如要求 mirror 须先说明与强制新底图冲突）\n"
            "- 整体风格关键词：\n"
            "- 主色 / 辅助色 / 禁用色 / 状态色（文字对比度 ≥ 4.5:1）：\n"
            "- 字体体系与最小字号（建议 ≥ 16px）：\n"
            "- 必备页型：封面、可扩展目录（≥3 独立模块）、章节、通用内容、KPI/数据、对比/案例、结尾\n"
            "- 喜欢的参考 / 不喜欢或必须避免：\n"
            "- 固定底图与原生可编辑对象边界：\n\n"
            "## 2. 四类叙事页关键视觉简报（确认后输出 `[KEY_VISUAL_BRIEF_CONFIRMED]`）\n"
            "- 统一视觉约束：同一视觉世界、色调光线一致；绝对禁止生成文字、数字、伪 Logo、目录节点、表格与水印\n"
            "- 封面底图（cover-visual.png）：主体、构图、封面主副标题、文案负空间位置（左/右/居中）\n"
            "- 目录底图（directory-clean-visual.png）：干净背景题材、目录模块区、常见章节数（3~6 章）、禁止固定节点\n"
            "- 章节底图（chapter-visual.png）：与封面系列关系、章节标题区位置、单底图复用或多变体\n"
            "- 结尾底图（closing-visual.png）：收束场景情绪、使命/口号、副标题与联系方式需求\n\n"
            "## 3. 底图方向稿确认（四张独立生成并检查通过后输出 `[KEY_VISUAL_DRAFT_CONFIRMED]`）\n"
            "- cover-visual.png：\n"
            "- directory-clean-visual.png：\n"
            "- chapter-visual.png：\n"
            "- closing-visual.png：\n",
            encoding="utf-8",
        )
    print(f"[OK] 公司模板工作区已就绪：{project_path}")
    print(f"[OK] 品牌简报草案：{brief_path}")
    print(f"[OK] 模板包输出目录：{project_path / 'template_output'}")
    return 0


def copy_template_into_project(template_dir: Path, project_path: Path) -> None:
    dst_tpl = project_path / "templates"
    dst_img = project_path / "images"
    dst_tpl.mkdir(parents=True, exist_ok=True)
    dst_img.mkdir(parents=True, exist_ok=True)

    # Copy design specs / manifests / svg references
    for fname in ("design_spec.md", "spec_lock.md", "manifest.json", "summary.md"):
        src = template_dir / fname
        if src.is_file():
            shutil.copy2(src, dst_tpl / fname)
    for svg_src in sorted(template_dir.glob("*.svg")):
        shutil.copy2(svg_src, dst_tpl / svg_src.name)
    for sub in ("svg", "svg-flat"):
        if (template_dir / sub).is_dir():
            sub_dst = dst_tpl / sub
            if sub_dst.exists():
                shutil.rmtree(sub_dst)
            shutil.copytree(template_dir / sub, sub_dst)

    # Copy reusable image assets (supports both import-template/assets and template_output/images)
    copied_imgs = 0
    for img_dir_name in ("images", "assets"):
        src_img_dir = template_dir / img_dir_name
        if src_img_dir.is_dir():
            for p in src_img_dir.iterdir():
                if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
                    shutil.copy2(p, dst_img / p.name)
                    copied_imgs += 1
    print(f"[OK] 已载入模板参考与 {copied_imgs} 个图片资产到：{project_path}")


def command_init_editable(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(ENGINE_SCRIPTS / "project_manager.py"),
        "init",
        args.project_name,
        "--format",
        args.format,
        "--dir",
        args.dir,
    ]
    result = run(cmd, capture=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if result.returncode:
        return result.returncode

    match = re.search(r"\[OK\] Project initialized:\s*(.+)", result.stdout)
    if not match:
        print("无法从输出中解析项目路径。", file=sys.stderr)
        return 1
    project_path = Path(match.group(1).strip()).expanduser().resolve()
    template_source = None
    if getattr(args, "use_default_template", False):
        template_source = DEFAULT_EDITABLE_TEMPLATE
    elif args.from_template:
        template_source = Path(args.from_template).expanduser().resolve()
    if template_source is not None:
        if not template_source.is_dir():
            print(f"指定的模板目录不存在：{template_source}", file=sys.stderr)
            return 1
        copy_template_into_project(template_source, project_path)
        if getattr(args, "seed_slides", False):
            seeded = 0
            for svg_src in sorted(template_source.glob("*.svg")):
                txt = svg_src.read_text(encoding="utf-8")
                # Rewrite template-relative images/ references to project svg_output relative ../images/
                txt = re.sub(r'href="images/', 'href="../images/', txt)
                (project_path / "svg_output" / svg_src.name).write_text(txt, encoding="utf-8")
                seeded += 1
            print(f"[OK] 已将 {seeded} 页默认模板页面写入 svg_output/ 可直接试跑或改写。")
    return 0


def command_import_sources(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(ENGINE_SCRIPTS / "project_manager.py"),
        "import-sources",
        args.project_path,
        *args.sources,
        "--copy",
    ]
    return run(cmd).returncode


def command_project_tool(args: argparse.Namespace, script_name: str, suffix: str | None = None) -> int:
    target = Path(args.project_path).expanduser().resolve()
    if suffix:
        target = target / suffix
    return run([sys.executable, str(ENGINE_SCRIPTS / script_name), str(target)]).returncode


def command_quality_template(args: argparse.Namespace) -> int:
    template_dir = Path(args.template_dir).expanduser().resolve()
    svg_dir = template_dir / "svg" if (template_dir / "svg").is_dir() else template_dir
    return run([
        sys.executable,
        str(ENGINE_SCRIPTS / "svg_quality_checker.py"),
        str(svg_dir),
        "--template-mode",
        "--format",
        args.format,
    ]).returncode


def resolve_svg_image(svg_path: Path, href: str) -> Path | None:
    if not href or href.startswith(("data:", "http://", "https://")):
        return None
    return (svg_path.parent / href).resolve()


def command_audit_template(args: argparse.Namespace) -> int:
    template_dir = Path(args.template_dir).expanduser().resolve()
    svg_dir = template_dir / "svg" if (template_dir / "svg").is_dir() else template_dir
    svg_files = sorted(svg_dir.glob("*.svg"))
    if not svg_files:
        print(f"未找到 SVG 模板页：{template_dir}", file=sys.stderr)
        return 1

    expected_viewbox = CANVAS_VIEWBOX.get(args.format)
    errors: list[str] = []
    warnings: list[str] = []
    font_sizes: list[float] = []
    toc_files = 0

    if not (template_dir / "design_spec.md").is_file() and not (svg_dir / "design_spec.md").is_file():
        errors.append("缺少 design_spec.md")

    for svg_path in svg_files:
        try:
            root = ET.parse(svg_path).getroot()
        except ET.ParseError as exc:
            errors.append(f"{svg_path.name} XML 解析失败：{exc}")
            continue
        viewbox = root.attrib.get("viewBox")
        if expected_viewbox and viewbox != expected_viewbox:
            errors.append(f"{svg_path.name} viewBox 为 {viewbox!r}，应为 {expected_viewbox!r}")
        for node in root.iter():
            size = node.attrib.get("font-size")
            if size:
                try:
                    font_sizes.append(float(size.replace("px", "").strip()))
                except ValueError:
                    warnings.append(f"{svg_path.name} 存在无法识别的字号：{size}")
            if node.tag.endswith("image"):
                href = node.attrib.get("href") or node.attrib.get("{http://www.w3.org/1999/xlink}href")
                img_path = resolve_svg_image(svg_path, href or "")
                if img_path is not None and not img_path.is_file():
                    errors.append(f"{svg_path.name} 引用的图片不存在：{href}")

        stem = svg_path.stem.lower()
        if any(token in stem for token in ("toc", "directory", "contents")):
            toc_files += 1
            ids = [node.attrib.get("id", "") for node in root.iter()]
            item_ids = [v for v in ids if re.search(r"(?:directory|toc)-(?:item|entry)-\d+", v)]
            if len(item_ids) < 3:
                errors.append(f"{svg_path.name} 仅检测到 {len(item_ids)} 个独立目录模块，至少需要 3 个")

    if toc_files == 0:
        warnings.append("模板包中未识别到目录页（toc / directory / contents）")
    if font_sizes and min(font_sizes) < args.min_font_size:
        errors.append(f"最小字号为 {min(font_sizes):g}px，低于要求的 {args.min_font_size:g}px")

    print("公司模板可编辑性与扩展性审计")
    print(f"- SVG 页型数：{len(svg_files)}")
    print(f"- 目录页数：{toc_files}")
    print(f"- 最小字号：{min(font_sizes):g}px" if font_sizes else "- 最小字号：未检测到文字")
    if warnings:
        print("\n提示：")
        for w in warnings:
            print(f"- {w}")
    if errors:
        print("\n错误：")
        for e in errors:
            print(f"- {e}")
        return 1
    print("\n模板审计通过。")
    return 0


def command_export_pptx(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(ENGINE_SCRIPTS / "svg_to_pptx.py"),
        str(Path(args.project_path).expanduser().resolve()),
        "-a",
        args.animation,
        "-t",
        args.transition,
    ]
    if args.no_notes:
        cmd.append("--no-notes")
    return run(cmd).returncode


def command_verify_pptx(args: argparse.Namespace) -> int:
    pptx_path = Path(args.pptx_path).expanduser().resolve()
    if not pptx_path.is_file():
        print(f"PPTX 不存在：{pptx_path}", file=sys.stderr)
        return 1

    counts = {"slides": 0, "p:txBody": 0, "p:sp": 0, "p:pic": 0, "p:timing": 0, "p:transition": 0}
    try:
        with zipfile.ZipFile(pptx_path, "r") as archive:
            bad = archive.testzip()
            if bad:
                print(f"PPTX ZIP 校验失败：{bad}", file=sys.stderr)
                return 1
            slide_names = sorted(
                name for name in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
            )
            counts["slides"] = len(slide_names)
            for name in slide_names:
                root = ET.fromstring(archive.read(name))
                for key in ("p:txBody", "p:sp", "p:pic", "p:timing", "p:transition"):
                    counts[key] += len(root.findall(f".//{key}", P_NS))
    except (OSError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f"PPTX 读取失败：{exc}", file=sys.stderr)
        return 1

    print(f"原生可编辑 PPTX 校验：{pptx_path}")
    for key, value in counts.items():
        print(f"- {key}: {value}")

    failures: list[str] = []
    if counts["slides"] == 0:
        failures.append("没有幻灯片")
    if counts["p:txBody"] == 0 or counts["p:sp"] == 0:
        failures.append("未检测到原生可编辑文本框或图形对象")
    if not args.allow_animation and (counts["p:timing"] or counts["p:transition"]):
        failures.append("检测到播放动画或页面转场")

    if failures:
        print("\n校验失败：")
        for f in failures:
            print(f"- {f}")
        return 1
    print("\n原生可编辑 PPTX 结构校验通过。")
    return 0


def extract_color_from_template(template_dir: Path) -> tuple[str | None, str | None]:
    accent = None
    ink = None
    manifest_file = template_dir / "manifest.json"
    if manifest_file.is_file():
        try:
            data = json.loads(manifest_file.read_text(encoding="utf-8"))
            colors = data.get("theme", {}).get("colors", {}) if isinstance(data.get("theme"), dict) else {}
            if not colors and isinstance(data.get("themeColors"), dict):
                colors = data["themeColors"]
            accent = colors.get("accent1") or colors.get("accent")
            ink = colors.get("dk1") or colors.get("dk2")
        except Exception:
            pass
    design_spec = template_dir / "design_spec.md"
    if design_spec.is_file():
        txt = design_spec.read_text(encoding="utf-8", errors="ignore")
        if not accent:
            m = re.search(r"primary_color:\s*['\"]?(#[0-9a-fA-F]{6})['\"]?", txt)
            if m:
                accent = m.group(1)
        if not ink:
            m = re.search(r"secondary_color:\s*['\"]?(#[0-9a-fA-F]{6})['\"]?", txt)
            if m:
                ink = m.group(1)
    def norm(c: str | None) -> str | None:
        if not c:
            return None
        c = c.strip()
        if re.fullmatch(r"[0-9a-fA-F]{6}", c):
            c = "#" + c
        return c.upper() if re.fullmatch(r"#[0-9a-fA-F]{6}", c) else None
    return norm(accent), norm(ink)


def command_sync_html_theme(args: argparse.Namespace) -> int:
    deck_dir = Path(args.deck).expanduser().resolve()
    if getattr(args, "use_default_template", False):
        template_dir = DEFAULT_EDITABLE_TEMPLATE
    elif args.from_template:
        template_dir = Path(args.from_template).expanduser().resolve()
    else:
        print("请指定 --from-template 或 --use-default-template。", file=sys.stderr)
        return 1
    if not (deck_dir / "theme.js").is_file():
        print(f"目标目录不是已初始化的 HTML 演示工程：{deck_dir}", file=sys.stderr)
        return 1
    if not template_dir.is_dir():
        print(f"模板目录不存在：{template_dir}", file=sys.stderr)
        return 1

    auto_accent, auto_ink = extract_color_from_template(template_dir)
    accent = args.accent or auto_accent
    ink = args.ink or auto_ink

    cmd = [sys.executable, str(SCRIPTS_DIR / "set_theme.py"), str(deck_dir), "--mode", args.mode]
    if accent:
        cmd.extend(["--accent", accent])
    if ink:
        cmd.extend(["--ink", ink])
    if args.paper:
        cmd.extend(["--paper", args.paper])

    img_dir = template_dir / "images" if (template_dir / "images").is_dir() else template_dir / "assets"
    role_candidates = {
        "cover": ("cover-bg.png", "cover-visual.png", "cover-background.png", "cover.png"),
        "agenda": ("directory-clean-visual.png", "toc-bg.png", "agenda-bg.png", "agenda.png"),
        "section": ("chapter-bg.png", "chapter-visual.png", "section-background.png", "section.png"),
        "content": ("content-bg.png", "content-background.png", "content-visual.png", "content.png"),
        "closing": ("closing-bg.png", "closing-visual.png", "closing-background.png", "closing.png"),
    }
    if img_dir.is_dir():
        for role, names in role_candidates.items():
            for fname in names:
                cand = img_dir / fname
                if cand.is_file():
                    cmd.extend([f"--{role}-background", str(cand)])
                    break

    logo_path = Path(args.logo).expanduser().resolve() if args.logo else None
    if logo_path is None and img_dir.is_dir():
        for fname in ("brand-mark.png", "logo.png", "brand-logo.png", "logo.webp"):
            if (img_dir / fname).is_file():
                logo_path = img_dir / fname
                break
    if logo_path and logo_path.is_file():
        cmd.extend(["--logo", str(logo_path)])
    if args.hide_footer:
        cmd.append("--hide-footer")

    return run(cmd).returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("preflight", help="预检内置引擎、Python 依赖与本机渲染环境")
    p.set_defaults(handler=command_preflight)

    p = sub.add_parser("import-template", help="免 LibreOffice 直接解析用户公司 .pptx 模板")
    p.add_argument("pptx_file")
    p.add_argument("-o", "--output")
    p.add_argument("--manifest-only", action="store_true")
    p.add_argument("--inheritance-mode", choices=("both", "layered", "flat"), default="both")
    p.set_defaults(handler=command_import_template)

    p = sub.add_parser("init-template", help="初始化「打造公司专属模板」工作区")
    p.add_argument("template_name")
    p.add_argument("--dir", default="templates")
    p.add_argument("--format", choices=("ppt169", "ppt43"), default="ppt169")
    p.set_defaults(handler=command_init_template)

    p = sub.add_parser("quality-template", help="运行模板模式 SVG 质量校验")
    p.add_argument("template_dir")
    p.add_argument("--format", choices=("ppt169", "ppt43"), default="ppt169")
    p.set_defaults(handler=command_quality_template)

    p = sub.add_parser("audit-template", help="审计模板包可编辑性与可扩展目录")
    p.add_argument("template_dir")
    p.add_argument("--format", choices=("ppt169", "ppt43"), default="ppt169")
    p.add_argument("--min-font-size", type=float, default=16)
    p.set_defaults(handler=command_audit_template)

    p = sub.add_parser("init-editable", help="初始化原生可编辑 PPTX 汇报项目（支持公司模板或内置默认模板）")
    p.add_argument("project_name")
    p.add_argument("--dir", default="projects")
    p.add_argument("--format", choices=("ppt169", "ppt43"), default="ppt169")
    p.add_argument("--from-template", help="已有公司模板包目录或 import-template 输出目录")
    p.add_argument("--use-default-template", action="store_true", help="使用内置脱敏中性默认可编辑模板包直接起步")
    p.add_argument("--seed-slides", action="store_true", help="同时把模板页复制到 svg_output/ 以便快速试跑或改写")
    p.set_defaults(handler=command_init_editable)

    p = sub.add_parser("import-sources", help="复制原始汇报素材到可编辑项目工作区")
    p.add_argument("project_path")
    p.add_argument("sources", nargs="+")
    p.set_defaults(handler=command_import_sources)

    for name, help_text, script, suffix in (
        ("analyze-images", "分析项目内图片尺寸与长宽比", "analyze_images.py", "images"),
        ("quality-project", "运行项目 SVG 质量校验", "svg_quality_checker.py", None),
        ("split-notes", "拆分演讲备注到单页", "total_md_split.py", None),
        ("finalize", "执行 SVG 后处理（准备导出）", "finalize_svg.py", None),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("project_path")
        p.set_defaults(handler=lambda a, sc=script, sf=suffix: command_project_tool(a, sc, sf))

    p = sub.add_parser("export-pptx", help="导出原生可编辑 DrawingML PPTX（默认无动画无转场）")
    p.add_argument("project_path")
    p.add_argument("--animation", default="none")
    p.add_argument("--transition", default="none")
    p.add_argument("--no-notes", action="store_true")
    p.set_defaults(handler=command_export_pptx)

    p = sub.add_parser("verify-pptx", help="校验原生可编辑 PPTX 对象结构与无动画转场")
    p.add_argument("pptx_path")
    p.add_argument("--allow-animation", action="store_true")
    p.set_defaults(handler=command_verify_pptx)

    p = sub.add_parser("sync-html-theme", help="将导入、刚打造或默认的模板色值、Logo 与底图一键同步到 HTML 工程")
    p.add_argument("deck", help="由 init_deck.py 创建的 HTML 工程目录")
    p.add_argument("--from-template", help="模板包目录或 import-template 输出目录")
    p.add_argument("--use-default-template", action="store_true", help="同步内置默认中性模板主题")
    p.add_argument("--mode", choices=("use", "generate", "optimize"), default="use")
    p.add_argument("--accent")
    p.add_argument("--ink")
    p.add_argument("--paper")
    p.add_argument("--logo")
    p.add_argument("--hide-footer", action="store_true")
    p.set_defaults(handler=command_sync_html_theme)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
