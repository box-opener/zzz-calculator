"""Compile release curves and explicit, independently switchable scenario rules."""

from dataclasses import dataclass, replace
import re

from ...element_scope import GENERAL_RESISTANCE_IGNORE
from core.types import (
    ScenarioParameterDerivedValue,
    AnyFilter,
    BattleEventKind,
    CharacterId,
    CharacterRole,
    CurrentDefenseValueSource,
    DamageDealerFilter,
    CalculationNode,
    DamageType,
    EffectId,
    EffectOperation,
    EffectRule,
    EffectSourceType,
    EffectTarget,
    EventCreationEffect,
    EventCreationResult,
    EventTemplateId,
    EventTemplateIdFilter,
    FixedMultiplier,
    ModifierEffect,
    ModifierResult,
    MoveId,
    PanelStatDerivedValue,
    Resolved,
    SkillGroup,
    SnapshotRule,
)
from ...ids import (
    DamageEventSemanticId,
    RuleItemId,
    ScenarioConditionId,
    ScenarioParameterId,
)
from ...moves import (
    DamageEventTemplateRef,
    DerivedDamageEventTemplateRef,
    MultiplierRelation,
)
from ...rules import CalculationRuleItem, RuleEligibility
from ...scenario import (
    ConditionResolution,
    ScenarioCondition,
    ScenarioIntegerParameter,
    ParameterResolution,
)
from ..config import CharacterSkillLevel
from ..nanoka_compiler import (
    NanokaMoveSpec,
    NanokaDamageParameterSpec,
    NanokaReviewedMapping,
    build_definition,
    compile_direct_moves,
    effective_skill_level,
    source_for,
)
from ..nanoka_source import load_nanoka_raw_record
from .curves import AGENTS, CURVES


@dataclass(frozen=True)
class Config:
    core_level: int
    cinema_level: int
    skill_levels: tuple[CharacterSkillLevel, ...]
    character_level: int = 60

    def __post_init__(self):
        if isinstance(self.character_level, bool) or not 1 <= self.character_level <= 60:
            raise ValueError("character_level must be between 1 and 60")

    def skill_level_for(self, group):
        return next((x.level for x in self.skill_levels if x.skill_group == group), 12)


def mapping(owner):
    specs = []
    # Authored numbered stages share a move, while each curve stays selectable.
    stages = {
        **{
            str(start + i): i
            for start in (1601100, 1601000, 1611000, 1621000, 1631000, 1641000, 1651000)
            for i in range(1, 5)
        },
        "1611005": 1,
        "1611006": 2,
        "1611007": 3,
        "1611029": 3,
        "1631020": 4,
        "1661001": 1,
        "1661002": 2,
        "1661003": 3,
    }
    first_curve = {}
    for key, name, param, (group, tags) in CURVES[owner]:
        borrowed = (
            SkillGroup.BASIC_ATTACK if key == "1601114" else SkillGroup.SPECIAL_ATTACK
        )
        label = (
            name if param == "伤害倍率" else f"{name}（{param.removesuffix('倍率')}）"
        )
        if key in {"1601114", "1611013"}:
            label = "毁伤（单次）"
        # Kafka's final round explicitly adds the opening and final curves.
        opening = {"1651019": "1651008", "1651020": "1651009"}.get(key)
        parameter = NanokaDamageParameterSpec(
            "main",
            param,
            source_skill_id=None if opening else key,
            source_skill_components=((opening, 1.0), (key, 1.0)) if opening else (),
        )
        move_key = first_curve.setdefault(name, key)
        specs.append(
            NanokaMoveSpec(
                key,
                MoveId(f"move:{owner}:{move_key}") if group else None,
                label,
                name,
                group,
                frozenset(tags),
                (parameter,),
                (
                    MultiplierRelation.SEQUENTIAL_STAGE
                    if key in stages
                    else MultiplierRelation.COMPLETE
                ),
                AGENTS[owner][2],
                stage_index=stages.get(key),
                parameter_skill_group=group or borrowed,
            )
        )
    return NanokaReviewedMapping(tuple(specs))


def fixed(value):
    return FixedMultiplier(Resolved(value))


class Builder:
    def __init__(self, owner: CharacterId, data, config: Config, extra: bool):
        self.owner = owner
        self.config = config
        self.extra = extra
        self.cinema = config.cinema_level
        self.raw = load_nanoka_raw_record(data, expected_character_id=owner)
        name, self.role, self.element = AGENTS[owner]
        if (
            self.raw.name != name
            or self.raw.source_version != "3.4"
            or self.raw.source_url
            != f"https://static.nanoka.cc/zzz/3.4/zh/character/{data['id']}.json"
            or not 1 <= config.core_level <= 7
            or not 0 <= self.cinema <= 6
        ):
            raise ValueError("invalid release character record or configuration")
        self.core = self.raw.core_levels[config.core_level - 1]
        self.text = re.sub("<[^>]*>", "", self.core.description)
        self.rules = []
        self.conditions = []
        self.parameters = []
        self.derived = []
        self.entries = {}
        self.templates = {}
        entries, templates, self.diagnostics = compile_direct_moves(
            character_id=owner,
            config=config,
            raw_record=self.raw,
            reviewed_mapping=mapping(owner),
        )
        for spec, entry, template in zip(
            CURVES[owner], entries, templates, strict=True
        ):
            key = spec[0]
            if self.role == CharacterRole.VANGUARD:
                ref = replace(template.ref, damage_type=DamageType.SHARPENED)
                entry = replace(entry, main_damage_event=ref)
                template = replace(
                    template,
                    ref=ref,
                    base_source=CurrentDefenseValueSource(owner),
                    sharp_crit_damage=data["stats"]["sharp_critical_damage"] / 10000,
                )
            self.entries[key] = entry
            self.templates[key] = template

    def level(self, group):
        return effective_skill_level(self.config, group)

    def number(self, prefix, suffix="%", scale=100):
        matches = re.findall(
            re.escape(prefix) + r"([\d.]+)" + re.escape(suffix), self.text
        )
        if len(matches) != 1:
            raise ValueError(f"{self.raw.name} expected one core value after {prefix}")
        return float(matches[0]) / scale

    def value(self, node, coefficient, cap, threshold=0, base=0):
        return PanelStatDerivedValue(
            self.owner,
            node,
            Resolved(coefficient),
            base=Resolved(base),
            cap_max=Resolved(cap),
            threshold=Resolved(threshold),
        )

    def parameter(self, key, label, max_value, default=0):
        pid = ScenarioParameterId(f"parameter:{self.owner}:{key}")
        self.parameters.append(
            ScenarioIntegerParameter(
                pid,
                label,
                label,
                ParameterResolution.USER_SELECTED,
                default,
                0,
                max_value,
            )
        )
        return pid

    def condition(self, key, label, default=False):
        cid = ScenarioConditionId(f"condition:{self.owner}:{key}")
        self.conditions.append(
            ScenarioCondition(
                cid, label, label, ConditionResolution.USER_SELECTED, default
            )
        )
        return cid

    def source(self, kind):
        if kind == "extra":
            return (
                EffectSourceType.ADDITIONAL_ABILITY,
                self.core.extra_ability_description,
                self.extra,
            )
        if isinstance(kind, int):
            return (
                EffectSourceType.CINEMA,
                self.raw.mindscapes[kind - 1].description,
                self.cinema >= kind,
            )
        if kind in self.entries:
            return EffectSourceType.SKILL, self.entries[kind].original_text, True
        return EffectSourceType.CORE_PASSIVE, self.core.description, True

    def scope(self, *keys):
        items = tuple(
            EventTemplateIdFilter(self.templates[k].ref.template_id) for k in keys
        )
        return items[0] if len(items) == 1 else AnyFilter(items)

    def rule(
        self, key, label, kind="core", *, when=(), unless=(), eligible=True, stack=None
    ):
        category, text, available = self.source(kind)
        if isinstance(kind, int):
            label = f"{kind}影·{label}"
        elif kind == "extra":
            label = "额外能力·" + label
        source = source_for(self.owner, key, category, label, text)
        rule = CalculationRuleItem(
            RuleItemId(f"rule:{self.owner}:{key}"),
            self.owner,
            source,
            label,
            text,
            (
                RuleEligibility.ELIGIBLE
                if eligible and available
                else RuleEligibility.INELIGIBLE
            ),
            condition_ids=when,
            condition_not_ids=unless,
            stack_count=stack,
            stack_min=0 if stack else None,
            stack_max=stack,
        )
        self.rules.append(rule)
        return rule

    def effect(self, rule, *, target=EffectTarget.TEAM, filters=(), condition=None):
        return EffectRule(
            EffectId(
                f"effect:{self.owner}:{rule.rule_id.split(':',3)[-1]}:{len(rule.effects)}"
            ),
            rule.source,
            self.owner,
            target,
            SnapshotRule.SETTLEMENT,
            filters=filters,
            condition=condition,
        )

    def add(self, rule, effect):
        index = self.rules.index(rule)
        updated = replace(rule, effects=(*rule.effects, effect))
        self.rules[index] = updated
        return updated

    def mod(
        self,
        key,
        label,
        node,
        value,
        kind="core",
        *,
        team=False,
        panel=False,
        filters=(),
        operation=EffectOperation.ADD,
        condition=None,
        recipient=None,
        explicit_resistance_scope=False,
        **kwargs,
    ):
        rule = self.rule(key, label, kind, **kwargs)
        if (
            node == CalculationNode.DAMAGE_RESISTANCE_IGNORE
            and not explicit_resistance_scope
        ):
            filters = (*filters, GENERAL_RESISTANCE_IGNORE)
        if not team and not panel:
            filters = (DamageDealerFilter(self.owner), *filters)
        effect = self.effect(
            rule,
            target=EffectTarget.SELF if panel and not team else EffectTarget.TEAM,
            filters=filters,
            condition=condition,
        )
        if recipient:
            effect = replace(
                effect, target=EffectTarget.RECIPIENT, recipient_character_id=recipient
            )
        self.add(
            rule,
            ModifierEffect(
                effect,
                ModifierResult(
                    node,
                    operation,
                    (
                        value
                        if isinstance(
                            value,
                            (PanelStatDerivedValue, ScenarioParameterDerivedValue),
                        )
                        else Resolved(value)
                    ),
                ),
            ),
        )

    def child(
        self,
        key,
        label,
        parents,
        ratio,
        kind="core",
        *,
        copy=None,
        make=None,
        when=(),
        unless=(),
        condition=None,
        count=1,
        parameter=None,
        filters=(),
    ):
        rule = self.rule(key, label, kind, when=when, unless=unless)
        ref = DamageEventTemplateRef(
            EventTemplateId(f"template:{self.owner}:{key}"),
            DamageEventSemanticId(f"event:{self.owner}:{key}"),
            label,
            DamageType.DIRECT,
            element=self.element,
            source_rule_item_id=rule.rule_id,
        )
        if copy:
            original = self.templates[copy]
            ref = replace(
                ref,
                damage_type=original.ref.damage_type,
                skill_group=original.ref.skill_group,
                damage_tags=original.ref.damage_tags,
            )
            template = replace(original, ref=ref, move_id=None)
        else:
            template = make(ref)
        self.templates[key] = template
        self.derived.append(
            DerivedDamageEventTemplateRef(
                template.ref,
                fixed(ratio),
                repeat_count=count,
                repeat_count_parameter_id=parameter,
                skip_when_repeat_count_zero=parameter is not None,
            )
        )
        if parents:
            filters = (self.scope(*parents), *filters)
        effect = self.effect(rule, filters=filters, condition=condition)
        self.add(
            rule,
            EventCreationEffect(
                effect,
                EventCreationResult(
                    BattleEventKind.DAMAGE,
                    template.ref.template_id,
                    unique_per_source_event=True,
                ),
            ),
        )

    def ratio(self, key):
        return self.entries[key].multiplier_variants[0].multiplier.value.value

    def finish(self):
        return build_definition(
            character_id=self.owner,
            role=self.role,
            element=self.element,
            source=source_for(
                self.owner,
                "release",
                EffectSourceType.SPECIAL_MECHANISM,
                self.raw.name,
                self.raw.source_url,
            ),
            entries=self.entries.values(),
            templates=self.templates.values(),
            rules=self.rules,
            conditions=self.conditions,
            parameters=self.parameters,
            independent_derived_damage_events=self.derived,
            diagnostics=self.diagnostics,
        )
