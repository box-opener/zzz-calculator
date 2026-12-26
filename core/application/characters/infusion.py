"""Current target infusion is shared by wind agents, unlike timed ally buffs."""

from core.types import (
    CalculationNode,
    DamageType,
    DamageTypeFilter,
    EffectId,
    EffectOperation,
    EffectRule,
    EffectSourceType,
    EffectTarget,
    ModifierEffect,
    ModifierResult,
    Resolved,
    SnapshotRule,
)
from ..element_scope import element_scope_filter
from ..ids import RuleItemId
from ..rules import CalculationRuleItem, RuleEligibility
from ..scenario import CURRENT_INFUSION, INFUSION_ATTRIBUTES, WIND_WEATHERED
from .nanoka_compiler import source_for

def infusion_rules(owner):
    """Declare once on the same provider as the team's base Wind bonus."""
    for element, condition in CURRENT_INFUSION.items():
        key = f"infused-{element.value}"
        label = f"浸染·{INFUSION_ATTRIBUTES[element]}属性直伤独立提升10%"
        source = source_for(
            owner, key, EffectSourceType.SPECIAL_MECHANISM, label, label
        )
        yield CalculationRuleItem(
            RuleItemId(f"rule:{owner}:{key}"),
            owner,
            source,
            label,
            label,
            RuleEligibility.ELIGIBLE,
            condition_ids=(WIND_WEATHERED.condition_id, condition.condition_id),
            effects=(
                ModifierEffect(
                    EffectRule(
                        EffectId(f"effect:{owner}:{key}"),
                        source,
                        owner,
                        EffectTarget.TEAM,
                        SnapshotRule.SETTLEMENT,
                        filters=(
                            DamageTypeFilter(DamageType.DIRECT),
                            element_scope_filter(element),
                        ),
                    ),
                    ModifierResult(
                        CalculationNode.DAMAGE_SPECIAL_INDEPENDENT_REGION,
                        EffectOperation.ADD,
                        Resolved(0.10),
                    ),
                ),
            ),
        )
