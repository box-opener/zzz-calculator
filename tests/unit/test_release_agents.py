"""Regression cases for Nanoka 3.4 release characters and their team interactions."""

from math import isfinite

import pytest

from core.application.characters.live34 import AGENTS
from core.application.equipment.wengine import (
    WEngineBuildInput,
    compile_wengine,
    signature_wengine_id_for,
)
from core.data.loader import load_character_record
from core.presentation.calculation_service import calculate_payload
from core.presentation.registry import (
    build_registered_build_preview,
    compile_registered_definition,
    registration_for,
)


def request(ids, move, *, cinema=0, weapon=False, active=(), params=None):
    team = [f"character:{i}" for i in ids]
    cfg = {i: dict(core_level=7, cinema_level=cinema) for i in team}
    builds = {}
    enabled = []
    for owner in team:
        d = compile_registered_definition(owner, cfg[owner], team, strict=False)
        enabled.extend(
            x.rule_id for x in d.rule_items if x.eligibility.value == "eligible"
        )
        builds[owner] = dict(level=60, build_mode="equipment-build")
        if weapon:
            engine = signature_wengine_id_for(owner)
            builds[owner].update(
                wengine_id=engine, wengine_level=60, wengine_refinement=1
            )
            w = compile_wengine(
                WEngineBuildInput(engine, owner),
                owner_capabilities=registration_for(owner).equipment_capabilities,
            )
            enabled.extend(
                x.rule_id for x in w.rule_items if x.eligibility.value == "eligible"
            )
    return dict(
        primary_character_id=team[0],
        team_character_ids=team,
        supporting_character_ids=team[1:],
        formation_character_ids=team,
        move_entry_id=f"move-entry:{team[0]}:{move}",
        compile_configs=cfg,
        character_builds=builds,
        enemy=dict(
            enemy_id="enemy:release",
            level=70,
            initial_defense=794.0,
            damage_resistance={},
            damage_reduction=0.0,
            stun_vulnerability_bonus=0.5,
            is_stunned=True,
        ),
        condition_values={f"condition:character:{item}": True for item in active},
        parameter_values={
            f"parameter:character:{k}": v for k, v in (params or {}).items()
        },
        enabled_rule_item_ids=enabled,
        rule_stack_counts={},
        selected_trigger_inputs=[],
    )


def run(payload):
    result = calculate_payload(payload)
    assert all(
        t["complete"] and isfinite(t["value"]) for t in result["totals"].values()
    ), result["diagnostics"]
    return result


def nodes(result, index=0, mode="expected"):
    return {
        x["node"]: x["value"]
        for x in result["events"][index]["modes"][mode]["calculation_breakdown"]
    }


def stats(result, index=0):
    return result["resolved_character_snapshots"][index]["stats"]


@pytest.mark.parametrize("owner", AGENTS)
@pytest.mark.parametrize("cinema", (0, 6))
def test_release_curves_execute_with_matching_signature(owner, cinema):
    numeric = owner.split(":")[-1]
    raw = load_character_record(owner)
    assert raw["source_version"] == "3.4"
    assert (
        raw["source_url"]
        == f"https://static.nanoka.cc/zzz/3.4/zh/character/{numeric}.json"
    )
    assert signature_wengine_id_for(owner) == f"wengine:14{numeric[:3]}"
    definition = compile_registered_definition(
        owner, dict(core_level=7, cinema_level=cinema), [owner]
    )
    assert not definition.diagnostics
    assert (
        len(definition.move_entries)
        == {
            "1601": 34,
            "1611": 25,
            "1621": 20,
            "1631": 17 + int(cinema >= 1),
            "1641": 20,
            "1651": 20 + int(cinema >= 4),
            "1661": 15,
        }[numeric]
    )
    p = request([numeric], "", cinema=cinema, weapon=True)
    for move in definition.move_entries:
        p["move_entry_id"] = move.entry_id
        result = run(p)
        assert result["events"] and result["totals"]["expected"]["value"] > 0


@pytest.mark.parametrize(
    "owner,key,level,rate",
    [
        (1601, "1601114", "basic-attack", 1.619),
        (1611, "1611013", "special-attack", 16.256),
    ],
)
def test_neutral_destruction_and_crit_build(owner, key, level, rate):
    p = request([owner], key)
    result = run(p)
    assert result["events"][0]["damage_type"] == "sharpened"
    assert nodes(result)["damage.skill-multiplier"] == pytest.approx(rate)
    assert nodes(result)["sharpened.crit-damage"] == 1.5
    assert nodes(result, mode="full-crit")["sharpened.crit-region"] == 6.25
    assert nodes(result, mode="non-crit")["sharpened.crit-region"] == 1
    cid = p["primary_character_id"]
    preview = build_registered_build_preview(cid).out_of_combat_stats
    assert preview["crit_rate"] == pytest.approx(0.338 + 0.5 * 0.35)
    assert preview["crit_damage"] == 0.5
    p["enabled_rule_item_ids"].remove(f"rule:{cid}:initial-crit")
    assert stats(run(p))["crit_rate"] == pytest.approx(
        0.338 + (0.4 if owner == 1601 else 0)
    )
    p["compile_configs"][cid]["skill_levels"] = {level: 1}
    assert nodes(run(p))["damage.skill-multiplier"] < rate


@pytest.mark.parametrize(
    "rate,factor", [(0, 1), (0.5, 1.75), (1, 2.5), (1.5, 4.375), (2, 6.25), (3, 6.25)]
)
def test_manual_sharp_rolls_never_convert_combat_crit_damage(rate, factor):
    p = request([1611], "1611001")
    cid = p["primary_character_id"]
    panel = build_registered_build_preview(cid).out_of_combat_stats
    panel.update(crit_rate=rate, crit_damage=9.0, defense=1000.0, attack=1.0)
    p["character_builds"][cid] = dict(level=60, out_of_combat_stats=panel)
    result = run(p)
    assert nodes(result)["sharpened.crit-region"] == pytest.approx(factor)
    assert nodes(result)["damage.base-value"] == pytest.approx(1094)


def test_claret_cinema_child_has_no_chain_bonus_and_uses_special_level():
    p = request([1611], "1611020", cinema=6)
    result = run(p)
    assert len(result["events"]) == 2
    assert nodes(result)["damage.normal-bonus"] == pytest.approx(0.2)
    assert nodes(result, 1)["damage.normal-bonus"] == 0
    p["move_entry_id"] = "move-entry:character:1611:1611013"
    assert (
        nodes(result, 1)["damage.skill-multiplier"]
        == nodes(run(p))["damage.skill-multiplier"]
    )
    p["enabled_rule_item_ids"].remove("rule:character:1611:destruction")
    assert nodes(result, 1)["damage.skill-multiplier"] == pytest.approx(
        1.3 * nodes(run(p))["damage.skill-multiplier"]
    )


def test_sunbringer_ember_is_recorded_then_deducted_once_and_not_rescaled():
    p = request(
        [1601], "1601011", cinema=6, params={"1601:stored": 3210}, active=["1601:first"]
    )
    result = run(p)
    trace = nodes(result)
    hit = result["totals"]["expected"]["value"] - trace["sharpened.ember-damage"]
    assert trace["sharpened.ember-gain"] == pytest.approx(hit * 0.6 * 2)
    assert trace["sharpened.ember-damage"] == pytest.approx(3210 + hit * 0.6 * 2 * 1.8)
    p["move_entry_id"] = "move-entry:character:1601:1601104"
    p["parameter_values"]["parameter:character:1601:marks"] = 3
    hit = run(p)
    assert hit["events"][1]["repeat_count"] == 3
    assert nodes(hit)["sharpened.ember-damage"] == 0
    assert nodes(hit, 1)["sharpened.ember-gain"] == pytest.approx(
        hit["events"][1]["modes"]["expected"]["value"] * 0.4 * 1.35
    )


def test_roxy_crit_uses_owner_once_and_current_er_does_not_feed_initial():
    p = request(
        [1631, 1621],
        "1631006",
        weapon=True,
        active=["1621:infusion-fire", "1621:infusion-electric", "1621:winded"],
    )
    result = run(p)
    assert stats(result, 1)["impact"] == pytest.approx(128.8)
    assert nodes(result)["character.current.crit-damage"] == pytest.approx(
        0.788 + 0.6 + 0.434 * 0.4
    )
    assert nodes(result)["damage.special-independent-region"] == pytest.approx(1.1)
    assert nodes(result)["vulnerability.enemy-normal"] == pytest.approx(0.08)
    white = build_registered_build_preview(
        "character:1631", wengine_id="wengine:14163"
    ).out_of_combat_stats["attack"]
    assert stats(result)["attack"] == pytest.approx(
        white + stats(result)["crit_rate"] * 850
    )


@pytest.mark.parametrize(
    "eyes,repeats", [(0, [1]), (1, [1, 1, 1]), (2, [1, 2, 2]), (3, [1, 3, 1, 2])]
)
def test_roxy_cyclones(eyes, repeats):
    result = run(request([1621], "1621005", cinema=6, params={"1621:eyes": eyes}))
    assert [e["repeat_count"] for e in result["events"]] == repeats
    if eyes == 3:
        assert nodes(result, 2)["damage.skill-multiplier"] == pytest.approx(4.934 * 2.5)
        assert (
            nodes(result, 3)["damage.skill-multiplier"]
            == nodes(result, 2)["damage.skill-multiplier"]
        )


def test_robin_initial_hp_defense_cap_stun_recipient_and_guarantee():
    p = request(
        [1661, 1601, 1621], "1661006", cinema=6, active=["1661:aria", "1661:beat"]
    )
    cid = p["primary_character_id"]
    panel = build_registered_build_preview(cid).out_of_combat_stats
    panel["hp"] = 30000
    p["character_builds"][cid] = dict(level=60, out_of_combat_stats=panel)
    result = run(p)
    assert stats(result, 1)["defense"] == pytest.approx(441.1145 + 920 * 1.25)
    assert stats(result, 2)["attack"] == pytest.approx(741.2958 + 800)
    assert stats(result, 1)["attack"] == pytest.approx(626.0261)
    assert nodes(result, 1)["damage.base-value"] == pytest.approx(
        30000 * (0.44 + 16 * 0.08) * 2
    )
    assert (
        result["totals"]["expected"]["value"] == result["totals"]["full-crit"]["value"]
    )


def test_scorch_crit_scope_and_resistance_exclusions():
    active = ["1641:scorch", "1641:target-has-anomaly", "1661:ignore-res"]
    p = request([1641, 1651, 1661], "1641005", cinema=6, active=active)
    result = run(p)
    assert nodes(result)["resistance.damage-ignore"] == pytest.approx(0.30)
    assert nodes(result, 1)["resistance.damage-ignore"] == 0
    assert nodes(result, 1)["anomaly.discharge.crit-region"] == pytest.approx(
        1 + 0.3 * 1.05
    )
    assert nodes(result, 2)["anomaly.discharge.crit-region"] == pytest.approx(
        1 + 0.3 * 0.65
    )
    p["move_entry_id"] = "move-entry:character:1641:anomaly"
    assert nodes(run(p))["anomaly.attribute.crit-region"] == pytest.approx(
        1 + 0.3 * 0.65
    )
    p["move_entry_id"] = "move-entry:character:1641:disorder"
    assert not any("crit" in k for k in nodes(run(p)))
    assert nodes(run(p))["disorder.total-multiplier"] == 16.5
    wind = run(request([1641, 1621, 1631], "disorder", active=["1641:scorch"]))
    assert len(wind["events"]) == 1
    assert nodes(wind)["anomaly.turbulence.crit-region"] == pytest.approx(
        1 + 0.3 * 0.25
    )
    p = request([1581, 1641], "basic-vertical-rainbow", active=["1641:scorch"])
    p["luminance_source_slots"] = [
        dict(
            slot_id="slot-1",
            kind="ordinary-anomaly",
            source_character_id="character:1641",
        )
    ]
    assert nodes(run(p), 1)["anomaly.attribute.crit-region"] == pytest.approx(
        1 + 0.3 * 0.4
    )


def test_kafka_arc_bounces_shared_chain_and_stun_floor():
    p = request([1651, 1641], "1651019", active=["1651:target-has-anomaly"])
    result = run(p)
    assert nodes(result)["damage.skill-multiplier"] == pytest.approx(8.381 + 2.859)
    assert result["events"][1]["damage_subtype"] == "arc"
    p["parameter_values"]["parameter:character:1651:bounce"] = 3
    assert run(p)["events"][1]["modes"]["expected"]["value"] == pytest.approx(
        result["events"][1]["modes"]["expected"]["value"] / 8
    )
    p = request(
        [1641, 1651],
        "1641012",
        cinema=4,
        active=["1651:target-has-anomaly", "1651:chain-ready"],
    )
    assert run(p)["events"][1]["damage_subtype"] == "arc"
    p["enemy"]["is_stunned"] = False
    assert len(run(p)["events"]) == 1
    p["move_entry_id"] = "move-entry:character:1641:disorder"
    assert nodes(run(p))["vulnerability.effective-stun"] == pytest.approx(0.35)


@pytest.mark.parametrize("owner", AGENTS)
def test_all_release_core_levels_and_signature_refinements(owner):
    for level in range(1, 8):
        definition = compile_registered_definition(
            owner, dict(core_level=level, cinema_level=3), [owner]
        )
        assert not definition.diagnostics
    for refinement in range(1, 6):
        weapon = compile_wengine(
            WEngineBuildInput(
                signature_wengine_id_for(owner), owner, refinement=refinement
            ),
            owner_capabilities=registration_for(owner).equipment_capabilities,
        )
        assert weapon.complete and all(
            item.eligibility.value == "eligible" for item in weapon.rule_items
        )


def test_koleda_potential_converts_only_the_vanguard_branch():
    p = request([1611, 1101], "1611001")
    p["compile_configs"]["character:1101"]["potential_level"] = 6
    p["enabled_rule_item_ids"] = [
        "rule:character:1101:potential6:vanguard-sharp-crit",
        "rule:character:1101:potential6:non-vanguard-team-crit-damage",
    ]
    result = run(p)
    assert nodes(result)["sharpened.crit-damage"] == pytest.approx(1.62)
    assert stats(result)["crit_damage"] == pytest.approx(0.5)
    assert stats(result, 1)["crit_damage"] == pytest.approx(0.85)


def test_sharp_signature_and_robin_use_separate_bonus_and_crit_regions():
    p = request(
        [1601, 1621, 1661],
        "1601011",
        cinema=6,
        weapon=True,
        active=[
            "1601:day",
            "1601:united",
            "1621:infusion-fire",
            "1661:aria",
            "1661:ignore-res",
        ],
    )
    p["condition_values"].update(
        {
            "condition:wengine:14160:owner:1601:engaged": True,
            "condition:wengine:14166:owner:1661:shield": True,
        }
    )
    result = run(p)
    assert nodes(result)["sharpened.damage-region"] == pytest.approx(1 + 0.1 + 0.15)
    assert nodes(result)["sharpened.crit-damage"] == pytest.approx(
        1.5 + 0.25 + 0.434 * 0.2 + 0.15
    )
    assert nodes(result)["character.current.crit-rate"] == pytest.approx(
        0.513 + 0.2 + 0.4
    )
    assert nodes(result)["resistance.damage-ignore"] == pytest.approx(0.30)


def test_turbulence_orders_remaining_time_and_two_candidates():
    p = request([1641, 1621, 1631], "disorder", params={"1641:remaining": 4})
    result = run(p)
    assert nodes(result)["anomaly.turbulence.total-multiplier"] == 13
    choices = result["turbulence_candidates"]
    assert {c["trigger_id"] for c in choices} == {"character:1621", "character:1631"}
    assert sum(c["selected"] for c in choices) == 1
    assert result["totals"]["expected"]["value"] == max(c["value"] for c in choices)
    assert result["events"][0]["modes"]["expected"]["anomaly_effect_strength_trace"]
    p.update(turbulence_mode="full")
    assert nodes(run(p))["anomaly.turbulence.total-multiplier"] == 19
    p.update(turbulence_mode="remaining", turbulence_remaining_seconds=4.5)
    assert nodes(run(p))["anomaly.turbulence.total-multiplier"] == 13.5
    p["turbulence_remaining_seconds"] = 11
    with pytest.raises(ValueError, match="剩余时间"):
        calculate_payload(p)


def test_velina_as_second_trigger_without_a_previous_weathering_state():
    p = request([1641, 1561, 1621], "disorder")
    p.update(turbulence_mode="remaining", turbulence_remaining_seconds=4.5)
    result = run(p)
    choices = {c["trigger_id"]: c for c in result["turbulence_candidates"]}
    assert choices["character:1561"]["multiplier"] == 15
    assert choices["character:1561"]["selected"]
    assert choices["character:1621"]["multiplier"] == 13.5
    assert (
        len([e for e in result["events"] if e["damage_subtype"] == "turbulence"]) == 1
    )


def test_remielle_prism_on_ordinary_and_special_flare():
    p = request([1581, 1641], "basic-vertical-rainbow", cinema=2)
    p["luminance_source_slots"] = [
        dict(
            slot_id="slot-1",
            kind="ordinary-anomaly",
            source_character_id="character:1641",
        ),
        dict(
            slot_id="slot-2", kind="special-entry", source_character_id="character:1581"
        ),
    ]
    normal = run(p)
    p["condition_values"]["condition:remielle:enemy-prism-active"] = True
    enhanced = run(p)
    assert nodes(enhanced)["defense.damage-ignore"] == 0
    for i in (1, 2):
        assert nodes(normal, i)["defense.damage-ignore"] == 0
        assert nodes(enhanced, i)["defense.damage-ignore"] == pytest.approx(0.15)
        assert enhanced["events"][i]["modes"]["expected"][
            "anomaly_effect_strength_trace"
        ]
    p = request([1641, 1581], "1641005", cinema=2, active=["1641:target-has-anomaly"])
    assert run(p)["events"][1]["modes"]["expected"]["anomaly_effect_strength_trace"]


def test_release_discs_full_build_and_stun_wearer_threshold():
    from core.presentation.registry import build_registered_drive_disc_editor_view

    p = request([1601, 1621], "1601001", weapon=True)
    for who, set_id in (("character:1601", 34300), ("character:1621", 34400)):
        discs = []
        for slot, main in enumerate(
            ["hp-flat", "attack-flat", "defense-flat", "attack-percent"], 1
        ):
            substats = [
                "attack-percent" if slot == 2 else "attack-flat",
                "crit-rate",
                "crit-damage",
                "penetration-flat",
            ]
            discs.append(
                dict(
                    slot=slot,
                    set_id=f"drive-disc:{set_id}",
                    main_stat=main,
                    substats=[dict(stat=stat, roll_count=2) for stat in substats],
                )
            )
        p["character_builds"][who]["drive_discs"] = discs
        view = build_registered_drive_disc_editor_view(
            who, team_character_ids=p["team_character_ids"], discs=discs
        )
        assert all(rule.original_text and rule.modifiers for rule in view.rule_items)
        p["enabled_rule_item_ids"].extend(rule.rule_id for rule in view.rule_items)
        p["condition_values"].update(
            {c.condition_id: True for c in view.scenario_conditions}
        )
    result = run(p)
    assert nodes(result)["defense.damage-ignore"] == pytest.approx(0.4)
    assert nodes(result)["sharpened.damage-region"] == pytest.approx(1.08)
    assert stats(result, 1)["crit_damage"] == pytest.approx(0.5 + 0.384 + 0.30)
    p["enabled_rule_item_ids"].remove("rule:wengine:14162:owner:1621:crit-rate")
    assert nodes(run(p))["sharpened.damage-region"] == pytest.approx(1.0)
