from __future__ import annotations

from dataclasses import replace
from math import ceil, floor

import pytest
from fastapi.testclient import TestClient

from core.application.build import assemble_build
from core.presentation.build_preview import out_of_combat_penetration_force, out_of_combat_stat_breakdown
from core.presentation.base_stats import character_base_stats
from core.presentation.registry import build_registered_build_preview
from core.types import (
    BuildContributionLayer, BuildMode, BuildSource, BuildSourceType, BuildStatContribution,
    CharacterBuildDefinition, CharacterId, CharacterSnapshot, CharacterStat, Resolved,
    Unresolved, UnresolvedReason,
)
from web.api import app


client = TestClient(app)


def test_attack_breakdown_counts_weapon_as_white_and_discs_as_additional() -> None:
    response = client.post("/api/v1/builds/preview", json={
        "character_id": "character:1431", "wengine_id": "wengine:14143",
        "drive_discs": [
            {"slot": 2, "set_id": "drive-disc:31000", "main_stat": "attack-flat", "substats": []},
            {"slot": 6, "set_id": "drive-disc:31000", "main_stat": "attack-percent", "substats": []},
        ],
    })
    assert response.status_code == 200, response.text
    panel = response.json()
    white = 938 + 743
    assert panel["stat_breakdown"]["attack"]["white_value"] == pytest.approx(white)
    assert panel["stat_breakdown"]["attack"]["additional_value"] == pytest.approx(504 + 316)
    assert panel["out_of_combat_stats"]["attack"] == pytest.approx(white + 504 + 316)


@pytest.mark.parametrize("stat,main,ratio", [
    ("hp", "hp-percent", 0.30), ("defense", "defense-percent", 0.48),
    ("anomaly_mastery", "anomaly-mastery-percent", 0.30),
    ("energy_regen", "energy-regen-percent", 0.60),
])
def test_percentage_panel_breakdown_uses_the_matching_white_stat(stat, main, ratio) -> None:
    response = client.post("/api/v1/builds/preview", json={
        "character_id": "character:1431", "drive_discs": [
            {"slot": 6, "set_id": "drive-disc:31000", "main_stat": main, "substats": []},
        ],
    })
    assert response.status_code == 200, response.text
    panel = response.json()
    white = panel["base_stats"][stat]
    assert panel["stat_breakdown"][stat]["white_value"] == white
    additional = white * ratio
    if stat != "energy_regen":
        additional = ceil(additional) if stat == "hp" else floor(additional)
    assert panel["stat_breakdown"][stat]["additional_value"] == pytest.approx(additional)
    assert panel["out_of_combat_stats"][stat] == pytest.approx(white + additional)


def test_unknown_flat_addition_keeps_white_value_but_unknown_weapon_white_stays_missing() -> None:
    owner = CharacterId("character:1431")
    base = character_base_stats(owner)
    for layer, expected_white in (
        (BuildContributionLayer.OUT_OF_COMBAT_FLAT, int(base.attack.value)),
        (BuildContributionLayer.WHITE_VALUE, None),
    ):
        build = assemble_build(CharacterBuildDefinition(
            character_id=owner, level=60, mode=BuildMode.EQUIPMENT_BUILD, base_stats=base,
            contributions=(BuildStatContribution(
                contribution_id="unknown-attack", source=BuildSource("unknown", BuildSourceType.WENGINE, "Unknown"),
                stat=CharacterStat.ATTACK, layer=layer,
                value=Unresolved(UnresolvedReason.MISSING_DATA, "Unknown contribution"),
            ),),
        ))
        result = out_of_combat_stat_breakdown(build)["attack"]
        assert result.white_value == expected_white
        assert result.additional_value is None


def test_ye_level_60_base_stats_are_normalized_from_fixed_nanoka_record() -> None:
    stats = character_base_stats("character:1431")

    assert stats.hp.value == pytest.approx(7673.7042)
    assert stats.attack.value == pytest.approx(938.2102)
    assert stats.defense.value == pytest.approx(606.5977)
    assert stats.impact.value == 83
    assert stats.crit_rate.value == pytest.approx(0.194)
    assert stats.crit_damage.value == pytest.approx(0.50)
    assert stats.anomaly_mastery.value == 93
    assert stats.anomaly_proficiency.value == 94
    assert stats.energy_regen.value == pytest.approx(1.2)


def test_live_build_preview_returns_real_base_and_current_panel() -> None:
    response = client.post(
        "/api/v1/builds/preview",
        json={
            "character_id": "character:1431",
            "level": 60,
            "wengine_id": "wengine:14143",
            "wengine_level": 60,
            "wengine_refinement": 1,
            "drive_discs": [],
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["complete"] is True
    assert payload["base_stats"]["attack"] == 938
    assert payload["base_stats"]["crit_rate"] == pytest.approx(0.194)
    # 938 character attack + 743 W-Engine white attack.
    assert payload["out_of_combat_stats"]["attack"] == pytest.approx(1681)
    assert any(
        item["source_type"] == "character" and item["source_label"] == "叶瞬光·角色基础"
        for item in payload["provenance"]
    )
    assert any(
        item["source_type"] == "w-engine" and item["stat"] == "attack"
        for item in payload["provenance"]
    )


def test_live_rupture_panel_displays_force_from_final_out_of_combat_stats() -> None:
    yixuan_response = client.post(
        "/api/v1/builds/preview",
        json={"character_id": "character:1371", "level": 60, "drive_discs": []},
    )
    assert yixuan_response.status_code == 200, yixuan_response.text
    yixuan = yixuan_response.json()
    stats = yixuan["out_of_combat_stats"]
    assert stats["penetration_force"] == 261 + 837

    equipped_response = client.post(
        "/api/v1/builds/preview",
        json={
            "character_id": "character:1371",
            "level": 60,
            "wengine_id": "wengine:14137",
            "wengine_level": 60,
            "wengine_refinement": 1,
            "drive_discs": [],
        },
    )
    assert equipped_response.status_code == 200, equipped_response.text
    equipped = equipped_response.json()
    equipped_stats = equipped["out_of_combat_stats"]
    assert equipped_stats["attack"] > equipped["base_stats"]["attack"]
    assert equipped_stats["penetration_force"] == pytest.approx(
        floor(0.30 * equipped_stats["attack"]) + floor(0.10 * equipped_stats["hp"])
    )

    ye_response = client.post(
        "/api/v1/builds/preview",
        json={"character_id": "character:1431", "level": 60, "drive_discs": []},
    )
    assert ye_response.status_code == 200, ye_response.text
    assert "penetration_force" not in ye_response.json()["out_of_combat_stats"]


def test_live_force_preserves_unresolved_attack_instead_of_showing_zero() -> None:
    base = character_base_stats("character:1371")
    snapshot = CharacterSnapshot(
        character_id=CharacterId("character:1371"),
        level=60,
        settlement_stats=replace(
            base,
            attack=Unresolved(
                reason=UnresolvedReason.MISSING_DATA,
                notes="attack not resolved",
            ),
        ),
    )
    assert out_of_combat_penetration_force(snapshot) is None


def test_partial_drive_disc_preview_preserves_known_values_and_display_metadata() -> (
    None
):
    response = client.post(
        "/api/v1/builds/preview",
        json={
            "character_id": "character:1431",
            "level": 60,
            "drive_discs": [
                {
                    "slot": 4,
                    "set_id": "drive-disc:31000",
                    "main_stat": None,
                    "substats": [
                        {"stat": "crit-rate", "roll_count": 1},
                        {"stat": "attack-flat", "roll_count": 2},
                    ],
                }
            ],
        },
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["complete"] is False
    assert payload["out_of_combat_stats"]["crit_rate"] == pytest.approx(0.218)
    disc = payload["drive_discs"][0]
    assert disc["main_stat"] is None
    assert disc["complete"] is False
    crit = next(item for item in disc["substats"] if item["stat_key"] == "crit-rate")
    assert crit["label"] == "暴击率"
    assert crit["value_per_roll"] == pytest.approx(0.024)
    assert crit["display_value_per_roll"] == "2.4%"
    assert crit["roll_count"] == 1
    assert crit["total_value"] == pytest.approx(0.024)
    assert crit["display_total_value"] == "2.4%"
    assert any(item["blocking"] for item in payload["diagnostics"])


def test_build_preview_and_non_max_level_are_explicit() -> None:
    response = client.post(
        "/api/v1/builds/preview",
        json={"character_id": "character:1311", "level": 60},
    )
    assert response.status_code == 200
    assert response.json()["base_stats"]["attack"] == pytest.approx(715)

    with pytest.raises(ValueError, match="only available at level 60"):
        build_registered_build_preview("character:1431", level=59)
