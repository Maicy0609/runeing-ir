"""咒语目录：覆盖与深度分档。"""
from pathlib import Path

from runeing.catalog import build

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "corpus" / "corpus.jsonl"


def test_covers_all_spells() -> None:
    entries = build(CORPUS)
    names = {e.name for e in entries}
    assert len(entries) >= 25
    for expected in ("光射线", "闪光术", "丢冰块", "火苗", "冰旋刃"):
        assert expected in names


def test_light_ray_is_full() -> None:
    entry = next(e for e in build(CORPUS) if e.name == "光射线")
    assert entry.depth == "full"
    assert entry.rings == 1
    assert entry.rune_count == 4


def test_flash_is_partial() -> None:
    entry = next(e for e in build(CORPUS) if e.name == "闪光术")
    assert entry.rune_count == 2
    assert entry.depth == "partial", "结构只是推断，不能升成 full"


def test_name_only_not_upgraded() -> None:
    """没有魔文数就是没有，不能因为别的咒语有就补上。"""
    entry = next(e for e in build(CORPUS) if e.name == "火苗")
    assert entry.rune_count is None
    assert entry.depth == "ring_only", "有环数但无魔文数，只能算 ring_only"


def test_depth_matches_fields() -> None:
    """分档必须由字段推出来，不能只图“四选一必然恒真”。"""
    for e in build(CORPUS):
        if e.rune_count is not None and e.structure:
            assert e.depth == "full", e.name
        elif e.rune_count is not None:
            assert e.depth == "partial", e.name
        elif e.rings is not None:
            assert e.depth == "ring_only", e.name
        else:
            assert e.depth == "name_only", e.name
