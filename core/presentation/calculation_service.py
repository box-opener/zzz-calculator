"""Translate named browser inputs into the existing application request."""

from __future__ import annotations

from .base_stats import initial_crit_conversion

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from core.application import (
    CalculationScenario,
    CharacterMatchProfile,
    CritDisplayMode,
    HistoryRecordMode,
    EnemyMatchProfile,
    MoveCalculationRequest,
    ScenarioRuleStack,
    ScenarioTriggerFact,
    assemble_build,
    calculate_move,
    compile_wengine,
    compile_drive_discs,
    stable_set_id,
)
from core.application.characters.aria.reviewed import ARIA_THIRD_CHARGE_KEYS
from core.application.characters.dialyn import DIALYN_ID
from core.application.characters.remielle import REMIELLE_ID
from core.application.characters.remielle.reviewed import phase_damage_defaults
from core.application.characters.seed import SEED_ID
from core.application.characters.definition import CharacterCalculationDefinition
from core.application.characters.templates import (
    AttributeAnomalyDamageEventTemplate,
    DamageEventTemplate,
    LuminanceFlareDamageEventTemplate,
    PolarDisorderDamageEventTemplate,
)
from core.application.characters.vivian.reviewed import (
    DIRECT_BLOSSOM_MUTATION_SOURCE_EFFECT_ID,
    MUTATION_TRIGGERED,
    PROPHECY_TICK_COUNT,
    VIVIAN_ID,
)
from core.application.characters.nekomata.reviewed import (
    NEKOMATA_C1_STUN_BACK_HIT_RULE_ID,
    NEKOMATA_ID,
)
from core.application.characters.soldier0_anby.reviewed import (
    SOLDIER0_ANBY_CANGGUANG_THIRD_WHITE_THUNDER,
    SOLDIER0_ANBY_EXTRA_ABILITY_RULE_ID,
    SOLDIER0_ANBY_ID,
    SOLDIER0_ANBY_SILVER_STAR_ACTIVE,
    SOLDIER0_ANBY_SILVER_STAR_STATE,
    SOLDIER0_ANBY_WHITE_THUNDER_ACTIVE,
    SOLDIER0_ANBY_WHITE_THUNDER_STATE,
)
from core.application.equipment.wengine_ids import (
    NEKOMATA_C1_STUN_BACK_HIT_MECHANISM,
)
from core.application.ids import (
    DamageEventSemanticId,
    MoveEntryId,
    MultiplierVariantId,
    RuleItemId,
)
from core.application.moves import (
    DamageEventTemplateRef,
    DerivedDamageEventTemplateRef,
    MoveCalculationEntry,
    MultiplierRelation,
    MultiplierVariant,
)
from core.application.rules import CalculationRuleItem, RuleEligibility
from core.application.scenario import ScenarioCondition, WIND_WEATHERED
from core.application.execution.modifiers import is_panel_modifier_path
from core.application.execution.anomaly_source_profiles import (
    FULL_GAUGE_ANOMALY_PROFILE,
)
from core.types import (
    AnomalySourceChoice,
    AnomalyRecordId,
    BattleEventKind,
    BattleStateId,
    BASE_ELEMENT_BY_ELEMENT,
    ANOMALY_ELEMENTS,
    DamageSubtype,
    DamageType,
    DamageTag,
    DamageTagFilter,
    DamageDealerIdentityFilter,
    DynamicIdentity,
    EventCreationEffect,
    EventTemplateIdFilter,
    BuildMode,
    BuildStatContribution,
    CharacterBuildDefinition,
    CharacterId,
    BuildContributionTrace,
    CharacterSnapshot,
    CharacterStats,
    LuminanceSourceChoice,
    LuminanceSourceKind,
    CalculationNode,
    NoCritRule,
    FixedMultiplier,
    EffectId,
    Element,
    EnemyId,
    EnemySnapshot,
    InitialCharacterSnapshot,
    Modifier,
    ModifierEffect,
    EffectOperation,
    Resolved,
    EventTemplateId,
    SnapshotRule,
    StateId,
    SkillGroup,
    Unresolved,
    UnresolvedReason,
    WEngineBuildInput,
    WEngineId,
    DriveDiscBuildInput,
    DriveDiscSlot,
    DriveDiscStatKey,
    DriveDiscSubstatRoll,
    EquippedDriveDisc,
)

from core.presentation.assembler import build_move_calculation_view
from core.presentation.calculation import (
    DamageEventView,
    MoveTotalsView,
    PanelSourceResultView,
)
from core.presentation.diagnostics import DiagnosticView
from core.presentation.requests import (
    CharacterBuildInput,
    EnemyInput,
    MoveCalculationViewRequest,
    SelectedTriggerInput,
)
from core.presentation.serialization import to_jsonable
from core.presentation.registry import (
    VIVIAN_DISCHARGE_SELECTION_ENTRY_ID,
    VIVIAN_PROPHECY_TICK_SELECTION_ENTRY_ID,
    equipment_capabilities_for_definition,
    compile_seed_with_resolved_partner,
    registration_for,
    normalize_weathering,
    seed_attack_teammates,
    compile_registered_definition,
    effective_character_damage_element,
    element_enables_frostbite_crit_damage,
    supported_character_registrations,
)
from core.presentation.frostbite import (
    FROSTBITE_CONDITION_PREFIX,
    FROSTBITE_RULE_PREFIX,
    frostbite_crit_damage_controls,
)
from core.presentation.base_stats import (
    character_base_stat_contributions,
    character_base_stats,
)


REMIELLE_FLARE_PARENT_TO_ENTRY = {
    "move-entry:character:1581:basic-vertical-rainbow": "move-entry:character:1581:flare:basic-vertical-rainbow",
    "move-entry:character:1581:basic-surprise": "move-entry:character:1581:flare:basic-surprise",
    "move-entry:character:1581:ultimate-chaotic-finale": "move-entry:character:1581:flare:ultimate",
    "move-entry:character:1581:special-assist-feather-dance": "move-entry:character:1581:flare:support-flower-dance",
}

NANGONGYU_VOICE_DISCHARGE_ENTRY_ID = (
    "move-entry:character:1511:core:voice-discharge"
)
NANGONGYU_VOICE_READY_CONDITION_ID = "condition:character:1511:voice-discharge-ready"
NANGONGYU_VOICE_CHANGED_CONDITION_ID = "condition:character:1511:voice-changed-mode"
NANGONGYU_ACTIVE_ANOMALY_CONDITION_ID = "condition:character:1511:target-has-active-anomaly"
NANGONGYU_VOICE_STACK_PARAMETER_ID = "parameter:character:1511:voice-stacks"


@dataclass(frozen=True, slots=True)
class _BuiltCharacterRecord:
    snapshot: CharacterSnapshot
    initial_snapshot: InitialCharacterSnapshot
    rule_items: tuple[CalculationRuleItem, ...] = ()
    scenario_conditions: tuple[ScenarioCondition, ...] = ()
    provenance: tuple[BuildContributionTrace, ...] = ()
    damage_event_templates: tuple[DamageEventTemplate, ...] = ()
    derived_damage_events: tuple[DerivedDamageEventTemplateRef, ...] = ()


def calculate_payload(
    payload: Mapping[str, Any], *, substat_increment: tuple[str, DriveDiscStatKey] | None = None,
    preview_rules: bool = False,
) -> dict[str, Any]:
    """Execute the three display modes and return one presentation response."""

    # Ignore retired detonation inputs from previously saved Sunbringer drafts.
    team = payload.get("team_character_ids")
    if isinstance(team, (list, tuple)) and "character:1601" in team:
        payload = dict(payload)
        if isinstance(payload.get("parameter_values"), Mapping):
            payload["parameter_values"] = dict(payload["parameter_values"])
            payload["parameter_values"].pop("parameter:character:1601:stored", None)
        old = tuple("rule:character:1601:" + key for key in ("stored", "detonate", "echo"))
        if isinstance(payload.get("enabled_rule_item_ids"), (list, tuple, set, frozenset)):
            payload["enabled_rule_item_ids"] = [r for r in payload["enabled_rule_item_ids"] if r not in old]
    payload = _normalize_nangongyu_discharge_conditions(payload)

    requested_move_entry_id = str(payload.get("move_entry_id", ""))
    vivian_discharge_selected = (
        requested_move_entry_id == VIVIAN_DISCHARGE_SELECTION_ENTRY_ID
    )
    vivian_prophecy_tick_selected = (
        requested_move_entry_id == VIVIAN_PROPHECY_TICK_SELECTION_ENTRY_ID
    )
    if vivian_prophecy_tick_selected:
        raw_parameters = payload.get("parameter_values", {})
        if isinstance(raw_parameters, Mapping) and raw_parameters.get(
            str(PROPHECY_TICK_COUNT)
        ) is None:
            payload = {
                **payload,
                "parameter_values": {
                    **raw_parameters,
                    str(PROPHECY_TICK_COUNT): 1,
                },
            }
    if vivian_discharge_selected:
        raw_conditions = payload.get("condition_values", {})
        if isinstance(raw_conditions, Mapping) and raw_conditions.get(
            str(MUTATION_TRIGGERED)
        ) is None:
            payload = {
                **payload,
                "condition_values": {
                    **raw_conditions,
                    str(MUTATION_TRIGGERED): True,
                },
            }

    definitions = _compile_definitions(payload)
    definitions = _apply_soldier0_anby_potential_identity(definitions, payload)
    definitions = _without_static_vivian_blossom_placeholder(definitions)
    turbulence_mode = payload.get("turbulence_mode", "auto")
    if turbulence_mode not in ("auto", "full", "remaining"):
        raise ValueError("未知的乱流触发顺序")
    if turbulence_mode != "auto":
        # Both trigger orders are valid. The Wind-second branch cannot
        # require the target to have already been Weathered.
        definitions = tuple(
            replace(d, rule_items=tuple(
                replace(rule, condition_ids=())
                if rule.rule_id in {
                    "rule:character:1561:core:wind-triggered-turbulence-candidate",
                    "rule:character:1621:turbulence",
                    "rule:character:1631:turbulence",
                }
                else rule for rule in d.rule_items
            )) if d.base_element is Element.WIND else d
            for d in definitions
        )
    endgame_scene = None
    if payload.get('endgame_selection') is not None:
        from core.presentation.endgame import resolve_selection
        endgame_scene = resolve_selection(payload['endgame_selection'], definitions)
        resolved_enemy = endgame_scene['enemy']
        if any(resolved_enemy[key] is None for key in ('initial_defense', 'stun_vulnerability_bonus')):
            raise ValueError('终局目标缺少防御或失衡倍率，请明确覆写缺失字段')
        payload = {**payload, 'enemy': resolved_enemy}
    primary = definitions[0]
    rem_flow_element = primary.base_element
    if primary.character_id == REMIELLE_ID:
        rem_elements = tuple(
            item.main_damage_event.element
            for item in primary.move_entries
            if item.main_damage_event.element is not None
        )
        if rem_elements and all(item is rem_elements[0] for item in rem_elements):
            rem_flow_element = rem_elements[0]
    view_request = _presentation_request(
        payload,
        luminance_flow_element=rem_flow_element,
        normal_source_elements=_normal_source_element_options(definitions),
        reviewed_anomaly_source_elements=_reviewed_anomaly_source_element_options(
            definitions
        ),
        nangong_polar_source_available=_nangong_polar_source_available(
            definitions,
            requested_move_entry_id,
        ),
    )
    if vivian_discharge_selected and primary.character_id != VIVIAN_ID:
        raise ValueError("Vivian Discharge selection requires Vivian as current operator")
    supplied_operator = payload.get("current_operator")
    if supplied_operator is not None and str(supplied_operator) != str(
        primary.character_id
    ):
        raise ValueError(
            "current_operator must equal primary_character_id for Direct UI"
        )
    raw_team_ids = payload.get("team_character_ids")
    if not isinstance(raw_team_ids, (list, tuple)):
        raise ValueError("team_character_ids is required")
    team_ids = tuple(CharacterId(str(item)) for item in raw_team_ids)
    if not team_ids or len(set(team_ids)) != len(team_ids):
        raise ValueError("team_character_ids must be a non-empty unique array")
    expected_team_ids = (
        primary.character_id,
        *tuple(
            CharacterId(str(item))
            for item in payload.get("supporting_character_ids", ())
        ),
    )
    if team_ids != expected_team_ids:
        raise ValueError(
            "team_character_ids must exactly equal primary plus supporting character IDs"
        )
    for character_id in team_ids:
        registration_for(character_id)
    definition_ids = {definition.character_id for definition in definitions}
    if not set(team_ids).issubset(definition_ids):
        raise ValueError("every team character must have a compiled definition")
    current_operator = CharacterId(primary.character_id)
    if current_operator not in set(team_ids):
        raise ValueError("current_operator must be a team member")

    build_records = _build_records(
        view_request.character_builds, definitions,
        current_operator=current_operator,
        enabled_rules=payload.get("enabled_rule_item_ids"),
        substat_increment=substat_increment,
    )
    definitions = _resolve_seed_core_partner(
        definitions,
        team_ids,
        build_records,
        payload.get("compile_configs", {}),
    )
    primary = definitions[0]
    additional_rule_items = tuple(
        rule for record in build_records for rule in record.rule_items
    )
    additional_scenario_conditions = tuple(
        condition
        for record in build_records
        for condition in record.scenario_conditions
    )
    if endgame_scene is not None:
        compiled_scene = endgame_scene['compiled']
        additional_rule_items += compiled_scene.rules
        additional_scenario_conditions += compiled_scene.conditions
        raw_enabled = payload.get('enabled_rule_item_ids')
        if raw_enabled is not None and any(str(r).startswith('rule:endgame:') for r in raw_enabled):
            raise ValueError('场地规则应通过当前终局选择排除，不能提交任意场地规则 ID')
        if any(str(k).startswith('condition:endgame:') for k in payload.get('condition_values', {})) or any(str(k).startswith('rule:endgame:') for k in payload.get('rule_stack_counts', {})):
            raise ValueError('场地状态应通过 endgame_selection.states 提交')
        enabled = tuple(raw_enabled) if raw_enabled is not None else tuple(
            str(r.rule_id) for r in (*tuple(r for d in definitions for r in d.rule_items), *additional_rule_items)
            if r.eligibility is not RuleEligibility.INELIGIBLE and not str(r.rule_id).startswith('rule:endgame:'))
        payload = {**payload, 'enabled_rule_item_ids': enabled + tuple(
            str(r.rule_id) for r in compiled_scene.rules
            if str(r.rule_id) not in endgame_scene['disabled'])}
    additional_damage_event_templates = tuple(
        template
        for record in build_records
        for template in record.damage_event_templates
    )
    additional_derived_damage_events = tuple(
        derived
        for record in build_records
        for derived in record.derived_damage_events
    )
    build_provenance = tuple(
        trace for record in build_records for trace in record.provenance
    )
    if vivian_discharge_selected and "enabled_rule_item_ids" not in payload:
        payload = {
            **payload,
            "enabled_rule_item_ids": tuple(
                str(rule.rule_id)
                for definition in definitions
                for rule in definition.rule_items
                if rule.eligibility is not RuleEligibility.INELIGIBLE
            )
            + tuple(
                str(rule.rule_id)
                for rule in additional_rule_items
                if rule.eligibility is not RuleEligibility.INELIGIBLE
            ),
        }
    scenario = _scenario(
        payload,
        definitions,
        current_operator,
        team_ids,
        additional_rule_items=additional_rule_items,
        additional_scenario_conditions=additional_scenario_conditions,
    )
    enemy_snapshot, enemy_profile, base_modifiers = _enemy_inputs(
        view_request.enemy,
        scenario,
    )
    if endgame_scene is not None:
        supplied = endgame_scene['enemy']['damage_resistance']
        enemy_snapshot = replace(enemy_snapshot, damage_resistance={
            element: value if BASE_ELEMENT_BY_ELEMENT[element].value in supplied else Unresolved(
                UnresolvedReason.MISSING_DATA, notes=f'终局目标未提供 {BASE_ELEMENT_BY_ELEMENT[element].value} 伤害抗性，请显式覆写')
            for element, value in enemy_snapshot.damage_resistance.items()})
    move_entry_id = (
        "move-entry:character:1331:ether-corrosion"
        if vivian_discharge_selected
        else view_request.move_entry_id
    )
    base_snapshots = tuple(item.snapshot for item in build_records)
    initial_snapshots = tuple(item.initial_snapshot for item in build_records)
    team_profiles = tuple(
        CharacterMatchProfile(
            character_id=character_id,
            role=registration_for(character_id).role,
        )
        for character_id in team_ids
    )
    executions = {}
    requests = {}
    selected_move = next(
        (item for item in primary.move_entries if str(item.entry_id) == move_entry_id),
        None,
    )
    template_by_id = {
        item.ref.template_id: item for item in primary.damage_event_templates
    }
    is_remielle_flare = bool(
        primary.character_id == REMIELLE_ID
        and selected_move is not None
        and isinstance(
            template_by_id.get(selected_move.main_damage_event.template_id),
            LuminanceFlareDamageEventTemplate,
        )
    )
    remaining_seconds = None
    if turbulence_mode != "auto" and (
        selected_move is None or selected_move.main_damage_event.damage_type != DamageType.DISORDER
        or selected_move.main_damage_event.element is None
        or not any(d.base_element == Element.WIND for d in definitions)
    ):
        raise ValueError("乱流需要非风属性的普通紊乱入口和风属性队员")
    if selected_move and selected_move.main_damage_event.damage_type == DamageType.DISORDER:
        raw_seconds = payload.get("turbulence_remaining_seconds")
        if turbulence_mode == "remaining" and raw_seconds is not None:
            if isinstance(raw_seconds, bool) or not isinstance(raw_seconds, (float, int)):
                raise ValueError("请填写乱流剩余秒数")
            remaining_seconds = float(raw_seconds)
        elif turbulence_mode != "full":
            parameter_id = selected_move.multiplier_variants[0].parameter_value_id
            if parameter_id is not None and parameter_id in payload.get("parameter_values", {}):
                parameter = next(p for p in scenario.parameters if p.parameter_id == parameter_id)
                if parameter.value is not None:
                    units = 2 if "半秒" in parameter.label + parameter.original_text else 1
                    remaining_seconds = parameter.value / units
    remielle_flare_child_entry_id = REMIELLE_FLARE_PARENT_TO_ENTRY.get(move_entry_id)
    source_choices = (
        view_request.luminance_source_slots
        if is_remielle_flare or remielle_flare_child_entry_id is not None
        else ()
    )
    for mode in (CritDisplayMode.EXPECTED,) if preview_rules else (
        CritDisplayMode.NON_CRIT,
        CritDisplayMode.EXPECTED,
        CritDisplayMode.FULL_CRIT,
    ):
        slot_executions = []
        slot_requests = []

        def make_request(request_entry_id: str, choice):
            return MoveCalculationRequest(
                definition=primary,
                supporting_definitions=definitions[1:],
                move_entry_id=MoveEntryId(request_entry_id),
                turbulence_remaining_seconds=remaining_seconds,
                scenario=scenario,
                battle_state_id=BattleStateId(
                    str(payload.get("battle_state_id", "battle:ui"))
                ),
                battle_time=float(payload.get("battle_time", 0.0)),
                base_character_snapshots=base_snapshots,
                initial_character_snapshots=initial_snapshots,
                target_snapshot=enemy_snapshot,
                team_profiles=team_profiles,
                target_profile=enemy_profile,
                additional_rule_items=additional_rule_items,
                additional_damage_event_templates=additional_damage_event_templates,
                additional_derived_damage_events=additional_derived_damage_events,
                additional_scenario_conditions=additional_scenario_conditions,
                base_calculation_modifiers=base_modifiers,
                history_record_mode=HistoryRecordMode.STATIC_SINGLE_CHARACTER,
                luminance_source_choice=choice,
                polarity_anomaly_source_choice=(
                    view_request.polarity_anomaly_source_choice
                ),
                burnice_anomaly_source_choice=(
                    view_request.burnice_anomaly_source_choice
                ),
                grace_anomaly_source_choice=(
                    view_request.grace_anomaly_source_choice
                ),
                discharge_anomaly_source_choice=(
                    view_request.discharge_anomaly_source_choice
                ),
                crit_display_mode=mode,
            )

        if remielle_flare_child_entry_id is not None and source_choices:
            parent_request = make_request(move_entry_id, None)
            parent_execution = calculate_move(parent_request)
            slot_requests.append(parent_request)
            slot_executions.append(parent_execution)
            parent_semantic_id = str(selected_move.main_damage_event.semantic_id)
            hit_source_present = any(
                str(event.semantic_id) == parent_semantic_id
                for event in parent_execution.output.events
            )
            if hit_source_present:
                for choice in source_choices:
                    child_request = make_request(remielle_flare_child_entry_id, choice)
                    slot_requests.append(child_request)
                    slot_executions.append(calculate_move(child_request))
        else:
            request_entry_id = move_entry_id
            choices = source_choices if is_remielle_flare else (None,)
            if not choices:
                choices = (None,)
            for choice in choices:
                request = make_request(request_entry_id, choice)
                slot_requests.append(request)
                slot_executions.append(calculate_move(request))
        if preview_rules:
            from .rule_preview import preview_move_rules
            return preview_move_rules(
                slot_requests, slot_executions,
                initial_builds=lambda enabled: _build_records(
                    view_request.character_builds, definitions,
                    current_operator=current_operator, enabled_rules=enabled,
                ),
                scene_controls=endgame_scene["compiled"].controls if endgame_scene else (),
            )
        requests[mode] = slot_requests[0]
        executions[mode] = _merge_source_slot_executions(
            slot_executions,
            move_entry_id=MoveEntryId(move_entry_id),
            crit_display_mode=mode,
        )
    if turbulence_mode != "auto" and not executions[CritDisplayMode.EXPECTED].turbulence_candidates:
        raise ValueError("未生成乱流，请检查风属性角色的乱流规则与异常记录")
    source_labels = {
        str(rule.rule_id): rule.display_name
        for definition in definitions
        for rule in definition.rule_items
    }
    source_labels.update(
        {str(rule.rule_id): rule.display_name for rule in additional_rule_items}
    )
    source_labels.update(
        {
            str(effect.rule.effect_id): effect.rule.source.label
            for definition in definitions
            for rule in definition.rule_items
            for effect in rule.effects
        }
    )
    source_labels.update(
        {
            str(effect.rule.effect_id): effect.rule.source.label
            for rule in additional_rule_items
            for effect in rule.effects
        }
    )
    source_types = {
        str(rule.rule_id): rule.source.source_type.value
        for definition in definitions
        for rule in definition.rule_items
    }
    source_types.update(
        {
            str(rule.rule_id): rule.source.source_type.value
            for rule in additional_rule_items
        }
    )
    source_types.update(
        {
            str(effect.rule.effect_id): effect.rule.source.source_type.value
            for definition in definitions
            for rule in definition.rule_items
            for effect in rule.effects
        }
    )
    source_types.update(
        {
            str(effect.rule.effect_id): effect.rule.source.source_type.value
            for rule in additional_rule_items
            for effect in rule.effects
        }
    )
    source_owners = {
        str(effect.rule.effect_id): str(effect.rule.owner)
        for definition in definitions
        for rule in definition.rule_items
        for effect in rule.effects
        if effect.rule.owner is not None
    }
    source_owners.update(
        {
            str(effect.rule.effect_id): str(effect.rule.owner)
            for rule in additional_rule_items
            for effect in rule.effects
            if effect.rule.owner is not None
        }
    )
    panel_source_results = _vivian_panel_source_results(
        definitions=definitions,
        requests=requests,
        executions=executions,
        source_labels=source_labels,
        source_types=source_types,
        source_owners=source_owners,
    )
    selected_entry = next(
        (
            item
            for item in primary.move_entries
            if str(item.entry_id) == move_entry_id
        ),
        None,
    )
    view = build_move_calculation_view(
        executions,
        source_labels,
        build_provenance=build_provenance,
        source_types=source_types,
        source_owners=source_owners,
        selected_entry_diagnostics=(
            tuple(
                item for item in selected_entry.diagnostics if not item.blocking
            )
            if selected_entry is not None
            else ()
        ),
    )
    if vivian_discharge_selected:
        vivian_source_result = next(
            (
                item
                for item in panel_source_results
                if item.source_character_id == str(VIVIAN_ID)
            ),
            None,
        )
        if vivian_source_result is None:
            raise ValueError(
                "Vivian Discharge source result is unavailable for her current panel"
            )
        view = replace(
            view,
            move_entry_id=VIVIAN_DISCHARGE_SELECTION_ENTRY_ID,
            events=vivian_source_result.events,
            totals=vivian_source_result.totals,
            diagnostics=_unique_view_diagnostics(
                (*view.diagnostics, *vivian_source_result.diagnostics)
            ),
        )
    result = to_jsonable(replace(view, panel_source_results=panel_source_results))
    if endgame_scene is not None:
        result['scenario_provenance'] = endgame_scene['provenance']
    return result


def _normalize_nangongyu_discharge_conditions(
    payload: Mapping[str, Any],
) -> Mapping[str, Any]:
    """Keep impossible voice-mode/proc selections local to this query."""

    if (
        str(payload.get("primary_character_id", "")) != "character:1511"
        or str(payload.get("move_entry_id", ""))
        != NANGONGYU_VOICE_DISCHARGE_ENTRY_ID
    ):
        return payload
    raw_conditions = payload.get("condition_values", {})
    if not isinstance(raw_conditions, Mapping):
        return payload
    conditions = dict(raw_conditions)
    changed_mode_selected = conditions.get(NANGONGYU_VOICE_CHANGED_CONDITION_ID) is True
    raw_configs = payload.get("compile_configs", {})
    primary_config = (
        raw_configs.get("character:1511", {})
        if isinstance(raw_configs, Mapping)
        else {}
    )
    cinema_level = (
        primary_config.get("cinema_level", 0)
        if isinstance(primary_config, Mapping)
        else 0
    )
    enemy = payload.get("enemy", {})
    is_stunned = enemy.get("is_stunned") is True if isinstance(enemy, Mapping) else False
    ready_selected = conditions.get(NANGONGYU_VOICE_READY_CONDITION_ID) is True
    raw_enabled_rules = payload.get("enabled_rule_item_ids")
    if ready_selected and isinstance(raw_enabled_rules, (list, tuple, set, frozenset)):
        required_rule_id = (
            "rule:character:1511:cinema6:changed-voice-discharge"
            if changed_mode_selected
            else "rule:character:1511:core:voice-discharge"
        )
        if required_rule_id not in {str(item) for item in raw_enabled_rules}:
            # The disabled-guard rule is optional too, so it cannot be the sole
            # protection against treating a rule-disabled selection as complete.
            conditions[NANGONGYU_VOICE_READY_CONDITION_ID] = None
            ready_selected = False
    if changed_mode_selected:
        if isinstance(cinema_level, int) and not isinstance(cinema_level, bool) and cinema_level < 6:
            # Cinema 6 is a static lock. Leave its static condition untouched
            # and block this selected query through the existing entry gate.
            conditions.pop(NANGONGYU_VOICE_CHANGED_CONDITION_ID, None)
            conditions[NANGONGYU_VOICE_READY_CONDITION_ID] = None
        elif not is_stunned and ready_selected:
            # Changed Voice clears when the enemy enters Stun. Do not reinterpret
            # a contradictory selected proc as normal Voice.
            conditions[NANGONGYU_VOICE_READY_CONDITION_ID] = None
    elif ready_selected and is_stunned:
        raw_parameters = payload.get("parameter_values", {})
        raw_stacks = (
            raw_parameters.get(NANGONGYU_VOICE_STACK_PARAMETER_ID, 4)
            if isinstance(raw_parameters, Mapping)
            else 4
        )
        if (
            isinstance(raw_stacks, int)
            and not isinstance(raw_stacks, bool)
            and raw_stacks < 4
        ):
            # Normal Voice is available at four layers on a stunned target,
            # or at one to four layers after leaving Stun.
            conditions[NANGONGYU_VOICE_READY_CONDITION_ID] = None
    if conditions == dict(raw_conditions):
        return payload
    normalized = dict(payload)
    normalized["condition_values"] = conditions
    return normalized


def _nested_effect_filters(filters):
    for item in filters:
        yield item
        nested = getattr(item, "filters", ())
        if nested:
            yield from _nested_effect_filters(nested)


def _nangong_polar_source_available(
    definitions: tuple[CharacterCalculationDefinition, ...],
    move_entry_id: str,
) -> bool:
    """Return whether this compiled team's Polar rules can match the selected direct hit."""

    if not any(str(item.character_id) == "character:1511" for item in definitions):
        return False
    primary = definitions[0]
    entry = next(
        (item for item in primary.move_entries if str(item.entry_id) == move_entry_id),
        None,
    )
    if entry is None or entry.main_damage_event.damage_type is not DamageType.DIRECT:
        return False
    polar_template_ids = {
        item.ref.template_id
        for definition in definitions
        for item in definition.damage_event_templates
        if isinstance(item, PolarDisorderDamageEventTemplate)
    }
    if not polar_template_ids:
        return False
    is_current_operator_chain = (
        DamageTag.CHAIN_ATTACK in entry.damage_tags
        and entry.main_damage_event.damage_type is DamageType.DIRECT
    )
    for definition in definitions:
        for rule in definition.rule_items:
            for effect in rule.effects:
                if not isinstance(effect, EventCreationEffect):
                    continue
                if effect.result.event_template_id not in polar_template_ids:
                    continue
                filters = tuple(_nested_effect_filters(effect.rule.filters))
                if any(
                    isinstance(item, EventTemplateIdFilter)
                    and item.template_id == entry.main_damage_event.template_id
                    for item in filters
                ):
                    return True
                if is_current_operator_chain and any(
                    isinstance(item, DamageTagFilter)
                    and item.damage_tag is DamageTag.CHAIN_ATTACK
                    for item in filters
                ) and any(
                    isinstance(item, DamageDealerIdentityFilter)
                    and item.identity is DynamicIdentity.CURRENT_OPERATOR
                    for item in filters
                ):
                    return True
    return False


def _merge_source_slot_executions(executions, *, move_entry_id, crit_display_mode):
    """Combine independently calculated Remielle source slots for one Flare."""

    if not executions:
        raise ValueError("source-slot execution list must not be empty")
    first = executions[0]
    events = tuple(
        event
        for execution in executions
        for event in execution.output.events
    )
    diagnostics = []
    seen_diagnostics = set()
    for execution in executions:
        for diagnostic in execution.output.diagnostics:
            key = (
                str(diagnostic.diagnostic_id),
                diagnostic.message,
                diagnostic.blocking,
            )
            if key not in seen_diagnostics:
                seen_diagnostics.add(key)
                diagnostics.append(diagnostic)
    known_totals = tuple(
        execution.output.known_total
        for execution in executions
        if execution.output.known_total is not None
    )
    no_sources = not events and all(item.output.complete for item in executions)
    known_total = 0.0 if no_sources else sum(known_totals) if known_totals else None
    output = replace(
        first.output,
        move_entry_id=move_entry_id,
        crit_display_mode=crit_display_mode,
        events=events,
        known_total=known_total,
        complete=all(item.output.complete for item in executions),
        diagnostics=tuple(diagnostics),
    )
    traces = tuple(
        trace
        for execution in executions
        for trace in execution.event_traces
    )
    return replace(first, output=output, event_traces=traces)


def _without_static_vivian_blossom_placeholder(
    definitions: tuple[CharacterCalculationDefinition, ...],
) -> tuple[CharacterCalculationDefinition, ...]:
    """Keep the browser's separate panel-source model from blocking a known hit.

    The application compiler retains its unresolved child for callers that own
    an explicit historical AnomalyRecord. The browser request instead returns
    per-active-panel source calculations, so that single placeholder is not a
    source of its formal move total.
    """

    updated = []
    for definition in definitions:
        if definition.character_id != VIVIAN_ID:
            updated.append(definition)
            continue
        rules = tuple(
            replace(
                rule,
                effects=tuple(
                    effect
                    for effect in rule.effects
                    if effect.rule.effect_id
                    != DIRECT_BLOSSOM_MUTATION_SOURCE_EFFECT_ID
                ),
            )
            for rule in definition.rule_items
        )
        updated.append(replace(definition, rule_items=rules))
    return tuple(updated)


def _vivian_panel_source_results(
    *,
    definitions: tuple[CharacterCalculationDefinition, ...],
    requests: Mapping[CritDisplayMode, MoveCalculationRequest],
    executions: Mapping[CritDisplayMode, object],
    source_labels: dict[str, str],
    source_types: dict[str, str],
    source_owners: dict[str, str],
) -> tuple[PanelSourceResultView, ...]:
    """Show Vivian mutation results for each active member's own static source.

    Each source is evaluated in a separate calculation using the formal current
    panels already settled for the selected request. These source results are
    presented beside, never added to, the selected move's battle total.
    """

    if not any(item.character_id == VIVIAN_ID for item in definitions):
        return ()

    expected_execution = executions[CritDisplayMode.EXPECTED]
    settled_snapshots = expected_execution.resolved_character_snapshots
    stripped_definitions = tuple(_without_panel_effects(item) for item in definitions)
    base_request = requests[CritDisplayMode.EXPECTED]
    stripped_build_rules = tuple(
        _without_panel_effects_from_rule(item)
        for item in base_request.additional_rule_items
    )
    result_views: list[PanelSourceResultView] = []
    scenario = base_request.scenario
    enabled_rule_ids = {str(item) for item in scenario.enabled_rule_item_ids}
    mutation_condition = next(
        (
            item.value
            for item in scenario.conditions
            if str(item.condition_id) == "condition:vivian:mutation-triggered"
        ),
        None,
    )
    c6_count = next(
        (
            item.value
            for item in scenario.parameters
            if str(item.parameter_id) == "parameter:vivian:cinema6-feather-count"
        ),
        None,
    )
    vivian_definition = next(
        item for item in definitions if item.character_id == VIVIAN_ID
    )
    vivian_rule_items = {str(item.rule_id): item for item in vivian_definition.rule_items}

    for source_definition in definitions:
        registration = registration_for(source_definition.character_id)
        source_entries = _panel_source_entries(source_definition)
        if not source_entries:
            source_element = registration.base_element
            unsupported_diagnostic = (
                None
                if source_element in _FULL_GAUGE_ANOMALY_PROFILE
                else DiagnosticView(
                    diagnostic_id=f"vivian-panel-source:{source_definition.character_id}:{source_element.value}",
                    kind="missing-data",
                    message=(
                        "This active character's element has no supported static "
                        f"attribute-anomaly source: {source_element.value}."
                    ),
                    blocking=True,
                    original_text="The result uses one static full-gauge source from this active character's current panel.",
                )
            )
            specs = ((source_element, None, source_definition, unsupported_diagnostic),)
        else:
            specs = tuple(
                (element, entry, source_definition, None)
                for element, entry, source_definition in source_entries
            )

        for source_element, source_entry, probe_definition, source_data_diagnostic in specs:
            mutation_element_suffix = _VIVIAN_MUTATION_ELEMENT_RULE_SUFFIX.get(
                source_element
            )
            core_rule_id = (
                f"rule:character:1331:core:anomaly-mutation:{mutation_element_suffix}"
                if mutation_element_suffix is not None
                else ""
            )
            c6_rule_id = (
                f"rule:character:1331:cinema6:max-feather-mutation:{mutation_element_suffix}"
                if mutation_element_suffix is not None
                else ""
            )
            core_rule = vivian_rule_items.get(core_rule_id)
            c6_rule = vivian_rule_items.get(c6_rule_id)
            core_enabled = bool(
                core_rule is not None
                and core_rule.eligibility is not RuleEligibility.INELIGIBLE
                and core_rule_id in enabled_rule_ids
            )
            c6_enabled = bool(
                c6_rule is not None
                and c6_rule.eligibility is not RuleEligibility.INELIGIBLE
                and c6_rule_id in enabled_rule_ids
            )
            core_expected = core_enabled and mutation_condition is True
            c6_expected = c6_enabled and c6_count is not None and c6_count > 0
            unresolved_activation = (
                (core_enabled and mutation_condition is None)
                or (c6_enabled and c6_count is None)
            )
            expected_event = core_expected or c6_expected or unresolved_activation

            if not expected_event:
                result_views.append(
                    PanelSourceResultView(
                        source_character_id=str(source_definition.character_id),
                        source_character_name=registration.catalog.display_name,
                        element=source_element.value,
                        events=(),
                        totals=_panel_source_totals((), zero=True),
                    )
                )
                continue

            if source_data_diagnostic is not None:
                totals = _panel_source_totals((), diagnostics=(source_data_diagnostic,))
                result_views.append(
                    PanelSourceResultView(
                        source_character_id=str(source_definition.character_id),
                        source_character_name=registration.catalog.display_name,
                        element=source_element.value,
                        events=(),
                        totals=totals,
                        diagnostics=(source_data_diagnostic,),
                    )
                )
                continue

            if source_entry is None:
                synthetic = _synthetic_panel_source_entry(
                    source_definition.character_id,
                    source_element,
                )
                if synthetic is None:
                    diagnostic = DiagnosticView(
                        diagnostic_id=f"vivian-panel-source:{source_definition.character_id}:{source_element.value}",
                        kind="missing-data",
                        message=(
                            f"No static full-gauge anomaly multiplier is available for {source_element.value}; "
                            "this source result cannot be calculated."
                        ),
                        blocking=True,
                        original_text="The result uses one static full-gauge source from this active character's current panel.",
                    )
                    result_views.append(
                        PanelSourceResultView(
                            source_character_id=str(source_definition.character_id),
                            source_character_name=registration.catalog.display_name,
                            element=source_element.value,
                            events=(),
                            totals=_panel_source_totals((), diagnostics=(diagnostic,)),
                            diagnostics=(diagnostic,),
                        )
                    )
                    continue
                synthetic_entry, synthetic_template = synthetic
                probe_definition = replace(
                    source_definition,
                    move_entries=(*source_definition.move_entries, synthetic_entry),
                    damage_event_templates=(
                        *source_definition.damage_event_templates,
                        synthetic_template,
                    ),
                )
                source_entry = synthetic_entry
            elif source_definition is not probe_definition:
                probe_definition = source_definition

            stripped_probe = _without_panel_effects(probe_definition)
            supporting = tuple(
                _without_panel_effects(item)
                for item in definitions
                if item.character_id != source_definition.character_id
            )
            source_executions = {}
            for mode, original_request in requests.items():
                source_executions[mode] = calculate_move(
                    replace(
                        original_request,
                        definition=stripped_probe,
                        supporting_definitions=supporting,
                        move_entry_id=source_entry.entry_id,
                        base_character_snapshots=settled_snapshots,
                        additional_rule_items=stripped_build_rules,
                    )
                )

            source_view = build_move_calculation_view(
                source_executions,
                source_labels,
                source_types=source_types,
                source_owners=source_owners,
            )
            mutation_events = tuple(
                event
                for event in source_view.events
                if event.damage_subtype == "discharge"
            )
            source_diagnostics: tuple[DiagnosticView, ...] = ()
            if not mutation_events:
                source_diagnostics = _unique_view_diagnostics(
                    (
                        *source_view.diagnostics,
                        DiagnosticView(
                            diagnostic_id=f"vivian-panel-source:{source_definition.character_id}:{source_element.value}:discharge-missing",
                            kind="missing-data",
                            message=(
                                "A Vivian mutation result was selected for this source, "
                                "but no discharge event was produced; inspect the source-rule trace."
                            ),
                            blocking=True,
                            original_text=(
                                core_rule.original_text if core_expected and core_rule is not None
                                else c6_rule.original_text if c6_rule is not None
                                else None
                            ),
                        ),
                    )
                )
                totals = _panel_source_totals((), diagnostics=source_diagnostics)
            else:
                source_diagnostics = _unique_view_diagnostics(source_view.diagnostics)
                totals = _panel_source_totals(
                    mutation_events,
                    diagnostics=source_diagnostics,
                )

            result_views.append(
                PanelSourceResultView(
                    source_character_id=str(source_definition.character_id),
                    source_character_name=registration.catalog.display_name,
                    element=source_element.value,
                    events=mutation_events,
                    totals=totals,
                    diagnostics=source_diagnostics,
                )
            )
    return tuple(result_views)


_FULL_GAUGE_ANOMALY_PROFILE = FULL_GAUGE_ANOMALY_PROFILE

_VIVIAN_MUTATION_ELEMENT_RULE_SUFFIX = {
    Element.ETHER: "ether",
    Element.XUANMO: "ether:xuanmo",
    Element.ELECTRIC: "electric",
    Element.FIRE: "fire",
    Element.PHYSICAL: "physical",
    Element.LINREN: "physical:linren",
    Element.ICE: "ice",
    Element.LIESHUANG: "ice:lieshuang",
    Element.WIND: "wind",
}


def _panel_source_entries(definition):
    templates = {item.ref.template_id: item for item in definition.damage_event_templates}
    entries: dict[Element, object] = {}
    for entry in definition.move_entries:
        template = templates.get(entry.main_damage_event.template_id)
        if isinstance(template, AttributeAnomalyDamageEventTemplate):
            entries.setdefault(template.element, entry)
    if entries:
        return tuple((element, entry, definition) for element, entry in entries.items())
    return ()


def _synthetic_panel_source_entry(character_id: CharacterId, element: Element):
    profile = _FULL_GAUGE_ANOMALY_PROFILE.get(element)
    if profile is None:
        return None
    multiplier, source_repeat_count = profile
    repeat_count = source_repeat_count if source_repeat_count > 1 else None
    suffix = f"{character_id}:{element.value}"
    template_id = EventTemplateId(f"template:panel-source:{suffix}")
    semantic_id = DamageEventSemanticId(f"event:panel-source:{suffix}")
    record_id = AnomalyRecordId(f"anomaly:panel-source:{suffix}")
    ref = DamageEventTemplateRef(
        template_id=template_id,
        semantic_id=semantic_id,
        label=f"当前面板满异常来源（{element.value}）",
        damage_type=DamageType.ANOMALY,
        damage_subtype=DamageSubtype.ATTRIBUTE_ANOMALY,
        element=element,
    )
    template = AttributeAnomalyDamageEventTemplate(
        ref=ref,
        damage_dealer=character_id,
        element=element,
        anomaly_triggerer=character_id,
        history_record_source=record_id,
        crit_rule=NoCritRule(),
        move_id=None,
    )
    entry = MoveCalculationEntry(
        entry_id=MoveEntryId(f"move-entry:panel-source:{suffix}"),
        character_id=character_id,
        move_id=None,
        display_name=f"当前面板满异常来源（{element.value}）",
        original_text="按静态单人100%积蓄假设，从该上场角色已结算面板创建一份来源记录。",
        skill_group=None,
        damage_tags=frozenset(),
        multiplier_relation=(
            MultiplierRelation.UNIT_REPEAT
            if repeat_count is not None
            else MultiplierRelation.COMPLETE
        ),
        multiplier_variants=(
            MultiplierVariant(
                variant_id=MultiplierVariantId(f"variant:panel-source:{suffix}"),
                label=(
                    "每跳异常倍率（满异常持续周期）"
                    if repeat_count is not None
                    else "单次满异常倍率"
                ),
                parameter_name=(
                    "异常单跳倍率" if repeat_count is not None else "满异常倍率"
                ),
                multiplier=FixedMultiplier(Resolved(multiplier)),
                repeat_count=repeat_count,
            ),
        ),
        main_damage_event=ref,
    )
    return entry, template


def _panel_source_totals(
    events: tuple[DamageEventView, ...],
    *,
    zero: bool = False,
    diagnostics: tuple[DiagnosticView, ...] = (),
) -> dict[str, MoveTotalsView]:
    totals: dict[str, MoveTotalsView] = {}
    for mode in CritDisplayMode:
        event_modes = tuple(item.modes[mode.value] for item in events)
        known_values = tuple(
            item.known_value for item in event_modes if item.known_value is not None
        )
        event_diagnostics = _unique_view_diagnostics(
            (
                *diagnostics,
                *(diagnostic for item in event_modes for diagnostic in item.diagnostics),
            )
        )
        totals[mode.value] = MoveTotalsView(
            value=0.0 if zero else sum(known_values) if known_values else None,
            complete=(
                zero
                or (
                    bool(event_modes)
                    and len(known_values) == len(event_modes)
                    and all(item.status == "calculated" for item in event_modes)
                    and not any(item.blocking for item in event_diagnostics)
                )
            ),
            diagnostics=event_diagnostics,
        )
    return totals


def _without_panel_effects(
    definition: CharacterCalculationDefinition,
) -> CharacterCalculationDefinition:
    return replace(
        definition,
        rule_items=tuple(
            _without_panel_effects_from_rule(item)
            for item in definition.rule_items
        ),
    )


def _without_panel_effects_from_rule(rule: CalculationRuleItem) -> CalculationRuleItem:
    return replace(
        rule,
        effects=tuple(
            effect
            for effect in rule.effects
            if not (
                isinstance(effect, ModifierEffect)
                and is_panel_modifier_path(effect.result.modifier_path)
            )
        ),
    )


def _unique_view_diagnostics(items):
    seen = set()
    result = []
    for item in items:
        identity = (item.message, item.blocking)
        if identity not in seen:
            seen.add(identity)
            result.append(item)
    return tuple(result)


def _compile_definitions(
    payload: Mapping[str, Any]
) -> tuple[CharacterCalculationDefinition, ...]:
    primary_id = str(payload.get("primary_character_id", ""))
    if not primary_id:
        raise ValueError("primary_character_id is required")
    supporting = tuple(
        str(item) for item in payload.get("supporting_character_ids", ())
    )
    ids = (primary_id, *supporting)
    if len(set(ids)) != len(ids):
        raise ValueError("primary and supporting character IDs must be unique")
    raw_formation_ids = payload.get("formation_character_ids")
    formation_ids = None
    if raw_formation_ids is not None:
        if not isinstance(raw_formation_ids, (list, tuple)):
            raise ValueError("formation_character_ids must be an ordered array")
        formation_ids = tuple(str(item) for item in raw_formation_ids)
        if len(set(formation_ids)) != len(formation_ids) or set(formation_ids) != set(ids):
            raise ValueError(
                "formation_character_ids must contain each active teammate exactly once"
            )
    configs = payload.get("compile_configs", {})
    if not isinstance(configs, Mapping):
        raise ValueError("compile_configs must be an object")
    definitions = []
    for character_id in ids:
        config = configs.get(character_id, {})
        if not isinstance(config, Mapping):
            raise ValueError(f"compile config must be an object: {character_id}")
        compile_values = dict(config)
        if character_id in {"character:1621", "character:1661"}:
            builds = payload.get("character_builds", {})
            build = builds.get(character_id, {}) if isinstance(builds, Mapping) else {}
            if isinstance(build, Mapping):
                compile_values["character_level"] = build.get("level", 60)
        if character_id in {str(DIALYN_ID), str(REMIELLE_ID)}:
            compile_values["formation_character_ids"] = formation_ids
        definitions.append(
            compile_registered_definition(
                character_id,
                compile_values,
                ids,
                strict=False,
            )
        )
    primary_definition = definitions[0]
    frostbite_element = effective_character_damage_element(primary_definition)
    if any(
        element_enables_frostbite_crit_damage(
            effective_character_damage_element(definition)
        )
        for definition in definitions
    ):
        frostbite_condition, frostbite_rule = frostbite_crit_damage_controls(
            primary_definition.character_id,
            frostbite_element,
        )
        definitions[0] = replace(
            primary_definition,
            rule_items=(*primary_definition.rule_items, frostbite_rule),
            scenario_conditions=(
                *primary_definition.scenario_conditions,
                frostbite_condition,
            ),
        )
    return tuple(definitions)


def _apply_soldier0_anby_potential_identity(
    definitions: tuple[CharacterCalculationDefinition, ...],
    payload: Mapping[str, Any],
) -> tuple[CharacterCalculationDefinition, ...]:
    """Apply Potential 1's Chain/Ultimate identity only for the active rule selection."""

    if not definitions or definitions[0].character_id != SOLDIER0_ANBY_ID:
        return definitions
    configs = payload.get("compile_configs", {})
    config = configs.get(str(SOLDIER0_ANBY_ID), {}) if isinstance(configs, Mapping) else {}
    if not isinstance(config, Mapping):
        return definitions
    potential_level = config.get("potential_level", 0)
    if isinstance(potential_level, bool) or not isinstance(potential_level, int):
        return definitions
    if potential_level < 1 or "enabled_rule_item_ids" not in payload:
        return definitions
    requested_rules = payload.get("enabled_rule_item_ids")
    if requested_rules is None:
        additional_ability_enabled = True
    elif isinstance(requested_rules, (list, tuple, set, frozenset)):
        additional_ability_enabled = str(SOLDIER0_ANBY_EXTRA_ABILITY_RULE_ID) in {
            str(item) for item in requested_rules
        }
    else:
        return definitions
    if not additional_ability_enabled:
        return definitions

    primary = definitions[0]
    extra = next(
        (
            item
            for item in primary.rule_items
            if item.rule_id == SOLDIER0_ANBY_EXTRA_ABILITY_RULE_ID
        ),
        None,
    )
    if extra is None or extra.eligibility is RuleEligibility.INELIGIBLE:
        return definitions

    ref_updates = {}
    updated_entries = []
    for entry in primary.move_entries:
        if entry.skill_group not in {SkillGroup.CHAIN_ATTACK, SkillGroup.ULTIMATE}:
            updated_entries.append(entry)
            continue
        tags = entry.damage_tags | frozenset({DamageTag.FOLLOW_UP_ATTACK})
        ref = replace(entry.main_damage_event, damage_tags=tags)
        ref_updates[ref.template_id] = ref
        updated_entries.append(
            replace(entry, damage_tags=tags, main_damage_event=ref)
        )
    if not ref_updates:
        return definitions
    templates = tuple(
        replace(template, ref=ref_updates[template.ref.template_id])
        if template.ref.template_id in ref_updates
        else template
        for template in primary.damage_event_templates
    )
    updated = replace(
        primary,
        move_entries=tuple(updated_entries),
        damage_event_templates=templates,
    )
    return (updated, *definitions[1:])


def _normal_source_element_options(definitions):
    result: dict[str, tuple[Element, ...]] = {}
    for definition in definitions:
        elements = {
            item.element
            for item in definition.damage_event_templates
            if isinstance(item, AttributeAnomalyDamageEventTemplate)
            and item.element in ANOMALY_ELEMENTS
        }
        if not elements and definition.base_element in ANOMALY_ELEMENTS:
            elements.add(definition.base_element)
        result[str(definition.character_id)] = tuple(
            sorted(elements, key=lambda item: item.value)
        )
    return result


def _resolve_seed_core_partner(
    definitions: tuple[CharacterCalculationDefinition, ...],
    team_ids: tuple[CharacterId, ...],
    build_records: tuple[_BuiltCharacterRecord, ...],
    raw_compile_configs: Any,
) -> tuple[CharacterCalculationDefinition, ...]:
    """Resolve Seed's Core recipient from the other Attack agents' Initial ATK.

    This deliberately runs after panel assembly and reads only Initial snapshots.
    Ties resolve to the lowest numeric character ID, independent of team order.
    If a candidate panel is missing, the first-pass placeholder remains in place.
    """

    seed_index = next(
        (index for index, item in enumerate(definitions) if item.character_id == SEED_ID),
        None,
    )
    if seed_index is None:
        return definitions
    candidates = seed_attack_teammates(team_ids)
    if len(candidates) <= 1:
        return definitions

    initial_by_id = {
        record.initial_snapshot.character_id: record.initial_snapshot
        for record in build_records
    }
    attack_values = []
    for character_id in candidates:
        snapshot = initial_by_id.get(character_id)
        attack = None if snapshot is None else snapshot.initial_stats.attack
        if not isinstance(attack, Resolved):
            return definitions
        attack_values.append((character_id, float(attack.value)))

    maximum = max(value for _, value in attack_values)
    winners = tuple(character_id for character_id, value in attack_values if value == maximum)
    partner = min(winners, key=lambda character_id: int(str(character_id).rsplit(":", 1)[-1]))

    configs = raw_compile_configs if isinstance(raw_compile_configs, Mapping) else {}
    raw_seed_values = configs.get(str(SEED_ID), {})
    seed_values = raw_seed_values if isinstance(raw_seed_values, Mapping) else {}
    resolved = compile_seed_with_resolved_partner(
        seed_values,
        team_ids,
        partner,
    )
    updated = list(definitions)
    updated[seed_index] = resolved
    return tuple(updated)


def _reviewed_anomaly_source_element_options(definitions):
    """Return only typed ordinary-anomaly elements with reviewed templates."""

    return {
        str(definition.character_id): tuple(
            sorted(
                {
                    item.element
                    for item in definition.damage_event_templates
                    if isinstance(item, AttributeAnomalyDamageEventTemplate)
                    and item.element in ANOMALY_ELEMENTS
                },
                key=lambda item: item.value,
            )
        )
        for definition in definitions
    }


def _presentation_request(
    payload: Mapping[str, Any],
    *,
    luminance_flow_element: Element | None = None,
    normal_source_elements: Mapping[str, tuple[Element, ...]] | None = None,
    reviewed_anomaly_source_elements: Mapping[str, tuple[Element, ...]] | None = None,
    nangong_polar_source_available: bool = False,
) -> MoveCalculationViewRequest:
    """Validate the browser-shaped request before domain assembly."""

    primary_id = str(payload.get("primary_character_id", ""))
    if not primary_id:
        raise ValueError("primary_character_id is required")
    supporting_ids = tuple(
        str(item) for item in payload.get("supporting_character_ids", ())
    )
    team_ids = (primary_id, *supporting_ids)
    supplied_team_ids = payload.get("team_character_ids")
    if not isinstance(supplied_team_ids, (list, tuple)):
        raise ValueError("team_character_ids is required")
    if tuple(str(item) for item in supplied_team_ids) != team_ids:
        raise ValueError(
            "team_character_ids must exactly equal primary plus supporting character IDs"
        )
    raw_formation_ids = payload.get("formation_character_ids")
    if raw_formation_ids is not None:
        if not isinstance(raw_formation_ids, (list, tuple)):
            raise ValueError("formation_character_ids must be an ordered array")
        formation_ids = tuple(str(item) for item in raw_formation_ids)
        if len(set(formation_ids)) != len(formation_ids) or set(formation_ids) != set(team_ids):
            raise ValueError(
                "formation_character_ids must contain each active teammate exactly once"
            )
    raw_builds = payload.get("character_builds")
    if not isinstance(raw_builds, Mapping):
        raise ValueError("character_builds must be an object keyed by character ID")
    builds = []
    for character_id in team_ids:
        if character_id not in raw_builds:
            raise ValueError(f"character build is required: {character_id}")
        raw = raw_builds[character_id]
        if not isinstance(raw, Mapping):
            raise ValueError(f"character build must be an object: {character_id}")
        if "level" not in raw:
            raise ValueError(f"character build level is required: {character_id}")
        try:
            build_mode = BuildMode(
                str(raw.get("build_mode", BuildMode.MANUAL_PANEL.value))
            )
        except ValueError as exc:
            raise ValueError(f"unsupported build_mode: {character_id}") from exc
        if build_mode is BuildMode.EQUIPMENT_BUILD:
            base_stats = raw.get("base_stats")
            if base_stats is None:
                base_stats = _stats_mapping(
                    character_base_stats(character_id, level=int(raw["level"]))
                )
            elif not isinstance(base_stats, Mapping):
                raise ValueError(f"base_stats must be an object: {character_id}")
            stats = raw.get("out_of_combat_stats", base_stats)
        else:
            base_stats = None
            stats = raw.get("out_of_combat_stats", raw.get("stats"))
        if not isinstance(stats, Mapping):
            raise ValueError(f"out_of_combat_stats must be an object: {character_id}")
        if build_mode is BuildMode.MANUAL_PANEL:
            # Preserve the legacy API's required panel sources. Damage-bonus
            # maps remain optional and default to zero in _character_stats.
            required_stats = {
                "attack",
                "crit_rate",
                "crit_damage",
                "penetration_rate",
                "penetration_flat",
            }
            missing_stats = required_stats - set(stats)
            if missing_stats:
                raise ValueError(
                    f"character build stats are missing for {character_id}: "
                    f"{sorted(missing_stats)}"
                )
            element_bonus = stats.get("element_damage_bonus", {})
            if not isinstance(element_bonus, Mapping):
                raise ValueError(
                    f"element_damage_bonus must be an object: {character_id}"
                )
        builds.append(
            CharacterBuildInput(
                character_id=character_id,
                level=int(raw["level"]),
                out_of_combat_stats=stats,
                build_mode=build_mode,
                base_stats=base_stats,
                wengine_id=(
                    str(raw["wengine_id"])
                    if raw.get("wengine_id") is not None
                    else None
                ),
                wengine_level=int(raw.get("wengine_level", 60)),
                wengine_refinement=int(raw.get("wengine_refinement", 1)),
                drive_discs=_parse_drive_discs(raw.get("drive_discs", ())),
            )
        )
    raw_enemy = payload.get("enemy")
    if not isinstance(raw_enemy, Mapping):
        raise ValueError("enemy must be an object")
    resistances = raw_enemy.get("damage_resistance", {})
    if not isinstance(resistances, Mapping):
        raise ValueError("enemy damage_resistance must be an object")
    required_enemy_fields = {
        "enemy_id",
        "level",
        "initial_defense",
        "damage_resistance",
        "damage_reduction",
        "stun_vulnerability_bonus",
        "is_stunned",
    }
    missing_enemy_fields = required_enemy_fields - set(raw_enemy)
    if missing_enemy_fields:
        raise ValueError(f"enemy fields are missing: {sorted(missing_enemy_fields)}")
    if not isinstance(raw_enemy["is_stunned"], bool):
        raise ValueError("enemy is_stunned must be a boolean")
    enemy = EnemyInput(
        enemy_id=str(raw_enemy["enemy_id"]),
        level=int(raw_enemy["level"]),
        initial_defense=float(raw_enemy["initial_defense"]),
        damage_resistance=resistances,
        damage_reduction=float(raw_enemy["damage_reduction"]),
        stun_vulnerability_bonus=float(raw_enemy["stun_vulnerability_bonus"]),
        is_stunned=raw_enemy["is_stunned"],
    )
    selected = payload.get("selected_trigger_inputs", ())
    if not isinstance(selected, (list, tuple)):
        raise ValueError("selected_trigger_inputs must be an array")
    selected_inputs = tuple(
        SelectedTriggerInput(
            input_id=str(item.get("input_id", "")),
            actor_id=(
                str(item["actor_id"]) if item.get("actor_id") is not None else None
            ),
        )
        for item in selected
        if isinstance(item, Mapping)
    )
    if len(selected_inputs) != len(selected):
        raise ValueError("selected trigger input must be an object")
    if any(
        item.actor_id is None or not item.actor_id.strip() for item in selected_inputs
    ):
        raise ValueError(
            "an unspecified trigger must be omitted instead of sending an empty actor"
        )
    selected_conditions = payload.get("condition_values", {})
    selected_parameters = payload.get("parameter_values", {})
    if not isinstance(selected_conditions, Mapping) or not isinstance(
        selected_parameters, Mapping
    ):
        raise ValueError("condition_values and parameter_values must be objects")
    move_entry_id = str(payload.get("move_entry_id", ""))
    if not move_entry_id.strip():
        raise ValueError("move_entry_id is required")
    raw_luminance_sources = payload.get("luminance_source_slots")
    luminance_sources: tuple[LuminanceSourceChoice, ...] = ()
    if primary_id == str(REMIELLE_ID):
        if luminance_flow_element is None:
            raise ValueError("Remielle Flow element is required for virtual-void sources")
        if raw_luminance_sources is None:
            source_specs = tuple(
                {
                    "slot_id": f"ordinary-{character_id}",
                    "kind": LuminanceSourceKind.ORDINARY_ANOMALY.value,
                    "source_character_id": character_id,
                }
                for character_id in team_ids[1:]
                if registration_for(character_id).base_element is not Element.LUMINANCE
            )
        else:
            if not isinstance(raw_luminance_sources, (list, tuple)):
                raise ValueError("luminance_source_slots must be an array")
            if len(raw_luminance_sources) > 3:
                raise ValueError("at most three Luminance source slots may be selected")
            if any(not isinstance(item, Mapping) for item in raw_luminance_sources):
                raise ValueError("each Luminance source slot must be an object")
            source_specs = tuple(raw_luminance_sources)
        compile_configs = payload.get("compile_configs", {})
        rem_config = (
            compile_configs.get(primary_id, {})
            if isinstance(compile_configs, Mapping)
            else {}
        )
        cinema = (
            int(rem_config.get("cinema_level", 0))
            if isinstance(rem_config, Mapping)
            else 0
        )
        parsed_sources = []
        seen_slots = set()
        for index, item in enumerate(source_specs):
            try:
                kind = LuminanceSourceKind(str(item.get("kind", "")))
            except ValueError as exc:
                raise ValueError("unknown Remielle Luminance source kind") from exc
            slot_id = str(item.get("slot_id", f"slot-{index + 1}")).strip()
            if not slot_id or slot_id in seen_slots or len(slot_id) > 64:
                raise ValueError("Luminance source slot IDs must be unique and non-empty")
            seen_slots.add(slot_id)
            if kind is LuminanceSourceKind.ORDINARY_ANOMALY:
                source_character_id = str(item.get("source_character_id", ""))
                if source_character_id not in team_ids or source_character_id == primary_id:
                    raise ValueError("ordinary source must be an active non-Remielle teammate")
                source_options = tuple(
                    (normal_source_elements or {}).get(source_character_id, ())
                )
                if not source_options:
                    fallback_element = registration_for(source_character_id).base_element
                    source_options = (fallback_element,) if fallback_element in ANOMALY_ELEMENTS else ()
                if not source_options:
                    raise ValueError(
                        f"no ordinary anomaly source element is supported for {source_character_id}"
                    )
                default_element = registration_for(source_character_id).base_element
                if default_element not in source_options:
                    default_element = source_options[0]
                raw_element = item.get("element")
                source_element = (
                    default_element
                    if raw_element is None
                    else _element(str(raw_element))
                )
                if source_element not in source_options:
                    raise ValueError(
                        f"source element {source_element.value} is not available for {source_character_id}"
                    )
                if source_element is Element.LUMINANCE:
                    raise ValueError("ordinary Luminance source records are not supported")
            else:
                source_character_id = primary_id
                source_element = luminance_flow_element
                required_cinema = {
                    LuminanceSourceKind.SPECIAL_ENTRY: 1,
                    LuminanceSourceKind.SPECIAL_REFILL: 4,
                    LuminanceSourceKind.SPECIAL_BASIC4: 6,
                }[kind]
                if cinema < required_cinema:
                    raise ValueError(
                        f"{kind.value} virtual void requires Remielle cinema {required_cinema}"
                    )
            parsed_sources.append(
                LuminanceSourceChoice(
                    slot_id=slot_id,
                    source_character_id=CharacterId(source_character_id),
                    kind=kind,
                    element=source_element,
                )
            )
        luminance_sources = tuple(parsed_sources)
    elif raw_luminance_sources not in (None, (), []):
        raise ValueError("Luminance source slots require Remielle as current operator")
    raw_polar_source = payload.get("polarity_anomaly_source")
    polarity_source_choice: AnomalySourceChoice | None = None
    kafka_chain = (
        "character:1651" in team_ids
        and selected_conditions.get("condition:character:1651:chain-ready") is True
        and selected_conditions.get("condition:character:1651:target-has-anomaly") is True
    )
    if primary_id in {"character:1221", "character:1651"} or kafka_chain or nangong_polar_source_available:
        source_spec = raw_polar_source
        if source_spec is None:
            source_spec = {
                "source_character_id": (
                    "character:1651" if kafka_chain else "character:1511"
                    if nangong_polar_source_available
                    else primary_id
                )
            }
        if not isinstance(source_spec, Mapping):
            raise ValueError("polarity_anomaly_source must be an object")
        source_character_id = str(source_spec.get("source_character_id", ""))
        if source_character_id not in team_ids:
            raise ValueError("Polar anomaly source must be an active teammate")
        source_options = tuple(
            (normal_source_elements or {}).get(source_character_id, ())
        )
        if not source_options:
            raise ValueError(
                f"no ordinary anomaly source is supported for {source_character_id}"
            )
        native_element = registration_for(source_character_id).base_element
        default_element = native_element if native_element in source_options else source_options[0]
        raw_source_element = source_spec.get("element")
        source_element = (
            default_element
            if raw_source_element is None
            else _element(str(raw_source_element))
        )
        if source_element not in source_options:
            raise ValueError(
                f"anomaly element {source_element.value} is not available for "
                f"{source_character_id}"
            )
        polarity_source_choice = AnomalySourceChoice(
            source_character_id=CharacterId(source_character_id),
            element=source_element,
        )
    elif raw_polar_source not in (None, {}, ()):
        raise ValueError(
            "polarity_anomaly_source is only valid for Yanagi, Kafka or a direct hit that can trigger Nangong Yu's Polar Disorder"
        )
    raw_burnice_source = payload.get("burnice_anomaly_source")
    burnice_source_choice: AnomalySourceChoice | None = None
    burnice_throw_entry = "move-entry:character:1171:special-throw"
    if primary_id == "character:1171" and move_entry_id == burnice_throw_entry:
        source_spec = raw_burnice_source
        if source_spec is None:
            source_spec = {"source_character_id": primary_id}
        if not isinstance(source_spec, Mapping):
            raise ValueError("burnice_anomaly_source must be an object")
        source_character_id = str(source_spec.get("source_character_id", ""))
        if source_character_id not in team_ids:
            raise ValueError("Burnice Discharge source must be an active teammate")
        source_options = tuple(
            (reviewed_anomaly_source_elements or {}).get(source_character_id, ())
        )
        if not source_options:
            raise ValueError(
                f"no reviewed ordinary anomaly source is available for {source_character_id}"
            )
        native_element = registration_for(source_character_id).base_element
        default_element = native_element if native_element in source_options else source_options[0]
        raw_source_element = source_spec.get("element")
        source_element = (
            default_element
            if raw_source_element is None
            else _element(str(raw_source_element))
        )
        if source_element not in source_options:
            raise ValueError(
                f"Burnice Discharge source element {source_element.value} is not available for {source_character_id}"
            )
        burnice_source_choice = AnomalySourceChoice(
            source_character_id=CharacterId(source_character_id),
            element=source_element,
        )
    elif raw_burnice_source not in (None, {}, ()):
        raise ValueError(
            "burnice_anomaly_source is only valid for Burnice's Potential 1 Special Throw entry"
        )
    raw_grace_source = payload.get("grace_anomaly_source")
    grace_source_choice: AnomalySourceChoice | None = None
    grace_discharge_entries: set[str] = set()
    if selected_conditions.get("condition:grace:pulse-grenade-ready") is True:
        grace_discharge_entries.add(
            "move-entry:character:1181:potential1-pulse-grenade"
        )
        grace_discharge_entries.add(
            "move-entry:character:1181:potential1-cycle-single-throw"
        )
    if primary_id == "character:1181" and move_entry_id in grace_discharge_entries:
        source_spec = raw_grace_source
        if source_spec is None:
            source_spec = {"source_character_id": primary_id}
        if not isinstance(source_spec, Mapping):
            raise ValueError("grace_anomaly_source must be an object")
        source_character_id = str(source_spec.get("source_character_id", ""))
        if source_character_id not in team_ids:
            raise ValueError("Grace Discharge source must be an active teammate")
        source_options = tuple(
            (reviewed_anomaly_source_elements or {}).get(source_character_id, ())
        )
        if not source_options:
            raise ValueError(
                f"no reviewed ordinary anomaly source is available for {source_character_id}"
            )
        native_element = registration_for(source_character_id).base_element
        default_element = native_element if native_element in source_options else source_options[0]
        raw_source_element = source_spec.get("element")
        source_element = default_element if raw_source_element is None else _element(str(raw_source_element))
        if source_element not in source_options:
            raise ValueError(
                f"Grace Discharge source element {source_element.value} is not available for {source_character_id}"
            )
        grace_source_choice = AnomalySourceChoice(
            source_character_id=CharacterId(source_character_id),
            element=source_element,
        )
    elif raw_grace_source not in (None, {}, ()):
        raise ValueError(
            "grace_anomaly_source is only valid for Grace's Potential 1 grenade entries"
        )
    raw_discharge_source = payload.get("discharge_anomaly_source")
    discharge_source_choice: AnomalySourceChoice | None = None
    aria_third_charge_entries = {
        f"move-entry:character:1501:{key}" for key in ARIA_THIRD_CHARGE_KEYS
    }
    aria_discharge_triggered = (
        primary_id == "character:1501"
        and move_entry_id in aria_third_charge_entries
        and selected_conditions.get(
            "condition:aria:third-charge-anomaly-hit"
        )
        is True
    )
    nangong_discharge_triggered = (
        primary_id == "character:1511"
        and move_entry_id == NANGONGYU_VOICE_DISCHARGE_ENTRY_ID
        and selected_conditions.get(NANGONGYU_VOICE_READY_CONDITION_ID) is True
        and selected_conditions.get(NANGONGYU_ACTIVE_ANOMALY_CONDITION_ID) is True
    )
    promeia_core_entry = "move-entry:character:1541:ex-judgment"
    promeia_target_anomaly = selected_conditions.get(
        "condition:character:1541:target-has-anomaly"
    ) is True
    promeia_frost_consumed = selected_conditions.get(
        "condition:character:1541:current-action-consumes-frost-punishment"
    ) is True
    promeia_discharge_triggered = (
        primary_id == "character:1541"
        and promeia_target_anomaly
        and (
            (
                move_entry_id == promeia_core_entry
                and promeia_frost_consumed
            )
            or move_entry_id
            in {
                "move-entry:character:1541:chain-hanging-reckoning",
                "move-entry:character:1541:ultimate-bone-punishment",
            }
        )
    )
    phoenix_triggered = (
        primary_id == "character:1641"
        and move_entry_id in {"move-entry:character:1641:1641005", "move-entry:character:1641:1641019"}
        and selected_conditions.get("condition:character:1641:target-has-anomaly") is True
    )
    if aria_discharge_triggered or nangong_discharge_triggered or promeia_discharge_triggered or phoenix_triggered:
        source_spec = raw_discharge_source
        if source_spec is None:
            source_spec = {"source_character_id": primary_id}
        if not isinstance(source_spec, Mapping):
            raise ValueError("discharge_anomaly_source must be an object")
        source_character_id = str(source_spec.get("source_character_id", ""))
        if source_character_id not in team_ids:
            raise ValueError("Discharge anomaly source must be an active teammate")
        source_options = tuple(
            element
            for element in (reviewed_anomaly_source_elements or {}).get(
                source_character_id, ()
            )
            if element in ANOMALY_ELEMENTS
        )
        if not source_options:
            raise ValueError(
                f"no reviewed ordinary anomaly source is available for {source_character_id}"
            )
        native_element = registration_for(source_character_id).base_element
        default_element = (
            native_element
            if native_element in source_options
            else source_options[0]
        )
        raw_source_element = source_spec.get("element")
        source_element = (
            default_element
            if raw_source_element is None
            else _element(str(raw_source_element))
        )
        if source_element not in source_options:
            raise ValueError(
                f"Discharge source element {source_element.value} is not available for {source_character_id}"
            )
        discharge_source_choice = AnomalySourceChoice(
            source_character_id=CharacterId(source_character_id),
            element=source_element,
        )
    elif raw_discharge_source not in (None, {}, ()):
        nangong_voice_entry = (
            primary_id == "character:1511"
            and move_entry_id == NANGONGYU_VOICE_DISCHARGE_ENTRY_ID
        )
        if not nangong_voice_entry:
            raise ValueError(
                "discharge_anomaly_source requires a triggered Aria, Nangong Yu, Promeia or Phoenix Discharge"
            )
    return MoveCalculationViewRequest(
        primary_character_id=primary_id,
        supporting_character_ids=supporting_ids,
        move_entry_id=move_entry_id,
        character_builds=tuple(builds),
        enemy=enemy,
        selected_condition_values=selected_conditions,
        selected_parameter_values=selected_parameters,
        enabled_rule_item_ids=frozenset(
            str(item) for item in payload.get("enabled_rule_item_ids", ())
        ),
        selected_trigger_inputs=selected_inputs,
        rule_stack_counts=(
            {
                str(key): int(value)
                for key, value in payload.get("rule_stack_counts", {}).items()
            }
            if isinstance(payload.get("rule_stack_counts", {}), Mapping)
            else {}
        ),
        luminance_source_slots=luminance_sources,
        polarity_anomaly_source_choice=polarity_source_choice,
        burnice_anomaly_source_choice=burnice_source_choice,
        grace_anomaly_source_choice=grace_source_choice,
        discharge_anomaly_source_choice=discharge_source_choice,
    )


def _parse_drive_discs(raw_value: object) -> tuple[EquippedDriveDisc, ...]:
    if not isinstance(raw_value, Sequence) or isinstance(raw_value, (str, bytes)):
        raise ValueError("drive_discs must be an array")
    discs = []
    for raw in raw_value:
        if not isinstance(raw, Mapping):
            raise ValueError("Drive Disc must be an object")
        raw_substats = raw.get("substats", ())
        if not isinstance(raw_substats, Sequence) or isinstance(
            raw_substats,
            (str, bytes),
        ):
            raise ValueError("Drive Disc substats must be an array")
        substats = []
        for item in raw_substats:
            if not isinstance(item, Mapping):
                raise ValueError("Drive Disc substat must be an object")
            substats.append(
                DriveDiscSubstatRoll(
                    DriveDiscStatKey(str(item.get("stat", ""))),
                    int(item.get("roll_count", 0)),
                )
            )
        raw_main_stat = raw.get("main_stat")
        main_stat = (
            None
            if raw_main_stat is None or str(raw_main_stat) == ""
            else DriveDiscStatKey(str(raw_main_stat))
        )
        discs.append(
            EquippedDriveDisc(
                slot=DriveDiscSlot(int(raw.get("slot", 0))),
                set_id=stable_set_id(
                    str(raw.get("set_id", "")).removeprefix("drive-disc:")
                ),
                main_stat=main_stat,
                substats=tuple(substats),
            )
        )
    return tuple(discs)


def _build_records(
    builds: tuple[CharacterBuildInput, ...],
    definitions: tuple[CharacterCalculationDefinition, ...],
    *, current_operator: CharacterId | None = None, enabled_rules=None,
    substat_increment: tuple[str, DriveDiscStatKey] | None = None,
) -> tuple[_BuiltCharacterRecord, ...]:
    records = []
    definitions_by_character = {
        definition.character_id: definition for definition in definitions
    }
    nekomata_definition = next(
        (item for item in definitions if item.character_id == NEKOMATA_ID),
        None,
    )
    nekomata_c1_unlocked = bool(
        nekomata_definition
        and any(
            item.rule_id == NEKOMATA_C1_STUN_BACK_HIT_RULE_ID
            and item.eligibility is RuleEligibility.ELIGIBLE
            for item in nekomata_definition.rule_items
        )
    )
    for build in builds:
        character_id = CharacterId(build.character_id)
        registration = registration_for(character_id)
        if build.build_mode is BuildMode.MANUAL_PANEL:
            if substat_increment and substat_increment[0] == build.character_id:
                raise ValueError("词条收益对比需要装备构筑")
            stats = _character_stats(build.out_of_combat_stats, character_id)
            resolved_build = assemble_build(
                CharacterBuildDefinition(
                    character_id=character_id,
                    level=build.level,
                    mode=BuildMode.MANUAL_PANEL,
                    manual_panel_stats=stats,
                )
            )
            records.append(
                _BuiltCharacterRecord(
                    snapshot=resolved_build.character_snapshot,
                    initial_snapshot=resolved_build.initial_snapshot,
                    provenance=resolved_build.provenance,
                )
            )
            continue

        if build.base_stats is None:
            base_stats = character_base_stats(character_id, level=build.level)
        else:
            base_stats = _character_stats(build.base_stats, character_id)
        rule_items: tuple[CalculationRuleItem, ...] = ()
        conditions: tuple[ScenarioCondition, ...] = ()
        damage_event_templates: tuple[DamageEventTemplate, ...] = ()
        derived_damage_events: tuple[DerivedDamageEventTemplateRef, ...] = ()
        contributions: tuple[BuildStatContribution, ...] = (
            character_base_stat_contributions(character_id)
        )
        if build.wengine_id is not None:
            owner_capabilities = equipment_capabilities_for_definition(
                definitions_by_character[character_id]
            )
            if (
                character_id == NEKOMATA_ID
                and nekomata_c1_unlocked
                and owner_capabilities is not None
            ):
                owner_capabilities = replace(
                    owner_capabilities,
                    mechanisms=owner_capabilities.mechanisms
                    | frozenset({NEKOMATA_C1_STUN_BACK_HIT_MECHANISM}),
                )
            wengine = compile_wengine(
                WEngineBuildInput(
                    WEngineId(build.wengine_id),
                    character_id,
                    level=build.wengine_level,
                    refinement=build.wengine_refinement,
                ),
                owner_capabilities=owner_capabilities,
            )
            if not wengine.complete:
                messages = "; ".join(item.message for item in wengine.diagnostics)
                raise ValueError(messages)
            contributions = (*contributions, *wengine.contributions)
            rule_items = wengine.rule_items
            conditions = wengine.scenario_conditions
            damage_event_templates = wengine.damage_event_templates
            derived_damage_events = wengine.derived_damage_events
        if build.drive_discs:
            drive = compile_drive_discs(
                DriveDiscBuildInput(character_id, build.drive_discs),
                current_operator=current_operator,
                owner_capabilities=equipment_capabilities_for_definition(
                    definitions_by_character[character_id]
                ),
            )
            if not drive.complete:
                messages = "; ".join(item.message for item in drive.diagnostics)
                raise ValueError(messages)
            contributions = (*contributions, *drive.contributions)
            rule_items = (*rule_items, *drive.rule_items)
            conditions = (*conditions, *drive.scenario_conditions)
        if substat_increment and substat_increment[0] == build.character_id:
            from core.application.equipment.drive_disc import compile_substat_increment
            contributions = (*contributions, compile_substat_increment(*substat_increment))
        resolved_build = assemble_build(
            CharacterBuildDefinition(
                character_id=character_id,
                level=build.level,
                mode=BuildMode.EQUIPMENT_BUILD,
                base_stats=base_stats,
                contributions=contributions,
                initial_crit_conversion=initial_crit_conversion(character_id, enabled_rules),
            ),
            rule_items=rule_items,
        )
        if not resolved_build.complete:
            messages = "; ".join(item.message for item in resolved_build.diagnostics)
            raise ValueError(
                messages or f"equipment build is unresolved: {character_id}"
            )
        records.append(
            _BuiltCharacterRecord(
                snapshot=resolved_build.character_snapshot,
                initial_snapshot=resolved_build.initial_snapshot,
                rule_items=rule_items,
                scenario_conditions=conditions,
                provenance=resolved_build.provenance,
                damage_event_templates=damage_event_templates,
                derived_damage_events=derived_damage_events,
            )
        )
    return tuple(records)


def _character_stats(
    raw: Mapping[str, Any], character_id: CharacterId
) -> CharacterStats:
    values = dict(raw)
    element_bonus = raw.get("element_damage_bonus", {})
    if not isinstance(element_bonus, Mapping):
        raise ValueError(f"element_damage_bonus must be an object: {character_id}")
    bonuses = {
        _element(key): Resolved(float(value)) for key, value in element_bonus.items()
    }
    for element in set(BASE_ELEMENT_BY_ELEMENT.values()):
        bonuses.setdefault(element, Resolved(0.0))

    def stat(name: str):
        if name in values:
            return Resolved(float(values[name]))
        return Unresolved(
            reason=UnresolvedReason.MISSING_DATA,
            notes=f"character stat is not supplied: {name}",
        )

    return CharacterStats(
        hp=stat("hp"),
        attack=stat("attack"),
        defense=stat("defense"),
        impact=stat("impact"),
        crit_rate=stat("crit_rate"),
        crit_damage=stat("crit_damage"),
        anomaly_mastery=stat("anomaly_mastery"),
        anomaly_proficiency=stat("anomaly_proficiency"),
        penetration_rate=stat("penetration_rate"),
        penetration_flat=stat("penetration_flat"),
        energy_regen=stat("energy_regen"),
        element_damage_bonus=bonuses,
    )


def _stats_mapping(stats: CharacterStats) -> dict[str, object]:
    """Convert reviewed domain stats to the browser/build input shape."""

    def value(item):
        if isinstance(item, Resolved):
            return float(item.value)
        raise ValueError(f"reviewed character base stat is unresolved: {item.notes}")

    return {
        "hp": value(stats.hp),
        "attack": value(stats.attack),
        "defense": value(stats.defense),
        "impact": value(stats.impact),
        "crit_rate": value(stats.crit_rate),
        "crit_damage": value(stats.crit_damage),
        "anomaly_mastery": value(stats.anomaly_mastery),
        "anomaly_proficiency": value(stats.anomaly_proficiency),
        "penetration_rate": value(stats.penetration_rate),
        "penetration_flat": value(stats.penetration_flat),
        "energy_regen": value(stats.energy_regen),
        "element_damage_bonus": {
            element.value: value(item)
            for element, item in stats.element_damage_bonus.items()
        },
    }


def _enemy_inputs(enemy: EnemyInput, scenario: CalculationScenario | None = None):
    enemy_id = EnemyId(enemy.enemy_id)
    specified_resistances: dict[Element, float] = {}
    for key, value in enemy.damage_resistance.items():
        element = _element(key)
        base_element = BASE_ELEMENT_BY_ELEMENT[element]
        numeric = float(value)
        previous = specified_resistances.get(base_element)
        if previous is not None and previous != numeric:
            raise ValueError(
                "enemy resistance aliases must share the base-element value: "
                f"{base_element.value}"
            )
        specified_resistances[base_element] = numeric
    base_resistances = {
        element: Resolved(specified_resistances.get(element, 0.0))
        for element in Element
        if BASE_ELEMENT_BY_ELEMENT[element] is element
    }
    resistances = {
        element: base_resistances[BASE_ELEMENT_BY_ELEMENT[element]]
        for element in Element
    }
    snapshot = EnemySnapshot(
        enemy_id=enemy_id,
        level=enemy.level,
        initial_defense=Resolved(enemy.initial_defense),
        damage_resistance=resistances,
        anomaly_buildup_resistance={},
        daze_resistance=Unresolved(
            reason=UnresolvedReason.MISSING_DATA,
            notes="daze resistance is not supplied by the Direct UI",
        ),
        damage_reduction=Resolved(enemy.damage_reduction),
        is_stunned=enemy.is_stunned,
    )
    enemy_states = (
        {StateId("state:enemy:stunned")} if enemy.is_stunned else set()
    )
    if scenario is not None:
        condition_values = {
            condition.condition_id: condition.value
            for condition in scenario.conditions
        }
        if condition_values.get(SOLDIER0_ANBY_SILVER_STAR_ACTIVE) is True:
            enemy_states.add(SOLDIER0_ANBY_SILVER_STAR_STATE)
        if condition_values.get(SOLDIER0_ANBY_WHITE_THUNDER_ACTIVE) is True:
            enemy_states.add(SOLDIER0_ANBY_WHITE_THUNDER_STATE)
    profile = EnemyMatchProfile(enemy_id=enemy_id, states=frozenset(enemy_states))
    base = Modifier(
        effect_id=EffectId("base:ui:enemy-stun-vulnerability"),
        modifier_path=CalculationNode.ENEMY_STUN_VULNERABILITY,
        operation=EffectOperation.ADD,
        value=Resolved(enemy.stun_vulnerability_bonus),
        snapshot_rule=SnapshotRule.SETTLEMENT,
    )
    return snapshot, profile, (base,)


def _scenario(
    payload: Mapping[str, Any],
    definitions: tuple[CharacterCalculationDefinition, ...],
    current_operator: CharacterId,
    team_ids: tuple[CharacterId, ...],
    *,
    additional_rule_items: tuple[CalculationRuleItem, ...] = (),
    additional_scenario_conditions: tuple[ScenarioCondition, ...] = (),
) -> CalculationScenario:
    condition_values = payload.get("condition_values", {})
    parameter_values = payload.get("parameter_values", {})
    if not isinstance(condition_values, Mapping) or not isinstance(
        parameter_values, Mapping
    ):
        raise ValueError("condition_values and parameter_values must be objects")
    condition_values = dict(condition_values)
    if any(d.character_id == REMIELLE_ID for d in definitions):
        condition_values = phase_damage_defaults(condition_values)
    known_condition_ids = {
        condition.condition_id
        for definition in definitions
        for condition in definition.scenario_conditions
    }
    known_condition_ids.update(
        condition.condition_id for condition in additional_scenario_conditions
    )
    if WIND_WEATHERED.condition_id in known_condition_ids:
        condition_values = normalize_weathering(condition_values)
        # In auto mode an omitted switch uses the spec's default Wind
        # replacement for ordinary Disorder. Explicit False always wins.
        if payload.get("turbulence_mode", "auto") == "auto" and any(
            entry.entry_id == payload.get("move_entry_id")
            and entry.main_damage_event.damage_type == DamageType.DISORDER
            and entry.main_damage_event.element not in (None, Element.WIND)
            for entry in definitions[0].move_entries
        ):
            condition_values.setdefault(WIND_WEATHERED.condition_id, True)
    known_parameter_ids = {
        parameter.parameter_id
        for definition in definitions
        for parameter in definition.scenario_parameters
    }
    registered_character_ids = {
        str(item.character_id) for item in supported_character_registrations()
    }
    for condition_id in tuple(condition_values):
        condition_id = str(condition_id)
        if (
            condition_id.startswith(FROSTBITE_CONDITION_PREFIX)
            and condition_id.removeprefix(FROSTBITE_CONDITION_PREFIX)
            in registered_character_ids
            and condition_id
            not in {str(item) for item in known_condition_ids}
        ):
            condition_values.pop(condition_id, None)
    unknown_conditions = set(condition_values) - {
        str(item) for item in known_condition_ids
    }
    if REMIELLE_ID in {item.character_id for item in definitions}:
        # Legacy clients sent this checkbox before source slots became the
        # authoritative indication that at least one virtual void is selected.
        unknown_conditions.discard("condition:remielle:virtual-lights-available")
    if unknown_conditions:
        raise ValueError(f"unknown scenario conditions: {sorted(unknown_conditions)}")
    unknown_parameters = set(parameter_values) - {
        str(item) for item in known_parameter_ids
    }
    if unknown_parameters:
        raise ValueError(f"unknown scenario parameters: {sorted(unknown_parameters)}")
    static_condition_values = {
        str(condition.condition_id): condition.value
        for definition in definitions
        for condition in definition.scenario_conditions
        if condition.resolution.value == "static"
    }
    static_condition_values.update(
        {
            str(condition.condition_id): condition.value
            for condition in additional_scenario_conditions
            if condition.resolution.value == "static"
        }
    )
    overridden_static = set(condition_values) & set(static_condition_values)
    if overridden_static:
        raise ValueError(
            "static scenario conditions must not be submitted: "
            f"{sorted(overridden_static)}"
        )
    conditions = []
    parameters = []
    raw_enabled_rules = payload.get("enabled_rule_item_ids")
    enabled_rule_ids_for_defaults = (
        None
        if raw_enabled_rules is None
        else {str(item) for item in raw_enabled_rules}
        if isinstance(raw_enabled_rules, (list, tuple, set, frozenset))
        else set()
    )
    duration_extra_rule_ids = {
        Element.ETHER: "rule:character:1501:extra-ability:ether-corrosion-duration",
        Element.XUANMO: "rule:character:1501:extra-ability:ether-corrosion-duration",
        Element.ICE: "rule:character:1541:extra-ability:frost-chill-duration",
        Element.LIESHUANG: "rule:character:1541:extra-ability:frost-chill-duration",
    }
    selected_entry_id = str(payload.get("move_entry_id", ""))
    if selected_entry_id == "move-entry:character:1641:disorder":
        duration_extra_rule_ids[Element.FIRE] = "rule:character:1641:burn"
    if selected_entry_id == "move-entry:character:1651:disorder":
        duration_extra_rule_ids[Element.ELECTRIC] = "rule:character:1651:shock"
    selected_disorder_variant = next(
        (
            variant
            for definition in definitions
            for entry in definition.move_entries
            if str(entry.entry_id) == selected_entry_id
            and entry.main_damage_event.damage_type is DamageType.DISORDER
            and entry.main_damage_event.element
            in duration_extra_rule_ids
            and len(entry.multiplier_variants) == 1
            for variant in entry.multiplier_variants
            if variant.parameter_value_id is not None
        ),
        None,
    )
    duration_parameter_id = (
        selected_disorder_variant.parameter_value_id
        if selected_disorder_variant is not None
        else None
    )
    selected_duration_element = next(
        (
            entry.main_damage_event.element
            for definition in definitions
            for entry in definition.move_entries
            if str(entry.entry_id) == selected_entry_id
            and entry.main_damage_event.damage_type is DamageType.DISORDER
            and entry.main_damage_event.element in duration_extra_rule_ids
        ),
        None,
    )
    selected_duration_extra_rule_id = (
        duration_extra_rule_ids.get(selected_duration_element)
        if selected_duration_element is not None
        else None
    )
    selected_duration_extra_rule = next(
        (
            rule
            for definition in definitions
            for rule in definition.rule_items
            if str(rule.rule_id) == selected_duration_extra_rule_id
        ),
        None,
    )
    selected_duration_extra_enabled = bool(
        selected_duration_extra_rule is not None
        and selected_duration_extra_rule.eligibility.value != "ineligible"
        and (
            enabled_rule_ids_for_defaults is None
            or selected_duration_extra_rule_id in enabled_rule_ids_for_defaults
        )
    )
    for definition in definitions:
        for condition in definition.scenario_conditions:
            if any(item.condition_id == condition.condition_id for item in conditions):
                continue
            if condition.resolution.value == "static":
                conditions.append(condition)
            else:
                conditions.append(
                    replace(
                        condition,
                        value=condition_values.get(
                            str(condition.condition_id), condition.value
                        ),
                    )
                )
        for parameter in definition.scenario_parameters:
            if any(item.parameter_id == parameter.parameter_id for item in parameters):
                continue
            default_value = parameter.value
            resolved_parameter = parameter
            if (
                duration_parameter_id is not None
                and parameter.parameter_id == duration_parameter_id
            ):
                parameter_wording = f"{parameter.label} {parameter.original_text}".lower()
                duration_units_per_second = (
                    2
                    if "半秒" in parameter_wording
                    or "half-second" in parameter_wording
                    or "half second" in parameter_wording
                    else 1
                    if "秒" in parameter_wording or "second" in parameter_wording
                    else None
                )
                if duration_units_per_second is not None:
                    base_duration_seconds = (
                        20
                        if selected_duration_element is Element.LIESHUANG
                        else 10
                    )
                    duration_seconds = base_duration_seconds + (
                        (2 if selected_duration_element is Element.FIRE else 3) if selected_duration_extra_enabled else 0
                    )
                    maximum = duration_seconds * duration_units_per_second
                    parameter_key = str(parameter.parameter_id)
                    requested_value = parameter_values.get(
                        parameter_key,
                        duration_seconds * duration_units_per_second,
                    )
                    # Keep an explicitly supplied value available to the
                    # execution layer so it can diagnose a value longer than
                    # the actual record. The UI still presents the active
                    # record duration as its maximum.
                    resolved_maximum = maximum
                    if (
                        parameter_key in parameter_values
                        and isinstance(requested_value, int)
                        and not isinstance(requested_value, bool)
                    ):
                        resolved_maximum = max(maximum, requested_value)
                    resolved_parameter = replace(
                        parameter,
                        maximum=resolved_maximum,
                        value=requested_value,
                    )
                    default_value = requested_value
            if (
                str(parameter.parameter_id) == "parameter:aria:ether-disorder-remaining-half-seconds"
                and duration_parameter_id is None
                and str(parameter.parameter_id) not in parameter_values
            ):
                aria_duration_rule_id = duration_extra_rule_ids[Element.ETHER]
                aria_duration_rule = next(
                    (
                        rule
                        for definition in definitions
                        for rule in definition.rule_items
                        if str(rule.rule_id) == aria_duration_rule_id
                    ),
                    None,
                )
                aria_extra_enabled = bool(
                    aria_duration_rule is not None
                    and aria_duration_rule.eligibility.value != "ineligible"
                    and (
                        enabled_rule_ids_for_defaults is None
                        or aria_duration_rule_id in enabled_rule_ids_for_defaults
                    )
                )
                default_value = 26 if aria_extra_enabled else 20
            parameters.append(
                replace(
                    resolved_parameter,
                    value=parameter_values.get(
                        str(parameter.parameter_id), default_value
                    ),
                )
            )
    for condition in additional_scenario_conditions:
        if any(item.condition_id == condition.condition_id for item in conditions):
            continue
        if condition.resolution.value == "static":
            conditions.append(condition)
        else:
            conditions.append(
                replace(
                    condition,
                    value=condition_values.get(
                        str(condition.condition_id), condition.value
                    ),
                )
            )
    for condition_id, value in condition_values.items():
        if value is not None and not isinstance(value, bool):
            raise ValueError(
                f"scenario condition must be boolean or null: {condition_id}"
            )
    for parameter_id, value in parameter_values.items():
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int)
        ):
            raise ValueError(
                f"scenario parameter must be integer or null: {parameter_id}"
            )
    trigger_facts = []
    trigger_inputs = payload.get("selected_trigger_inputs", ())
    if not isinstance(trigger_inputs, (list, tuple)):
        raise ValueError("selected_trigger_inputs must be an array")
    for item in trigger_inputs:
        if not isinstance(item, Mapping):
            raise ValueError("selected trigger input must be an object")
        input_id = str(item.get("input_id", ""))
        prefix = "scenario-trigger:"
        suffix = ":actor"
        if not input_id.startswith(prefix) or not input_id.endswith(suffix):
            raise ValueError(f"invalid presentation trigger input: {input_id}")
        effect_id = EffectId(input_id[len(prefix) : -len(suffix)])
        known_trigger_effect_ids = {
            effect.rule.effect_id
            for definition in definitions
            for rule in definition.rule_items
            for effect in rule.effects
            if effect.rule.trigger is not None
            and effect.rule.trigger.event_kind is BattleEventKind.SUPPORT_ENTRY
        }
        known_trigger_effect_ids.update(
            effect.rule.effect_id
            for rule in additional_rule_items
            for effect in rule.effects
            if effect.rule.trigger is not None
            and effect.rule.trigger.event_kind is BattleEventKind.SUPPORT_ENTRY
        )
        if effect_id not in known_trigger_effect_ids:
            raise ValueError(f"unknown presentation trigger input: {input_id}")
        actor = item.get("actor_id")
        actor_id = CharacterId(str(actor)) if actor is not None else None
        if actor_id is not None and actor_id not in team_ids:
            raise ValueError("trigger actor must be a team member")
        trigger_facts.append(
            ScenarioTriggerFact(
                effect_id=effect_id,
                event_kind=BattleEventKind.SUPPORT_ENTRY,
                actor=actor_id,
            )
        )
    enabled = payload.get("enabled_rule_item_ids")
    if "enabled_rule_item_ids" not in payload:
        raise ValueError("enabled_rule_item_ids is required")
    known_rule_ids = {
        rule.rule_id for definition in definitions for rule in definition.rule_items
    }
    known_rule_ids.update(rule.rule_id for rule in additional_rule_items)
    if enabled is None:
        enabled_ids = frozenset(
            {
                rule.rule_id
                for definition in definitions
                for rule in definition.rule_items
                if rule.eligibility.value != "ineligible"
            }
            | {
                rule.rule_id
                for rule in additional_rule_items
                if rule.eligibility.value != "ineligible"
            }
        )
    else:
        if not isinstance(enabled, (list, tuple, set, frozenset)):
            raise ValueError("enabled_rule_item_ids must be an array")
        enabled_ids = frozenset(RuleItemId(str(item)) for item in enabled)
        enabled_ids = frozenset(
            item
            for item in enabled_ids
            if not (
                str(item).startswith(FROSTBITE_RULE_PREFIX)
                and str(item).removeprefix(FROSTBITE_RULE_PREFIX)
                in registered_character_ids
                and item not in known_rule_ids
            )
        )
        unknown_enabled = enabled_ids - known_rule_ids
        if unknown_enabled:
            raise ValueError(
                "enabled_rule_item_ids contains unknown rules: "
                f"{sorted(map(str, unknown_enabled))}"
            )
    stack_counts = payload.get("rule_stack_counts", {})
    if not isinstance(stack_counts, Mapping):
        raise ValueError("rule_stack_counts must be an object")
    return CalculationScenario(
        scenario_id=str(payload.get("scenario_id", "ui")),
        current_operator=current_operator,
        conditions=tuple(conditions),
        parameters=tuple(parameters),
        trigger_facts=tuple(trigger_facts),
        enabled_rule_item_ids=enabled_ids,
        rule_stack_counts=tuple(
            ScenarioRuleStack(RuleItemId(str(rule_id)), int(value))
            for rule_id, value in stack_counts.items()
        ),
    )


def _element(value: Any) -> Element:
    aliases = {
        "物理": Element.PHYSICAL,
        "物理属性": Element.PHYSICAL,
        "以太": Element.ETHER,
        "以太属性": Element.ETHER,
        "火": Element.FIRE,
        "火属性": Element.FIRE,
        "电": Element.ELECTRIC,
        "电属性": Element.ELECTRIC,
        "冰": Element.ICE,
        "冰属性": Element.ICE,
        "风": Element.WIND,
        "风属性": Element.WIND,
        "明光": Element.LUMINANCE,
        "烈霜": Element.LIESHUANG,
        "玄墨": Element.XUANMO,
        "凛刃": Element.LINREN,
    }
    if str(value) in aliases:
        return aliases[str(value)]
    try:
        return Element(str(value))
    except ValueError as exc:
        raise ValueError(f"unsupported element value: {value}") from exc


__all__ = ["calculate_payload"]
