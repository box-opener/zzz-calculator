"""Roxy, Severian and Robin. All triggers describe the currently selected hit."""

from dataclasses import replace
from ...ids import DamageEventSemanticId
from ...scenario import CURRENT_INFUSION, INFUSION_ATTRIBUTES, WIND_WEATHERED
from core.types import (
    AnyFilter,
    CalculationNode as N,
    DamageSubtype,
    DamageSubtypeFilter,
    NotFilter,
    CurrentMaxHPValueSource,
    DamageType,
    DamageTypeFilter,
    EffectOperation,
    Element,
    ElementFilter,
    EventTemplateId,
    GuaranteedCritEffect,
    ScenarioParameterRangeCondition,
    SkillGroup,
)


from ...element_scope import element_scope_filter
from ..infusion import infusion_rules
from ..templates import TurbulenceDamageEventTemplate


def wind_state(b, wind_owners):
    # Declare the ordinary Wind bonus once. The application compares eligible
    # turbulence candidates and retains only the highest settlement.
    provider = next(
        (
            i
            for i in ("character:1561", "character:1621", "character:1631")
            if i in wind_owners
        ),
        b.owner,
    )
    b.conditions.append(WIND_WEATHERED)
    b.conditions.extend(CURRENT_INFUSION.values())
    winded = WIND_WEATHERED.condition_id
    if provider == b.owner:
        b.rules.extend(infusion_rules(b.owner))
        b.mod(
            "wind-bonus",
            "风化·风属性直伤与贯穿独立增伤",
            N.DAMAGE_SPECIAL_INDEPENDENT_REGION,
            0.1,
            filters=(
                ElementFilter(Element.WIND),
                AnyFilter(
                    (
                        DamageTypeFilter(DamageType.DIRECT),
                        DamageTypeFilter(DamageType.PENETRATION),
                    )
                ),
            ),
            team=True,
            when=(winded,),
        )
    b.child(
        "turbulence",
        f"{b.raw.name}·乱流（当前非风异常记录）",
        (),
        1.0,
        when=(winded,),
        make=lambda ref: TurbulenceDamageEventTemplate(
            replace(
                ref,
                damage_type=DamageType.ANOMALY,
                damage_subtype=DamageSubtype.TURBULENCE,
            ),
            b.owner,
            Element.WIND,
            b.owner,
        ),
        filters=(
            DamageTypeFilter(DamageType.DISORDER),
            NotFilter(ElementFilter(Element.WIND)),
            NotFilter(DamageSubtypeFilter(DamageSubtype.POLAR_DISORDER)),
            NotFilter(DamageSubtypeFilter(DamageSubtype.ARC)),
        ),
    )
    return winded


def roxy(b, winded):
    er = N.CHARACTER_INITIAL_ENERGY_REGEN
    b.mod(
        "attack",
        "初始回能转攻击力",
        N.CHARACTER_COMBAT_ATTACK_FLAT_BONUS,
        b.value(er, 500, b.number("攻击力提升5点，最多提升", "点", 1), 1.2),
        panel=True,
    )
    b.mod(
        "impact",
        "初始回能转冲击力",
        N.CHARACTER_COMBAT_IMPACT_FLAT_BONUS,
        b.value(er, 40, b.number("冲击力提升0.4点，最多提升", "点", 1), 1.2),
        panel=True,
    )
    rate = N.CHARACTER_CURRENT_CRIT_RATE
    cd = b.value(rate, 0.4, b.number("暴击伤害提升0.4%，最多提升"))
    sharp = b.value(rate, 0.2, b.number("锐暴伤害提升0.2%，最多提升"))
    direct = DamageTypeFilter(DamageType.DIRECT)
    normal = AnyFilter((direct, DamageTypeFilter(DamageType.PENETRATION)))
    # Each persistent attribute gives Wind exactly once, even after purification.
    previous = []
    for el, label in (*INFUSION_ATTRIBUTES.items(), (Element.WIND, "风")):
        active = b.condition(f"infusion-{el.value}", f"{label}属性浸染或净化增益仍有效")
        for recipient in (el, Element.WIND) if el != Element.WIND else (el,):
            key = f"{el.value}-{recipient.value}"
            scope = element_scope_filter(recipient)
            once = tuple(previous) if recipient == Element.WIND else ()
            b.mod(
                f"crit-{key}",
                f"{label}属性增益·{'风' if recipient==Element.WIND else label}伤害暴伤",
                N.CHARACTER_CURRENT_CRIT_DAMAGE,
                cd,
                team=True,
                filters=(normal, scope),
                when=(active,),
                unless=once,
            )
            if recipient in (Element.FIRE, Element.ELECTRIC, Element.WIND):
                b.mod(
                    f"sharp-{key}",
                    f"{label}属性增益·{'风' if recipient==Element.WIND else label}伤害锐暴",
                    N.SHARP_CRIT_DAMAGE,
                    sharp,
                    team=True,
                    filters=(DamageTypeFilter(DamageType.SHARPENED), scope),
                    when=(active,),
                    unless=once,
                )
        previous.append(active)
        current = (
            ()
            if el == Element.WIND
            else (CURRENT_INFUSION[el].condition_id,)
        )
        b.mod(
            f"winded-{el.value}",
            f"风化目标·{label}属性直伤独立提升8%",
            N.DAMAGE_SPECIAL_INDEPENDENT_REGION,
            0.08,
            "extra",
            team=True,
            filters=(direct, element_scope_filter(el)),
            when=(winded, *current),
        )
    level = b.config.character_level
    b.mod("damage", f"{level}级自身增伤", N.DAMAGE_NORMAL_BONUS,
          min(800, 80 + level * 12) / 1000, "extra")
    b.mod(
        "stun",
        "队伍攻击命中后的失衡易伤",
        N.ENEMY_STUN_VULNERABILITY,
        0.3,
        "extra",
        team=True,
        when=(b.condition("stun", "队伍攻击已命中目标"),),
    )
    b.mod(
        "duration",
        "风化延长20秒",
        N.ANOMALY_DURATION_BONUS,
        20,
        "extra",
        team=True,
        filters=(ElementFilter(Element.WIND),
                 DamageSubtypeFilter(DamageSubtype.ATTRIBUTE_ANOMALY)),
    )
    b.mod(
        "resistance",
        "敬请安息降低全抗",
        N.ENEMY_RESISTANCE_REDUCTION,
        0.15,
        1,
        team=True,
        when=(b.condition("resistance", "敬请安息减抗生效"),),
    )
    b.mod(
        "self-crit", "自身暴击伤害", N.CHARACTER_CURRENT_CRIT_DAMAGE, 0.4, 1, panel=True
    )
    b.mod(
        "spin",
        "小心风寒失衡易伤",
        N.ENEMY_STUN_VULNERABILITY,
        0.3,
        2,
        team=True,
        when=(b.condition("spin", "小心风寒失衡易伤生效"),),
    )
    b.mod(
        "ultimate",
        "终结技增伤",
        N.DAMAGE_NORMAL_BONUS,
        0.2,
        4,
        filters=(b.scope("1621012"),),
    )
    b.mod(
        "ignore",
        "无视风抗",
        N.DAMAGE_RESISTANCE_IGNORE,
        0.15,
        6,
        filters=(ElementFilter(Element.WIND),),
    )
    eyes = b.parameter("eyes", "恕不远送引爆风眼数量", 3)
    wind = b.parameter("energy", "敬请安息消耗风能点数", 3)
    b.child(
        "extra-hit",
        "每点风能额外爆炸",
        ("1621023",),
        b.ratio("1621021"),
        "1621023",
        copy="1621021",
        parameter=wind,
    )
    b.child(
        "burst",
        "风眼爆鸣",
        ("1621005",),
        b.ratio("1621022"),
        "1621022",
        copy="1621022",
        parameter=eyes,
    )
    b.child(
        "small",
        "微型风旋",
        ("1621005",),
        b.ratio("1621019"),
        "1621019",
        copy="1621019",
        parameter=eyes,
        condition=ScenarioParameterRangeCondition(eyes, 1, 2),
    )
    for key, kind, count in (("giant", "1621020", 1), ("echo", 6, 2)):
        b.child(
            key,
            "巨型风旋" if count == 1 else "余响·额外巨型风旋",
            ("1621005",),
            b.ratio("1621020"),
            kind,
            copy="1621020",
            count=count,
            condition=ScenarioParameterRangeCondition(eyes, 3, 3),
        )
    b.mod(
        "cyclone",
        "巨型风旋倍率变为250%",
        N.DAMAGE_SKILL_MULTIPLIER,
        2.5,
        6,
        filters=(b.scope("1621020", "giant", "echo"),),
        operation=EffectOperation.MULTIPLY,
    )


def severian(b, wind_ally):
    b.mod(
        "crit",
        "核心暴击伤害",
        N.CHARACTER_CURRENT_CRIT_DAMAGE,
        b.number("暴击伤害提升"),
        panel=True,
    )
    b.mod("damage", "核心增伤", N.DAMAGE_NORMAL_BONUS, b.number("造成的伤害提升"))
    b.mod(
        "wind",
        "其他风属性队友增伤",
        N.DAMAGE_NORMAL_BONUS,
        b.number("伤害额外提升"),
        eligible=wind_ally,
    )
    b.mod(
        "attack",
        "暴击率转攻击力",
        N.CHARACTER_COMBAT_ATTACK_FLAT_BONUS,
        b.value(N.CHARACTER_CURRENT_CRIT_RATE, 850, 850),
        "extra",
        panel=True,
    )
    b.mod(
        "ignore",
        "无视风抗",
        N.DAMAGE_RESISTANCE_IGNORE,
        0.15,
        1,
        filters=(ElementFilter(Element.WIND),),
    )
    b.mod(
        "penetration",
        "穿透率",
        N.CHARACTER_CURRENT_PENETRATION_RATE,
        0.2,
        2,
        panel=True,
        when=(b.condition("penetration", "极限闪避或苍风影猎后的穿透率提升生效"),),
    )
    b.mod(
        "entry",
        "入场攻击力",
        N.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
        0.1,
        4,
        panel=True,
        when=(b.condition("entry", "进入战斗或换入后攻击力提升生效"),),
    )
    b.mod(
        "last-hit",
        "苍风影猎末击倍率+350%",
        N.DAMAGE_SKILL_MULTIPLIER,
        3.5,
        6,
        filters=(b.scope("1631006"),),
    )
    if b.cinema >= 1:
        # Replacement uses Chain damage and curve, without an extra entry hit.
        original = b.templates["1631012"]
        ref = replace(original.ref,
            template_id=EventTemplateId("template:character:1631:entry-chain:main"),
            semantic_id=DamageEventSemanticId("event:character:1631:entry-chain:main"),
            label="清场时刻·一影替换为连携技（非重击）")
        b.templates["entry-chain"] = replace(original, ref=ref)
        b.entries["entry-chain"] = replace(
            b.entries["1631012"],
            main_damage_event=ref,
            entry_id=f"move-entry:{b.owner}:entry-chain",
            display_name=ref.label,
            original_text=b.raw.mindscapes[0].description,
        )


def robin(b, stun_allies):
    aria = b.condition("aria", "守护咏叹防御力加成仍有效")
    beat = b.condition("beat", "本次守护咏叹已消耗重音节拍")
    shield = b.condition("shield", "和鸣护盾触发的增伤生效")
    b.mod(
        "damage",
        "和鸣护盾·全队增伤",
        N.DAMAGE_NORMAL_BONUS,
        b.number("造成的伤害提升"),
        team=True,
        when=(shield,),
    )
    level = b.level(SkillGroup.SPECIAL_ATTACK)
    per_thousand = 44 + level * 3
    for enhanced in (False, True):
        amount = per_thousand * (1.25 if enhanced else 1)
        b.mod(
            "beat" if enhanced else "aria",
            "守护咏叹·" + ("重音节拍" if enhanced else "普通"),
            N.CHARACTER_COMBAT_DEFENSE_FLAT_BONUS,
            b.value(N.CHARACTER_INITIAL_HP, amount / 1000, amount * 10, 16000),
            "1661004",
            panel=True,
            team=True,
            when=(aria, beat) if enhanced else (aria,),
            unless=() if enhanced else (beat,),
        )
    for ally in stun_allies:
        b.mod(
            f"attack-{ally}",
            "击破角色攻击力",
            N.CHARACTER_COMBAT_ATTACK_FLAT_BONUS,
            min(800, 80 + 12 * b.config.character_level),
            "extra",
            panel=True,
            recipient=ally,
        )
    b.mod(
        "defense",
        "消耗重音节拍·全队无视防御",
        N.DAMAGE_DEFENSE_IGNORE,
        0.2,
        1,
        team=True,
        when=(b.condition("ignore-def", "消耗重音节拍后的无视防御生效"),),
    )
    b.mod(
        "resistance",
        "追加攻击·全队无视全抗",
        N.DAMAGE_RESISTANCE_IGNORE,
        0.15,
        2,
        team=True,
        when=(b.condition("ignore-res", "追加攻击后的无视全抗生效"),),
    )
    b.mod("self", "自身增伤", N.DAMAGE_NORMAL_BONUS, 0.1, 4)
    b.mod(
        "sharp",
        "守护咏叹·锐化增伤",
        N.SHARP_DAMAGE_BONUS,
        0.15,
        6,
        team=True,
        filters=(DamageTypeFilter(DamageType.SHARPENED),),
        when=(aria,),
    )
    b.child(
        "hp-hit",
        "震律齐鸣·最大生命值附加",
        ("1661006",),
        0.44 + level * 0.08,
        "1661006",
        copy="1661006",
    )
    b.templates["hp-hit"] = replace(
        b.templates["hp-hit"], base_source=CurrentMaxHPValueSource(b.owner)
    )
    b.mod(
        "double",
        "生命值附加倍率翻倍",
        N.DAMAGE_SKILL_MULTIPLIER,
        2.0,
        6,
        filters=(b.scope("hp-hit"),),
        operation=EffectOperation.MULTIPLY,
    )
    rule = b.rule("crit", "震律齐鸣必定暴击", 6)
    b.add(
        rule,
        GuaranteedCritEffect(b.effect(rule, filters=(b.scope("1661006", "hp-hit"),))),
    )
