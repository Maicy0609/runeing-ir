"""命令行入口：正常文件、缺文件、带 BOM 的文件。"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "examples" / "compile.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args], capture_output=True, text=True, check=False
    )


def test_cli_compiles_example() -> None:
    result = _run(str(ROOT / "examples" / "light_ray.rune"))
    assert result.returncode == 0
    assert "form=projectile" in result.stdout


def test_cli_rejects_oversize() -> None:
    result = _run(str(ROOT / "examples" / "oversize.rune"))
    assert result.returncode == 1
    assert "E_CAPACITY" in result.stdout


def test_cli_reports_missing_file_without_traceback(tmp_path: Path) -> None:
    result = _run(str(tmp_path / "nope.rune"))
    assert result.returncode == 1
    assert "文件不存在" in result.stdout
    assert "Traceback" not in result.stderr


def test_cli_accepts_utf8_bom(tmp_path: Path) -> None:
    """Windows 编辑器存出的 UTF-8 BOM 文件不能报“无法解析”。"""
    path = tmp_path / "bom.rune"
    path.write_text("点光 : 光 = 发光 -> 点\n", encoding="utf-8-sig")
    result = _run(str(path))
    assert result.returncode == 0, result.stdout
    assert "form=opaque" in result.stdout
