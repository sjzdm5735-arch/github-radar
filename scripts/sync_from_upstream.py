#!/usr/bin/env python3
"""Synchronize latest upstream commits from wangge-dev/github-radar while preserving attribution banner."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_REPO = "wangge-dev/github-radar"
UPSTREAM_URL = f"https://github.com/{UPSTREAM_REPO}.git"

PRESERVE_LOCAL = {".git", ".github", "NOTICE.md", "scripts"}


def build_banner(sha: str) -> str:
    return (
        "> [!IMPORTANT]\n"
        "> **开源项目归属与同步声明（非原创声明）**\n"
        f"> - 本仓库完整迁移并自动同步自开源项目 **[{UPSTREAM_REPO}](https://github.com/{UPSTREAM_REPO})**"
        "（原作者：**[wangge-dev](https://github.com/wangge-dev)** / 旺哥），遵循原项目 **[MIT License](LICENSE)**，**著作权归原作者所有，本仓库绝不声明为自有原创**。\n"
        f"> - 当前已同步上游基准提交：[`{sha[:10]}`](https://github.com/{UPSTREAM_REPO}/commit/{sha})，并通过 GitHub Actions 每日自动跟进原作者最新更新。欢迎前往原作者仓库点 **Star ⭐** 支持！\n"
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        up_dir = Path(tmp) / "upstream"
        subprocess.run(["git", "clone", "--depth", "1", UPSTREAM_URL, str(up_dir)], check=True)
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=up_dir, text=True).strip()

        # Remove tracked files outside PRESERVE_LOCAL
        for item in ROOT.iterdir():
            if item.name in PRESERVE_LOCAL:
                continue
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

        # Copy all upstream files
        for item in up_dir.iterdir():
            if item.name in {".git", ".github"}:
                continue
            dst = ROOT / item.name
            if item.is_dir():
                shutil.copytree(item, dst)
            else:
                shutil.copy2(item, dst)

        # Re-inject attribution banner into README.md
        readme_path = ROOT / "README.md"
        if readme_path.exists():
            raw = readme_path.read_text(encoding="utf-8")
            lines = raw.splitlines()
            banner = build_banner(sha)
            if lines and lines[0].startswith("# "):
                new_txt = lines[0] + "\n\n" + banner + "\n" + "\n".join(lines[1:]).lstrip("\n") + "\n"
            else:
                new_txt = banner + "\n" + raw
            readme_path.write_text(new_txt, encoding="utf-8")

    # Run all native unit tests before accepting update
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, check=True)
    print(f"Synced upstream {UPSTREAM_REPO} @ {sha[:10]} and passed all unit tests.")


if __name__ == "__main__":
    main()
