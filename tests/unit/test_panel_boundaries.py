"""In-game panel checkpoints and transfer across the out-of-combat boundary."""

import pytest
from fastapi.testclient import TestClient

from core.presentation.calculation_service import calculate_payload
from core.presentation.registry import build_registered_build_preview
from web.api import app

client = TestClient(app)
PHOENIX = "character:1641"
REMIELLE = "character:1581"
ALICE = "character:1401"


def _disc(slot, set_id, main, rolls):
    # Fill unused rolls without adding HP or ATK. Only the tested inputs matter.
    keys = list(rolls)
    for key in (
        "defense-flat",
        "defense-percent",
        "penetration-flat",
        "crit-damage",
        "crit-rate",
    ):
        if len(keys) == 4:
            break
        if key != main and key not in keys:
            keys.append(key)
    counts = [rolls.get(key, 1) for key in keys]
    counts[-1] += 8 - sum(counts)
    return {
        "slot": slot,
        "set_id": f"drive-disc:{set_id}",
        "main_stat": main,
        "substats": [
            {"stat": key, "roll_count": count} for key, count in zip(keys, counts)
        ],
    }


def _build(weapon, sets, mains, percent, flat):
    discs = []
    for slot, (set_id, main, p, f) in enumerate(
        zip(sets, mains, percent, flat, strict=True), 1
    ):
        rolls = {k: v for k, v in (("attack-percent", p), ("attack-flat", f)) if v}
        discs.append(_disc(slot, set_id, main, rolls))
    return {
        "level": 60,
        "build_mode": "equipment-build",
        "wengine_id": weapon,
        "drive_discs": discs,
    }


def _request(builds, move, rules):
    team = list(builds)
    return {
        "primary_character_id": team[0],
        "team_character_ids": team,
        "formation_character_ids": team,
        "supporting_character_ids": team[1:],
        "compile_configs": {cid: {"core_level": 7, "cinema_level": 0} for cid in team},
        "move_entry_id": move,
        "condition_values": {},
        "character_builds": builds,
        "enemy": {
            "enemy_id": "enemy:panel",
            "level": 70,
            "initial_defense": 794,
            "damage_resistance": {},
            "damage_reduction": 0,
            "stun_vulnerability_bonus": 0,
            "is_stunned": False,
        },
        "enabled_rule_item_ids": rules,
    }


def test_two_agent_transfer_uses_displayed_attack_and_keeps_fractional_buff():
    # Reconstruct the measured ATK layers without depending on external exports.
    common = ["hp-flat", "attack-flat", "defense-flat", "anomaly-proficiency-flat"]
    builds = {
        PHOENIX: _build(
            "wengine:14164",
            [31300, 31300, 33000, 31300, 31300, 33000],
            common + ["fire-damage-bonus", "anomaly-mastery-percent"],
            [2, 2, 2, 4, 3, 2],
            [0, 0, 0, 1, 0, 2],
        ),
        REMIELLE: _build(
            "wengine:14158",
            [34100, 34100, 31300, 31300, 34100, 34100],
            common + ["attack-percent", "attack-percent"],
            [1, 2, 2, 3, 0, 0],
            [0, 0, 2, 2, 0, 0],
        ),
    }
    for owner, white, extra in ((PHOENIX, 1585, 1086), (REMIELLE, 1566, 2271)):
        build = builds[owner]
        panel = build_registered_build_preview(
            owner, wengine_id=build["wengine_id"], discs=build["drive_discs"]
        )
        assert panel.complete
        assert panel.stat_breakdown["attack"].white_value == white
        assert panel.stat_breakdown["attack"].additional_value == extra
        assert panel.out_of_combat_stats["attack"] == white + extra

    rule = "rule:character:1581:extra-ability:team-initial-attack"
    p = _request(builds, "move-entry:character:1641:1641001", [rule])
    preview = client.post("/api/v1/moves/rules", json=p).json()
    assert rule in preview["rules"]
    assert preview["conversions"][
        "effect:character:1581:extra-ability:team-initial-attack"
    ] == pytest.approx(460.44)
    out = calculate_payload(p)
    assert [
        s["stats"]["attack"] for s in out["resolved_character_snapshots"]
    ] == pytest.approx([3131.44, 4297.44])


def test_alice_mastery_is_whole_before_conversion_but_proficiency_can_be_fractional():
    disc = _disc(6, 34100, "anomaly-mastery-percent", {"attack-flat": 2})
    build = {"level": 60, "build_mode": "equipment-build", "drive_discs": [disc]}
    panel = build_registered_build_preview(ALICE, discs=[disc])
    assert panel.out_of_combat_stats["anomaly_mastery"] == 184  # 142 × 1.30
    p = _request(
        {ALICE: build, REMIELLE: {"level": 60, "build_mode": "equipment-build"}},
        "move-entry:alice:1401:physical-anomaly",
        ["rule:alice:1401:extra-ability"],
    )
    preview = calculate_payload(p, preview_rules=True)
    assert preview["conversions"][
        "effect:character:1401:extra-ability:anomaly-mastery-to-proficiency"
    ] == pytest.approx(70.4)
    assert calculate_payload(p)["resolved_character_snapshots"][0]["stats"][
        "anomaly_proficiency"
    ] == pytest.approx(188.4)


def test_selected_move_hides_locked_rules_and_unrelated_damage_but_retains_activation():
    builds = {
        REMIELLE: {"level": 60, "build_mode": "equipment-build"},
        PHOENIX: {"level": 60, "build_mode": "equipment-build"},
    }
    p = _request(builds, "move-entry:character:1581:basic-flutter-1", [])
    p["luminance_source_slots"] = [
        {
            "source_character_id": PHOENIX,
            "slot_id": "slot-1",
            "kind": "ordinary-anomaly",
        }
    ]
    prism = "condition:remielle:enemy-prism-active"
    flare = "rule:character:1581:core:flare-ap-multiplier"
    basic = calculate_payload(p, preview_rules=True)
    assert flare not in basic["rules"]
    assert "condition:remielle:phase-shift-damage-active" in basic["conditions"]
    p["move_entry_id"] = "move-entry:character:1581:basic-vertical-rainbow"
    charged = calculate_payload(p, preview_rules=True)
    assert flare in charged["rules"]
    assert prism not in charged["conditions"]
    p["compile_configs"][REMIELLE]["cinema_level"] = 2
    assert prism in calculate_payload(p, preview_rules=True)["conditions"]


YIXUAN = "character:1371"
LUCIA = "character:1451"


def _yixuan_discs():
    # Only the rolls that contribute to HP/ATK matter for the panel measurement.
    return [
        _disc(1, 33100, "hp-flat", {"hp-percent": 2}),
        _disc(2, 32700, "attack-flat", {"hp-percent": 2}),
        _disc(3, 32700, "defense-flat", {"hp-percent": 1}),
        _disc(4, 33100, "crit-damage", {"hp-percent": 2, "attack-percent": 2}),
        _disc(5, 33100, "ether-damage-bonus", {"hp-percent": 2, "hp-flat": 2}),
        _disc(6, 33100, "hp-percent", {}),
    ]


@pytest.mark.parametrize("removed,hp,atk,force", [
    ((), 18919, 2027, 2499),
    ((1,), 16217, 2027, 2229),
    ((2, 5, 6), 15179, 1711, 2030),
])
def test_rupture_initial_panel_whole_points(removed, hp, atk, force):
    discs = [d for d in _yixuan_discs() if d["slot"] not in removed]
    panel = build_registered_build_preview(YIXUAN, wengine_id="wengine:14137", discs=discs)
    assert panel.complete
    assert panel.stat_breakdown["hp"].white_value == 8373
    assert panel.stat_breakdown["hp"].additional_value == hp - 8373
    stats = panel.out_of_combat_stats
    assert (stats["hp"], stats["attack"], stats["penetration_force"]) == (hp, atk, force)


def test_yixuan_lucia_rounding_and_shared_followup_cooldown():
    builds = {
        YIXUAN: dict(level=60, build_mode="equipment-build", wengine_id="wengine:14137",
                      drive_discs=_yixuan_discs()),
        LUCIA: dict(level=60, build_mode="equipment-build", wengine_id="wengine:14145"),
    }
    p = _request(builds, "move-entry:character:1371:basic-xiaoyun-jin-1", [
        "rule:character:1451:core:ether-curtain-team-hp",
        "rule:wengine:14145:owner:1451:team-damage-buff",
        "rule:character:1451:core:additional-attack",
        "rule:character:1371:extra-ability:lightning",
    ])
    p["condition_values"] = {
        "condition:lucia:spring-curtain-active": True,
        "condition:wengine:14145:owner:1451:veil-triggered-buff-active": True,
        "condition:lucia:dream-active": True,
        "condition:lucia:additional-attack-ready": True,
        "condition:yixuan:perfect-support-switch-out-active": True,
    }
    p["selected_trigger_inputs"] = [{
        "input_id": "scenario-trigger:effect:character:1371:extra-ability:lightning:actor",
        "actor_id": LUCIA,
    }]
    result = calculate_payload(p)
    assert result["totals"]["expected"]["complete"]
    assert [event["dealer_id"] for event in result["events"]] == [YIXUAN, YIXUAN, LUCIA]
    for event in result["events"][:2]:
        values = {item["node"]: item["value"]
                  for item in event["modes"]["expected"]["calculation_breakdown"]}
        assert values["character.current.max-hp"] == 22703
        assert values["penetration.initial-force"] == 2499
        assert values["penetration.force"] == pytest.approx(2877.4)
