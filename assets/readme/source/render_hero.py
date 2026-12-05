#!/usr/bin/env python3
"""从 source/hero-layout.svg 与真实实样截图重新合成 2400x1360 的 assets/readme/hero.png。"""
from __future__ import annotations
import base64, pathlib, subprocess, sys, tempfile

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
]

def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        if pathlib.Path(c).is_file():
            return c
    raise RuntimeError("未找到本机 Chrome / Chromium 浏览器，无法渲染 hero.png。")

def main() -> int:
    src_dir = pathlib.Path(__file__).resolve().parent
    out_png = src_dir.parent / "hero.png"
    svg = (src_dir / "hero-layout.svg").read_text(encoding="utf-8")
    for fname in ("html-proof.png", "editable-proof.png"):
        fp = src_dir / fname
        if fp.is_file():
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            svg = svg.replace(f'href="{fname}"', f'href="data:image/png;base64,{b64}"')
    chrome = find_chrome()
    with tempfile.TemporaryDirectory(prefix="wrs-hero-") as tmp:
        hp = pathlib.Path(tmp) / "hero.html"
        hp.write_text(
            '<!doctype html><html><head><meta charset="utf-8">'
            '<style>*{margin:0;padding:0;box-sizing:border-box}html,body{width:1200px;height:680px;background:transparent;overflow:hidden}svg{display:block;width:1200px;height:680px}</style>'
            f'</head><body>{svg}</body></html>',
            encoding="utf-8",
        )
        r = subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--default-background-color=00000000", "--force-device-scale-factor=2",
            "--window-size=1200,680", f"--screenshot={out_png}", f"file://{hp}"
        ], capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr, file=sys.stderr)
            return 1
    print(f"Rendered {out_png} (2400x1360 @ 2x)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
