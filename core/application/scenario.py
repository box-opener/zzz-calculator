"""Static calculation scenarios and user-selectable conditions."""

from dataclasses import dataclass
from enum import StrEnum

from core.types import BattleEventKind, CharacterId, EffectId, Element, MoveId

from .ids import RuleItemId, ScenarioConditionId, ScenarioParameterId


class ConditionResolution(StrEnum):
    STATIC = "static"
    USER_SELECTED = "user-selected"


class ParameterResolution(StrEnum):
    STATIC = "static"
    USER_SELECTED = "user-selected"


@dataclass(frozen=True, slots=True)
class ScenarioTriggerFact:
    effect_id: EffectId
    event_kind: BattleEventKind
    move_id: MoveId | None = None
    actor: CharacterId | None = None

    def __post_init__(self) -> None:
        if not str(self.effect_id):
            raise ValueError("trigger fact effect_id must not be empty")


@dataclass(frozen=True, slots=True)
class ScenarioRuleStack:
    """The stack count selected for one calculation-rule item in a scenario.

    ``CalculationRuleItem.stack_count`` remains the compiled default.  This
    value is the optional per-calculation selection and is resolved by the
    application layer after the rule item has been matched.
    """

    rule_item_id: RuleItemId
    value: int

    def __post_init__(self) -> None:
        if not str(self.rule_item_id):
            raise ValueError("scenario stack rule_item_id must not be empty")
        if self.value < 0:
            raise ValueError("scenario stack value must be non-negative")


@dataclass(frozen=True, slots=True)
class ScenarioCondition:
    condition_id: ScenarioConditionId
    label: str
    original_text: str
    resolution: ConditionResolution
    value: bool | None

    def __post_init__(self) -> None:
        if not str(self.condition_id):
            raise ValueError("condition_id must not be empty")
        if not self.label.strip():
            raise ValueError("condition label must not be empty")
        if self.resolution is ConditionResolution.STATIC and self.value is None:
            raise ValueError("static conditions must have a resolved value")


# Wind agents share one fact about the target. Each may declare it, while
# CalculationScenario still holds exactly one value for the whole team.
WIND_WEATHERED = ScenarioCondition(
    ScenarioConditionId("condition:enemy:wind-weathered"),
    "目标当前处于风化状态",
    "风化状态统一作用于风属性与浸染属性独立增伤和自动乱流。",
    ConditionResolution.USER_SELECTED,
    False,
)


INFUSION_ATTRIBUTES = {
    Element.FIRE: "火",
    Element.ICE: "冰",
    Element.ELECTRIC: "电",
    Element.PHYSICAL: "物理",
    Element.ETHER: "以太",
}
CURRENT_INFUSION = {
    element: ScenarioCondition(
        ScenarioConditionId(f"condition:enemy:infused-{element.value}"),
        f"目标当前浸染属性为{label}",
        "仅指当前风化期间的浸染属性，净化后保留的暴伤增益另计。",
        ConditionResolution.USER_SELECTED,
        False,
    )
    for element, label in INFUSION_ATTRIBUTES.items()
}


@dataclass(frozen=True, slots=True)
class ScenarioIntegerParameter:
    parameter_id: ScenarioParameterId
    label: str
    original_text: str
    resolution: ParameterResolution
    value: int | None
    minimum: int
    maximum: int | None

    def __post_init__(self) -> None:
        if not str(self.parameter_id):
            raise ValueError("parameter_id must not be empty")
        if not self.label.strip():
            raise ValueError("parameter label must not be empty")
        if self.minimum < 0:
            raise ValueError("parameter minimum must be non-negative")
        if self.maximum is not None and self.maximum < self.minimum:
            raise ValueError("parameter bounds must be ordered")
        if self.resolution is ParameterResolution.STATIC and self.value is None:
            raise ValueError("static parameters must have a resolved value")
        if self.value is not None and (
            self.value < self.minimum
            or (self.maximum is not None and self.value > self.maximum)
        ):
            raise ValueError("parameter value must be within its legal bounds")


@dataclass(frozen=True, slots=True)
class CalculationScenario:
    scenario_id: str
    current_operator: CharacterId
    conditions: tuple[ScenarioCondition, ...] = ()
    parameters: tuple[ScenarioIntegerParameter, ...] = ()
    trigger_facts: tuple[ScenarioTriggerFact, ...] = ()
    enabled_rule_item_ids: frozenset[RuleItemId] = frozenset()
    rule_stack_counts: tuple[ScenarioRuleStack, ...] = ()

    def __post_init__(self) -> None:
        if not self.scenario_id.strip():
            raise ValueError("scenario_id must not be empty")
        condition_ids = tuple(item.condition_id for item in self.conditions)
        if len(set(condition_ids)) != len(condition_ids):
            raise ValueError("scenario condition IDs must be unique")
        parameter_ids = tuple(item.parameter_id for item in self.parameters)
        if len(set(parameter_ids)) != len(parameter_ids):
            raise ValueError("scenario parameter IDs must be unique")
        trigger_effect_ids = tuple(item.effect_id for item in self.trigger_facts)
        if len(set(trigger_effect_ids)) != len(trigger_effect_ids):
            raise ValueError("scenario trigger facts must be unique per effect")
        stack_rule_ids = tuple(
            item.rule_item_id for item in self.rule_stack_counts
        )
        if len(set(stack_rule_ids)) != len(stack_rule_ids):
            raise ValueError("scenario rule stack selections must be unique")

    def selected_stack(self, rule_item_id: RuleItemId) -> int | None:
        """Return the explicit stack selection, if this scenario has one."""

        selected = next(
            (
                item.value
                for item in self.rule_stack_counts
                if item.rule_item_id == rule_item_id
            ),
            None,
        )
        return selected
