#!/usr/bin/env python3
"""Create a working offline deck with fictional example content."""

import argparse
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    destination = args.output.resolve()
    starter = Path(__file__).resolve().parents[1] / "assets" / "starter"
    if destination.exists():
        parser.error("目标目录已存在。请选择新目录，或直接编辑已有汇报。")
    shutil.copytree(starter, destination)
    print(destination / "index.html")


if __name__ == "__main__":
    main()
