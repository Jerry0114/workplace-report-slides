#!/usr/bin/env python3
"""将离线 HTML 导出的逐页 PNG 封装为 16:9 无备注、无动画、原字节无损的图片型 PPTX 并回读校验。"""

from __future__ import annotations

import argparse
import json
import struct
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
SLIDE_W, SLIDE_H = 18288000, 10287000  # 16:9 widescreen (20in x 11.25in / standard 16:9)
GROUP_XML = (
    '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
    '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
    '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
)


def make_rels(items: list[tuple[str, str, str]]) -> str:
    body = "".join(
        f'<Relationship Id="{rid}" Type="{R_NS}/{kind}" Target="{escape(target)}"/>'
        for rid, kind, target in items
    )
    return f'<Relationships xmlns="{REL_NS}">{body}</Relationships>'


def resolve_png_list(png_dir: Path) -> list[Path]:
    manifest = png_dir / "index.json"
    if manifest.is_file():
        records = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(records, list) or not records:
            raise ValueError(f"{manifest} 为空或格式错误。")
        paths = []
        for item in records:
            image_name = item.get("image") if isinstance(item, dict) else None
            if not image_name:
                raise ValueError(f"{manifest} 缺少 image 字段。")
            image_path = (png_dir / image_name).resolve()
            if not image_path.is_file():
                raise ValueError(f"找不到清单引用的图片：{image_path}")
            paths.append(image_path)
        return paths

    paths = sorted(p.resolve() for p in png_dir.glob("*.png") if p.is_file())
    if not paths:
        raise ValueError(f"目录下未找到 PNG 图片：{png_dir}")
    return paths


def read_validated_png(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"不是合法 PNG 文件：{path.name}")
    width, height = struct.unpack(">II", data[16:24])
    if width <= 0 or height <= 0:
        raise ValueError(f"PNG 尺寸无效：{path.name}")
    ratio = width / height
    if abs(ratio - (16 / 9)) > 0.02:
        raise ValueError(f"PNG 比例非 16:9（{width}x{height}）：{path.name}")
    return data


def verify_pptx(pptx_path: Path, expected_images: list[bytes]) -> dict[str, object]:
    with zipfile.ZipFile(pptx_path, "r") as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"PPTX ZIP CRC 校验失败：{bad}")
        names = archive.namelist()
        if any(("notesSlides" in n or "notesMasters" in n) for n in names):
            raise ValueError("检测到残留备注页")
        pres = ET.fromstring(archive.read("ppt/presentation.xml"))
        sld_sz = pres.find(f"{{{P_NS}}}sldSz")
        sld_lst = pres.find(f"{{{P_NS}}}sldIdLst")
        if sld_sz is None or sld_lst is None:
            raise ValueError("presentation.xml 缺少尺寸或页表")
        if (int(sld_sz.get("cx", "0")), int(sld_sz.get("cy", "0"))) != (SLIDE_W, SLIDE_H):
            raise ValueError("PPTX 画布尺寸不符")
        if len(sld_lst) != len(expected_images):
            raise ValueError(f"PPTX 页数不符：期望 {len(expected_images)}，实际 {len(sld_lst)}")

        for index, raw in enumerate(expected_images, 1):
            slide_xml = ET.fromstring(archive.read(f"ppt/slides/slide{index}.xml"))
            pics = slide_xml.findall(f".//{{{P_NS}}}pic")
            if len(pics) != 1:
                raise ValueError(f"第 {index} 页不是单图页面")
            if slide_xml.find(f".//{{{P_NS}}}timing") is not None or slide_xml.find(f".//{{{P_NS}}}transition") is not None:
                raise ValueError(f"第 {index} 页包含动画或转场")
            ext = slide_xml.find(f".//{{{P_NS}}}pic/{{{P_NS}}}spPr/{{{A_NS}}}xfrm/{{{A_NS}}}ext")
            if ext is None or (int(ext.get("cx", "0")), int(ext.get("cy", "0"))) != (SLIDE_W, SLIDE_H):
                raise ValueError(f"第 {index} 页图片未铺满画布")
            media = archive.read(f"ppt/media/image{index}.png")
            if media != raw:
                raise ValueError(f"第 {index} 页媒体字节与源 PNG 不一致")
            rel_xml = ET.fromstring(archive.read(f"ppt/slides/_rels/slide{index}.xml.rels"))
            if not any(el.get("Target") == f"../media/image{index}.png" for el in rel_xml):
                raise ValueError(f"第 {index} 页图片关系不匹配")

    return {
        "slides": len(expected_images),
        "pngBytesPreserved": True,
        "notes": False,
        "animations": False,
        "transitions": False,
    }


def export_image_pptx(png_dir: Path, output: Path, overwrite: bool = False) -> dict[str, object]:
    if output.exists() and not overwrite:
        raise ValueError(f"输出文件已存在，请更换路径或显式传入 --overwrite：{output}")
    png_paths = resolve_png_list(png_dir)
    images = [read_validated_png(p) for p in png_paths]

    output.parent.mkdir(parents=True, exist_ok=True)
    files: dict[str, str | bytes] = {}
    files["_rels/.rels"] = make_rels([("rId1", "officeDocument", "ppt/presentation.xml")])
    slide_id_list = "".join(
        f'<p:sldId id="{255 + n}" r:id="rId{n + 1}"/>' for n in range(1, len(images) + 1)
    )
    files["ppt/presentation.xml"] = (
        f'<p:presentation xmlns:p="{P_NS}" xmlns:a="{A_NS}" xmlns:r="{R_NS}">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f"<p:sldIdLst>{slide_id_list}</p:sldIdLst>"
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="screen16x9"/>'
        '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    )
    files["ppt/_rels/presentation.xml.rels"] = make_rels(
        [("rId1", "slideMaster", "slideMasters/slideMaster1.xml")]
        + [(f"rId{n + 1}", "slide", f"slides/slide{n}.xml") for n in range(1, len(images) + 1)]
    )
    files["ppt/slideMasters/slideMaster1.xml"] = (
        f'<p:sldMaster xmlns:p="{P_NS}" xmlns:a="{A_NS}" xmlns:r="{R_NS}">'
        f"<p:cSld><p:spTree>{GROUP_XML}</p:spTree></p:cSld>"
        '<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" '
        'accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" '
        'hlink="hlink" tx1="dk1" tx2="dk2"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        "<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>"
    )
    files["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = make_rels(
        [
            ("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
            ("rId2", "theme", "../theme/theme1.xml"),
        ]
    )
    files["ppt/slideLayouts/slideLayout1.xml"] = (
        f'<p:sldLayout xmlns:p="{P_NS}" xmlns:a="{A_NS}" xmlns:r="{R_NS}" type="blank" preserve="1">'
        f'<p:cSld name="Blank"><p:spTree>{GROUP_XML}</p:spTree></p:cSld>'
        "<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>"
    )
    files["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = make_rels(
        [("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]
    )
    colors = [
        ("dk1", "000000"), ("lt1", "FFFFFF"), ("dk2", "1E293B"), ("lt2", "F8FAFC"),
        ("accent1", "334155"), ("accent2", "475569"), ("accent3", "64748B"),
        ("accent4", "94A3B8"), ("accent5", "CBD5E1"), ("accent6", "E2E8F0"),
        ("hlink", "1D4ED8"), ("folHlink", "6D28D9"),
    ]
    clr_scheme = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in colors)
    files["ppt/theme/theme1.xml"] = (
        f'<a:theme xmlns:a="{A_NS}" name="Workplace Report"><a:themeElements>'
        f'<a:clrScheme name="Neutral">{clr_scheme}</a:clrScheme>'
        '<a:fontScheme name="Default">'
        '<a:majorFont><a:latin typeface="Arial"/><a:ea typeface="Microsoft YaHei"/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Arial"/><a:ea typeface="Microsoft YaHei"/><a:cs typeface=""/></a:minorFont>'
        "</a:fontScheme>"
        '<a:fmtScheme name="Default">'
        "<a:fillStyleLst>" + '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3 + "</a:fillStyleLst>"
        "<a:lnStyleLst>" + '<a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:prstDash val="solid"/></a:ln>' * 3 + "</a:lnStyleLst>"
        "<a:effectStyleLst>" + "<a:effectStyle><a:effectLst/></a:effectStyle>" * 3 + "</a:effectStyleLst>"
        "<a:bgFillStyleLst>" + '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3 + "</a:bgFillStyleLst>"
        "</a:fmtScheme></a:themeElements></a:theme>"
    )

    for n, data in enumerate(images, 1):
        files[f"ppt/media/image{n}.png"] = data
        files[f"ppt/slides/slide{n}.xml"] = (
            f'<p:sld xmlns:p="{P_NS}" xmlns:a="{A_NS}" xmlns:r="{R_NS}">'
            f"<p:cSld><p:spTree>{GROUP_XML}"
            f'<p:pic><p:nvPicPr><p:cNvPr id="2" name="Slide {n}"/>'
            '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            '<p:blipFill><a:blip r:embed="rId2"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{SLIDE_W}" cy="{SLIDE_H}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
            "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>"
        )
        files[f"ppt/slides/_rels/slide{n}.xml.rels"] = make_rels(
            [
                ("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                ("rId2", "image", f"../media/image{n}.png"),
            ]
        )

    ct_overrides = (
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        + "".join(
            f'<Override PartName="/ppt/slides/slide{n}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            for n in range(1, len(images) + 1)
        )
    )
    files["[Content_Types].xml"] = (
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        f"{ct_overrides}</Types>"
    )

    with zipfile.ZipFile(output, "w" if overwrite else "x", zipfile.ZIP_DEFLATED) as archive:
        for name, payload in files.items():
            if isinstance(payload, bytes):
                archive.writestr(name, payload)
            else:
                archive.writestr(name, ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + payload).encode("utf-8"))

    return verify_pptx(output, images)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("png_dir", type=Path, help="由 render.mjs 导出的 PNG 目录（含 index.json 或顺序 PNG）")
    parser.add_argument("--out", type=Path, required=True, help="输出图片型 .pptx 路径")
    parser.add_argument("--overwrite", action="store_true", help="允许覆盖已有文件")
    args = parser.parse_args()
    result = export_image_pptx(args.png_dir.resolve(), args.out.resolve(), overwrite=args.overwrite)
    print(f"图片型 PPTX 导出与回读通过：{result['slides']} 页，PNG 原字节无损，无备注/动画/转场 -> {args.out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
