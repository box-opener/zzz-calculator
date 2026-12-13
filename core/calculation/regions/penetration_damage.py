"""Pure regions used only by penetration damage."""

from dataclasses import dataclass
from decimal import Decimal
from math import floor

from core.types import (
    CalculationNode, CharacterId, CharacterStats, InitialCharacterSnapshot, Resolved, SnapshotRule,
)

from ..nodes import CalculationNodeValue
from ..result import CalculationResult


@dataclass(frozen=True, slots=True)
class PenetrationForceInput:
    current_attack: float
    current_max_hp: float
    additional_force: float = 0.0
    initial_stats: CharacterStats | None = None

    @classmethod
    def for_source(
        cls,
        source_id: CharacterId,
        initial_snapshots: tuple[InitialCharacterSnapshot, ...],
        current_attack: float,
        current_max_hp: float,
        additional_force: float,
    ) -> "PenetrationForceInput":
        initial = next(
            (s.initial_stats for s in initial_snapshots if s.character_id == source_id),
            None,
        )
        return cls(current_attack, current_max_hp, additional_force, initial)


@dataclass(frozen=True, slots=True)
class PenetrationDamageBonusRegionInput:
    damage_bonus: float = 0.0


def _node(
    node: CalculationNode, value: float, read_rule: SnapshotRule = SnapshotRule.SETTLEMENT,
) -> CalculationNodeValue:
    return CalculationNodeValue(
        node=node,
        value=Resolved(value),
        read_rule=read_rule,
    )


def calculate_penetration_force(
    input: PenetrationForceInput,
) -> CalculationResult:
    # Only the initial ATK and HP contributions are truncated separately.
    # Combat gains and additional Force are continuous. A standalone live
    # input without an initial panel cannot be split into those components.
    initial = input.initial_stats
    attack = input.current_attack
    hp = input.current_max_hp
    base = 0
    breakdown = []
    if (initial is not None and isinstance(initial.attack, Resolved)
            and isinstance(initial.hp, Resolved)):
        atk0, hp0 = initial.attack.value, initial.hp.value
        base = floor(Decimal(str(atk0)) * 3 / 10) + floor(Decimal(str(hp0)) / 10)
        attack -= atk0
        hp -= hp0
        breakdown.extend((
            _node(CalculationNode.CHARACTER_INITIAL_ATTACK, atk0, SnapshotRule.INITIAL),
            _node(CalculationNode.CHARACTER_INITIAL_HP, hp0, SnapshotRule.INITIAL),
            _node(CalculationNode.PENETRATION_INITIAL_FORCE, base, SnapshotRule.INITIAL),
        ))
    force = base + attack * 0.30 + hp * 0.10 + input.additional_force
    breakdown.extend((
        _node(CalculationNode.CHARACTER_CURRENT_ATTACK, input.current_attack),
        _node(CalculationNode.CHARACTER_CURRENT_MAX_HP, input.current_max_hp),
    ))
    if input.additional_force != 0.0:
        breakdown.append(
            _node(CalculationNode.PENETRATION_FORCE_BONUS, input.additional_force)
        )
    breakdown.append(_node(CalculationNode.PENETRATION_FORCE, force))
    return CalculationResult(
        value=force,
        breakdown=tuple(breakdown),
    )


def calculate_penetration_damage_bonus_region(
    input: PenetrationDamageBonusRegionInput,
) -> CalculationResult:
    region = 1.0 + input.damage_bonus
    return CalculationResult(
        value=region,
        breakdown=(
            _node(CalculationNode.PENETRATION_DAMAGE_BONUS, input.damage_bonus),
            _node(CalculationNode.PENETRATION_DAMAGE_BONUS_REGION, region),
        ),
    )
