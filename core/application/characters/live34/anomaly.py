"""Release anomaly records and source-dependent Phoenix and Kafka hits."""

from dataclasses import replace

from core.types import (
    ANOMALY_ELEMENTS,
    AnyFilter,
    AnomalyRecordId,
    CalculationNode as N,
    CurrentAttackValueSource,
    DamageSubtype,
    DamageSubtypeFilter,
    DamageType,
    DamageTypeFilter,
    DamageTagFilter,
    DamageTag,
    ScenarioParameterDerivedValue,
    Resolved,
    Element,
    ElementFilter,
    EnemyStateFilter,
    EventTemplateId,
    EventTemplateIdFilter,
    NotFilter,
    MoveId,
    NoCritRule,
    SkillGroup,
    StandardCritRule,
    StateId,
)
from ...moves import (
    DamageEventTemplateRef,
    MoveCalculationEntry,
    MultiplierRelation,
    MultiplierVariant,
)
from ..templates import (
    AttributeAnomalyDamageEventTemplate,
    DisorderDamageEventTemplate,
    DirectDamageEventTemplate,
    DischargeDamageEventTemplate,
    PolarDisorderDamageEventTemplate,
)
from .builder import fixed
from .curves import EX


def query(b, key, template, ratio, text, repeat=None, **params):
    ref = template.ref
    b.templates[key] = template
    b.entries[key] = MoveCalculationEntry(
        entry_id=f"move-entry:{b.owner}:{key}",
        character_id=b.owner,
        move_id=template.move_id,
        display_name=ref.label,
        original_text=text,
        skill_group=ref.skill_group,
        damage_tags=ref.damage_tags,
        multiplier_relation=(
            MultiplierRelation.UNIT_REPEAT if repeat else MultiplierRelation.COMPLETE
        ),
        multiplier_variants=(
            MultiplierVariant(
                f"variant:{b.owner}:{key}",
                ref.label,
                ref.label,
                fixed(ratio),
                repeat_count=repeat,
                **params,
            ),
        ),
        main_damage_event=ref,
    )


def reference(b, key, label, damage_type, **kwargs):
    return DamageEventTemplateRef(
        f"template:{b.owner}:{key}",
        f"event:{b.owner}:{key}",
        label,
        damage_type,
        **kwargs,
    )


def standard_records(b):
    # The final record duration sets the full tick count at execution.
    el = b.element
    name, tick, count = {
        Element.ELECTRIC: ("感电", 1.25, 10),
        Element.FIRE: ("灼烧", 0.5, 20),
    }[el]
    record = AnomalyRecordId(f"record:{b.owner}:{el.value}")
    ref = reference(
        b,
        "anomaly",
        f"属性异常：{name}",
        DamageType.ANOMALY,
        damage_subtype=DamageSubtype.ATTRIBUTE_ANOMALY,
        element=el,
    )
    query(
        b,
        "anomaly",
        AttributeAnomalyDamageEventTemplate(
            ref,
            b.owner,
            el,
            b.owner,
            record,
            NoCritRule(),
            MoveId(f"move:{b.owner}:anomaly"),
        ),
        tick,
        f"静态单人{name}，按当前异常记录结算。",
        count,
    )
    ref = reference(b, "disorder", f"紊乱：{name}", DamageType.DISORDER, element=el)
    remaining = b.parameter(
        "remaining", f"{name}剩余秒数", 13 if el != Element.FIRE else 12, 10
    )
    query(
        b,
        "disorder",
        DisorderDamageEventTemplate(
            ref,
            b.owner,
            el,
            b.owner,
            record,
            NoCritRule(),
            MoveId(f"move:{b.owner}:disorder"),
        ),
        4.5,
        f"按{name}剩余时间结算紊乱。",
        parameter_value_id=remaining,
        parameter_base_value=4.5,
        parameter_coefficient=1 if el == Element.FIRE else 1.25,
    )


def phoenix(b):
    active = b.condition("scorch", "目标处于灼蚀状态")
    b.mod(
        "proficiency",
        "异常精通提升",
        N.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS,
        b.number("异常精通提升", "点", 1),
        panel=True,
    )
    scope = (
        AnyFilter(
            (
                DamageSubtypeFilter(DamageSubtype.ATTRIBUTE_ANOMALY),
                DamageSubtypeFilter(DamageSubtype.LUMINANCE),
            )
        ),
    )
    b.mod(
        "crit",
        "灼蚀·属性异常暴击率",
        N.SHARED_ANOMALY_CRIT_RATE,
        b.value(N.CHARACTER_INITIAL_ANOMALY_MASTERY, 0.007, 1.0, 155, 0.3),
        team=True,
        filters=scope,
        when=(active,),
    )
    for key, kind, amount in (
        ("scorch", "core", b.number("暴击伤害为")),
        ("extra", "extra", 0.15),
        ("cinema", 1, 0.25),
    ):
        b.mod(
            key,
            "灼蚀·异常暴击伤害",
            N.ANOMALY_CRIT_DAMAGE,
            amount,
            kind,
            team=True,
            filters=scope,
            when=(active,),
        )
    ref = reference(
        b,
        "dot",
        "灼蚀（单次）",
        DamageType.DIRECT,
        element=b.element,
        skill_group=EX[0],
        damage_tags=frozenset(EX[1]),
    )
    query(
        b,
        "dot",
        DirectDamageEventTemplate(
            ref,
            b.owner,
            b.element,
            CurrentAttackValueSource(b.owner),
            StandardCritRule(b.owner),
            None,
        ),
        b.number("每8秒受到菲欧妮"),
        b.core.description,
    )
    b.mod(
        "burn",
        "灼烧延长2秒",
        N.ANOMALY_DURATION_BONUS,
        2,
        2,
        filters=(ElementFilter(Element.FIRE),),
    )
    b.mod("damage", "对灼蚀目标增伤", N.DAMAGE_NORMAL_BONUS, 0.3, 2, when=(active,))
    b.mod("res", "无视全抗", N.DAMAGE_RESISTANCE_IGNORE, 0.15, 6)
    b.mod(
        "def",
        "异放无视防御",
        N.DAMAGE_DEFENSE_IGNORE,
        0.4,
        6,
        filters=(DamageSubtypeFilter(DamageSubtype.DISCHARGE),),
    )
    anomaly = b.condition("target-has-anomaly", "终结一击命中处于属性异常的敌人")

    def discharge(ref):
        return DischargeDamageEventTemplate(
            replace(
                ref,
                damage_type=DamageType.ANOMALY,
                damage_subtype=DamageSubtype.DISCHARGE,
            ),
            b.owner,
            b.element,
            b.owner,
            None,
            NoCritRule(),
            None,
            multiplier_from_source_event=False,
            source_multiplier_by_element=tuple(
                (e, 1.0) for e in sorted(ANOMALY_ELEMENTS)
            ),
            source_multiplier_uses_tick_profile=False,
        )

    for key, parent, label, ratio in (
        (
            "basic-discharge",
            "1641005",
            "焚罪",
            2.25 + 0.2 * (b.level(SkillGroup.BASIC_ATTACK) - 1),
        ),
        (
            "ult-discharge",
            "1641019",
            "烬火追魂",
            3 + 0.27 * (b.level(SkillGroup.ULTIMATE) - 1),
        ),
    ):
        b.child(
            key,
            label + "·异放",
            (parent,),
            ratio,
            parent,
            make=discharge,
            when=(anomaly,),
        )
        b.mod(
            key + "-crit",
            label + "异放·暴击伤害提升",
            N.DISCHARGE_CRIT_BONUS,
            0.4,
            parent,
            filters=(b.scope(key),),
        )
    b.child(
        "extra-discharge",
        "额外异放",
        ("1641005", "1641019"),
        6.0,
        4,
        make=discharge,
        when=(anomaly,),
    )


def kafka(b):
    b.mod(
        "proficiency",
        "异常精通",
        N.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS,
        b.number("异常精通提升", "点", 1),
        panel=True,
    )
    disorder = DamageTypeFilter(DamageType.DISORDER)
    b.mod(
        "stun",
        "紊乱失衡易伤下限",
        N.DISORDER_STUN_FLOOR,
        b.number("此次[紊乱]伤害额外计算"),
        team=True,
        filters=(disorder,),
    )
    b.mod(
        "shock",
        "感电持续时间延长3秒",
        N.ANOMALY_DURATION_BONUS,
        3,
        "extra",
        filters=(ElementFilter(Element.ELECTRIC),),
    )
    b.mod(
        "mastery",
        "初始回能转异常掌控",
        N.CHARACTER_COMBAT_ANOMALY_MASTERY_FLAT_BONUS,
        b.value(N.CHARACTER_INITIAL_ENERGY_REGEN, 10 / 0.12, 140, 1.2),
        "extra",
        panel=True,
        when=(b.condition("mastery", "进入接战或其他角色施加异常后的掌控加成生效"),),
    )
    b.mod(
        "team",
        "全队紊乱增伤",
        N.DISORDER_TRIGGER_DAMAGE_BONUS,
        0.25,
        1,
        team=True,
        filters=(disorder,),
    )
    hunt = b.condition("hunt", "狩猎序曲或退出后20秒内")
    b.mod(
        "hunt",
        "狩猎序曲·异常精通",
        N.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS,
        35,
        2,
        panel=True,
        when=(hunt,),
    )
    b.mod("bonus", "狩猎序曲·增伤", N.DAMAGE_NORMAL_BONUS, 0.25, 2, when=(hunt,))
    hit = b.condition("target-has-anomaly", "命中处于属性异常状态的目标")
    basic = b.level(SkillGroup.BASIC_ATTACK)
    special = b.level(SkillGroup.SPECIAL_ATTACK)
    ultimate = b.level(SkillGroup.ULTIMATE)

    def polar(ref, ratio, ap, *, arc=False):
        return PolarDisorderDamageEventTemplate(
            replace(
                ref,
                damage_type=DamageType.DISORDER,
                element=None,
                damage_subtype=DamageSubtype.ARC if arc else None,
            ),
            b.owner,
            b.owner,
            None,
            ratio,
            ap,
        )

    for key, label, parents, ratio, ap, kind in (
        ("basic-arc", "折磨·掣电", ("1651004",), 0.01, 1.1 + basic * 0.1, "1651004"),
        (
            "special-arc",
            "宣叙·掣电",
            ("1651008", "1651019"),
            0.15,
            10.4 + special * 0.8,
            "1651008",
        ),
        (
            "basic-polar",
            "失序回响·极性紊乱",
            ("1651005",),
            0.25,
            14.2 + 1.15 * basic,
            "1651005",
        ),
        (
            "ult-polar",
            "终结技·极性紊乱",
            ("1651013",),
            0.25,
            14.2 + 1.15 * ultimate,
            "1651013",
        ),
    ):
        b.child(
            key,
            label,
            parents,
            1.0,
            kind,
            make=lambda ref: polar(
                ref, ratio, ap, arc=key in {"basic-arc", "special-arc"}
            ),
            when=(hit,),
        )
    for key, label, ratio, ap, text in (
        (
            "arc",
            "敌人攻击·掣电",
            0.03,
            b.number("并额外附加卡芙卡"),
            b.core.description,
        ),
        ("chain-arc", "四影·连携重击掣电", 0.6, 0, b.raw.mindscapes[3].description),
    ):
        if key == "chain-arc" and b.cinema < 4:
            continue
        ref = reference(b, key, label, DamageType.DISORDER)
        query(b, key, polar(ref, ratio, ap, arc=True), 1.0, text)
    arcs = ["basic-arc", "special-arc", "arc"]
    if b.cinema >= 4:
        arcs.append("chain-arc")
    chain = b.condition("chain-ready", "本次为可触发四影掣电的连携重击")
    b.child(
        "chain-trigger",
        "连携重击·掣电",
        (),
        1.0,
        4,
        make=lambda ref: polar(ref, 0.6, 0, arc=True),
        when=(hit, chain),
        filters=(
            EnemyStateFilter(StateId("state:enemy:stunned")),
            DamageTagFilter(DamageTag.CHAIN_ATTACK),
            NotFilter(EventTemplateIdFilter(EventTemplateId("template:character:1631:entry-chain:main"))),
        ),
    )
    arcs.append("chain-trigger")
    # A bounce deals a fraction of the recorded hit, not an additional hit on
    # the selected enemy. Query one target, without replaying target order.
    index = b.parameter("bounce", "掣电查询目标（0 原目标，1–3 第几次弹射）", 3)
    b.mod(
        "bounce",
        "掣电弹射每次衰减50%",
        N.DISORDER_BOUNCE_INDEX,
        ScenarioParameterDerivedValue(index, Resolved(1.0)),
        filters=(b.scope(*arcs),),
    )
    b.mod(
        "ignore",
        "掣电无视全抗",
        N.DAMAGE_RESISTANCE_IGNORE,
        0.15,
        1,
        filters=(b.scope(*arcs),),
        explicit_resistance_scope=True,
    )
    b.mod(
        "def",
        "宣叙及其掣电无视防御",
        N.DAMAGE_DEFENSE_IGNORE,
        0.3,
        6,
        filters=(b.scope("1651008", "1651019", "special-arc"),),
    )
