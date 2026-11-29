"""容量测试：``capacity_status`` 只认采样点，``capacity_verdict`` 是判定入口。"""
from runeing.core import capacity_status, capacity_verdict


def test_known_points() -> None:
    assert capacity_status(10) == "常态"
    assert capacity_status(13) == "一秒后崩溃"
    assert capacity_status(15) == "失败"


def test_unknown_points_are_not_interpolated() -> None:
    # 11、12 不得被内插成“边缘”之类
    assert capacity_status(11) == "unknown"
    assert capacity_status(12) == "unknown"
    assert capacity_status(14) == "unknown"


def test_out_of_range_is_unknown() -> None:
    for n in (0, 1, 4, 9, 16, 100):
        assert capacity_status(n) == "unknown"


def test_verdict_monotone_both_ends() -> None:
    """判定入口两端都用单调性：≤10 常态，≥15 失败；中间只认采样点。"""
    for n in (0, 4, 10):
        assert capacity_verdict(n) == "常态"
    assert capacity_verdict(13) == "一秒后崩溃"
    for n in (15, 16, 20, 100):
        assert capacity_verdict(n) == "失败"
    for n in (11, 12, 14):
        assert capacity_verdict(n) == "unknown"


def test_verdict_uses_monotone_upper_bound() -> None:
    """判定入口：≤10 一律常态。只采样 10 不等于 4 就无法判定。"""
    from runeing.core import capacity_verdict

    for n in (1, 4, 9, 10):
        assert capacity_verdict(n) == "常态", f"{n} 个魔文应在常态内"
    assert capacity_verdict(11) == "unknown"
    assert capacity_verdict(12) == "unknown"
    assert capacity_verdict(13) == "一秒后崩溃"
    assert capacity_verdict(14) == "unknown"
    assert capacity_verdict(15) == "失败"


def test_spell_capacity_agrees_with_verdict() -> None:
    """Spell.capacity() 与编译器的 check() 必须同一个结论。"""
    from runeing.core import Ring, Rune, Spell, capacity_verdict

    spell = Spell(
        name="光射线",
        rings=(Ring(tuple(Rune(name) for name in ("发光", "点", "发射", "发射")),),),
        element="光",
    )
    assert spell.capacity() == capacity_verdict(4) == "常态"
