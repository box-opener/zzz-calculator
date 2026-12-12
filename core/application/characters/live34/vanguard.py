"""Reviewed Vanguard rules. Destruction borrows a skill level, without its tags."""

from core.types import (
    AnyFilter,
    EventTemplateIdFilter,
    EventTemplateId,
    CalculationNode as N,
    DamageType,
    DamageTypeFilter,
    EffectOperation,
    NotFilter,
    ScenarioParameterDerivedValue,
    Resolved,
)

SHARP = DamageTypeFilter(DamageType.SHARPENED)


def vanguard(b):
    b.rule("initial-crit", "核心被动·初始暴击伤害的35%转为初始暴击率")
    if b.owner == "character:1611":
        claret(b)
    else:
        sunbringer(b)


def claret(b):
    marked = b.condition("scarlet", "处于猩红铭刻")
    dodge = b.condition("dodge", "锻星或伏钺期间已触发极限闪避")
    edge = b.condition("edge", "毁伤触发的残锋生效")
    always = b.scope("1611020", "1611021", "1611027", "1611028", "1611030")
    for key, filters, when in (
        ("move", (always,), ()),
        ("marked", (NotFilter(always),), (marked,)),
    ):
        b.mod(
            f"crit-{key}",
            "猩红铭刻或指定招式·暴击率",
            N.CHARACTER_CURRENT_CRIT_RATE,
            b.number("期间，暴击率提升"),
            filters=filters,
            when=when,
        )
        b.mod(
            f"ignore-{key}",
            "猩红铭刻或指定招式·无视电抗",
            N.DAMAGE_RESISTANCE_IGNORE,
            0.18,
            2,
            filters=filters,
            when=when,
        )
    b.mod(
        "dodge",
        "锻星与伏钺闪避后增伤",
        N.DAMAGE_NORMAL_BONUS,
        0.15,
        filters=(b.scope("1611005", "1611006", "1611007", "1611029", "1611008"),),
        when=(dodge,),
    )
    b.mod(
        "edge",
        "残锋·全队锐暴伤害",
        N.SHARP_CRIT_DAMAGE,
        0.25,
        "extra",
        team=True,
        filters=(SHARP,),
        when=(edge,),
    )
    b.mod(
        "forge",
        "锻星三段、连携及终结增伤",
        N.DAMAGE_NORMAL_BONUS,
        0.2,
        4,
        filters=(b.scope("1611007", "1611029", "1611020", "1611021"),),
    )
    ratio = b.ratio("1611013")
    count = b.parameter("marks", "葬血强袭实际触发的毁伤次数", 3)
    hit = b.condition("horizontal", "斩金断铁横斩消耗一层残痕")
    b.child(
        "horizontal",
        "斩金断铁·毁伤",
        ("1611012",),
        ratio,
        "1611012",
        copy="1611013",
        when=(hit,),
    )
    b.child(
        "assault",
        "葬血强袭·毁伤",
        ("1611014",),
        ratio,
        "1611014",
        copy="1611013",
        parameter=count,
    )
    b.child(
        "free", "连携或终结·单体毁伤", ("1611020", "1611021"), ratio, 6, copy="1611013"
    )
    b.mod(
        "destruction",
        "毁伤倍率变为130%",
        N.DAMAGE_SKILL_MULTIPLIER,
        1.3,
        1,
        filters=(b.scope("1611013", "horizontal", "assault", "free"),),
        operation=EffectOperation.MULTIPLY,
    )


def sunbringer(b):
    day = b.condition("day", "极昼生效", True)
    team = b.condition("united", "众愿一心生效", True)
    b.mod(
        "day",
        "极昼·暴击率",
        N.CHARACTER_CURRENT_CRIT_RATE,
        b.number("效果，暴击率提升"),
        panel=True,
        when=(day,),
    )
    b.mod(
        "ignore",
        "极昼·无视防御",
        N.DAMAGE_DEFENSE_IGNORE,
        b.number("造成伤害无视目标"),
        when=(day,),
    )
    b.mod(
        "assist",
        "艾尔妲、林德薇恩支援突击增伤",
        N.DAMAGE_NORMAL_BONUS,
        0.2,
        filters=(b.scope("1601113", "1601013"),),
    )
    b.mod(
        "united",
        "众愿一心·全队锐暴伤害",
        N.SHARP_CRIT_DAMAGE,
        0.25,
        "extra",
        team=True,
        filters=(SHARP,),
        when=(team,),
    )
    b.mod("fire", "无视火抗", N.DAMAGE_RESISTANCE_IGNORE, 0.15, 1)
    b.mod("damage", "伤害提升", N.DAMAGE_NORMAL_BONUS, 0.1, 4)
    b.mod("defense", "无视防御", N.DAMAGE_DEFENSE_IGNORE, 0.15, 6)
    marks = b.parameter("marks", "本次重击实际消耗的残痕层数", 3)
    b.child(
        "destruction",
        "每层残痕触发毁伤",
        (
            "1601104",
            "1601004",
            "1601106",
            "1601115",
            "1601006",
            "1601016",
            "1601110",
            "1601010",
            "1601113",
            "1601013",
        ),
        b.ratio("1601114"),
        copy="1601114",
        parameter=marks,
    )
    # The mark is measured in final damage. Only a detonating hit deducts HP.
    detonators = b.scope("1601007", "1601011")
    special = b.scope("1601015", "1601107", "1601007", "1601111", "1601011")
    destruction = b.scope("1601114", "destruction")
    b.mod("ember", "指定招式·积攒烬痕", N.EMBER_RATE, 0.6, filters=(special,))
    b.mod(
        "destruction-ember",
        "全队毁伤·积攒烬痕",
        N.EMBER_RATE,
        0.4,
        filters=(
            SHARP,
            AnyFilter(
                (
                    destruction,
                    *(
                        EventTemplateIdFilter(
                            EventTemplateId(f"template:character:1611:{suffix}")
                        )
                        for suffix in ("1611013:main", "horizontal", "assault", "free")
                    ),
                )
            ),
        ),
        team=True,
    )
    b.mod(
        "other-ember",
        "其他招式·积攒烬痕",
        N.EMBER_RATE,
        0.3,
        2,
        filters=(SHARP, NotFilter(special), NotFilter(destruction)),
    )
    b.mod(
        "additional",
        "烬痕积攒量提升",
        N.EMBER_BONUS,
        0.35,
        2,
        team=True,
        filters=(SHARP,),
    )
    first = b.condition("first", "首次聚锋后的下一次永昼之炬或此愿，重塑万象")
    b.mod(
        "first",
        "首次烬痕加成",
        N.EMBER_BONUS,
        0.65,
        4,
        filters=(detonators,),
        when=(first,),
    )
    previous = b.parameter("stored", "本次招式前目标已有烬痕量", None)
    b.mod(
        "stored",
        "烬灭·清算已有烬痕",
        N.EMBER_STORED,
        ScenarioParameterDerivedValue(previous, Resolved(1.0)),
        filters=(detonators,),
    )
    b.mod(
        "detonate", "烬灭·清算本次烬痕", N.EMBER_DETONATION, 1.0, filters=(detonators,)
    )
    b.mod(
        "echo",
        "特殊永昼之炬·仅追加本次终结技烬痕的80%",
        N.EMBER_DETONATION,
        0.8,
        6,
        filters=(b.scope("1601011"),),
    )
