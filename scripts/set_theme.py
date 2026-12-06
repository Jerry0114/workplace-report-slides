#!/usr/bin/env python3
"""Apply, generate or optimize the starter's offline report theme."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


PRESETS = {
    "cobalt": {"accent": "#2537B8", "ink": "#162473", "paper": "#FFFFFF"},
    "neutral": {"accent": "#2537B8", "ink": "#162473", "paper": "#FFFFFF"},
    "slate": {"accent": "#4859B5", "ink": "#162238", "paper": "#F7F8FC"},
    "teal": {"accent": "#166A58", "ink": "#16352D", "paper": "#F2F8F5"},
    "sand": {"accent": "#945021", "ink": "#322319", "paper": "#FBF7EF"},
}
ROLES = ("cover", "agenda", "section", "content", "closing")
BACKGROUNDS = {".png", ".jpg", ".jpeg"}
PREFIX = "window.REPORT_THEME = "


def color(value):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise argparse.ArgumentTypeError("请输入六位十六进制色值，如 #166A58。")
    return value.upper()


def page_number(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("页码从 1 开始。")
    return number


def collect_image(image, allowed):
    if image.suffix.lower() not in allowed:
        raise ValueError(f"不支持的图片格式：{image.suffix}")
    return image.suffix.lower(), image.read_bytes()


def run(command):
    result = subprocess.run(command, capture_output=True, text=True, timeout=180)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or "模板转换失败。")


def load_backgrounds(args):
    pages = {role: getattr(args, role + "_page") for role in ROLES}
    backgrounds = {
        role: collect_image(image, BACKGROUNDS)
        for role in ROLES if (image := getattr(args, role + "_background"))
    }
    template = args.template_pptx or args.template_pdf
    if template is None:
        if any(pages.values()):
            raise ValueError("指定模板页码时需同时提供 PPTX/POTX 或 PDF。")
        return backgrounds
    if not any(pages.values()):
        raise ValueError("请至少指定一个底图页码，例如 --content-page 2。")
    if any(number and role in backgrounds for role, number in pages.items()):
        raise ValueError("同一页型请指定图片或模板页其中一种。")
    if not template.is_file():
        raise ValueError("模板文件不存在。")
    with TemporaryDirectory(prefix="report-template-") as folder:
        temporary = Path(folder)
        pdf = template.resolve()
        if args.template_pptx:
            if template.suffix.lower() not in {".pptx", ".potx"}:
                raise ValueError("请选择 PPTX 或 POTX。")
            profile = (temporary / "profile").as_uri()
            run([args.soffice, f"-env:UserInstallation={profile}", "--headless",
                 "--convert-to", "pdf", "--outdir", folder, str(template.resolve())])
            pdf = temporary / (template.stem + ".pdf")
            if not pdf.is_file():
                raise ValueError("LibreOffice 没有生成 PDF，请检查模板或提供导出的 PDF。")
        for role, number in pages.items():
            if number is None:
                continue
            output = temporary / role
            run([args.pdftoppm, "-f", str(number), "-l", str(number), "-singlefile",
                 "-scale-to", "1920", "-png", str(pdf), str(output)])
            image = output.with_suffix(".png")
            if not image.is_file():
                raise ValueError(f"无法导入第 {number} 页，请核对页码。")
            backgrounds[role] = collect_image(image, BACKGROUNDS)
    return backgrounds


def store_asset(deck, source):
    suffix, content = source
    digest = hashlib.sha256(content).hexdigest()
    target = deck / "assets" / "theme" / (digest + suffix)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_bytes(content)
    return target.relative_to(deck).as_posix()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--mode", required=True, choices=("use", "generate", "optimize"))
    parser.add_argument("--preset", choices=PRESETS)
    for name in ("accent", "ink", "paper"):
        parser.add_argument("--" + name, type=color)
    logos = parser.add_mutually_exclusive_group()
    logos.add_argument("--logo", type=Path)
    logos.add_argument("--clear-logo", action="store_true")
    footer = parser.add_mutually_exclusive_group()
    footer.add_argument("--hide-footer", action="store_true")
    footer.add_argument("--show-footer", action="store_true")
    parser.add_argument("--clear-backgrounds", action="store_true")
    templates = parser.add_mutually_exclusive_group()
    templates.add_argument("--template-pptx", type=Path)
    templates.add_argument("--template-pdf", type=Path)
    for role in ROLES:
        parser.add_argument(f"--{role}-page", type=page_number)
        parser.add_argument(f"--{role}-background", type=Path)
    parser.add_argument("--soffice", default="soffice")
    parser.add_argument("--pdftoppm", default="pdftoppm")
    args = parser.parse_args()
    deck = args.deck.resolve()
    file = deck / "theme.js"
    try:
        source = file.read_text(encoding="utf-8").strip()
        if not source.startswith(PREFIX):
            raise ValueError("theme.js 格式不匹配。请使用随包初始化的演示项目。")
        theme = json.loads(source[len(PREFIX):].removesuffix(";"))
        background_images = load_backgrounds(args)
        logo = collect_image(args.logo, BACKGROUNDS | {".webp"}) if args.logo else None
        if args.preset:
            theme.update(PRESETS[args.preset])
        for key in ("accent", "ink", "paper"):
            if getattr(args, key):
                theme[key] = getattr(args, key)
        if args.clear_logo:
            theme["logo"] = None
        if logo:
            theme["logo"] = store_asset(deck, logo)
        if args.hide_footer or args.show_footer:
            theme["hideFooter"] = args.hide_footer
        backgrounds = {} if args.clear_backgrounds else theme.get("backgrounds", {})
        for role, image in background_images.items():
            backgrounds[role] = store_asset(deck, image)
        theme.update(mode=args.mode, backgrounds=backgrounds)
        with TemporaryDirectory(dir=deck) as temp:
            updated = Path(temp) / file.name
            updated.write_text(PREFIX + json.dumps(theme, ensure_ascii=False, indent=2) + ";\n",
                               encoding="utf-8")
            updated.replace(file)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    print(file)


if __name__ == "__main__":
    main()
