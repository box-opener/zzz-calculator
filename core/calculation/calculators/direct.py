"""First end-to-end calculator: one direct-damage event."""

from __future__ import annotations

from core.types import (
    BASE_ELEMENT_BY_ELEMENT,
    CalculationContext,
    CalculationNode,
    CalculationNodeMultiplier,
    CurrentAnomalyProficiencyValueSource,
    CurrentDefenseValueSource,
    CurrentMaxHPValueSource,
    CurrentPenetrationForceValueSource,
    InitialAttackValueSource,
    InitialCharacterSnapshot,
    CharacterId,
    CharacterSnapshot,
    DirectDamageEvent,
    SharpenedDamageEvent,
    EffectOperation,
    FixedMultiplier,
    Modifier,
    Resolvable,
    Resolved,
    SnapshotRule,
    StandardCritRule,
    Unresolved,
    UnresolvedReason,
)

from ..nodes import CalculationNodeValue
from ..regions import (
    BroadVulnerabilityRegionInput,
    CritRegionInput,
    DefenseRegionInput,
    NormalDamageBonusRegionInput,
    PenetrationForceInput,
    ResistanceRegionInput,
    SpecialIndependentRegionInput,
    calculate_broad_vulnerability_region,
    calculate_crit_region,
    calculate_defense_region,
    calculate_normal_damage_bonus_region,
    calculate_penetration_force,
    calculate_resistance_region,
    calculate_special_independent_region,
)
from ..result import CalculationResult
from .errors import InvalidCalculationContextError


_SUPPORTED_MODIFIER_PATHS = frozenset(
    {
        CalculationNode.EMBER_RATE,
        CalculationNode.EMBER_BONUS,
        CalculationNode.EMBER_STORED,
        CalculationNode.EMBER_DETONATION,
        CalculationNode.SHARP_CRIT_DAMAGE,
        CalculationNode.SHARP_DAMAGE_BONUS,
        CalculationNode.DAMAGE_NORMAL_BONUS,
        CalculationNode.DAMAGE_SPECIAL_INDEPENDENT_REGION,
        CalculationNode.ENEMY_DEFENSE_INCREASE,
        CalculationNode.ENEMY_DEFENSE_REDUCTION,
        CalculationNode.DAMAGE_DEFENSE_IGNORE,
        CalculationNode.DAMAGE_PENETRATION_RATE,
        CalculationNode.DAMAGE_PENETRATION_FLAT,
        CalculationNode.DAMAGE_RESISTANCE_IGNORE,
        CalculationNode.ENEMY_RESISTANCE_REDUCTION,
        CalculationNode.ENEMY_STUN_VULNERABILITY,
        CalculationNode.ENEMY_NORMAL_VULNERABILITY,
        CalculationNode.ENEMY_MOVE_VULNERABILITY,
        CalculationNode.ENEMY_DAMAGE_REDUCTION,
    }
)


def _node(
    node: CalculationNode,
    value: float,
    read_rule: SnapshotRule = SnapshotRule.SETTLEMENT,
) -> CalculationNodeValue:
    return CalculationNodeValue(
        node=node,
        value=Resolved(value),
        read_rule=read_rule,
    )


def _snapshot_index(
    snapshots: tuple[CharacterSnapshot, ...],
) -> dict[CharacterId, CharacterSnapshot]:
    index: dict[CharacterId, CharacterSnapshot] = {}
    for snapshot in snapshots:
        if snapshot.character_id in index:
            raise InvalidCalculationContextError(
                f"duplicate character snapshot: {snapshot.character_id}"
            )
        index[snapshot.character_id] = snapshot
    return index


def _initial_snapshot_index(
    snapshots: tuple[InitialCharacterSnapshot, ...],
) -> dict[CharacterId, InitialCharacterSnapshot]:
    index: dict[CharacterId, InitialCharacterSnapshot] = {}
    for snapshot in snapshots:
        if snapshot.character_id in index:
            raise InvalidCalculationContextError(
                f"duplicate initial character snapshot: {snapshot.character_id}"
            )
        index[snapshot.character_id] = snapshot
    return index


def _required_snapshot(
    snapshots: dict[CharacterId, CharacterSnapshot],
    character_id: CharacterId,
    role: str,
) -> CharacterSnapshot:
    try:
        return snapshots[character_id]
    except KeyError as error:
        raise InvalidCalculationContextError(
            f"missing {role} character snapshot: {character_id}"
        ) from error


def _resolved_number(
    value: Resolvable[float],
    unresolved: list[Unresolved],
) -> float | None:
    if isinstance(value, Resolved):
        return value.value
    unresolved.append(value)
    return None


def _unsupported_modifier(modifier: Modifier) -> Unresolved:
    return Unresolved(
        reason=UnresolvedReason.MISSING_SPEC_RULE,
        notes=(
            f"DirectDamageCalculator does not support {modifier.operation.value} "
            f"for {modifier.modifier_path.value} from {modifier.effect_id}"
        ),
    )


def _modifier_totals(
    context: CalculationContext,
    unresolved: list[Unresolved],
) -> dict[CalculationNode, float]:
    totals = {node: 0.0 for node in _SUPPORTED_MODIFIER_PATHS}
    for modifier in context.modifiers:
        if modifier.modifier_path not in _SUPPORTED_MODIFIER_PATHS:
            continue
        if modifier.operation is not EffectOperation.ADD:
            unresolved.append(_unsupported_modifier(modifier))
            continue
        value = _resolved_number(modifier.value, unresolved)
        if value is not None:
            totals[modifier.modifier_path] += value
    return totals


class DirectDamageCalculator:
    """Calculate one direct-damage event from pre-resolved context inputs."""

    def calculate(self, context: CalculationContext) -> CalculationResult:
        event = context.event
        if not isinstance(event, (DirectDamageEvent, SharpenedDamageEvent)):
            raise InvalidCalculationContextError(
                "DirectDamageCalculator only accepts DirectDamageEvent"
            )
        if context.battle_state_id != event.metadata.battle_state_id:
            raise InvalidCalculationContextError(
                "CalculationContext battle_state_id does not match DamageEvent"
            )
        if context.target_snapshot.enemy_id != event.metadata.target_enemy:
            raise InvalidCalculationContextError(
                "target snapshot does not match DamageEvent target"
            )

        snapshots = _snapshot_index(context.character_snapshots)
        initial_source = isinstance(
            event.base_settlement_data_source,
            InitialAttackValueSource,
        )
        base_source = (
            None
            if initial_source
            else _required_snapshot(
                snapshots,
                event.base_settlement_data_source.character_id,
                "base settlement source",
            )
        )
        damage_dealer = _required_snapshot(
            snapshots,
            event.metadata.damage_dealer,
            "damage dealer",
        )

        unresolved: list[Unresolved] = []
        if isinstance(event.crit_rule, StandardCritRule):
            crit_source = _required_snapshot(
                snapshots,
                event.crit_rule.stat_owner,
                "crit stat owner",
            )
        elif isinstance(event.crit_rule, Unresolved):
            unresolved.append(event.crit_rule)
            crit_source = None
        else:
            raise InvalidCalculationContextError(
                "direct damage only supports StandardCritRule"
            )

        base_source_breakdown: tuple[CalculationNodeValue, ...]
        if isinstance(
            event.base_settlement_data_source,
            InitialAttackValueSource,
        ):
            initial_snapshots = _initial_snapshot_index(
                context.initial_character_snapshots
            )
            initial_source_snapshot = initial_snapshots.get(
                event.base_settlement_data_source.character_id
            )
            if initial_source_snapshot is None:
                unresolved.append(
                    Unresolved(
                        reason=UnresolvedReason.MISSING_DATA,
                        notes=(
                            "missing Initial ATK panel snapshot for damage basis: "
                            f"{event.base_settlement_data_source.character_id}"
                        ),
                    )
                )
                base_value = None
                base_source_breakdown = ()
            else:
                base_value = _resolved_number(
                    initial_source_snapshot.initial_stats.attack,
                    unresolved,
                )
                base_source_breakdown = (
                    (_node(
                        CalculationNode.CHARACTER_INITIAL_ATTACK,
                        base_value,
                        SnapshotRule.INITIAL,
                    ),)
                    if base_value is not None
                    else ()
                )
        elif isinstance(
            event.base_settlement_data_source,
            CurrentAnomalyProficiencyValueSource,
        ):
            assert base_source is not None
            base_value = _resolved_number(
                base_source.settlement_stats.anomaly_proficiency,
                unresolved,
            )
            base_value_node = CalculationNode.CHARACTER_CURRENT_ANOMALY_PROFICIENCY
            base_source_breakdown = (
                (_node(base_value_node, base_value),) if base_value is not None else ()
            )
        elif isinstance(
            event.base_settlement_data_source,
            CurrentMaxHPValueSource,
        ):
            assert base_source is not None
            base_value = _resolved_number(
                base_source.settlement_stats.hp,
                unresolved,
            )
            base_value_node = CalculationNode.CHARACTER_CURRENT_MAX_HP
            base_source_breakdown = (
                (_node(base_value_node, base_value),) if base_value is not None else ()
            )
        elif isinstance(
            event.base_settlement_data_source,
            CurrentDefenseValueSource,
        ):
            assert base_source is not None
            base_value = _resolved_number(
                base_source.settlement_stats.defense,
                unresolved,
            )
            base_value_node = CalculationNode.CHARACTER_CURRENT_DEFENSE
            base_source_breakdown = (
                (_node(base_value_node, base_value),) if base_value is not None else ()
            )
        elif isinstance(
            event.base_settlement_data_source,
            CurrentPenetrationForceValueSource,
        ):
            assert base_source is not None
            current_attack = _resolved_number(
                base_source.settlement_stats.attack,
                unresolved,
            )
            current_max_hp = _resolved_number(
                base_source.settlement_stats.hp,
                unresolved,
            )
            additional_force = (
                _resolved_number(
                    event.base_settlement_data_source.additional_force,
                    unresolved,
                )
                if event.base_settlement_data_source.additional_force is not None
                else 0.0
            )
            base_value_node = CalculationNode.PENETRATION_FORCE
            if current_attack is None or current_max_hp is None or additional_force is None:
                base_value = None
                base_source_breakdown = ()
            else:
                force = calculate_penetration_force(
                    PenetrationForceInput(
                        current_attack=current_attack,
                        current_max_hp=current_max_hp,
                        additional_force=additional_force,
                    )
                )
                base_value = force.value
                base_source_breakdown = force.breakdown
        else:
            assert base_source is not None
            base_value = _resolved_number(
                base_source.settlement_stats.attack,
                unresolved,
            )
            base_value_node = CalculationNode.CHARACTER_CURRENT_ATTACK
            base_source_breakdown = (
                (_node(base_value_node, base_value),) if base_value is not None else ()
            )
        if isinstance(event.multiplier, FixedMultiplier):
            skill_multiplier = _resolved_number(event.multiplier.value, unresolved)
        elif isinstance(event.multiplier, CalculationNodeMultiplier):
            unresolved.append(
                Unresolved(
                    reason=UnresolvedReason.MISSING_SPEC_RULE,
                    notes=(
                        "DirectDamageCalculator only supports FixedMultiplier; "
                        f"received node {event.multiplier.node.value}"
                    ),
                )
            )
            skill_multiplier = None
        else:
            unresolved.append(event.multiplier)
            skill_multiplier = None

        crit_rate = (
            1.0
            if isinstance(event.crit_rule, StandardCritRule)
            and event.crit_rule.guaranteed
            else _resolved_number(crit_source.settlement_stats.crit_rate, unresolved)
            if crit_source is not None
            else None
        )
        sharpened = isinstance(event, SharpenedDamageEvent)
        crit_damage = event.sharp_crit_damage if sharpened else (
            _resolved_number(crit_source.settlement_stats.crit_damage, unresolved)
            if crit_source is not None
            else None
        )
        penetration_rate = _resolved_number(
            damage_dealer.settlement_stats.penetration_rate,
            unresolved,
        )
        penetration_flat = _resolved_number(
            damage_dealer.settlement_stats.penetration_flat,
            unresolved,
        )
        initial_defense = _resolved_number(
            context.target_snapshot.initial_defense,
            unresolved,
        )
        damage_reduction = _resolved_number(
            context.target_snapshot.damage_reduction,
            unresolved,
        )

        base_element = BASE_ELEMENT_BY_ELEMENT[event.metadata.element]
        element_damage_bonus = _resolved_number(
            damage_dealer.settlement_stats.element_damage_bonus.get(
                base_element,
                Resolved(0.0),
            ),
            unresolved,
        )
        base_resistance = _resolved_number(
            context.target_snapshot.damage_resistance.get(
                base_element,
                Resolved(0.0),
            ),
            unresolved,
        )
        modifiers = _modifier_totals(context, unresolved)

        required_values = (
            base_value,
            skill_multiplier,
            crit_rate,
            crit_damage,
            penetration_rate,
            penetration_flat,
            initial_defense,
            damage_reduction,
            element_damage_bonus,
            base_resistance,
        )
        if unresolved or any(value is None for value in required_values):
            return CalculationResult(
                value=None,
                breakdown=(),
                unresolved=tuple(unresolved),
            )

        assert base_value is not None
        assert skill_multiplier is not None
        assert crit_rate is not None
        assert crit_damage is not None
        assert penetration_rate is not None
        assert penetration_flat is not None
        assert initial_defense is not None
        assert damage_reduction is not None
        assert element_damage_bonus is not None
        assert base_resistance is not None

        base_damage = base_value * skill_multiplier
        sharp_region = 1.0
        if sharpened:
            # Only the rate above 100% rolls again. Each successful roll
            # multiplies damage, and no third roll is possible.
            sharp_cd = crit_damage + modifiers[CalculationNode.SHARP_CRIT_DAMAGE]
            first = min(1.0, max(0.0, crit_rate))
            second = min(1.0, max(0.0, crit_rate - 1.0))
            factor = (1 + first * sharp_cd) * (1 + second * sharp_cd)
            sharp_region += modifiers[CalculationNode.SHARP_DAMAGE_BONUS]
            crit = CalculationResult(value=factor, breakdown=(
                _node(CalculationNode.CHARACTER_CURRENT_CRIT_RATE, crit_rate),
                _node(CalculationNode.SHARP_CRIT_DAMAGE, sharp_cd),
                _node(CalculationNode.SHARP_CRIT_REGION, factor),
                _node(CalculationNode.SHARP_DAMAGE_REGION, sharp_region),
            ))
        else:
            crit = calculate_crit_region(
                CritRegionInput(crit_rate=crit_rate, crit_damage=crit_damage)
            )
        normal_bonus = calculate_normal_damage_bonus_region(
            NormalDamageBonusRegionInput(
                element_damage_bonus=element_damage_bonus,
                matched_damage_bonus=modifiers[CalculationNode.DAMAGE_NORMAL_BONUS],
            )
        )
        special_independent = calculate_special_independent_region(
            SpecialIndependentRegionInput(
                independent_bonus=modifiers[
                    CalculationNode.DAMAGE_SPECIAL_INDEPENDENT_REGION
                ]
            )
        )
        defense = calculate_defense_region(
            DefenseRegionInput(
                attacker_level=damage_dealer.level,
                initial_defense=initial_defense,
                defense_increase=modifiers[
                    CalculationNode.ENEMY_DEFENSE_INCREASE
                ],
                defense_reduction=modifiers[
                    CalculationNode.ENEMY_DEFENSE_REDUCTION
                ],
                defense_ignore=modifiers[CalculationNode.DAMAGE_DEFENSE_IGNORE],
                penetration_rate=(
                    penetration_rate
                    + modifiers[CalculationNode.DAMAGE_PENETRATION_RATE]
                ),
                penetration_flat=(
                    penetration_flat
                    + modifiers[CalculationNode.DAMAGE_PENETRATION_FLAT]
                ),
            )
        )
        resistance = calculate_resistance_region(
            ResistanceRegionInput(
                base_resistance=base_resistance,
                resistance_ignore=modifiers[
                    CalculationNode.DAMAGE_RESISTANCE_IGNORE
                ],
                resistance_reduction=modifiers[
                    CalculationNode.ENEMY_RESISTANCE_REDUCTION
                ],
            )
        )
        vulnerability = calculate_broad_vulnerability_region(
            BroadVulnerabilityRegionInput(
                is_stunned=context.target_snapshot.is_stunned,
                stun_vulnerability=modifiers[
                    CalculationNode.ENEMY_STUN_VULNERABILITY
                ],
                normal_vulnerability=modifiers[
                    CalculationNode.ENEMY_NORMAL_VULNERABILITY
                ],
                move_vulnerability=modifiers[
                    CalculationNode.ENEMY_MOVE_VULNERABILITY
                ],
                damage_reduction=(
                    damage_reduction
                    + modifiers[CalculationNode.ENEMY_DAMAGE_REDUCTION]
                ),
                settlement_policy=context.vulnerability_policy,
            )
        )
        final_damage = (
            base_damage
            * crit.value
            * sharp_region
            * normal_bonus.value
            * special_independent.value
            * defense.value
            * resistance.value
            * vulnerability.value
        )
        assert final_damage is not None
        ember_breakdown = ()
        if sharpened and modifiers[CalculationNode.EMBER_RATE]:
            gain = final_damage * modifiers[CalculationNode.EMBER_RATE] * (
                1 + modifiers[CalculationNode.EMBER_BONUS]
            )
            deduction = (gain * modifiers[CalculationNode.EMBER_DETONATION]
                         + modifiers[CalculationNode.EMBER_STORED])
            final_damage += deduction
            ember_breakdown = (
                _node(CalculationNode.EMBER_GAIN, gain),
                _node(CalculationNode.EMBER_DAMAGE, deduction),
            )
        base_breakdown = (
            *base_source_breakdown,
            _node(CalculationNode.DAMAGE_SKILL_MULTIPLIER, skill_multiplier),
            _node(CalculationNode.DAMAGE_BASE_VALUE, base_damage),
        )
        return CalculationResult(
            value=final_damage,
            breakdown=(
                *base_breakdown,
                *crit.breakdown,
                *normal_bonus.breakdown,
                *special_independent.breakdown,
                *defense.breakdown,
                *resistance.breakdown,
                *vulnerability.breakdown,
                *ember_breakdown,
            ),
            unresolved=(
                *crit.unresolved,
                *normal_bonus.unresolved,
                *special_independent.unresolved,
                *defense.unresolved,
                *resistance.unresolved,
                *vulnerability.unresolved,
            ),
        )
