"""Probe a selected move without changing the user's compiled scene.

Compare damage events, not just matcher hits: an ATK buff on a DEF-based
dealer, a capped stat or a Daze effect can match and still change no damage.
"""
from dataclasses import replace
from math import isclose

from core.application.execution import calculate_move
from core.application.execution.modifiers import _resolve_effect_value
from core.application.rules import RuleEligibility
from core.application.scenario import (
    ConditionResolution, ParameterResolution, ScenarioRuleStack, ScenarioTriggerFact,
)
from core.types import (
    AllCondition, AnyCondition, EventCreationEffect, ModifierEffect,
    PanelStatDerivedValue, Resolved, RuleStackCondition, ScenarioParameterDerivedValue,
    ScenarioParameterRangeCondition,
)


def _damage(executions):
    return {
        (index, item.semantic_id, metric): value
        for index, execution in enumerate(executions)
        for item in execution.output.events
        for metric, value in (("damage", item.known_value), ("ember", item.ember_gain))
        if value is not None and value != 0
    }


def _changed(a, b):
    return a.keys() != b.keys() or any(
        not isclose(value, b[key], rel_tol=1e-11, abs_tol=1e-9) for key, value in a.items()
    )


def _conditions(condition):
    if isinstance(condition, (AllCondition, AnyCondition)):
        for child in condition.conditions:
            yield from _conditions(child)
    elif condition is not None:
        yield condition


def _with_params(scene, updates):
    return replace(scene, parameters=tuple(
        replace(p, value=updates[p.parameter_id])
        if p.parameter_id in updates and p.resolution == ParameterResolution.USER_SELECTED else p
        for p in scene.parameters
    ))


def _with_stack(scene, rule_id, value):
    return replace(scene, rule_stack_counts=(
        *(item for item in scene.rule_stack_counts if item.rule_item_id != rule_id),
        ScenarioRuleStack(rule_id, value),
    ))


def _active_scene(scene, rule, rules=()):
    """Enable only the prerequisites needed to make this switch reachable."""
    gates = {key: True for key in rule.condition_ids}
    gates.update({key: False for key in rule.condition_not_ids})
    if gates:
        scene = replace(scene, conditions=tuple(
            replace(c, value=gates[c.condition_id])
            if c.condition_id in gates and c.resolution == ConditionResolution.USER_SELECTED else c
            for c in scene.conditions
        ))
        cond_values = {c.condition_id: c.value for c in scene.conditions}
        siblings = {
            other.rule_id
            for other in rules
            if other.rule_id != rule.rule_id
            and (
                (set(other.condition_ids) & set(rule.condition_ids))
                or (set(other.condition_not_ids) & set(rule.condition_not_ids))
            )
            and (
                other.non_stacking_group_id is None
                or other.non_stacking_group_id != rule.non_stacking_group_id
            )
            and all(cond_values.get(cid) is True for cid in other.condition_ids)
            and all(cond_values.get(cid) is False for cid in other.condition_not_ids)
        }
        if siblings:
            scene = replace(
                scene,
                enabled_rule_item_ids=scene.enabled_rule_item_ids | siblings,
            )
    if rule.stack_max and (scene.selected_stack(rule.rule_id) or 0) == 0:
        scene = _with_stack(scene, rule.rule_id, rule.stack_max)
    facts = list(scene.trigger_facts)
    for effect in rule.effects:
        t = effect.rule.trigger
        if t and not any(x.effect_id == effect.rule.effect_id for x in facts):
            facts.append(ScenarioTriggerFact(effect.rule.effect_id, t.event_kind, t.move_id,
                                             actor=scene.current_operator))
        for cond in _conditions(effect.rule.condition):
            if isinstance(cond, RuleStackCondition):
                scene = _with_stack(scene, cond.rule_item_id, cond.required_value)
                if cond.requires_rule_enabled:
                    scene = replace(
                        scene,
                        enabled_rule_item_ids=scene.enabled_rule_item_ids | {cond.rule_item_id},
                    )
    return replace(scene, trigger_facts=tuple(facts))


def _conversion_values(request, execution, rules):
    result = {}
    for rule in rules:
        for effect in rule.effects:
            if not isinstance(effect, ModifierEffect) or not isinstance(
                effect.result.value, (PanelStatDerivedValue, ScenarioParameterDerivedValue)
            ):
                continue
            resolved = _resolve_effect_value(
                effect, request.initial_character_snapshots, [],
                scenario=request.scenario,
                current_character_snapshots=execution.resolved_character_snapshots,
            )
            if resolved and isinstance(resolved.result.value, Resolved):
                result[str(effect.rule.effect_id)] = resolved.result.value.value
    return result


def preview_move_rules(requests, executions, *, initial_builds, scene_controls=()):
    """Reuse the prepared source slots, builds and enemy for all counterfactuals."""
    first = requests[0]
    scene = first.scenario
    definitions = (first.definition, *first.supporting_definitions)
    rules = [r for r in (
        *(r for d in definitions for r in d.rule_items), *first.additional_rule_items,
    ) if r.eligibility != RuleEligibility.INELIGIBLE]
    by_id = {r.rule_id: r for r in rules}
    derived = {
        ref.template.template_id: ref
        for d in definitions for ref in (
            *d.independent_derived_damage_events,
            *(ref for entry in d.move_entries for ref in entry.derived_damage_events),
        )
    }
    result = _damage(executions)
    cache = {scene: result}

    def damage(probe):
        if probe not in cache:
            try:
                cache[probe] = _damage(
                    calculate_move(replace(req, scenario=probe)) for req in requests
                )
            except (ValueError, KeyError):
                # Mutually exclusive variants can make one probe illegal.
                cache[probe] = None
        return cache[probe]

    def differs(probe, alternate):
        a, b = damage(probe), damage(alternate)
        return a is not None and b is not None and _changed(a, b)

    def switch_matters(probe, rid):
        return differs(probe, replace(probe, enabled_rule_item_ids=probe.enabled_rule_item_ids ^ {rid}))

    relevant, conditions, parameters = set(), set(), set()
    param_map = {p.parameter_id:p for p in scene.parameters}
    conversions = _conversion_values(first, executions[0], rules)
    for rule in rules:
        rid = rule.rule_id
        if rid.endswith(":initial-crit"):
            # The build phase precedes the event matcher. Reassemble both
            # snapshot sets so the conversion is neither omitted nor doubled.
            alternate = initial_builds(scene.enabled_rule_item_ids ^ {rid})
            alternate_damage = _damage(calculate_move(replace(
                req, base_character_snapshots=tuple(b.snapshot for b in alternate),
                initial_character_snapshots=tuple(b.initial_snapshot for b in alternate),
            )) for req in requests)
            if _changed(result, alternate_damage):
                relevant.add(rid)
                previous = next(b for b in alternate if b.snapshot.character_id == rule.owner)
                original = next(b for b in first.initial_character_snapshots if b.character_id == rule.owner)
                a, b = original.initial_stats.crit_rate, previous.initial_snapshot.initial_stats.crit_rate
                if isinstance(a, Resolved) and isinstance(b, Resolved):
                    conversions[rid] = abs(a.value-b.value)
            continue
        probe = _active_scene(scene, rule, rules)
        controls = {}
        for effect in rule.effects:
            if isinstance(effect, EventCreationEffect):
                ref = derived.get(effect.result.event_template_id)
                if ref and ref.repeat_count_parameter_id:
                    controls[ref.repeat_count_parameter_id] = 1
            if isinstance(effect, ModifierEffect) and isinstance(effect.result.value, ScenarioParameterDerivedValue):
                controls[effect.result.value.parameter_id] = 1
            for cond in _conditions(effect.rule.condition):
                if isinstance(cond, ScenarioParameterRangeCondition):
                    controls[cond.parameter_id] = cond.minimum or cond.maximum or 0
        matters = switch_matters(probe, rid)
        for key, candidate in controls.items():
            param = param_map.get(key)
            if not param:
                continue
            other = param.minimum if param.value == candidate else candidate
            if param.maximum is not None:
                other = min(other, param.maximum)
            changed = _with_params(probe, {key: max(param.minimum, other)})
            if matters or switch_matters(changed, rid):
                parameters.add(key)
                matters = True
        if not matters:
            # A dormant source selector can require an anomaly record before
            # a child exists. Keep the activating control reachable if the
            # matcher requests this source, without showing unrelated gates.
            if any(isinstance(e, EventCreationEffect) for e in rule.effects):
                on = replace(probe, enabled_rule_item_ids=probe.enabled_rule_item_ids | {rid})
                for req in requests:
                    try:
                        output = calculate_move(replace(req, scenario=on)).output
                    except (ValueError, KeyError):
                        continue
                    if any(str(e.rule.effect_id) in str(diag.diagnostic_id)
                           for diag in output.diagnostics for e in rule.effects):
                        conditions.update(rule.condition_ids)
                        conditions.update(rule.condition_not_ids)
            continue
        relevant.add(rid)
        conditions.update(rule.condition_ids)
        conditions.update(rule.condition_not_ids)
        for effect in rule.effects:
            for cond in _conditions(effect.rule.condition):
                if isinstance(cond, RuleStackCondition) and cond.rule_item_id in by_id:
                    relevant.add(cond.rule_item_id)

    for req in requests:
        entry = next(e for e in req.definition.move_entries if e.entry_id == req.move_entry_id)
        conditions.update(entry.condition_ids)
        for variant in entry.multiplier_variants:
            conditions.update(variant.condition_ids)
            for key in (variant.parameter_value_id, variant.repeat_count_parameter_id):
                if key:
                    parameters.add(key)
    for param in scene.parameters:
        if param.parameter_id in parameters or param.resolution != ParameterResolution.USER_SELECTED:
            continue
        other = param.minimum if param.value != param.minimum else param.maximum
        if other is not None and differs(scene, _with_params(scene, {param.parameter_id:other})):
            parameters.add(param.parameter_id)
    # Include conditions consumed by the scenario itself, e.g. a source slot.
    for c in scene.conditions:
        if c.condition_id in conditions or c.resolution != ConditionResolution.USER_SELECTED:
            continue
        if differs(scene, replace(scene, conditions=tuple(
            replace(x,value=not x.value) if x.condition_id == c.condition_id else x for x in scene.conditions
        ))):
            conditions.add(c.condition_id)
    return {
        "rules":sorted(relevant), "conditions":sorted(conditions),
        "parameters":sorted(parameters), "conversions":conversions,
        "controls":[item["key"] for item in scene_controls if any(
            cid.endswith(":"+item["key"]) for cid in conditions
        )],
    }
