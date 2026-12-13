"""Discharge damage from an original anomaly record."""

from __future__ import annotations

from core.types import (
    BASE_ELEMENT_BY_ELEMENT,
    AnomalyCritCapability,
    AnomalyRecordId,
    CalculationContext,
    CalculationNode,
    DamageSubtype,
    DischargeDamageEvent,
    EffectOperation,
    IndependentAnomalyCrit,
    IndependentAnomalyCritRule,
    NoCritRule,
    RecordedAnomalyCritRule,
    Resolved,
    Unresolved,
    UnresolvedReason,
)

from ..regions import (
    BroadVulnerabilityRegionInput,
    DefenseRegionInput,
    DischargeCritRegionInput,
    DischargeDamageBonusRegionInput,
    ResistanceRegionInput,
    calculate_broad_vulnerability_region,
    calculate_defense_region,
    calculate_discharge_crit_region,
    calculate_discharge_damage_bonus_region,
    calculate_resistance_region,
)
from ..result import CalculationResult
from ._historical_anomaly import (
    COMMON_MODIFIER_PATHS,
    fixed_multiplier,
    modifier_totals,
    node_value,
    record_penetration,
    require_historical_context,
    resolved_number,
)
from .errors import InvalidCalculationContextError


_SUPPORTED_MODIFIER_PATHS = COMMON_MODIFIER_PATHS | frozenset(
    {
        CalculationNode.DISCHARGE_CRIT_BONUS,
        CalculationNode.DISCHARGE_DAMAGE_BONUS,
        CalculationNode.DISCHARGE_PROFICIENCY_MULTIPLIER,
    }
)


def _crit_values(
    context: CalculationContext,
    event: DischargeDamageEvent,
    record_capability: AnomalyCritCapability,
    record_id: AnomalyRecordId,
    unresolved: list[Unresolved],
) -> tuple[float | None, float | None]:
    rule = event.crit_rule
    if isinstance(rule, Unresolved):
        unresolved.append(rule)
        return None, None
    if isinstance(rule, NoCritRule):
        if isinstance(record_capability, Unresolved):
            unresolved.append(record_capability)
            return None, None
        if isinstance(record_capability, IndependentAnomalyCrit) and (
            DamageSubtype.DISCHARGE in record_capability.inherited_by
        ):
            raise InvalidCalculationContextError(
                "NoCritRule contradicts discharge-inheritable record capability"
            )
        return 0.0, 0.0
    if isinstance(rule, IndependentAnomalyCritRule):
        if not any(
            snapshot.character_id == rule.crit_owner
            for snapshot in context.character_snapshots
        ):
            raise InvalidCalculationContextError(
                f"missing discharge crit owner snapshot: {rule.crit_owner}"
            )
        return (
            resolved_number(rule.capability.crit_rate, unresolved),
            resolved_number(rule.capability.crit_damage, unresolved),
        )
    if rule.record_id != record_id:
        raise InvalidCalculationContextError(
            "discharge crit rule record does not match anomaly history record"
        )
    if rule.capability != record_capability:
        raise InvalidCalculationContextError(
            "discharge crit capability does not match anomaly history record"
        )
    if not isinstance(record_capability, IndependentAnomalyCrit) or (
        DamageSubtype.DISCHARGE not in record_capability.inherited_by
    ):
        raise InvalidCalculationContextError(
            "record capability is not inheritable by discharge damage"
        )
    return (
        resolved_number(record_capability.crit_rate, unresolved),
        resolved_number(record_capability.crit_damage, unresolved),
    )


def _crit_values_with_override(
    context: CalculationContext,
    event: DischargeDamageEvent,
    record_capability: AnomalyCritCapability,
    record_id: AnomalyRecordId,
    unresolved: list[Unresolved],
) -> tuple[float | None, float | None, bool]:
    overrides = {
        CalculationNode.DISCHARGE_CRIT_RATE_OVERRIDE: tuple(
            item
            for item in context.modifiers
            if item.modifier_path is CalculationNode.DISCHARGE_CRIT_RATE_OVERRIDE
        ),
        CalculationNode.DISCHARGE_CRIT_DAMAGE_OVERRIDE: tuple(
            item
            for item in context.modifiers
            if item.modifier_path is CalculationNode.DISCHARGE_CRIT_DAMAGE_OVERRIDE
        ),
    }
    has_override = any(overrides.values())
    if not has_override:
        rate, damage = _crit_values(
            context,
            event,
            record_capability,
            record_id,
            unresolved,
        )
        return rate, damage, False

    if any(len(items) != 1 for items in overrides.values()):
        unresolved.append(
            Unresolved(
                reason=UnresolvedReason.MISSING_SPEC_RULE,
                notes=(
                    "Discharge crit overrides require exactly one rate and one damage value; "
                    "an incomplete or duplicate override cannot fall back to record crit."
                ),
            )
        )
        return None, None, True

    values: dict[CalculationNode, float | None] = {}
    for node, items in overrides.items():
        modifier = items[0]
        if modifier.operation is not EffectOperation.OVERRIDE:
            unresolved.append(
                Unresolved(
                    reason=UnresolvedReason.MISSING_SPEC_RULE,
                    notes=(
                        f"Discharge crit override {node.value} from {modifier.effect_id} "
                        "requires the override operation."
                    ),
                )
            )
            values[node] = None
            continue
        values[node] = resolved_number(modifier.value, unresolved)
    return (
        values[CalculationNode.DISCHARGE_CRIT_RATE_OVERRIDE],
        values[CalculationNode.DISCHARGE_CRIT_DAMAGE_OVERRIDE],
        True,
    )


class DischargeDamageCalculator:
    def calculate(self, context: CalculationContext) -> CalculationResult:
        event, record, damage_dealer = require_historical_context(
            context,
            DischargeDamageEvent,
            "DischargeDamageCalculator",
        )
        unresolved: list[Unresolved] = []
        effect_strength = resolved_number(
            record.weighted_anomaly_effect_strength,
            unresolved,
        )
        historical_anomaly_bonus = resolved_number(
            record.anomaly_damage_bonus_region,
            unresolved,
        )
        multiplier = fixed_multiplier(
            event.multiplier,
            "DischargeDamageCalculator",
            unresolved,
        )
        source_anomaly_multiplier = multiplier
        crit_rate, crit_damage, crit_override = _crit_values_with_override(
            context,
            event,
            record.crit_capability,
            record.record_id,
            unresolved,
        )
        penetration_rate, penetration_flat = record_penetration(
            record,
            "discharge",
            unresolved,
        )
        initial_defense = resolved_number(
            context.target_snapshot.initial_defense,
            unresolved,
        )
        damage_reduction = resolved_number(
            context.target_snapshot.damage_reduction,
            unresolved,
        )
        base_element = BASE_ELEMENT_BY_ELEMENT[event.metadata.element]
        resistance_value = resolved_number(
            context.target_snapshot.damage_resistance.get(
                base_element,
                Resolved(0.0),
            ),
            unresolved,
        )
        modifiers = modifier_totals(
            context,
            _SUPPORTED_MODIFIER_PATHS,
            "DischargeDamageCalculator",
            unresolved,
        )
        if multiplier is not None:
            has_proficiency_ratio = any(
                item.modifier_path is CalculationNode.DISCHARGE_PROFICIENCY_MULTIPLIER
                for item in context.modifiers
            )
            proficiency_ratio = (
                modifiers[CalculationNode.DISCHARGE_PROFICIENCY_MULTIPLIER]
                if has_proficiency_ratio
                else 1.0
            )
            multiplier *= proficiency_ratio
        required = (
            effect_strength,
            historical_anomaly_bonus,
            multiplier,
            crit_rate,
            crit_damage,
            penetration_rate,
            penetration_flat,
            initial_defense,
            damage_reduction,
            resistance_value,
        )
        if unresolved or any(value is None for value in required):
            return CalculationResult(
                None,
                (),
                tuple(unresolved),
                anomaly_effect_strength_trace=record.anomaly_effect_strength_trace,
                anomaly_record_id=str(record.record_id),
            )

        assert effect_strength is not None
        assert historical_anomaly_bonus is not None
        assert multiplier is not None
        assert source_anomaly_multiplier is not None
        assert crit_rate is not None
        assert crit_damage is not None
        crit_damage += modifiers[CalculationNode.DISCHARGE_CRIT_BONUS]
        assert penetration_rate is not None
        assert penetration_flat is not None
        assert initial_defense is not None
        assert damage_reduction is not None
        assert resistance_value is not None

        base_damage = effect_strength * multiplier
        crit = calculate_discharge_crit_region(
            DischargeCritRegionInput(crit_rate, crit_damage)
        )
        discharge_bonus = calculate_discharge_damage_bonus_region(
            DischargeDamageBonusRegionInput(
                damage_bonus=modifiers[CalculationNode.DISCHARGE_DAMAGE_BONUS],
                anomaly_damage_bonus=historical_anomaly_bonus - 1.0,
            )
        )
        defense = calculate_defense_region(
            DefenseRegionInput(
                damage_dealer.level,
                initial_defense,
                modifiers[CalculationNode.ENEMY_DEFENSE_INCREASE],
                modifiers[CalculationNode.ENEMY_DEFENSE_REDUCTION],
                modifiers[CalculationNode.DAMAGE_DEFENSE_IGNORE],
                penetration_rate
                + modifiers[CalculationNode.DAMAGE_PENETRATION_RATE],
                penetration_flat
                + modifiers[CalculationNode.DAMAGE_PENETRATION_FLAT],
            )
        )
        resistance = calculate_resistance_region(
            ResistanceRegionInput(
                resistance_value,
                modifiers[CalculationNode.DAMAGE_RESISTANCE_IGNORE],
                modifiers[CalculationNode.ENEMY_RESISTANCE_REDUCTION],
            )
        )
        vulnerability = calculate_broad_vulnerability_region(
            BroadVulnerabilityRegionInput(
                is_stunned=context.target_snapshot.is_stunned,
                stun_vulnerability=modifiers[CalculationNode.ENEMY_STUN_VULNERABILITY],
                normal_vulnerability=modifiers[CalculationNode.ENEMY_NORMAL_VULNERABILITY],
                move_vulnerability=modifiers[CalculationNode.ENEMY_MOVE_VULNERABILITY],
                damage_reduction=damage_reduction + modifiers[CalculationNode.ENEMY_DAMAGE_REDUCTION],
                settlement_policy=context.vulnerability_policy,
            )
        )
        assert crit.value is not None
        assert discharge_bonus.value is not None
        assert defense.value is not None
        assert resistance.value is not None
        assert vulnerability.value is not None
        final = (
            base_damage
            * crit.value
            * discharge_bonus.value
            * defense.value
            * resistance.value
            * vulnerability.value
        )
        assert final is not None
        return CalculationResult(
            value=final,
            breakdown=(
                node_value(CalculationNode.ANOMALY_EFFECT_STRENGTH, effect_strength),
                node_value(
                    CalculationNode.ANOMALY_RECORD_PENETRATION_RATE,
                    penetration_rate,
                ),
                node_value(
                    CalculationNode.ANOMALY_RECORD_PENETRATION_FLAT,
                    penetration_flat,
                ),
                node_value(
                    CalculationNode.DISCHARGE_ORIGINAL_ANOMALY_MULTIPLIER,
                    source_anomaly_multiplier,
                ),
                node_value(
                    CalculationNode.DISCHARGE_PROFICIENCY_MULTIPLIER,
                    proficiency_ratio,
                ),
                node_value(CalculationNode.DISCHARGE_TOTAL_MULTIPLIER, multiplier),
                *(
                    (
                        node_value(
                            CalculationNode.DISCHARGE_CRIT_RATE_OVERRIDE,
                            crit_rate,
                        ),
                        node_value(
                            CalculationNode.DISCHARGE_CRIT_DAMAGE_OVERRIDE,
                            crit_damage,
                        ),
                    )
                    if crit_override
                    else ()
                ),
                node_value(CalculationNode.DAMAGE_BASE_VALUE, base_damage),
                node_value(CalculationNode.ANOMALY_CRIT_RATE, crit_rate),
                node_value(CalculationNode.ANOMALY_CRIT_DAMAGE, crit_damage),
                *crit.breakdown,
                *discharge_bonus.breakdown,
                *defense.breakdown,
                *resistance.breakdown,
                *vulnerability.breakdown,
            ),
            anomaly_effect_strength_trace=record.anomaly_effect_strength_trace,
            anomaly_record_id=str(record.record_id),
        )
