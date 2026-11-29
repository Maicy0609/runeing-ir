"""文档与实现不漂移：文档里的示例必须就是可跑文件的内容。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _first_code_line(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.split("#", 1)[0].strip()
        if stripped:
            return stripped
    raise AssertionError(f"{path} 没有有效代码行")


def test_language_doc_contains_runnable_examples() -> None:
    doc = (ROOT / "docs" / "language.md").read_text(encoding="utf-8")
    for name in ("light_ray.rune", "flash.rune", "oversize.rune", "bad_element.rune"):
        code = _first_code_line(ROOT / "examples" / name)
        assert code in doc, f"examples/{name} 的源码没有出现在 docs/language.md 中"


def test_readme_quickstart_matches_example() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    code = _first_code_line(ROOT / "examples" / "light_ray.rune")
    assert code in readme, "README 快速开始与 examples/light_ray.rune 不一致"


def test_doc_has_no_fullwidth_syntax() -> None:
    """语法符号必须 ASCII：文档里的示例行不得出现 → 或 ×。"""
    for name in ("light_ray.rune", "oversize.rune", "bad_element.rune"):
        code = _first_code_line(ROOT / "examples" / name)
        assert "→" not in code and "×" not in code, f"{name} 含全角语法符号"


def _count_test_functions() -> int:
    """数测试目录里 ``def test_*`` 的个数。"""
    import ast

    total = 0
    for path in sorted((ROOT / "proto" / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        total += sum(
            1
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        )
    return total


def test_readme_test_count_is_accurate() -> None:
    """README 里的测试数是断言，不是修辞。"""
    import re

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(r"(\d+) 个测试", readme)
    assert m, "README 里没有“N 个测试”的声明"
    assert int(m.group(1)) == _count_test_functions(), (
        f"README 写 {m.group(1)} 个测试，实际 {_count_test_functions()} 个"
    )


def test_roadmap_test_count_is_accurate() -> None:
    import re

    roadmap = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")
    m = re.search(r"测试\s*\|\s*(\d+) 个", roadmap)
    assert m, "ROADMAP 里没有测试数"
    assert int(m.group(1)) == _count_test_functions(), (
        f"ROADMAP 写 {m.group(1)} 个测试，实际 {_count_test_functions()} 个"
    )


def test_language_doc_lists_all_diagnostic_codes() -> None:
    """文档的诊断码表必须覆盖代码里能发出的每一个码。"""
    doc = (ROOT / "docs" / "language.md").read_text(encoding="utf-8")
    for code in (
        "C_OK",
        "C_ELEMENT",
        "W_CAPACITY",
        "W_ELEMENT",
        "W_STRUCTURE",
        "E_CAPACITY",
        "E_ELEMENT",
    ):
        assert code in doc, f"{code} 没有写进 docs/language.md"
