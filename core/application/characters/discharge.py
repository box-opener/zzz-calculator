"""Reviewed v3.4 release Discharge changes over the immutable Nanoka 3.2 records.

Source: https://zzz.gachabase.net/agents/{id}/{slug}/release?lang=chs
1501/aria, 1331/vivian, 1511/nangong-yu, 1171/burnice, 1181/grace.
All values below are percentages. The same values drive descriptions and effects.
"""

import re
from dataclasses import replace

from core.types import Element
from .nanoka_source import NanokaRawRecord

ARIA_PER_TEN = (9, 10.5, 12, 13.8, 15, 16.5, 18)
# Per ten AP, first for Ether/Electric/Fire/Wind, second for Physical/Ice.
VIVIAN_PER_TEN = (
    (2, 2.7), (2.34, 3.15), (2.68, 3.65), (3, 4.14),
    (3.32, 4.65), (3.65, 5), (4, 5.4),
)
VOICE = 450
CHANGED_VOICE = 500
SPECIAL_THROW = 300
PULSE = 357


def vivian_rates(level: int) -> tuple[float, ...]:
    """Ether, Electric, Fire, Physical, Ice and Wind in skill text order."""
    base, special = VIVIAN_PER_TEN[level - 1]
    return (base, base, base, special, special, base)


def fixed_source_rates(percent: float) -> tuple[tuple[Element, float], ...]:
    """The dynamic selector matches variants through their base element."""
    return tuple((element, percent / 100) for element in (
        Element.ETHER, Element.ELECTRIC, Element.FIRE,
        Element.PHYSICAL, Element.ICE, Element.WIND,
    ))


def _fixed_text(percent: float) -> str:
    return f"固定结算{percent:g}%倍率的对应属性的属性异常伤害"


def _update(text: str, replacement: str) -> str:
    # Only replace the old ratio clause. Preserve triggers, tags and unrelated buffs.
    updated, count = re.subn(
        r"额外结算一次(?:属性异常伤害，相对于原属性异常伤害的比例为|原属性异常)[^，；。\n]+",
        replacement, text,
    )
    if count != 1:
        raise ValueError("Expected one legacy Discharge ratio in the reviewed source")
    return updated.replace("伤害比例额外提升", "伤害倍率额外提升").replace(
        "[异放]</color>伤害：固定结算", "[异放]</color>效果：固定结算"
    )


def reviewed_discharge_text(raw: NanokaRawRecord) -> NanokaRawRecord:
    """Apply the release wording before compiling editor entries and rule traces."""
    if raw.code_name in ("Burnice", "Grace"):
        name, rate = (
            ("强化特殊技：灼热抛接法", SPECIAL_THROW)
            if raw.code_name == "Burnice" else ("[脉冲]", PULSE)
        )
        moves = tuple(
            replace(move, description=_update(move.description, _fixed_text(rate)))
            if move.name == name else move
            for move in raw.moves
        )
        return replace(raw, moves=moves)

    levels = []
    for core in raw.core_levels:
        if raw.code_name == "Aria":
            rate = ARIA_PER_TEN[core.level - 1]
            clause = f"按照固定倍率额外结算一次对应属性的属性异常伤害，倍率为每10点初始异常掌控{rate:g}%"
        elif raw.code_name == "Vivian":
            rates = "/".join(f"{rate:g}%" for rate in vivian_rates(core.level))
            clause = (
                "按照固定倍率额外结算一次对应属性的属性异常伤害，倍率为每10点异常精通"
                f"{rates}"
            )
        elif raw.code_name == "NangongYu":
            clause = _fixed_text(VOICE)
        else:
            raise ValueError(f"No reviewed Discharge text for {raw.code_name}")
        description = _update(core.description, clause)
        levels.append(replace(core, descriptions=(description, *core.descriptions[1:])))

    cinemas = list(raw.mindscapes)
    if raw.code_name == "NangongYu":
        text = _update(cinemas[5].description, _fixed_text(CHANGED_VOICE))
        cinemas[5] = replace(cinemas[5], description=text)
    elif raw.code_name == "Vivian":
        text = cinemas[5].description.replace("伤害的比例", "伤害的倍率").replace("伤害比例", "伤害倍率")
        cinemas[5] = replace(cinemas[5], description=text)
    return replace(raw, core_levels=tuple(levels), mindscapes=tuple(cinemas))
