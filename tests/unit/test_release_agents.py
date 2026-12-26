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


@pytest.mark.parametrize("move,cinema,rate", [
    ("1601011", 0, 0.6), ("1601101", 0, 0), ("1601101", 2, 0.3 * 1.35),
    ("1601011", 6, 0.6 * 2),
])
def test_ember_is_separate_in_every_mode_even_with_retired_draft_inputs(move, cinema, rate):
    p = request([1601], move, cinema=cinema, active=["1601:first"])
    original = run(p)
    p["parameter_values"]["parameter:character:1601:stored"] = 3210
    p["enabled_rule_item_ids"].extend(
        f"rule:character:1601:{name}" for name in ("stored", "detonate", "echo")
    )
    result = run(p)
    assert original["totals"] == result["totals"]
    for name in ("ember", "other-ember"):
        key = f"rule:character:1601:{name}"
        if key in p["enabled_rule_item_ids"]:
            p["enabled_rule_item_ids"].remove(key)
    disabled = run(p)
    for mode, total in result["totals"].items():
        assert "sharpened.ember-damage" not in nodes(result, mode=mode)
        assert total["ember_gain"] == pytest.approx(total["value"] * rate)
        assert total["value"] == disabled["totals"][mode]["value"]
        assert disabled["totals"][mode]["ember_gain"] == 0


def test_ember_aggregates_destruction_once_and_accepts_claret():
    result = run(request([1601], "1601104", cinema=6, params={"1601:marks": 3}))
    assert result["events"][1]["repeat_count"] == 3
    for mode, total in result["totals"].items():
        parent, child = (e["modes"][mode] for e in result["events"])
        assert child["ember_gain"] == pytest.approx(child["value"] * 3 * 0.4 * 1.35)
        assert total["ember_gain"] == pytest.approx(parent["ember_gain"] + child["ember_gain"])
        assert total["value"] == pytest.approx(parent["value"] + child["value"] * 3)
    result = run(request([1611, 1601], "1611021", cinema=6))
    child = result["events"][1]["modes"]["expected"]
    assert result["totals"]["expected"]["ember_gain"] == pytest.approx(child["value"] * 0.4 * 1.35)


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
    assert nodes(result)["damage.special-independent-region"] == pytest.approx(1.18)
    assert nodes(result)["vulnerability.enemy-normal"] == 0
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
    assert stats(result, 1)["defense"] == pytest.approx(441 + 920 * 1.25)
    assert stats(result, 2)["attack"] == pytest.approx(741 + 800)
    assert stats(result, 1)["attack"] == pytest.approx(626)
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


def test_turbulence_scorch_rule_preview_prism_def_ignore_and_no_derived_panel_errors():
    p = request([1641, 1561, 1581], "disorder", cinema=0, weapon=True)
    p["compile_configs"]["character:1581"]["cinema_level"] = 2
    p["turbulence_mode"] = "full"
    # Simulate initial UI state where Scorch and Prism are off, so their gated
    # rules are not yet enabled in the request.
    p["condition_values"]["condition:character:1641:scorch"] = False
    p["condition_values"]["condition:remielle:enemy-prism-active"] = False
    p["enabled_rule_item_ids"] = [
        rid
        for rid in p["enabled_rule_item_ids"]
        if rid
        not in {
            "rule:character:1641:crit",
            "rule:character:1641:scorch",
            "rule:character:1641:extra",
            "rule:character:1581:cinema2:team-anomaly-defense-ignore-on-prism",
        }
    ]
    preview_data = calculate_payload(p, preview_rules=True)
    assert "condition:character:1641:scorch" in preview_data["conditions"]
    assert "condition:remielle:enemy-prism-active" in preview_data["conditions"]
    assert "rule:character:1641:crit" in preview_data["rules"]
    assert "rule:character:1641:scorch" in preview_data["rules"]
    assert (
        "rule:character:1581:cinema2:team-anomaly-defense-ignore-on-prism"
        in preview_data["rules"]
    )

    p_active = request(
        [1641, 1561, 1581],
        "disorder",
        cinema=2,
        weapon=True,
        active=["1641:scorch"],
    )
    p_active["condition_values"].update(
        {
            "condition:remielle:enemy-prism-active": True,
            "condition:velina:broad-cyclone-dissipating": True,
            "condition:velina:enemy-wind-weathered": True,
        }
    )
    p_active["turbulence_mode"] = "full"
    result = run(p_active)
    assert result["totals"]["expected"]["complete"] is True
    assert not [d for d in result.get("diagnostics", []) if d["blocking"]]
    by_subtype = {
        e.get("damage_subtype") or e["damage_type"]: i
        for i, e in enumerate(result["events"])
    }
    turb_nodes = nodes(result, by_subtype["turbulence"])
    discharge_nodes = nodes(result, by_subtype["discharge"])
    direct_nodes = nodes(result, by_subtype["direct"])
    assert turb_nodes["anomaly.attribute.crit-rate"] > 0.3
    assert turb_nodes["anomaly.turbulence.crit-region"] > 1.0
    assert turb_nodes["defense.damage-ignore"] == pytest.approx(0.15)
    assert discharge_nodes["defense.damage-ignore"] == pytest.approx(0.15)
    assert direct_nodes["defense.damage-ignore"] == pytest.approx(0.0)


@pytest.mark.parametrize("move", ["1611020", "1611021"])
@pytest.mark.parametrize("marked", [False, True])
def test_claret_c6_destruction_inherits_during_bonuses_once(move, marked):
    p = request([1611], move, cinema=6, active=["1611:scarlet"] if marked else [])
    result = run(p)
    expected = stats(run(request([1611], "1611001", cinema=6)))["crit_rate"] + 0.3
    for index in (0, 1):
        assert nodes(result, index)["character.current.crit-rate"] == pytest.approx(expected)
        assert nodes(result, index)["resistance.damage-ignore"] == pytest.approx(0.18)


def test_claret_marked_crit_counts_toward_bloodmarrow_conversion():
    p = request([1611], "1611001", active=["1611:scarlet"])
    owner = p["primary_character_id"]
    panel = dict(build_registered_build_preview(owner).base_stats, crit_rate=0.6)
    p["character_builds"][owner].update(
        base_stats=panel, wengine_id="wengine:13021", wengine_refinement=1
    )
    p["enabled_rule_item_ids"] = [
        "rule:character:1611:crit-marked",
        "rule:wengine:13021:owner:1611:overcap-crit-damage",
    ]
    result = run(p)
    assert stats(result)["crit_rate"] == pytest.approx(1.1)
    assert nodes(result)["damage.normal-bonus"] == pytest.approx(0.048)
    p["condition_values"].clear()
    assert nodes(run(p))["damage.normal-bonus"] == 0


@pytest.mark.parametrize("support,suffix", [
    (1031, "cinema6:target-crit-rate-stacks"),
    (1521, "cinema6:team-bone-erosion"),
    (1481, "cinema6:after-sound-hit"),
    (1451, "core:additional-attack"),
    (1371, "cinema1:lightning"),
])
def test_sharpened_hits_support_crit_and_trigger_one_teammate_follow_up(support, suffix):
    p = request([1611, support], "1611021", cinema=6)
    owner = f"character:{support}"
    definition = compile_registered_definition(
        owner, p["compile_configs"][owner], p["team_character_ids"], strict=False
    )
    rule = next(r for r in definition.rule_items if r.rule_id.endswith(suffix))
    p["enabled_rule_item_ids"] = ["rule:character:1611:free", rule.rule_id]
    p["condition_values"] = {key: True for key in rule.condition_ids}
    if support == 1031:
        p["parameter_values"] = {"parameter:nicole:cinema6-target-crit-stacks": 10}
    if support == 1481:
        p["parameter_values"] = {"parameter:dialyn:after-sound-hit-count": 1}
        p["selected_trigger_inputs"] = [{
            "input_id": "scenario-trigger:effect:character:1481:cinema6:after-sound-hit:actor",
            "actor_id": p["primary_character_id"],
        }]
    result = run(p)
    if support == 1031:
        for index in (0, 1):
            assert nodes(result, index)["character.current.crit-rate"] == pytest.approx(
                stats(result)["crit_rate"] + 0.15
            )
    else:
        assert [e["dealer_id"] for e in result["events"]] == ["character:1611"] * 2 + [owner]


def test_robin_sharp_crit_and_roxy_duration_do_not_leak_into_direct_hit_trace():
    p = request([1631, 1661, 1621], "1631001", weapon=True)
    p["condition_values"] = {"condition:wengine:14166:owner:1661:shield": True}
    result = run(p)
    paths = {m["modifier_path"] for m in result["events"][0]["common_application_trace"]["applied_modifiers"]}
    assert "sharpened.crit-damage" not in paths
    assert "anomaly.attribute.duration-bonus" not in paths


def test_weathering_single_switch_and_legacy_inputs_apply_both_bonuses_once():
    p = request([1631, 1621, 1561], "1631001")
    key = "condition:enemy:wind-weathered"
    conditions = calculate_payload(p, preview_rules=True)["conditions"]
    assert [c for c in conditions if "weathered" in c or "winded" in c] == [key]
    for selected in ([key], ["condition:velina:enemy-wind-weathered", "condition:character:1621:winded"]):
        p["condition_values"] = dict.fromkeys(selected, True)
        values = nodes(run(p))
        assert values["damage.special-independent-region"] == pytest.approx(1.18)
        assert values["vulnerability.enemy-normal"] == 0
    p["condition_values"][key] = False
    values = nodes(run(p))
    assert values["damage.special-independent-region"] == 1
    assert values["vulnerability.enemy-normal"] == 0


@pytest.mark.parametrize("wind", [1561, 1621, 1631])
def test_weathering_can_disable_automatic_turbulence(wind):
    p = request([1641, wind], "disorder")
    p["condition_values"] = {"condition:enemy:wind-weathered": False}
    assert run(p)["events"][0]["damage_type"] == "disorder"
    p["condition_values"]["condition:enemy:wind-weathered"] = True
    assert run(p)["events"][0]["damage_subtype"] == "turbulence"


@pytest.mark.parametrize("level,amount", [(30, 440), (60, 800)])
def test_roxy_and_robin_scale_with_their_own_manual_build_level(level, amount):
    p = request([1621, 1631, 1661], "1621001")
    for owner in ("character:1621", "character:1661"):
        p["character_builds"][owner] = dict(
            level=level, build_mode="manual-panel",
            out_of_combat_stats=build_registered_build_preview(owner).out_of_combat_stats,
        )
    result = run(p)
    assert nodes(result)["damage.normal-bonus"] == pytest.approx(amount / 1000)
    assert [t["resolved_value"] for t in result["panel_traces"]
            if t["owner_character_id"] == "character:1661"] == [amount]


def test_severian_entry_chain_is_not_a_heavy_hit_for_kafka():
    p = request([1631, 1651], "entry-chain", cinema=4,
                active=["1651:chain-ready", "1651:target-has-anomaly"])
    assert len(run(p)["events"]) == 1
    p["move_entry_id"] = "move-entry:character:1631:1631012"
    assert run(p)["events"][1]["damage_subtype"] == "arc"


@pytest.mark.parametrize(
    "supports, expected",
    [([1561], 1.10), ([1631], 1.10), ([1621], 1.18), ([1621, 1561], 1.18),
     ([1631, 1621], 1.18), ([1561, 1631], 1.10)],
)
def test_pyrois_current_infusion_is_independent_and_applied_once(supports, expected):
    p = request([1551, *supports], "ultimate-military-execution")
    weathered = "condition:enemy:wind-weathered"
    infused = "condition:enemy:infused-ether"
    p["condition_values"] = {weathered: True, infused: True}
    d = nodes(run(p))
    assert d["damage.special-independent-region"] == pytest.approx(expected)
    assert d["vulnerability.enemy-normal"] == 0
    p["condition_values"][weathered] = False
    assert nodes(run(p))["damage.special-independent-region"] == 1


def test_roxy_current_infusion_and_timed_crit_bonus_are_distinct():
    p = request([1551, 1621], "ultimate-military-execution")
    p["condition_values"] = {
        "condition:enemy:wind-weathered": True,
        "condition:character:1621:infusion-ether": True,
        "condition:enemy:infused-fire": True,
    }
    previous = nodes(run(p))
    assert previous["damage.special-independent-region"] == 1
    del p["condition_values"]["condition:enemy:infused-fire"]
    p["condition_values"]["condition:character:1621:current-ether"] = True
    current = nodes(run(p))
    assert current["damage.special-independent-region"] == pytest.approx(1.18)
    assert current["character.current.crit-damage"] == previous["character.current.crit-damage"]
