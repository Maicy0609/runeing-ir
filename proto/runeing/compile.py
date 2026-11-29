"""魔法源语言的编译管线：检查 → IR → 求值。

检查项全部来自语料：

- 容量：10 常态 / 13 一秒后崩溃 / 15 失败，其余未采样
- 元素：有实例 / 仅提及 / 未出现 / 未收录
"""
from __future__ import annotations

from dataclasses import dataclass

from .core import CAP_TYPICAL, capacity_verdict
from .lang import SpellSource
from .template import Value
from .types import element_status

EMIT_RUNE = "发射"
"""投射模板里表示“发射”的魔文名。原文只给了语义标签，同名靠位置区分。"""


@dataclass(frozen=True)
class Diagnostic:
    level: str  # "错误" | "警告" | "信息"
    code: str
    message: str


@dataclass(frozen=True)
class Apply:
    """``emit`` 作用于 ``create`` 的结果。

    这是 IR 里唯一的结构关系，替代此前并列的 ``create`` / ``emit`` 字段。
    """

    emit: tuple[str, ...]
    create: tuple[str, ...]


@dataclass(frozen=True)
class IR:
    """中间表示：只保留结构决定的量。"""

    element: str
    runes: tuple[str, ...]
    apply: Apply | None

    @property
    def work(self) -> int:
        """结构工作量：目前唯一有依据的度量是魔文个数。"""
        return len(self.runes)

    @property
    def form(self) -> str:
        return "projectile" if self.apply is not None else "opaque"


def check(src: SpellSource) -> list[Diagnostic]:
    diags: list[Diagnostic] = []
    n = src.rune_count

    # 容量判定只有一个入口：capacity_verdict。n ≤ 10 是单调上界，不是内插。
    cap = capacity_verdict(n)
    if cap == "常态":
        diags.append(Diagnostic("信息", "C_OK", f"容量 {n}/{CAP_TYPICAL}：常态"))
    elif cap == "失败":
        diags.append(
            Diagnostic("错误", "E_CAPACITY", f"容量 {n}：超过稳定上限（十五个魔文已根本稳定不住）")
        )
    elif cap == "一秒后崩溃":
        diags.append(Diagnostic("警告", "W_CAPACITY", f"容量 {n}：可成型，但约一秒后崩溃"))
    else:
        diags.append(Diagnostic("警告", "W_CAPACITY", f"容量 {n}：未采样点，不内插，无法判定"))

    # 元素：只有“有实例”才配 C_ELEMENT。词表外的元素曾是回落到“有实例”，
    # 等于凭空给它发了一张证据。现在单列为“未收录”。
    es = element_status(src.element)
    if es == "有实例":
        diags.append(Diagnostic("信息", "C_ELEMENT", f"元素 {src.element}：有实例"))
    elif es == "仅提及":
        diags.append(Diagnostic("警告", "W_ELEMENT", f"元素 {src.element}：仅一句“同理”提及"))
    else:
        why = "原文未出现" if es == "未出现" else "未收录（词表外）"
        diags.append(Diagnostic("错误", "E_ELEMENT", f"元素 {src.element}：{why}"))

    # 形状像投射、但实体段里混进了发射魔文：不认，也不静默。
    if _looks_projectile(src.runes) and EMIT_RUNE in src.runes[:2]:
        diags.append(
            Diagnostic("警告", "W_STRUCTURE", "实体段含发射魔文：不识别为投射，降级 opaque")
        )

    return diags


def has_error(diags: list[Diagnostic]) -> bool:
    return any(d.level == "错误" for d in diags)


def _looks_projectile(runes: tuple[str, ...]) -> bool:
    """4 魔文、末两位是发射。只看形状，不看实体段。"""
    return len(runes) == 4 and runes[2:] == (EMIT_RUNE, EMIT_RUNE)


def lower(src: SpellSource) -> IR:
    """降级到 IR。4 魔文、末两位是发射、且实体段不含发射，才识别为投射模板。

    只按位置匹配会出假阳性：``发射 -> 发射 -> 发射 -> 发射`` 也会被认成投射，
    于是垃圾输入获得了 ``create=发射`` 的结构断言。实体段必须是元素实体，不是发射本身。
    """
    if _looks_projectile(src.runes) and EMIT_RUNE not in src.runes[:2]:
        return IR(
            element=src.element,
            runes=src.runes,
            apply=Apply(emit=src.runes[2:], create=src.runes[:2]),
        )
    return IR(element=src.element, runes=src.runes, apply=None)


def evaluate(ir: IR) -> Value:
    """求值：消费 ``apply`` 的结构，而不只是读 ``form``。

    ``pipeline`` 让「有 emit」与「无 emit」在结果里可区分：
    投射咒语返回 `(create, emit)` 两段，其余返回空。
    """
    if ir.apply is None:
        return Value(element=ir.element, form="opaque", work=ir.work)
    create = "+".join(ir.apply.create)
    emit = "+".join(ir.apply.emit)
    return Value(
        element=ir.element,
        form="projectile",
        work=ir.work,
        pipeline=(create, emit),
    )
