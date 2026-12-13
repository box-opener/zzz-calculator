from __future__ import annotations

import re
from dataclasses import replace

import pytest

from core.application import CalculationScenario, assemble_build
from core.application.equipment import compile_wengine, load_wengine_raw_record
from core.application.equipment import WENGINE_ECLIPSE_REMAINS_ID
from core.application.equipment.wengine import (
    ASTRA_DAMAGE_BUFF_CONDITION_ID,
    WENGINE_ALICE_ID,
    WENGINE_ASTRA_ID,
    WENGINE_TRIGGER_ID,
    WENGINE_YE_ID,
    WENGINE_YUZUHA_ID,
    SIGNATURE_WENGINE_BY_CHARACTER,
    YE_VEIL_ACTIVE_CONDITION_ID,
    signature_wengine_id_for,
)
from core.application.equipment.wengine_ids import (
    WENGINE_ELECTRO_STORM_I_ID,
    WENGINE_ELECTRO_STORM_II_ID,
    WENGINE_ELECTRO_STORM_III_ID,
    WENGINE_IDENTITY_STANDARD_ID,
    WENGINE_IDENTITY_ALTERNATE_ID,
    WENGINE_ASH_COBALT_BLUE_ID,
    WENGINE_LUNAR_DECRESCENT_ID,
    WENGINE_LUNAR_NOVILUNA_ID,
    WENGINE_LUNAR_PLENILUNA_ID,
    WENGINE_LUNAR_STRING_ID,
    WENGINE_REVERB_MARK_I_ID,
    WENGINE_REVERB_MARK_II_ID,
    WENGINE_TURBULENCE_ARROW_ID,
    WENGINE_TURBULENCE_AXE_ID,
    WENGINE_TURBULENCE_CANNON_ID,
    WENGINE_STREET_SUPERSTAR_ID,
    WENGINE_TIME_SLICE_ID,
    WENGINE_RAINFOREST_GOURMAND_ID,
    WENGINE_STARLIGHT_ENGINE_ID,
    WENGINE_HUMAN_IS_MEAT_ID,
    WENGINE_ATTACK_SAMPLE_IDS,
    WENGINE_SUPPORT_SAMPLE_IDS,
)
from core.presentation.registry import compile_registered_definition, registration_for
from core.data.loader import supported_character_ids
from core.data.wengines.loader import load_wengine_record, supported_wengine_ids
from core.application.matching import (
    CharacterMatchProfile,
    EffectMatchContext,
    EffectMatchStatus,
    EffectMatcher,
    EnemyMatchProfile,
)
from core.application.rules import RuleEligibility
from core.types import (
    AnyFilter,
    BuildContributionLayer,
    BuildMode,
    BuildSource,
    BuildSourceType,
    BuildStatContribution,
    BattleStateId,
    CharacterId,
    CharacterBuildDefinition,
    CharacterStats,
    CharacterRole,
    CharacterStat,
    DamageTag,
    DamageDealerFilter,
    CreatedByEffectFilter,
    AnyFilter,
    DamageSubtype,
    DamageSubtypeFilter,
    DamageTypeFilter,
    DamageType,
    EquipmentOwnerCapabilities,
    EnemyId,
    EnemySnapshot,
    CalculationContext,
    CharacterSnapshot,
    EffectOperation,
    CurrentAttackValueSource,
    CurrentDefenseValueSource,
    DamageEventId,
    DamageEventMetadata,
    DirectDamageEvent,
    Element,
    ElementFilter,
    Resolved,
    RuleStackCondition,
    PanelStatDerivedValue,
    CalculationNode,
    SkillGroup,
    WEngineBuildInput,
    WEngineId,
    MoveId,
    FixedMultiplier,
    StandardCritRule,
    NotFilter,
)


def _base_stats(*, attack: float = 1000.0) -> CharacterStats:
    return CharacterStats(
        hp=Resolved(10000.0),
        attack=Resolved(attack),
        defense=Resolved(500.0),
        impact=Resolved(100.0),
        crit_rate=Resolved(0.5),
        crit_damage=Resolved(0.5),
        anomaly_mastery=Resolved(100.0),
        anomaly_proficiency=Resolved(100.0),
        penetration_rate=Resolved(0.0),
        penetration_flat=Resolved(0.0),
        energy_regen=Resolved(1.2),
        element_damage_bonus={Element.PHYSICAL: Resolved(0.0)},
    )


def test_signature_wengine_raw_records_keep_confirmed_max_level_values() -> None:
    astra = load_wengine_raw_record(str(WENGINE_ASTRA_ID))
    ye = load_wengine_raw_record(str(WENGINE_YE_ID))

    assert astra.base_attack == 713.0
    assert astra.advanced_stat_name == "攻击力"
    assert astra.advanced_stat_value == 0.30
    assert ye.base_attack == 743.0
    assert ye.advanced_stat_name == "暴击伤害"
    assert ye.advanced_stat_value == 0.48


def test_first_nanoka_catalog_wengine_has_lossless_live_source_and_all_refinements() -> None:
    record = load_wengine_record(str(WENGINE_LUNAR_PLENILUNA_ID))
    raw = load_wengine_raw_record(str(WENGINE_LUNAR_PLENILUNA_ID))
    assert raw.name == "「月相」-望"
    assert raw.rarity == "B"
    assert raw.specialty is CharacterRole.ATTACK
    assert raw.source_version == "3.2"
    assert raw.source_url == "https://static.nanoka.cc/zzz/3.2/zh/weapon/12001.json"
    assert record["source_index_url"] == "https://static.nanoka.cc/zzz/3.2/weapon.json"
    assert record["raw_nanoka_detail"]["level"]["60"]["rate"] == 94090
    assert record["catalog"]["atk"] == 475
    assert (raw.base_attack, raw.advanced_stat_name, raw.advanced_stat_value) == (
        475.0,
        "攻击力",
        0.20,
    )
    assert str(WENGINE_LUNAR_PLENILUNA_ID) in supported_wengine_ids()

    owner = CharacterId("character:1431")
    capabilities = registration_for(owner).equipment_capabilities
    expected_bonus = (0.12, 0.14, 0.16, 0.18, 0.20)
    contributions = []
    for refinement, bonus in enumerate(expected_bonus, start=1):
        result = compile_wengine(
            WEngineBuildInput(
                WENGINE_LUNAR_PLENILUNA_ID,
                owner,
                level=60,
                refinement=refinement,
            ),
            owner_capabilities=capabilities,
        )
        assert result.complete is True
        assert result.rule_items[0].eligibility is RuleEligibility.ELIGIBLE
        assert result.contributions[0].value == Resolved(475.0)
        assert result.contributions[0].layer is BuildContributionLayer.WHITE_VALUE
        assert result.contributions[1].stat is CharacterStat.ATTACK
        assert result.contributions[1].layer is BuildContributionLayer.OUT_OF_COMBAT_PERCENT
        assert result.contributions[1].value == Resolved(0.20)
        effect = result.rule_items[0].effects[0]
        assert effect.result.modifier_path is CalculationNode.DAMAGE_NORMAL_BONUS
        assert effect.result.value == Resolved(bonus)
        assert {item.damage_tag for item in effect.rule.filters[1].filters} == {
            DamageTag.BASIC_ATTACK,
            DamageTag.DASH_ATTACK,
            DamageTag.DODGE_COUNTER,
        }
        contributions.append(result.contributions)
    assert contributions[0] == contributions[-1]

    wrong_owner = compile_wengine(
        WEngineBuildInput(WENGINE_LUNAR_PLENILUNA_ID, CharacterId("character:1251")),
        owner_capabilities=registration_for("character:1251").equipment_capabilities,
    )
    assert wrong_owner.contributions
    assert all(item.eligibility is RuleEligibility.INELIGIBLE for item in wrong_owner.rule_items)

    unsupported_level = compile_wengine(
        WEngineBuildInput(WENGINE_LUNAR_PLENILUNA_ID, owner, level=50),
        owner_capabilities=capabilities,
    )
    assert unsupported_level.complete is False
    assert unsupported_level.contributions == ()
    assert unsupported_level.rule_items == ()


def test_next_nanoka_catalog_wengine_batch_preserves_sources_build_stats_and_refinements() -> None:
    cases = (
        (
            WENGINE_LUNAR_DECRESCENT_ID,
            "「月相」-晦",
            CharacterRole.ATTACK,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.20,
            CharacterId("character:1431"),
            CalculationNode.DAMAGE_NORMAL_BONUS,
            "damage_bonus",
            (0.15, 0.175, 0.20, 0.225, 0.25),
        ),
        (
            WENGINE_LUNAR_NOVILUNA_ID,
            "「月相」-朔",
            CharacterRole.ATTACK,
            CharacterStat.CRIT_RATE,
            BuildContributionLayer.DIRECT_RATIO,
            0.16,
            CharacterId("character:1431"),
            None,
            "energy_restore",
            (3, 3.5, 4, 4.5, 5),
        ),
        (
            WENGINE_REVERB_MARK_I_ID,
            "「残响」-Ⅰ型",
            CharacterRole.SUPPORT,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.20,
            CharacterId("character:1311"),
            CalculationNode.CHARACTER_COMBAT_IMPACT_PERCENT_BONUS,
            "team_impact_percent",
            (0.08, 0.09, 0.10, 0.11, 0.12),
        ),
        (
            WENGINE_REVERB_MARK_II_ID,
            "「残响」-Ⅱ型",
            CharacterRole.SUPPORT,
            CharacterStat.ENERGY_REGEN,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.40,
            CharacterId("character:1311"),
            CalculationNode.CHARACTER_COMBAT_ANOMALY_MASTERY_FLAT_BONUS,
            "team_anomaly_mastery_flat",
            (10, 12, 13, 15, 16),
        ),
        (
            WENGINE_TURBULENCE_CANNON_ID,
            "「湍流」-铳型",
            CharacterRole.STUN,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.20,
            CharacterId("character:1361"),
            CalculationNode.DAZE_OUTGOING_BONUS,
            "ex_daze_bonus",
            (0.10, 0.115, 0.13, 0.145, 0.16),
        ),
        (
            WENGINE_TURBULENCE_ARROW_ID,
            "「湍流」-矢型",
            CharacterRole.STUN,
            CharacterStat.IMPACT,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.12,
            CharacterId("character:1361"),
            CalculationNode.DAZE_OUTGOING_BONUS,
            "primary_target_daze_bonus",
            (0.08, 0.09, 0.10, 0.11, 0.12),
        ),
        (
            WENGINE_TURBULENCE_AXE_ID,
            "「湍流」-斧型",
            CharacterRole.STUN,
            CharacterStat.ENERGY_REGEN,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.40,
            CharacterId("character:1361"),
            CalculationNode.CHARACTER_COMBAT_IMPACT_PERCENT_BONUS,
            "impact_percent",
            (0.09, 0.10, 0.11, 0.12, 0.13),
        ),
        (
            WENGINE_ELECTRO_STORM_I_ID,
            "「电磁暴」-壹式",
            CharacterRole.ANOMALY,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.20,
            CharacterId("character:1401"),
            CalculationNode.CHARACTER_COMBAT_ANOMALY_MASTERY_FLAT_BONUS,
            "anomaly_mastery_flat",
            (25, 28, 32, 36, 40),
        ),
        (
            WENGINE_ELECTRO_STORM_II_ID,
            "「电磁暴」-贰式",
            CharacterRole.ANOMALY,
            CharacterStat.ANOMALY_PROFICIENCY,
            BuildContributionLayer.OUT_OF_COMBAT_FLAT,
            60.0,
            CharacterId("character:1401"),
            CalculationNode.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS,
            "anomaly_proficiency_flat",
            (25, 28, 32, 36, 40),
        ),
        (
            WENGINE_ELECTRO_STORM_III_ID,
            "「电磁暴」-叁式",
            CharacterRole.ANOMALY,
            CharacterStat.PENETRATION_RATE,
            BuildContributionLayer.DIRECT_RATIO,
            0.16,
            CharacterId("character:1401"),
            None,
            "energy_restore",
            (3.5, 4, 4.5, 5, 5.5),
        ),
        (
            WENGINE_IDENTITY_STANDARD_ID,
            "「恒等式」-本格",
            CharacterRole.DEFENSE,
            CharacterStat.DEFENSE,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.32,
            CharacterId("character:1341"),
            CalculationNode.CHARACTER_COMBAT_DEFENSE_PERCENT_BONUS,
            "defense_percent",
            (0.20, 0.23, 0.26, 0.29, 0.32),
        ),
        (
            WENGINE_IDENTITY_ALTERNATE_ID,
            "「恒等式」-变格",
            CharacterRole.DEFENSE,
            CharacterStat.DEFENSE,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.32,
            CharacterId("character:1341"),
            None,
            "enemy_damage_reduction",
            (0.06, 0.07, 0.08, 0.09, 0.10),
        ),
        (
            WENGINE_ASH_COBALT_BLUE_ID,
            "「灰烬」-钴蓝",
            CharacterRole.RUPTURE,
            CharacterStat.HP,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.20,
            CharacterId("character:1371"),
            CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
            "attack_percent",
            (0.072, 0.082, 0.093, 0.104, 0.115),
        ),
        (
            WENGINE_STREET_SUPERSTAR_ID,
            "街头巨星",
            CharacterRole.ATTACK,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.25,
            CharacterId("character:1431"),
            CalculationNode.DAMAGE_NORMAL_BONUS,
            "ultimate_bonus_per_charge",
            (0.15, 0.172, 0.195, 0.217, 0.24),
        ),
        (
            WENGINE_RAINFOREST_GOURMAND_ID,
            "雨林饕客",
            CharacterRole.ANOMALY,
            CharacterStat.ANOMALY_PROFICIENCY,
            BuildContributionLayer.OUT_OF_COMBAT_FLAT,
            75.0,
            CharacterId("character:1401"),
            CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
            "attack_percent_per_stack",
            (0.025, 0.028, 0.032, 0.036, 0.04),
        ),
        (
            WENGINE_STARLIGHT_ENGINE_ID,
            "星徽引擎",
            CharacterRole.ATTACK,
            CharacterStat.ATTACK,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.25,
            CharacterId("character:1431"),
            CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
            "attack_percent",
            (0.12, 0.138, 0.156, 0.174, 0.192),
        ),
        (
            WENGINE_HUMAN_IS_MEAT_ID,
            "人为刀俎",
            CharacterRole.STUN,
            CharacterStat.ENERGY_REGEN,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            0.50,
            CharacterId("character:1361"),
            CalculationNode.CHARACTER_COMBAT_IMPACT_PERCENT_BONUS,
            "impact_percent_per_energy_stack",
            (0.02, 0.023, 0.026, 0.029, 0.032),
        ),
    )
    for (
        wengine_id,
        name,
        role,
        stat,
        layer,
        advanced_value,
        owner,
        effect_path,
        numeric_key,
        expected_values,
    ) in cases:
        record = load_wengine_record(str(wengine_id))
        raw = load_wengine_raw_record(str(wengine_id))
        numeric_id = str(wengine_id).split(":")[-1]
        expected_base = 475.0 if numeric_id.startswith("12") else 594.0
        assert raw.name == name
        assert raw.rarity == ("A" if numeric_id.startswith("13") else "B")
        assert raw.specialty is role
        assert raw.base_stat is CharacterStat.ATTACK
        assert raw.source_version == "3.2"
        assert raw.source_url == f"https://static.nanoka.cc/zzz/3.2/zh/weapon/{numeric_id}.json"
        assert record["source_index_url"] == "https://static.nanoka.cc/zzz/3.2/weapon.json"
        assert record["raw_nanoka_detail"]["id"] == int(numeric_id)
        assert record["catalog"]["atk"] == expected_base
        assert raw.base_attack == expected_base
        assert (raw.advanced_stat_name, raw.advanced_stat_value) == (
            record["nanoka_detail_fields"]["rand_property"]["name"],
            advanced_value,
        )
        assert tuple(item.refinement for item in raw.talents) == (1, 2, 3, 4, 5)
        assert tuple(item.numeric_values[numeric_key] for item in raw.talents) == expected_values
        capabilities = registration_for(owner).equipment_capabilities
        for refinement, value in enumerate(expected_values, start=1):
            talent = raw.talents[refinement - 1]
            assert talent.text == record["raw_nanoka_detail"]["talents"][
                str(refinement)
            ]["desc"]
            plain_text = re.sub(r"<[^>]+>", "", talent.text)
            if numeric_key in {
                "damage_bonus",
                "team_impact_percent",
                "ex_daze_bonus",
                "primary_target_daze_bonus",
                "impact_percent",
                "defense_percent",
                "enemy_damage_reduction",
                "attack_percent",
                "ultimate_bonus_per_charge",
                "attack_percent_per_stack",
                "impact_percent_per_energy_stack",
            }:
                text_value = float(re.search(r"([\d.]+)%", plain_text).group(1)) / 100
            elif numeric_key == "energy_restore":
                text_value = float(re.search(r"回复\s*([\d.]+)", plain_text).group(1))
            else:
                text_value = float(re.search(r"提升\s*([\d.]+)", plain_text).group(1))
            assert talent.numeric_values[numeric_key] == pytest.approx(text_value)
            if numeric_key == "team_anomaly_mastery_flat":
                assert talent.numeric_values["team_anomaly_proficiency_flat"] == pytest.approx(
                    text_value
                )
            if numeric_key == "ultimate_bonus_per_charge":
                assert talent.numeric_values["max_charges"] == 3
            if numeric_key in {"attack_percent_per_stack", "impact_percent_per_energy_stack"}:
                assert talent.numeric_values["energy_per_stack"] == 10
                assert talent.numeric_values["max_stacks"] == (
                    10 if numeric_key == "attack_percent_per_stack" else 8
                )
            result = compile_wengine(
                WEngineBuildInput(wengine_id, owner, refinement=refinement),
                owner_capabilities=capabilities,
            )
            assert result.complete is True
            assert result.contributions[0].value == Resolved(expected_base)
            assert result.contributions[1].stat is stat
            assert result.contributions[1].layer is layer
            assert result.contributions[1].value == Resolved(advanced_value)
            if effect_path is None:
                assert len(result.rule_items) == 1
                assert result.rule_items[0].effects == ()
                assert any(not item.blocking for item in result.diagnostics)
                assert result.rule_items[0].diagnostics[0].original_text == talent.text
                continue
            effect = result.rule_items[0].effects[0]
            assert effect.result.modifier_path is effect_path
            assert effect.result.value == Resolved(value)
            if numeric_key == "ultimate_bonus_per_charge":
                assert (result.rule_items[0].stack_count, result.rule_items[0].stack_min, result.rule_items[0].stack_max) == (
                    3,
                    0,
                    3,
                )
            if numeric_key == "attack_percent_per_stack":
                assert result.rule_items[0].stack_max == 10
            if numeric_key == "impact_percent_per_energy_stack":
                assert result.rule_items[0].stack_max == 8

    reverb = compile_wengine(
        WEngineBuildInput(WENGINE_REVERB_MARK_II_ID, CharacterId("character:1311")),
        owner_capabilities=registration_for("character:1311").equipment_capabilities,
    ).rule_items[0]
    assert reverb.effects[1].result.modifier_path is (
        CalculationNode.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS
    )
    assert reverb.non_stacking_group_id == "wengine:12005:sound-wave-team-anomaly-stats"


def test_vanguard_lunar_string_uses_white_defense_then_additive_defense_percent() -> None:
    owner = CharacterId("character:vanguard-test")
    capabilities = EquipmentOwnerCapabilities(
        owner,
        CharacterRole.VANGUARD,
        skill_groups=frozenset({SkillGroup.BASIC_ATTACK}),
        damage_tags=frozenset({DamageTag.BASIC_ATTACK}),
    )
    expected_bonuses = (0.18, 0.21, 0.24, 0.27, 0.30)
    weapons = tuple(
        compile_wengine(
            WEngineBuildInput(WENGINE_LUNAR_STRING_ID, owner, refinement=refinement),
            owner_capabilities=capabilities,
        )
        for refinement in range(1, 6)
    )
    weapon = weapons[-1]
    record = load_wengine_record(str(WENGINE_LUNAR_STRING_ID))

    assert weapon.raw.base_attack == 0.0
    assert weapon.raw.base_stat is CharacterStat.DEFENSE
    assert weapon.raw.static_base_value == 282.0
    assert record["catalog"]["atk"] == 282
    assert record["resolved_level_60"]["base_stat_key"] == "defense"
    assert record["resolved_level_60"]["base_stat_value"] == 282.0
    assert record["raw_nanoka_detail"][
        "base_property"
    ]["name"] == "基础防御力"
    assert tuple((item.stat, item.layer, item.value) for item in weapon.contributions) == (
        (CharacterStat.DEFENSE, BuildContributionLayer.WHITE_VALUE, Resolved(282.0)),
        (
            CharacterStat.DEFENSE,
            BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
            Resolved(0.32),
        ),
    )
    assert weapon.rule_items[0].eligibility is RuleEligibility.ELIGIBLE
    assert weapon.rule_items[0].effects[0].result.value == Resolved(0.30)
    assert not weapon.diagnostics
    assert tuple(result.rule_items[0].effects[0].result.value for result in weapons) == tuple(
        Resolved(value) for value in expected_bonuses
    )
    assert tuple(result.raw.talents[index].text for index, result in enumerate(weapons)) == tuple(
        record["raw_nanoka_detail"]["talents"][str(index + 1)]["desc"]
        for index in range(5)
    )

    defense_disc = BuildStatContribution(
        contribution_id="drive-disc:vanguard-test:defense-percent",
        source=BuildSource(
            source_id="drive-disc:test-defense-percent",
            source_type=BuildSourceType.DRIVE_DISC,
            label="Test DEF% Drive Disc",
        ),
        stat=CharacterStat.DEFENSE,
        layer=BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
        value=Resolved(0.30),
    )
    build = assemble_build(
        CharacterBuildDefinition(
            character_id=owner,
            level=60,
            mode=BuildMode.EQUIPMENT_BUILD,
            base_stats=_base_stats(attack=1000.0),
            contributions=(*weapon.contributions, defense_disc),
        )
    )
    assert build.initial_stats.attack == Resolved(1000.0)
    assert build.initial_stats.defense.value == pytest.approx(1266.0)

    fixed_defense = BuildStatContribution(
        contribution_id="drive-disc:vanguard-test:defense-flat",
        source=BuildSource(
            source_id="drive-disc:test-defense-flat",
            source_type=BuildSourceType.DRIVE_DISC,
            label="Test flat DEF Drive Disc",
        ),
        stat=CharacterStat.DEFENSE,
        layer=BuildContributionLayer.OUT_OF_COMBAT_FLAT,
        value=Resolved(50.0),
    )
    with_fixed_defense = assemble_build(
        CharacterBuildDefinition(
            character_id=owner,
            level=60,
            mode=BuildMode.EQUIPMENT_BUILD,
            base_stats=_base_stats(attack=1000.0),
            contributions=(*weapon.contributions, defense_disc, fixed_defense),
        )
    )
    assert with_fixed_defense.initial_stats.defense.value == pytest.approx(1316.0)
    assert with_fixed_defense.initial_stats.attack == Resolved(1000.0)

    wrong_role = compile_wengine(
        WEngineBuildInput(WENGINE_LUNAR_STRING_ID, CharacterId("character:1431")),
        owner_capabilities=registration_for("character:1431").equipment_capabilities,
    )
    assert wrong_role.contributions[0].stat is CharacterStat.DEFENSE
    assert wrong_role.contributions[0].value == Resolved(282.0)
    assert all(item.eligibility is RuleEligibility.INELIGIBLE for item in wrong_role.rule_items)


def test_time_slice_numeric_values_are_extracted_by_trigger_and_refinement() -> None:
    expected = {
        "dodge_counter_decibel": (20, 23, 26, 29, 32),
        "ex_special_decibel": (25, 28.5, 32, 35.5, 40),
        "assist_attack_decibel": (30, 34.5, 39, 43.5, 48),
        "chain_attack_decibel": (35, 40, 45, 50, 55),
        "energy_restore": (0.7, 0.8, 0.9, 1.0, 1.1),
    }
    owner = CharacterId("character:1311")
    capabilities = registration_for(owner).equipment_capabilities
    for refinement in range(1, 6):
        record = load_wengine_record(str(WENGINE_TIME_SLICE_ID))
        raw = load_wengine_raw_record(str(WENGINE_TIME_SLICE_ID))
        talent = raw.talents[refinement - 1]
        plain_text = re.sub(r"<[^>]+>", "", talent.text)
        source_values = tuple(float(item) for item in re.findall(r"[\d.]+", plain_text))
        assert tuple(source_values[:5]) == tuple(
            values[refinement - 1] for values in expected.values()
        )
        assert {
            key: talent.numeric_values[key] for key in expected
        } == {
            key: values[refinement - 1] for key, values in expected.items()
        }
        assert talent.text == record["raw_nanoka_detail"]["talents"][
            str(refinement)
        ]["desc"]
        result = compile_wengine(
            WEngineBuildInput(WENGINE_TIME_SLICE_ID, owner, refinement=refinement),
            owner_capabilities=capabilities,
        )
        assert result.rule_items[0].effects == ()
        assert result.rule_items[0].diagnostics[0].original_text == talent.text


def test_live_raw_advanced_stats_apply_max_star_growth_for_percent_and_flat_values() -> None:
    records = {
        wengine_id: load_wengine_record(wengine_id)
        for wengine_id in supported_wengine_ids()
    }
    live_records = {
        wengine_id: record
        for wengine_id, record in records.items()
        if record.get("source_version") == "3.2"
        and str(record.get("source_url", "")).startswith(
            "https://static.nanoka.cc/zzz/3.2/zh/weapon/"
        )
        and isinstance(record.get("raw_nanoka_detail"), dict)
    }
    assert {
        f"wengine:{numeric_id}" for numeric_id in range(13006, 13016)
    } <= set(live_records)
    assert "wengine:12011" in live_records
    assert {
        f"wengine:{numeric_id}"
        for numeric_id in (14146, 14147, 14148, 14150, 14151, 14152, 14153, 14154, 14155, 14156, 14157, 14158, 14159, 14161, 14162)
    } <= set(live_records)
    for record in live_records.values():
        raw_detail = record["raw_nanoka_detail"]
        rand_property = raw_detail["rand_property"]
        max_star_rate = raw_detail["stars"]["5"]["rand_rate"]
        grown_value = rand_property["value"] * (1 + max_star_rate / 10_000)
        expected = grown_value / 10_000 if "%" in rand_property["format"] else grown_value
        assert record["resolved_level_60"]["advanced_stat_value"] == pytest.approx(
            expected
        )


def test_third_nanoka_batch_refinement_values_match_each_live_talent_description() -> None:
    expected = {
        "13006": {
            "daze_bonus_at_50": (0.10, 0.115, 0.13, 0.145, 0.16),
            "daze_extra_bonus_at_75": (0.10, 0.115, 0.13, 0.145, 0.16),
        },
        "13007": {
            "hp_percent": (0.08, 0.09, 0.10, 0.11, 0.125),
            "impact_percent_after_hit": (0.10, 0.115, 0.13, 0.145, 0.16),
        },
        "13008": {"anomaly_proficiency_per_stack": (30, 34, 38, 42, 48)},
        "13009": {
            "attack_percent": (0.10, 0.115, 0.13, 0.145, 0.16),
            "target_damage_bonus": (0.15, 0.175, 0.20, 0.225, 0.25),
        },
        "13010": {
            "hp_percent": (0.08, 0.092, 0.104, 0.116, 0.128),
            "attack_percent_with_shield": (0.10, 0.115, 0.13, 0.145, 0.16),
        },
        "13011": {
            "damage_taken_reduction": (0.075, 0.085, 0.095, 0.105, 0.12),
            "energy_recovery_efficiency": (0.10, 0.115, 0.13, 0.145, 0.16),
        },
        "13012": {
            "crit_damage_bonus": (0.16, 0.184, 0.208, 0.232, 0.256),
            "ex_damage_bonus_below_half_hp": (0.20, 0.23, 0.26, 0.29, 0.32),
        },
        "13013": {
            "attack_percent": (0.06, 0.069, 0.078, 0.087, 0.096),
            "ex_damage_bonus": (0.15, 0.172, 0.195, 0.218, 0.24),
        },
        "13014": {"penetration_force_per_stack": (80, 92, 104, 116, 128)},
        "13015": {
            "attack_percent": (0.06, 0.069, 0.078, 0.087, 0.096),
            "extra_attack_percent_if_target_anomalous": (
                0.06,
                0.069,
                0.078,
                0.087,
                0.096,
            ),
        },
    }
    for numeric_id, expected_values in expected.items():
        record = load_wengine_record(f"wengine:{numeric_id}")
        raw_record = load_wengine_raw_record(f"wengine:{numeric_id}")
        assert raw_record.source_version == "3.2"
        assert raw_record.source_url.endswith(f"/zh/weapon/{numeric_id}.json")
        for refinement, talent in enumerate(raw_record.talents, start=1):
            raw_text = record["raw_nanoka_detail"]["talents"][str(refinement)]["desc"]
            assert talent.text == raw_text
            plain_text = re.sub(r"<[^>]+>", "", raw_text)
            text_cursor = 0
            for key, values in expected_values.items():
                value = values[refinement - 1]
                assert talent.numeric_values[key] == pytest.approx(value)
                displayed = (
                    value * 100
                    if 0 <= value <= 1 and key != "anomaly_proficiency_per_stack"
                    else value
                )
                number = f"{displayed:g}"
                text_position = plain_text.find(number, text_cursor)
                assert text_position >= text_cursor, (
                    numeric_id,
                    refinement,
                    key,
                    raw_text,
                )
                text_cursor = text_position + len(number)


def test_third_nanoka_batch_reviewed_compilers_keep_refinement_values_and_typed_nodes() -> None:
    cases = (
        (
            "13006",
            "character:1361",
            CharacterStat.IMPACT,
            0.15,
            "daze-bonus-at-50",
            CalculationNode.DAZE_OUTGOING_BONUS,
            (0.10, 0.16),
        ),
        (
            "13007",
            "character:1341",
            CharacterStat.HP,
            0.25,
            "impact-after-hit",
            CalculationNode.CHARACTER_COMBAT_IMPACT_PERCENT_BONUS,
            (0.10, 0.16),
        ),
        (
            "13008",
            "character:1401",
            CharacterStat.ATTACK,
            0.25,
            "anomaly-proficiency-per-stack",
            CalculationNode.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS,
            (30, 48),
        ),
        (
            "13009",
            "character:1401",
            CharacterStat.ANOMALY_PROFICIENCY,
            75.0,
            "target-anomaly-damage",
            CalculationNode.DAMAGE_NORMAL_BONUS,
            (0.15, 0.25),
        ),
        (
            "13010",
            "character:1341",
            CharacterStat.DEFENSE,
            0.40,
            "shield-stat",
            CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
            (0.10, 0.16),
        ),
        (
            "13011",
            "character:1341",
            CharacterStat.ATTACK,
            0.25,
            "incoming-damage-and-resource-effects",
            None,
            (None, None),
        ),
        (
            "13012",
            "character:1371",
            CharacterStat.ATTACK,
            0.25,
            "ex-special-low-hp-damage",
            CalculationNode.DAMAGE_NORMAL_BONUS,
            (0.20, 0.32),
        ),
        (
            "13013",
            "character:1431",
            CharacterStat.ATTACK,
            0.25,
            "ex-special-damage",
            CalculationNode.DAMAGE_NORMAL_BONUS,
            (0.15, 0.24),
        ),
        (
            "13014",
            "character:1371",
            CharacterStat.HP,
            0.25,
            "penetration-force-per-stack",
            CalculationNode.PENETRATION_FORCE_BONUS,
            (80, 128),
        ),
        (
            "13015",
            "character:1431",
            CharacterStat.CRIT_RATE,
            0.20,
            "anomalous-target-extra-attack-buff",
            CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS,
            (0.06, 0.096),
        ),
    )
    for numeric_id, owner_string, stat, advanced, suffix, node, values in cases:
        owner = CharacterId(owner_string)
        capabilities = registration_for(owner).equipment_capabilities
        raw_id = WEngineId(f"wengine:{numeric_id}")
        for refinement, expected_value in zip((1, 5), values, strict=True):
            result = compile_wengine(
                WEngineBuildInput(raw_id, owner, refinement=refinement),
                owner_capabilities=capabilities,
            )
            assert result.complete is True
            assert result.contributions[0].value == Resolved(594.0)
            assert result.contributions[1].stat is stat
            assert result.contributions[1].value == Resolved(advanced)
            rule = next(item for item in result.rule_items if item.rule_id.endswith(suffix))
            if node is None:
                assert rule.effects == ()
            else:
                matching = [item for item in rule.effects if item.result.modifier_path is node]
                assert len(matching) == 1
                assert matching[0].result.value == Resolved(expected_value)


def test_fourth_nanoka_batch_each_refinement_matches_its_own_live_source_text() -> None:
    expected = {
        "13016": {
            "damage_taken_reduction": (0.075, 0.086, 0.097, 0.108, 0.12),
            "malaise_buildup_reduction": (0.10, 0.115, 0.13, 0.145, 0.16),
        },
        "13017": {
            "defense_percent": (0.08, 0.09, 0.10, 0.11, 0.12),
            "ex_special_defense_percent": (0.08, 0.09, 0.10, 0.11, 0.12),
        },
        "13018": {
            "energy_restore": (2, 2.3, 2.6, 2.9, 3.2),
            "energy_restore_cooldown_seconds": (10, 10, 10, 10, 10),
            "damage_bonus_vs_anomalous_target": (0.115, 0.132, 0.15, 0.167, 0.184),
        },
        "13019": {
            "damage_bonus_per_stack": (0.04, 0.046, 0.052, 0.058, 0.064),
            "max_stacks": (3, 3, 3, 3, 3),
            "duration_seconds": (20, 20, 20, 20, 20),
            "max_trigger_rate_interval_seconds": (0.5, 0.5, 0.5, 0.5, 0.5),
            "crit_rate_at_max_stacks": (0.065, 0.075, 0.085, 0.094, 0.104),
        },
        "13020": {
            "daze_bonus": (0.072, 0.082, 0.092, 0.102, 0.115),
            "damage_bonus": (0.072, 0.082, 0.092, 0.102, 0.115),
            "duration_seconds": (30, 30, 30, 30, 30),
        },
        "13021": {
            "crit_rate_threshold": (1, 1, 1, 1, 1),
            "damage_bonus_per_crit_rate_ratio": (0.48, 0.56, 0.64, 0.72, 0.8),
            "damage_bonus_cap": (0.24, 0.28, 0.32, 0.36, 0.40),
        },
        "13101": {
            "electric_damage_bonus": (0.15, 0.175, 0.20, 0.22, 0.24),
            "energy_recovery_efficiency_bonus": (0.18, 0.205, 0.23, 0.25, 0.275),
            "duration_seconds": (8, 8, 8, 8, 8),
        },
        "13106": {
            "energy_regen_flat_while_backline": (0.45, 0.52, 0.58, 0.65, 0.72),
            "physical_damage_bonus_per_stack": (0.03, 0.035, 0.04, 0.044, 0.048),
            "max_stacks": (15, 15, 15, 15, 15),
            "duration_seconds": (1, 1, 1, 1, 1),
        },
        "13108": {
            "minimum_distance_meters": (6, 6, 6, 6, 6),
            "physical_damage_bonus_beyond_minimum_distance": (0.36, 0.41, 0.465, 0.52, 0.575),
            "duration_seconds": (8, 8, 8, 8, 8),
        },
        "13111": {
            "electric_damage_bonus": (0.50, 0.575, 0.65, 0.725, 0.80),
            "duration_seconds": (10, 10, 10, 10, 10),
            "internal_cooldown_seconds": (15, 15, 15, 15, 15),
        },
    }
    for numeric_id, expected_values in expected.items():
        source_record = load_wengine_record(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(f"wengine:{numeric_id}")
        assert raw.source_version == "3.2"
        assert raw.source_url.endswith(f"/zh/weapon/{numeric_id}.json")
        for refinement, talent in enumerate(raw.talents, start=1):
            original_text = source_record["raw_nanoka_detail"]["talents"][
                str(refinement)
            ]["desc"]
            assert talent.text == original_text
            plain_text = re.sub(r"<[^>]+>", "", original_text)
            for key, values in expected_values.items():
                value = values[refinement - 1]
                assert talent.numeric_values[key] == pytest.approx(value)
                if key in {
                    "damage_taken_reduction",
                    "malaise_buildup_reduction",
                    "defense_percent",
                    "ex_special_defense_percent",
                    "damage_bonus_vs_anomalous_target",
                    "damage_bonus_per_stack",
                    "crit_rate_at_max_stacks",
                    "daze_bonus",
                    "damage_bonus",
                    "damage_bonus_cap",
                    "electric_damage_bonus",
                    "energy_recovery_efficiency_bonus",
                    "physical_damage_bonus_per_stack",
                    "physical_damage_bonus_beyond_minimum_distance",
                }:
                    displayed = value * 100
                elif key == "damage_bonus_per_crit_rate_ratio":
                    displayed = value
                else:
                    displayed = value
                assert f"{displayed:g}" in plain_text


def test_fourth_nanoka_batch_preserves_defense_white_values_and_current_panel_formula_sources() -> None:
    vanguard_owner = CharacterId("vanguard:wengine-test")
    vanguard = EquipmentOwnerCapabilities(vanguard_owner, CharacterRole.VANGUARD)
    defense_stats = {
        "13017": (
            CharacterStat.DEFENSE,
            356.0,
            CharacterStat.DEFENSE,
            0.40,
            "defense-percent",
        ),
        "13021": (
            CharacterStat.DEFENSE,
            356.0,
            CharacterStat.CRIT_RATE,
            0.20,
            "overcap-crit-damage",
        ),
    }
    for numeric_id, (base_stat, base_value, advanced_stat, advanced_value, suffix) in defense_stats.items():
        raw_id = WEngineId(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(str(raw_id))
        assert raw.base_stat is base_stat
        assert raw.base_value == pytest.approx(base_value)
        assert raw.base_attack == 0.0
        for refinement in (1, 5):
            result = compile_wengine(
                WEngineBuildInput(raw_id, vanguard_owner, refinement=refinement),
                owner_capabilities=vanguard,
            )
            assert result.contributions[0].stat is base_stat
            assert result.contributions[0].value == Resolved(base_value)
            assert result.contributions[1].stat is advanced_stat
            assert result.contributions[1].value == Resolved(advanced_value)
            assert next(item for item in result.rule_items if item.rule_id.endswith(suffix))
        if numeric_id == "13021":
            rule = result.rule_items[0]
            derived = rule.effects[0].result.value
            assert isinstance(derived, PanelStatDerivedValue)
            assert derived.source_node is CalculationNode.CHARACTER_CURRENT_CRIT_RATE
            assert derived.threshold == Resolved(1.0)
            assert derived.coefficient == Resolved(0.8)
            assert derived.cap_max == Resolved(0.4)

    attack_capabilities = registration_for("character:1431").equipment_capabilities
    drill = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:13111"), CharacterId("character:1431")),
        owner_capabilities=attack_capabilities,
    )
    assert drill.rule_items[0].eligibility is RuleEligibility.INELIGIBLE
    assert drill.contributions[0].stat is CharacterStat.ATTACK


def test_fifth_nanoka_batch_refinement_values_match_live_source_text() -> None:
    expected = {
        "13112": {
            "damage_taken_reduction": (0.075, 0.085, 0.095, 0.105, 0.12),
            "extra_damage_defense_multiplier": (6.0, 6.9, 7.8, 8.7, 9.6),
            "internal_cooldown_seconds": (7.5, 7.5, 7.5, 7.5, 7.5),
        },
        "13113": {
            "ice_damage_bonus": (0.15, 0.175, 0.20, 0.22, 0.24),
            "team_attack_per_stack": (0.02, 0.023, 0.026, 0.029, 0.032),
            "max_stacks": (4, 4, 4, 4, 4),
            "duration_seconds": (12, 12, 12, 12, 12),
        },
        "13115": {
            "team_attack_per_stack": (0.025, 0.028, 0.032, 0.036, 0.04),
            "max_stacks": (4, 4, 4, 4, 4),
            "duration_seconds": (8, 8, 8, 8, 8),
            "max_stacks_per_teammate": (1, 1, 1, 1, 1),
        },
        "13127": {
            "energy_regen_flat_while_shielded": (0.4, 0.46, 0.52, 0.58, 0.64),
            "anomaly_buildup_bonus": (0.36, 0.40, 0.45, 0.50, 0.55),
        },
        "13128": {
            "duration_seconds": (5, 5, 5, 5, 5),
            "internal_cooldown_seconds": (0.3, 0.3, 0.3, 0.3, 0.3),
            "attack_percent": (0.08, 0.092, 0.104, 0.116, 0.128),
            "anomaly_proficiency_flat": (40, 46, 52, 58, 64),
            "anomaly_buildup_bonus": (0.25, 0.28, 0.32, 0.36, 0.40),
        },
        "13135": {
            "physical_damage_bonus": (0.15, 0.173, 0.195, 0.218, 0.24),
            "daze_bonus": (0.10, 0.115, 0.13, 0.145, 0.16),
            "duration_seconds": (10, 10, 10, 10, 10),
        },
        "13142": {
            "ex_special_ultimate_damage_bonus": (0.25, 0.287, 0.325, 0.362, 0.40),
            "energy_restore": (2, 2.3, 2.6, 2.9, 3.2),
            "energy_restore_cooldown_seconds": (5, 5, 5, 5, 5),
        },
        "13144": {
            "fire_damage_bonus": (0.15, 0.1725, 0.195, 0.2175, 0.24),
            "crit_rate_after_hp_loss": (0.15, 0.1725, 0.195, 0.2175, 0.24),
            "duration_seconds": (5, 5, 5, 5, 5),
        },
        "14001": {
            "attack_percent": (0.075, 0.086, 0.097, 0.108, 0.12),
            "extra_damage_attack_multiplier": (2, 2, 2, 2, 2),
            "extra_damage_cooldown_seconds": (8, 7.5, 7, 6.5, 6),
        },
        "14002": {
            "team_target_crit_rate_bonus": (0.12, 0.135, 0.155, 0.175, 0.20),
            "duration_seconds": (12, 12, 12, 12, 12),
        },
    }
    for numeric_id, expected_values in expected.items():
        source_record = load_wengine_record(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(f"wengine:{numeric_id}")
        assert raw.source_version == "3.2"
        assert raw.source_url.endswith(f"/zh/weapon/{numeric_id}.json")
        for refinement, talent in enumerate(raw.talents, start=1):
            original = source_record["raw_nanoka_detail"]["talents"][str(refinement)]["desc"]
            assert talent.text == original
            plain_text = re.sub(r"<[^>]+>", "", original)
            for key, values in expected_values.items():
                value = values[refinement - 1]
                assert talent.numeric_values[key] == pytest.approx(value)
                if key in {
                    "damage_taken_reduction",
                    "anomaly_buildup_bonus",
                    "attack_percent",
                    "physical_damage_bonus",
                    "daze_bonus",
                    "ex_special_ultimate_damage_bonus",
                    "fire_damage_bonus",
                    "crit_rate_after_hp_loss",
                    "team_target_crit_rate_bonus",
                    "extra_damage_defense_multiplier",
                    "extra_damage_attack_multiplier",
                    "ice_damage_bonus",
                    "team_attack_per_stack",
                }:
                    displayed = value * 100
                else:
                    displayed = value
                assert f"{displayed:g}" in plain_text


def test_fifth_nanoka_batch_reviewed_rules_keep_local_unresolved_sources_and_exact_scopes() -> None:
    cases = (
        ("13112", "character:1341", CharacterStat.DEFENSE, 0.40, "defense-counter-extra-damage"),
        ("13113", "character:1411", CharacterStat.ATTACK, 0.25, "team-attack-per-stack"),
        ("13115", "character:1311", CharacterStat.ENERGY_REGEN, 0.50, "team-attack-per-ally-stack"),
        ("13127", "character:1341", CharacterStat.ATTACK, 0.25, "ex-assist-anomaly-buildup"),
        ("13128", "character:1401", CharacterStat.ATTACK, 0.25, "random-anomaly-proficiency-buff"),
        ("13135", "character:1361", CharacterStat.IMPACT, 0.15, "follow-up-attack-damage-daze"),
        ("13142", "character:1341", CharacterStat.ATTACK, 0.25, "ex-ultimate-damage"),
        ("13144", "character:1371", CharacterStat.HP, 0.25, "crit-rate-after-hp-loss"),
        ("14001", "character:1431", CharacterStat.CRIT_RATE, 0.20, "crit-triggered-extra-damage"),
        ("14002", "character:1311", CharacterStat.ENERGY_REGEN, 0.50, "target-crit-rate"),
    )
    for numeric_id, owner_string, advanced_stat, advanced_value, suffix in cases:
        owner = CharacterId(owner_string)
        raw_id = WEngineId(f"wengine:{numeric_id}")
        capabilities = registration_for(owner).equipment_capabilities
        for refinement in (1, 5):
            result = compile_wengine(
                WEngineBuildInput(raw_id, owner, refinement=refinement),
                owner_capabilities=capabilities,
            )
            assert result.complete is True
            assert result.contributions[1].stat is advanced_stat
            assert result.contributions[1].value == Resolved(advanced_value)
            rule = next(item for item in result.rule_items if item.rule_id.endswith(suffix))
            if numeric_id in {"13112", "14001"}:
                event_effect = rule.effects[0]
                assert event_effect.result.event_template_id is not None
                assert event_effect.result.unresolved_template is None
                assert event_effect.result.unique_per_source_event is True
                assert event_effect.rule.filters == (
                    DamageDealerFilter(owner),
                    DamageTypeFilter(DamageType.DIRECT),
                    NotFilter(CreatedByEffectFilter(event_effect.rule.effect_id)),
                )
                template = next(
                    item
                    for item in result.damage_event_templates
                    if item.ref.template_id == event_effect.result.event_template_id
                )
                assert template.ref.damage_type is DamageType.DIRECT
                assert template.move_id is None
                assert template.ref.skill_group is None
                assert template.ref.damage_tags == frozenset()
                assert template.damage_dealer == owner
                assert template.crit_rule.stat_owner == owner
                assert template.crit_rule.guaranteed is (numeric_id == "13112")
                if numeric_id == "13112":
                    assert template.ref.element is Element.ICE
                    assert isinstance(template.base_source, CurrentDefenseValueSource)
                    assert result.derived_damage_events[0].multiplier.value.value == pytest.approx(
                        result.raw.talents[refinement - 1].numeric_values[
                            "extra_damage_defense_multiplier"
                        ]
                    )
                else:
                    assert template.ref.element is Element.PHYSICAL
                    assert isinstance(template.base_source, CurrentAttackValueSource)
                    assert result.derived_damage_events[0].multiplier.value.value == pytest.approx(
                        result.raw.talents[refinement - 1].numeric_values[
                            "extra_damage_attack_multiplier"
                        ]
                    )

    raw = load_wengine_raw_record("wengine:13112")
    assert raw.base_stat is CharacterStat.ATTACK
    assert raw.static_base_value == pytest.approx(624.0)
    car_raw = load_wengine_raw_record("wengine:13115")
    assert car_raw.talents[4].numeric_values["max_stacks_per_teammate"] == 1
    ball_raw = load_wengine_raw_record("wengine:14002")
    target_crit = next(
        effect
        for item in compile_wengine(
            WEngineBuildInput(
                WEngineId("wengine:14002"),
                CharacterId("character:1311"),
                refinement=5,
            ),
            owner_capabilities=registration_for("character:1311").equipment_capabilities,
        ).rule_items
        for effect in item.effects
    )
    assert target_crit.rule.target.value == "enemy"
    assert target_crit.result.modifier_path is CalculationNode.CHARACTER_CURRENT_CRIT_RATE
    assert ball_raw.talents[4].numeric_values["team_target_crit_rate_bonus"] == pytest.approx(
        0.20
    )
    assert registration_for("character:1341").equipment_capabilities.can_produce_element(
        Element.PHYSICAL
    )
    assert registration_for("character:1251").equipment_capabilities.can_produce_element(
        Element.PHYSICAL
    )


def test_big_cylinder_requires_explicit_native_element_instead_of_picking_a_capability() -> None:
    owner = CharacterId("character:1341")
    capabilities = replace(
        registration_for(owner).equipment_capabilities,
        native_element=None,
    )
    result = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:13112"), owner, refinement=5),
        owner_capabilities=capabilities,
    )
    assert result.damage_event_templates == ()
    rule = next(
        item for item in result.rule_items
        if item.rule_id.endswith("defense-counter-extra-damage")
    )
    unresolved = rule.effects[0].result.unresolved_template
    assert unresolved is not None
    assert unresolved.reason.value == "missing-data"
    assert "native element" in unresolved.notes


def test_sixth_nanoka_batch_refinement_values_match_each_live_source_text() -> None:
    expected = {
        "14003": {"daze_bonus_per_charge": (0.04, 0.046, 0.052, 0.058, 0.064)},
        "14105": {
            "penetration_damage_bonus_per_stack": (0.06, 0.07, 0.08, 0.09, 0.10),
            "crit_rate_at_half_hp": (0.20, 0.23, 0.26, 0.29, 0.32),
        },
        "14107": {
            "shield_strength_bonus": (0.30, 0.38, 0.46, 0.52, 0.60),
            "team_damage_bonus": (0.18, 0.225, 0.27, 0.315, 0.36),
            "team_daze_bonus": (0.12, 0.15, 0.18, 0.21, 0.24),
        },
        "14109": {
            "crit_damage_bonus": (0.50, 0.57, 0.65, 0.72, 0.80),
            "ice_damage_bonus_per_stack": (0.20, 0.23, 0.26, 0.29, 0.32),
        },
        "14110": {
            "energy_regen_flat_while_backline": (0.60, 0.75, 0.90, 1.05, 1.20),
            "impact_percent_per_stack": (0.10, 0.125, 0.15, 0.175, 0.20),
        },
        "14114": {
            "basic_damage_bonus_per_stack": (0.06, 0.075, 0.09, 0.105, 0.12),
            "basic_daze_bonus_per_stack": (0.06, 0.075, 0.09, 0.105, 0.12),
        },
        "14116": {
            "impact_percent_after_assist": (0.25, 0.2875, 0.325, 0.3625, 0.40),
            "depression_crit_damage_bonus_per_stack": (
                0.015,
                0.0172,
                0.0195,
                0.0217,
                0.024,
            ),
        },
        "14117": {
            "energy_regen_flat_while_backline": (0.60, 0.75, 0.90, 1.05, 1.20),
            "damage_bonus_per_stack": (0.035, 0.044, 0.052, 0.061, 0.07),
            "anomaly_proficiency_bonus_at_threshold": (50, 62, 75, 87, 100),
        },
        "14118": {
            "attack_percent": (0.12, 0.15, 0.18, 0.21, 0.24),
            "anomaly_proficiency_per_stack": (25, 31, 37, 43, 50),
        },
        "14122": {
            "electric_buildup_efficiency": (0.30, 0.35, 0.40, 0.45, 0.50),
            "anomaly_proficiency_on_anomalous_target": (75, 85, 95, 105, 115),
            "disorder_damage_bonus": (0.25, 0.275, 0.30, 0.325, 0.35),
        },
    }
    percent_keys = {
        "daze_bonus_per_charge",
        "penetration_damage_bonus_per_stack",
        "crit_rate_at_half_hp",
        "shield_strength_bonus",
        "team_damage_bonus",
        "team_daze_bonus",
        "crit_damage_bonus",
        "ice_damage_bonus_per_stack",
        "impact_percent_per_stack",
        "basic_damage_bonus_per_stack",
        "basic_daze_bonus_per_stack",
        "impact_percent_after_assist",
        "depression_crit_damage_bonus_per_stack",
        "damage_bonus_per_stack",
        "attack_percent",
        "electric_buildup_efficiency",
        "disorder_damage_bonus",
    }
    for numeric_id, expected_values in expected.items():
        record = load_wengine_record(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(f"wengine:{numeric_id}")
        assert raw.source_version == "3.2"
        assert raw.source_url == (
            f"https://static.nanoka.cc/zzz/3.2/zh/weapon/{numeric_id}.json"
        )
        assert record["source_index_url"] == "https://static.nanoka.cc/zzz/3.2/weapon.json"
        assert tuple(item.refinement for item in raw.talents) == (1, 2, 3, 4, 5)
        for refinement, talent in enumerate(raw.talents, start=1):
            original = record["raw_nanoka_detail"]["talents"][str(refinement)]["desc"]
            assert talent.text == original
            source_text = re.sub(r"<[^>]+>", "", original)
            for key, values in expected_values.items():
                value = values[refinement - 1]
                assert talent.numeric_values[key] == pytest.approx(value)
                displayed = value * 100 if key in percent_keys else value
                assert re.search(rf"(?<![\d.]){displayed:g}(?![\d.])", source_text), (
                    numeric_id,
                    refinement,
                    key,
                    original,
                )


def test_sixth_nanoka_batch_builds_and_compilers_keep_role_and_event_scopes() -> None:
    from core.types import AllCondition, DynamicIdentity, DynamicIdentityCondition, PanelStatThresholdCondition

    cases = (
        ("14003", "character:1361", CharacterStat.IMPACT, 0.15),
        ("14105", "character:1371", CharacterStat.HP, 0.30),
        ("14107", "character:1341", CharacterStat.IMPACT, 0.18),
        ("14109", "character:1401", CharacterStat.CRIT_RATE, 0.24),
        ("14110", "character:1361", CharacterStat.IMPACT, 0.18),
        ("14114", "character:1361", CharacterStat.IMPACT, 0.18),
        ("14116", "character:1361", CharacterStat.IMPACT, 0.18),
        ("14117", "character:1401", CharacterStat.ATTACK, 0.30),
        ("14118", "character:1401", CharacterStat.PENETRATION_RATE, 0.24),
        ("14122", "character:1401", CharacterStat.ATTACK, 0.30),
    )
    for numeric_id, owner_text, stat, value in cases:
        owner = CharacterId(owner_text)
        result = compile_wengine(
            WEngineBuildInput(WEngineId(f"wengine:{numeric_id}"), owner, refinement=5),
            owner_capabilities=registration_for(owner).equipment_capabilities,
        )
        assert result.complete is True
        assert result.contributions[1].stat is stat
        assert result.contributions[1].value == Resolved(value)
        assert result.rule_items

    cradle = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14105"), CharacterId("character:1371")),
        owner_capabilities=registration_for("character:1371").equipment_capabilities,
    )
    assert cradle.rule_items[0].eligibility is RuleEligibility.INELIGIBLE
    assert cradle.rule_items[1].eligibility is RuleEligibility.ELIGIBLE

    depression = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14116"), CharacterId("character:1361")),
        owner_capabilities=registration_for("character:1361").equipment_capabilities,
    )
    depression_rule = next(
        item for item in depression.rule_items if item.rule_id.endswith("depression-target-stacks")
    )
    effect = depression_rule.effects[0]
    assert effect.rule.target.value == "enemy"
    assert effect.result.modifier_path is CalculationNode.CHARACTER_CURRENT_CRIT_DAMAGE
    assert depression_rule.stack_max == 20
    assert depression_rule.non_stacking_group_id == "wengine:14116:depression-target-crit-damage"

    shaker = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14117"), CharacterId("character:1401")),
        owner_capabilities=registration_for("character:1401").equipment_capabilities,
    )
    ap_rule = next(
        item for item in shaker.rule_items if item.rule_id.endswith("anomaly-proficiency-at-five-stacks")
    )
    assert ap_rule.condition_ids == (
        shaker.scenario_conditions[0].condition_id,
    )
    assert ap_rule.condition_ids[0] != shaker.rule_items[1].rule_id

    timeweaver = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14122"), CharacterId("character:1401")),
        owner_capabilities=registration_for("character:1401").equipment_capabilities,
    )
    disorder_rule = next(
        item for item in timeweaver.rule_items if item.rule_id.endswith("over-threshold-disorder-damage")
    )
    condition = disorder_rule.effects[0].rule.condition
    assert isinstance(condition, AllCondition)
    assert DynamicIdentityCondition(DynamicIdentity.DISORDER_TRIGGER) in condition.conditions
    threshold = next(
        item for item in condition.conditions if isinstance(item, PanelStatThresholdCondition)
    )
    assert threshold.source_character_id == CharacterId("character:1401")
    assert threshold.source_node is CalculationNode.CHARACTER_CURRENT_ANOMALY_PROFICIENCY
    assert threshold.minimum == 375.0


def test_big_cylinder_proc_matches_wearer_attack_while_another_team_member_is_operator() -> None:
    wearer = CharacterId("character:1341")
    operator = CharacterId("character:1431")
    result = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:13112"), wearer, refinement=5),
        owner_capabilities=registration_for(wearer).equipment_capabilities,
    )
    rule = next(
        item
        for item in result.rule_items
        if item.rule_id.endswith("defense-counter-extra-damage")
    )
    selected_condition = replace(result.scenario_conditions[0], value=True)
    scenario = CalculationScenario(
        scenario_id="scenario:wengine-background-wearer",
        current_operator=operator,
        conditions=(selected_condition,),
        enabled_rule_item_ids=frozenset({rule.rule_id}),
    )
    target_id = EnemyId("enemy:wengine-background-wearer")
    event = DirectDamageEvent(
        metadata=DamageEventMetadata(
            event_id=DamageEventId("damage:zhao:background-assist"),
            battle_state_id=BattleStateId("battle:wengine-background-wearer"),
            damage_dealer=wearer,
            target_enemy=target_id,
            element=Element.ICE,
            created_at=1.0,
            skill_group=SkillGroup.ASSIST,
            move_id=MoveId("move:zhao:support-afterglow"),
            damage_tags=frozenset({DamageTag.ASSIST, DamageTag.FOLLOW_UP_ATTACK}),
        ),
        base_settlement_data_source=CurrentAttackValueSource(wearer),
        multiplier=FixedMultiplier(Resolved(1.0)),
        crit_rule=StandardCritRule(wearer),
    )
    wearer_snapshot = CharacterSnapshot(wearer, 60, _base_stats())
    operator_snapshot = CharacterSnapshot(operator, 60, _base_stats())
    enemy = EnemySnapshot(
        enemy_id=target_id,
        level=60,
        initial_defense=Resolved(1000.0),
        damage_resistance={Element.ICE: Resolved(0.0)},
        anomaly_buildup_resistance={},
        daze_resistance=Resolved(0.0),
        damage_reduction=Resolved(0.0),
    )
    context = EffectMatchContext(
        current_event=event,
        calculation_context=CalculationContext(
            event=event,
            battle_state_id=event.metadata.battle_state_id,
            character_snapshots=(wearer_snapshot, operator_snapshot),
            target_snapshot=enemy,
        ),
        scenario=scenario,
        team=(
            CharacterMatchProfile(operator, CharacterRole.ATTACK),
            CharacterMatchProfile(wearer, CharacterRole.DEFENSE),
        ),
        target=EnemyMatchProfile(target_id),
    )
    matches = EffectMatcher().match_rule_items((rule,), context)
    assert matches[0].status is EffectMatchStatus.MATCHED
    assert matches[0].matched_effects == (rule.effects[0],)


def test_new_signature_raw_records_use_resolved_level_60_percentages() -> None:
    alice = load_wengine_raw_record(str(WENGINE_ALICE_ID))
    yuzuha = load_wengine_raw_record(str(WENGINE_YUZUHA_ID))
    trigger = load_wengine_raw_record(str(WENGINE_TRIGGER_ID))

    assert (alice.base_attack, alice.advanced_stat_name, alice.advanced_stat_value) == (
        713.0,
        "攻击力",
        0.30,
    )
    assert (yuzuha.base_attack, yuzuha.advanced_stat_name, yuzuha.advanced_stat_value) == (
        713.0,
        "能量自动回复",
        0.60,
    )
    assert (trigger.base_attack, trigger.advanced_stat_name, trigger.advanced_stat_value) == (
        713.0,
        "暴击率",
        0.24,
    )
    assert tuple(item.refinement for item in alice.talents) == (1, 2, 3, 4, 5)
    assert tuple(item.refinement for item in yuzuha.talents) == (1, 2, 3, 4, 5)
    assert tuple(item.refinement for item in trigger.talents) == (1, 2, 3, 4, 5)


def test_signature_mapping_is_explicit_and_not_name_derived() -> None:
    assert SIGNATURE_WENGINE_BY_CHARACTER[CharacterId("character:1311")] == WENGINE_ASTRA_ID
    assert signature_wengine_id_for(CharacterId("character:1431")) == WENGINE_YE_ID
    assert signature_wengine_id_for(CharacterId("character:1401")) == WENGINE_ALICE_ID
    assert signature_wengine_id_for(CharacterId("character:1411")) == WENGINE_YUZUHA_ID
    assert signature_wengine_id_for(CharacterId("character:1361")) == WENGINE_TRIGGER_ID


def test_new_signature_compilers_keep_static_values_and_owner_qualified_rules() -> None:
    cases = (
        (WENGINE_ALICE_ID, CharacterId("character:1401"), CharacterRole.ANOMALY, 0.30),
        (WENGINE_YUZUHA_ID, CharacterId("character:1411"), CharacterRole.SUPPORT, 0.60),
        (WENGINE_TRIGGER_ID, CharacterId("character:1361"), CharacterRole.STUN, 0.24),
    )
    for wengine_id, owner, role, advanced_value in cases:
        result = compile_wengine(
            WEngineBuildInput(wengine_id, owner),
            equipped_character_role=role,
        )
        assert result.complete is True
        assert result.contributions[0].value == Resolved(713.0)
        assert result.contributions[1].value == Resolved(advanced_value)
        assert all(str(item.rule_id).endswith(f"owner:{owner.rsplit(':', 1)[-1]}:{str(item.rule_id).rsplit(':', 1)[-1]}") for item in result.rule_items)


def test_new_signature_passives_are_ineligible_for_wrong_owner_roles_but_keep_stats() -> None:
    for wengine_id, owner, role in (
        (WENGINE_ALICE_ID, CharacterId("character:1411"), CharacterRole.SUPPORT),
        (WENGINE_YUZUHA_ID, CharacterId("character:1401"), CharacterRole.ANOMALY),
        (WENGINE_TRIGGER_ID, CharacterId("character:1401"), CharacterRole.ANOMALY),
    ):
        result = compile_wengine(
            WEngineBuildInput(wengine_id, owner),
            equipped_character_role=role,
        )
        assert result.contributions
        assert result.rule_items
        assert all(item.eligibility is RuleEligibility.INELIGIBLE for item in result.rule_items)


def test_astra_signature_compiles_white_attack_and_attack_percent() -> None:
    result = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )

    assert result.complete is True
    assert [item.layer for item in result.contributions] == [
        BuildContributionLayer.WHITE_VALUE,
        BuildContributionLayer.OUT_OF_COMBAT_PERCENT,
    ]
    assert result.contributions[0].value.value == 713.0
    assert result.contributions[1].stat is CharacterStat.ATTACK
    assert result.contributions[1].value.value == 0.30
    assert result.rule_items[0].condition_ids == (ASTRA_DAMAGE_BUFF_CONDITION_ID,)
    assert result.rule_items[0].stack_count == 2
    assert result.rule_items[0].stack_min == 0
    assert result.rule_items[0].stack_max == 2
    assert result.scenario_conditions[0].value is False


def test_astra_passive_is_ineligible_for_a_non_support_character() -> None:
    result = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:wrong")),
        equipped_character_role=CharacterRole.ATTACK,
    )

    assert result.contributions
    assert result.rule_items[0].eligibility is RuleEligibility.INELIGIBLE


def test_signature_static_values_flow_through_build_assembly() -> None:
    weapon = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    result = assemble_build(
        CharacterBuildDefinition(
            character_id=CharacterId("character:1311"),
            level=60,
            mode=BuildMode.EQUIPMENT_BUILD,
            base_stats=_base_stats(),
            contributions=weapon.contributions,
        ),
        rule_items=weapon.rule_items,
    )

    assert result.complete is True
    assert result.initial_stats.attack == Resolved(1713 + 513)
    assert result.rule_items == weapon.rule_items


def test_refinement_changes_only_reviewed_passive_values_not_static_identity() -> None:
    astra_r1 = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1311"), refinement=1),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    astra_r5 = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1311"), refinement=5),
        equipped_character_role=CharacterRole.SUPPORT,
    )

    assert astra_r1.contributions == astra_r5.contributions
    assert astra_r1.rule_items[0].effects[0].result.value.value == 0.10
    assert astra_r5.rule_items[0].effects[0].result.value.value == 0.16
    assert astra_r1.rule_items[0].rule_id == astra_r5.rule_items[0].rule_id


def test_equipment_instance_ids_include_the_equipped_owner() -> None:
    first = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    second = compile_wengine(
        WEngineBuildInput(WENGINE_ASTRA_ID, CharacterId("character:1431")),
        equipped_character_role=CharacterRole.ATTACK,
    )

    assert {
        item.rule_id for item in first.rule_items
    }.isdisjoint({item.rule_id for item in second.rule_items})
    assert {
        effect.rule.effect_id
        for item in first.rule_items
        for effect in item.effects
    }.isdisjoint(
        {
            effect.rule.effect_id
            for item in second.rule_items
            for effect in item.effects
        }
    )
    assert {
        item.contribution_id for item in first.contributions
    }.isdisjoint({item.contribution_id for item in second.contributions})
    assert first.scenario_conditions[0].condition_id != second.scenario_conditions[0].condition_id


def test_ye_signature_compiles_physical_resistance_ignore_and_veil_rules() -> None:
    result = compile_wengine(
        WEngineBuildInput(WENGINE_YE_ID, CharacterId("character:1431")),
        equipped_character_role=CharacterRole.ATTACK,
    )

    assert result.complete is True
    assert result.contributions[0].value.value == 743.0
    assert result.contributions[1].stat is CharacterStat.CRIT_DAMAGE
    assert result.contributions[1].value.value == 0.48
    assert len(result.rule_items) == 2
    resistance_rule = result.rule_items[0]
    veil_rule = result.rule_items[1]
    assert resistance_rule.effects[0].result.modifier_path is CalculationNode.DAMAGE_RESISTANCE_IGNORE
    assert resistance_rule.effects[0].result.operation is EffectOperation.ADD
    assert isinstance(resistance_rule.effects[0].rule.filters[0], AnyFilter)
    element_filters = resistance_rule.effects[0].rule.filters[0].filters
    assert {item.element for item in element_filters if isinstance(item, ElementFilter)} == {
        Element.PHYSICAL,
        Element.LINREN,
    }
    assert veil_rule.condition_ids == (YE_VEIL_ACTIVE_CONDITION_ID,)
    assert result.scenario_conditions == ()
    assert {
        effect.result.modifier_path for effect in veil_rule.effects
    } == {
        CalculationNode.DAMAGE_NORMAL_BONUS,
        CalculationNode.CHARACTER_CURRENT_CRIT_DAMAGE,
    }


def test_wengine_level_other_than_reviewed_max_is_explicitly_unresolved() -> None:
    result = compile_wengine(
        WEngineBuildInput(
            WENGINE_YE_ID,
            CharacterId("character:1431"),
            level=59,
        ),
        equipped_character_role=CharacterRole.ATTACK,
    )

    assert result.complete is False
    assert result.contributions == ()
    assert result.rule_items == ()
    assert result.diagnostics[0].blocking is True


def test_stage_18_2_5_sample_catalog_compiles_static_values_and_reviewed_effects() -> None:
    expected = {
        "wengine:14102": (684.0, CharacterStat.CRIT_RATE, 0.24),
        "wengine:14104": (684.0, CharacterStat.ATTACK, 0.30),
        "wengine:14119": (713.0, CharacterStat.CRIT_RATE, 0.24),
        "wengine:14120": (713.0, CharacterStat.CRIT_DAMAGE, 0.48),
        "wengine:14124": (713.0, CharacterStat.CRIT_DAMAGE, 0.48),
        "wengine:12006": (475.0, CharacterStat.HP, 0.20),
        "wengine:13103": (624.0, CharacterStat.ENERGY_REGEN, 0.50),
        "wengine:14121": (684.0, CharacterStat.PENETRATION_RATE, 0.24),
        "wengine:14145": (713.0, CharacterStat.HP, 0.30),
        "wengine:14149": (713.0, CharacterStat.ENERGY_REGEN, 0.60),
    }
    for wengine_id in WENGINE_ATTACK_SAMPLE_IDS + WENGINE_SUPPORT_SAMPLE_IDS:
        raw = load_wengine_raw_record(str(wengine_id))
        owner = CharacterId(
            "character:1431"
            if raw.specialty is CharacterRole.ATTACK
            else "character:1311"
        )
        result = compile_wengine(
            WEngineBuildInput(wengine_id, owner),
            equipped_character_role=raw.specialty,
        )
        base_attack, stat, advanced_value = expected[str(wengine_id)]
        assert result.complete is True
        assert result.contributions[0].value == Resolved(base_attack)
        assert result.contributions[1].stat is stat
        assert result.contributions[1].value == Resolved(advanced_value)
        assert result.rule_items
        assert all(item.effects for item in result.rule_items)


def test_new_signature_passive_filters_keep_each_textual_damage_scope_explicit() -> None:
    alice = compile_wengine(
        WEngineBuildInput(WENGINE_ALICE_ID, CharacterId("character:1401")),
        equipped_character_role=CharacterRole.ANOMALY,
    )
    alice_damage = next(
        item
        for item in alice.rule_items
        if str(item.rule_id).endswith(":physical-damage")
    )
    filters = alice_damage.effects[0].rule.filters
    assert len(filters) == 1
    assert isinstance(filters[0], AnyFilter)
    assert {
        item.element for item in filters[0].filters if isinstance(item, ElementFilter)
    } == {Element.PHYSICAL, Element.LINREN}

    yuzuha = compile_wengine(
        WEngineBuildInput(WENGINE_YUZUHA_ID, CharacterId("character:1411")),
        owner_capabilities=registration_for("character:1411").equipment_capabilities,
    )
    physical_rule = next(
        item
        for item in yuzuha.rule_items
        if str(item.rule_id).endswith(":anomaly-mastery")
    )
    assert physical_rule.eligibility is RuleEligibility.ELIGIBLE


def test_stage_18_2_5_reviewed_effects_keep_damage_filters_and_stack_bounds() -> None:
    owner = CharacterId("character:1431")
    steel = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14102"), owner),
        equipped_character_role=CharacterRole.ATTACK,
    )
    assert steel.rule_items[0].effects[0].result.value == Resolved(0.20)
    assert isinstance(steel.rule_items[0].effects[0].rule.filters[0], AnyFilter)
    assert steel.rule_items[1].condition_ids == (
        steel.scenario_conditions[0].condition_id,
    )

    brimstone = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14104"), owner),
        equipped_character_role=CharacterRole.ATTACK,
    )
    assert brimstone.rule_items[0].stack_count == 8
    assert brimstone.rule_items[0].stack_min == 0
    assert brimstone.rule_items[0].stack_max == 8
    assert brimstone.rule_items[0].effects[0].result.modifier_path is CalculationNode.CHARACTER_COMBAT_ATTACK_PERCENT_BONUS

    cradle = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14121"), CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    assert cradle.rule_items[1].stack_count == 6
    assert cradle.rule_items[1].effects[0].result.value == Resolved(0.017)


def test_b6_defaults_character_and_wengine_stack_effects_to_max() -> None:
    roaming = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:13003"), CharacterId("character:1331")),
        owner_capabilities=registration_for("character:1331").equipment_capabilities,
    )
    attack_stacks = next(
        item for item in roaming.rule_items
        if str(item.rule_id).endswith(":attack-per-energy-stack")
    )
    assert (attack_stacks.stack_count, attack_stacks.stack_min, attack_stacks.stack_max) == (10, 0, 10)

    rotor = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14003"), CharacterId("character:1431")),
        owner_capabilities=registration_for("character:1431").equipment_capabilities,
    )
    charge = next(
        item for item in rotor.rule_items
        if str(item.rule_id).endswith(":ex-special-daze-per-charge")
    )
    assert (charge.stack_count, charge.stack_min, charge.stack_max) == (6, 0, 6)


def test_b6_reviewed_character_and_wengine_rule_stacks_default_to_max() -> None:
    character_parameter_defaults = {}
    for character_id in supported_character_ids():
        definition = compile_registered_definition(
            character_id,
            {},
            [character_id],
            strict=False,
        )
        for rule in definition.rule_items:
            if rule.stack_count is None:
                continue
            if str(rule.rule_id) == "rule:character:1011:cinema6:charge-stacks":
                assert rule.stack_count == 0
                continue
            assert rule.stack_count == rule.stack_max, str(rule.rule_id)
        character_parameter_defaults.update(
            {
                str(parameter.parameter_id): parameter.value
                for parameter in definition.scenario_parameters
            }
        )

    assert character_parameter_defaults["parameter:nekomata:extra-ability-ex-damage-stacks"] == 2
    assert character_parameter_defaults["parameter:nekomata:cinema4-crit-rate-stacks"] == 2
    assert character_parameter_defaults["parameter:nekomata:cinema6-crit-damage-stacks"] == 3
    assert character_parameter_defaults["parameter:nekomata:physical-disorder-remaining-seconds"] == 10
    assert character_parameter_defaults["parameter:astra:wind-chime-tremolo-count"] is None
    assert character_parameter_defaults["parameter:ye:flowing-cloud-sword-count"] is None
    assert character_parameter_defaults["parameter:yuzuha:cinema6:strong-shell-count"] == 0
    assert character_parameter_defaults["parameter:alice:periodic-extra-tick-count"] == 1
    assert character_parameter_defaults["parameter:alice:victory-extra-attack-count"] == 6
    assert character_parameter_defaults["parameter:vivian:prophecy-tick-count"] is None
    assert character_parameter_defaults["parameter:vivian:cinema6-feather-count"] == 5
    assert character_parameter_defaults["parameter:nicole:cinema6-target-crit-stacks"] == 10
    assert character_parameter_defaults["parameter:zhao:final-judgment-charge-seconds"] is None
    assert character_parameter_defaults["parameter:qingyi:subjugation-stacks"] == 20
    assert character_parameter_defaults["parameter:qingyi:flashover-excess-percent"] == 0

    owner = CharacterId("character:b6-audit")
    for wengine_id in supported_wengine_ids():
        raw = load_wengine_raw_record(wengine_id)
        result = compile_wengine(
            WEngineBuildInput(WEngineId(wengine_id), owner),
            equipped_character_role=raw.specialty,
        )
        assert all(
            rule.stack_count == rule.stack_max
            for rule in result.rule_items
            if rule.stack_count is not None
        ), wengine_id


def test_equipment_effect_eligibility_uses_owner_capabilities_not_only_role() -> None:
    ye_capabilities = registration_for("character:1431").equipment_capabilities
    deep_sea = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14119"), CharacterId("character:1431")),
        owner_capabilities=ye_capabilities,
    )
    dash_rule = next(
        item for item in deep_sea.rule_items if str(item.rule_id).endswith("dash-crit-buff")
    )
    assert dash_rule.eligibility is RuleEligibility.INELIGIBLE

    astra_capabilities = registration_for("character:1311").equipment_capabilities
    dream = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14145"), CharacterId("character:1311")),
        owner_capabilities=astra_capabilities,
    )
    assert dream.rule_items[0].eligibility is RuleEligibility.INELIGIBLE

    song = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14149"), CharacterId("character:1311")),
        owner_capabilities=astra_capabilities,
    )
    assert all(item.eligibility is RuleEligibility.INELIGIBLE for item in song.rule_items)

    song_owner = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14149"), CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    assert len(song_owner.scenario_conditions) == 1
    assert isinstance(
        song_owner.rule_items[1].effects[0].rule.condition,
        RuleStackCondition,
    )
    dream_owner = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14145"), CharacterId("character:1311")),
        equipped_character_role=CharacterRole.SUPPORT,
    )
    assert dream_owner.rule_items[0].effects[0].rule.target.value == "team"
    assert all(
        effect.rule.target.value == "team"
        for rule in song_owner.rule_items
        for effect in rule.effects
    )


def test_wengine_element_filters_expand_base_elements_to_variants() -> None:
    for wengine_id, suffix, expected in (
        ("wengine:14119", "ice-damage", {Element.ICE, Element.LIESHUANG}),
        ("wengine:14124", "charged-ether-damage", {Element.ETHER, Element.XUANMO}),
    ):
        result = compile_wengine(
            WEngineBuildInput(WEngineId(wengine_id), CharacterId("character:1431")),
            equipped_character_role=CharacterRole.ATTACK,
        )
        rule = next(item for item in result.rule_items if str(item.rule_id).endswith(suffix))
        element_scope = next(
            item
            for item in rule.effects[0].rule.filters
            if isinstance(item, AnyFilter)
            and all(isinstance(child, ElementFilter) for child in item.filters)
        )
        assert {
            item.element for item in element_scope.filters if isinstance(item, ElementFilter)
        } == expected


def test_seventh_nanoka_batch_refinements_match_live_text_and_growth_metadata() -> None:
    expected = {
        "14125": {
            "impact_percent_per_stack": (.007, .0088, .0105, .0122, .014),
            "team_damage_bonus_at_threshold": (.20, .23, .26, .29, .32),
        },
        "14126": {
            "physical_damage_bonus_per_stack": (.12, .15, .18, .21, .24),
            "anomaly_buildup_efficiency_at_max": (.40, .50, .60, .70, .80),
        },
        "14129": {
            "crit_damage_bonus": (.45, .5175, .585, .6525, .72),
            "defense_ignore_bonus": (.25, .2875, .325, .3625, .40),
        },
        "14130": {
            "crit_rate_bonus": (.20, .23, .26, .29, .32),
            "defense_ignore_per_stack": (.15, .172, .195, .217, .24),
        },
        "14132": {
            "crit_damage_bonus": (.50, .575, .65, .725, .80),
            "fire_resistance_ignore_per_stack": (.125, .145, .165, .185, .20),
        },
        "14133": {
            "anomaly_buildup_efficiency": (.40, .46, .52, .58, .64),
            "anomaly_proficiency_per_stack": (20, 23, 26, 29, 32),
        },
        "14134": {
            "energy_regen_flat_bonus": (.46, .53, .60, .67, .74),
            "team_attack_percent": (.10, .115, .13, .145, .16),
            "team_hp_percent": (.10, .115, .13, .145, .16),
            "team_crit_damage_bonus": (.30, .345, .39, .435, .48),
        },
        "14137": {
            "crit_rate_bonus": (.20, .23, .26, .29, .32),
            "ether_damage_bonus_per_stack": (.08, .092, .104, .116, .128),
            "ultimate_ex_penetration_damage_bonus_per_stack": (
                .10,
                .115,
                .13,
                .145,
                .16,
            ),
        },
        "14138": {
            "crit_damage_bonus": (.30, .345, .39, .435, .48),
            "crit_damage_per_stack": (.10, .115, .13, .145, .16),
            "electric_damage_bonus_at_max_stacks": (.20, .23, .26, .29, .32),
        },
        "14139": {
            "ex_chain_ultimate_daze_bonus": (.28, .322, .364, .406, .448),
            "team_damage_bonus_per_stack": (.10, .115, .13, .145, .16),
        },
    }
    percent_keys = {
        "impact_percent_per_stack",
        "team_damage_bonus_at_threshold",
        "physical_damage_bonus_per_stack",
        "anomaly_buildup_efficiency_at_max",
        "crit_damage_bonus",
        "defense_ignore_bonus",
        "crit_rate_bonus",
        "defense_ignore_per_stack",
        "fire_resistance_ignore_per_stack",
        "anomaly_buildup_efficiency",
        "team_attack_percent",
        "team_hp_percent",
        "team_crit_damage_bonus",
        "ether_damage_bonus_per_stack",
        "ultimate_ex_penetration_damage_bonus_per_stack",
        "crit_damage_per_stack",
        "electric_damage_bonus_at_max_stacks",
        "ex_chain_ultimate_daze_bonus",
        "team_damage_bonus_per_stack",
    }
    for numeric_id, expected_values in expected.items():
        record = load_wengine_record(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(f"wengine:{numeric_id}")
        assert raw.source_version == "3.2"
        assert raw.source_url == (
            f"https://static.nanoka.cc/zzz/3.2/zh/weapon/{numeric_id}.json"
        )
        assert record["source_index_url"] == "https://static.nanoka.cc/zzz/3.2/weapon.json"
        assert tuple(item.refinement for item in raw.talents) == (1, 2, 3, 4, 5)
        for refinement, talent in enumerate(raw.talents, start=1):
            source_text = record["raw_nanoka_detail"]["talents"][str(refinement)]["desc"]
            assert talent.text == source_text
            plain_text = re.sub(r"<[^>]+>", "", source_text)
            for key, values in expected_values.items():
                value = values[refinement - 1]
                assert talent.numeric_values[key] == pytest.approx(value)
                displayed = value * 100 if key in percent_keys else value
                assert re.search(rf"(?<![\d.]){displayed:g}(?![\d.])", plain_text), (
                    numeric_id,
                    refinement,
                    key,
                    source_text,
                )


def test_seventh_nanoka_batch_compilers_keep_build_and_effect_scopes() -> None:
    from core.types import AllCondition, DynamicIdentity, DynamicIdentityCondition
    from core.application.equipment.wengine_reviewed import reviewed_mapping_for

    cases = (
        ("14125", "character:1361", CharacterStat.IMPACT, .18, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "impact_percent"),
        ("14126", "character:1401", CharacterStat.ANOMALY_PROFICIENCY, 90.0, BuildContributionLayer.OUT_OF_COMBAT_FLAT, "anomaly_proficiency_flat"),
        ("14129", "character:1431", CharacterStat.CRIT_RATE, .24, BuildContributionLayer.DIRECT_RATIO, "crit_rate"),
        ("14130", "character:1431", CharacterStat.ENERGY_REGEN, .60, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "energy_regen"),
        ("14132", "character:1431", CharacterStat.CRIT_RATE, .24, BuildContributionLayer.DIRECT_RATIO, "crit_rate"),
        ("14133", "character:1331", CharacterStat.ANOMALY_PROFICIENCY, 90.0, BuildContributionLayer.OUT_OF_COMBAT_FLAT, "anomaly_proficiency_flat"),
        ("14134", "character:1341", CharacterStat.HP, .30, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "hp_percent"),
        ("14137", "character:1371", CharacterStat.HP, .30, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "hp_percent"),
        ("14138", "character:1431", CharacterStat.CRIT_DAMAGE, .48, BuildContributionLayer.DIRECT_RATIO, "crit_damage"),
        ("14139", "character:1361", CharacterStat.ATTACK, .30, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "attack_percent"),
    )
    for numeric_id, owner_text, stat, advanced_value, layer, source_key in cases:
        owner = CharacterId(owner_text)
        wengine_id = WEngineId(f"wengine:{numeric_id}")
        result = compile_wengine(
            WEngineBuildInput(wengine_id, owner, refinement=5),
            owner_capabilities=registration_for(owner).equipment_capabilities,
        )
        raw = load_wengine_raw_record(f"wengine:{numeric_id}")
        source_record = load_wengine_record(str(wengine_id))
        mapping = reviewed_mapping_for(wengine_id)
        assert result.complete is True
        assert result.contributions[0].value == Resolved(raw.base_attack)
        assert result.contributions[1].stat is stat
        assert result.contributions[1].value == Resolved(advanced_value)
        assert result.contributions[1].layer is layer
        assert mapping.advanced_stat is stat
        assert mapping.advanced_layer is layer
        assert source_record["resolved_level_60"]["advanced_stat_key"] == source_key
        assert result.rule_items

    tea = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14125"), CharacterId("character:1361")),
        owner_capabilities=registration_for("character:1361").equipment_capabilities,
    )
    tea_rule = next(item for item in tea.rule_items if item.rule_id.endswith("impact-per-tea-stack"))
    tea_team = next(item for item in tea.rule_items if item.rule_id.endswith("tea-threshold-team-damage"))
    assert tea_rule.stack_max == 30
    assert tea_team.condition_ids == (tea.scenario_conditions[0].condition_id,)
    assert tea_team.non_stacking_group_id == "wengine:14125:tea-threshold-team-damage"

    razor = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14126"), CharacterId("character:1401")),
        owner_capabilities=registration_for("character:1401").equipment_capabilities,
    )
    razor_stack = razor.rule_items[0]
    buildup_effect = razor.rule_items[1].effects[0]
    assert razor_stack.stack_max == 3
    assert buildup_effect.rule.target.value == "team"
    assert isinstance(buildup_effect.rule.condition, AllCondition)
    assert DynamicIdentityCondition(DynamicIdentity.DAMAGE_DEALER) in buildup_effect.rule.condition.conditions
    assert RuleStackCondition(razor_stack.rule_id, 3) in buildup_effect.rule.condition.conditions

    sunfall = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14129"), CharacterId("character:1431")),
        owner_capabilities=registration_for("character:1431").equipment_capabilities,
    )
    assert sunfall.rule_items[0].eligibility is RuleEligibility.ELIGIBLE
    assert sunfall.rule_items[1].eligibility is RuleEligibility.INELIGIBLE
    assert sunfall.rule_items[1].condition_ids == (sunfall.scenario_conditions[0].condition_id,)

    night_harps = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14132"), CharacterId("character:1431")),
        owner_capabilities=registration_for("character:1431").equipment_capabilities,
    )
    ignore = night_harps.rule_items[1]
    assert ignore.stack_max == 2
    filters = ignore.effects[0].rule.filters
    assert any(isinstance(item, AnyFilter) for item in filters)
    elements = {
        child.element
        for item in filters
        for child in (item.filters if isinstance(item, AnyFilter) else (item,))
        if isinstance(child, ElementFilter)
    }
    assert elements == {Element.FIRE}

    curtain = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14134"), CharacterId("character:1341")),
        owner_capabilities=registration_for("character:1341").equipment_capabilities,
    )
    assert curtain.rule_items[1].non_stacking_group_id == "wengine:14134:team-attack-hp"
    assert all(effect.rule.target.value == "team" for effect in curtain.rule_items[1].effects)
    assert curtain.rule_items[2].condition_ids == (curtain.scenario_conditions[0].condition_id,)

    cyan = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14137"), CharacterId("character:1371")),
        owner_capabilities=registration_for("character:1371").equipment_capabilities,
    )
    cyan_stacks = cyan.rule_items[1]
    assert cyan_stacks.stack_max == 2
    assert {
        effect.result.modifier_path for effect in cyan_stacks.effects
    } == {CalculationNode.DAMAGE_NORMAL_BONUS, CalculationNode.PENETRATION_DAMAGE_BONUS}

    fuyuan = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14138"), CharacterId("character:1431")),
        owner_capabilities=registration_for("character:1431").equipment_capabilities,
    )
    assert fuyuan.rule_items[1].stack_max == 3
    assert fuyuan.rule_items[2].eligibility is RuleEligibility.INELIGIBLE

    fox = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14139"), CharacterId("character:1361")),
        owner_capabilities=registration_for("character:1361").equipment_capabilities,
    )
    assert fox.rule_items[0].effects[0].result.modifier_path is CalculationNode.DAZE_OUTGOING_BONUS
    assert fox.rule_items[1].eligibility is RuleEligibility.INELIGIBLE
    assert fox.rule_items[1].non_stacking_group_id == "wengine:14139:team-damage"


def test_final_nanoka_wengine_batch_compiles_both_endpoint_refinements_and_exact_scopes() -> None:
    from core.application.equipment.wengine_reviewed import reviewed_mapping_for
    from core.types import AllCondition, DynamicIdentity, DynamicIdentityCondition

    expected = {
        "14146": (CharacterStat.CRIT_RATE, BuildContributionLayer.DIRECT_RATIO, "crit_rate"),
        "14147": (CharacterStat.HP, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "hp_percent"),
        "14148": (CharacterStat.CRIT_RATE, BuildContributionLayer.DIRECT_RATIO, "crit_rate"),
        "14150": (CharacterStat.ANOMALY_MASTERY, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "anomaly_mastery_percent"),
        "14151": (CharacterStat.ANOMALY_MASTERY, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "anomaly_mastery_percent"),
        "14152": (CharacterStat.ENERGY_REGEN, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "energy_regen"),
        "14153": (CharacterStat.HP, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "hp_percent"),
        "14154": (CharacterStat.ANOMALY_MASTERY, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "anomaly_mastery_percent"),
        "14155": (CharacterStat.ATTACK, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "attack_percent"),
        "14156": (CharacterStat.ENERGY_REGEN, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "energy_regen"),
        "14157": (CharacterStat.CRIT_RATE, BuildContributionLayer.DIRECT_RATIO, "crit_rate"),
        "14158": (CharacterStat.ATTACK, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "attack_percent"),
        "14159": (CharacterStat.CRIT_DAMAGE, BuildContributionLayer.DIRECT_RATIO, "crit_damage"),
        "14161": (CharacterStat.DEFENSE, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "defense_percent"),
        "14162": (CharacterStat.ENERGY_REGEN, BuildContributionLayer.OUT_OF_COMBAT_PERCENT, "energy_regen"),
    }
    for numeric_id, (advanced_stat, layer, raw_key) in expected.items():
        wengine_id = WEngineId(f"wengine:{numeric_id}")
        raw = load_wengine_raw_record(str(wengine_id))
        source_record = load_wengine_record(str(wengine_id))
        mapping = reviewed_mapping_for(wengine_id)
        assert raw.source_version == "3.2"
        assert raw.source_url == (
            f"https://static.nanoka.cc/zzz/3.2/zh/weapon/{numeric_id}.json"
        )
        assert source_record["resolved_level_60"]["advanced_stat_key"] == raw_key
        assert mapping.advanced_stat is advanced_stat
        assert mapping.advanced_layer is layer
        for refinement in (1, 5):
            result = compile_wengine(
                WEngineBuildInput(
                    wengine_id,
                    CharacterId("character:1431"),
                    refinement=refinement,
                ),
                equipped_character_role=raw.specialty,
            )
            talent = raw.talents[refinement - 1]
            assert talent.text == source_record["raw_nanoka_detail"]["talents"][
                str(refinement)
            ]["desc"]
            assert result.rule_items
            assert result.contributions[0].stat is raw.base_stat
            assert result.contributions[0].value == Resolved(raw.static_base_value)
            assert result.contributions[1].stat is advanced_stat
            assert result.contributions[1].layer is layer
            assert result.contributions[1].value == Resolved(raw.advanced_stat_value)

    crimson_id = WEngineId("wengine:14161")
    crimson = load_wengine_raw_record(str(crimson_id))
    assert crimson.base_stat is CharacterStat.DEFENSE
    assert crimson.static_base_value == 431.0
    assert crimson.base_attack == 0.0
    assert crimson.advanced_stat_name == "防御力"

    qingyi = registration_for("character:1251").equipment_capabilities
    dialyn = registration_for("character:1481").equipment_capabilities
    physical_ex = {
        "element": Element.PHYSICAL,
        "skill_groups": (SkillGroup.SPECIAL_ATTACK,),
        "tags": (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK),
    }
    assert qingyi.damage_scopes is not None
    assert not qingyi.can_produce_damage_scope(**physical_ex)
    assert dialyn.can_produce_damage_scope(**physical_ex)

    qingyi_call = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14148"), qingyi.character_id),
        owner_capabilities=qingyi,
    )
    dialyn_call = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14148"), dialyn.character_id),
        owner_capabilities=dialyn,
    )
    qingyi_team_cd = next(
        item for item in qingyi_call.rule_items
        if item.rule_id.endswith("team-crit-damage-at-max-daze-stacks")
    )
    dialyn_team_cd = next(
        item for item in dialyn_call.rule_items
        if item.rule_id.endswith("team-crit-damage-at-max-daze-stacks")
    )
    assert qingyi_team_cd.eligibility is RuleEligibility.INELIGIBLE
    assert dialyn_team_cd.eligibility is RuleEligibility.ELIGIBLE

    qingyi_vivian = registration_for("character:1331").equipment_capabilities
    soul = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14150"), qingyi_vivian.character_id),
        owner_capabilities=qingyi_vivian,
    )
    owner_frontfield_damage = next(
        item for item in soul.rule_items
        if item.rule_id.endswith("anomalous-target-damage")
    ).effects[0]
    assert isinstance(owner_frontfield_damage.rule.condition, AllCondition)
    assert DynamicIdentityCondition(DynamicIdentity.CURRENT_OPERATOR) in (
        owner_frontfield_damage.rule.condition.conditions
    )

    neon = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14151"), qingyi.character_id),
        owner_capabilities=qingyi,
    )
    assert neon.rule_items[0].eligibility is RuleEligibility.ELIGIBLE
    assert all(item.eligibility is RuleEligibility.INELIGIBLE for item in neon.rule_items[1:])
    assert neon.rule_items[1].non_stacking_group_id == "wengine:14151:team-damage"
    assert neon.rule_items[2].non_stacking_group_id is None
    neon_r5 = compile_wengine(
        WEngineBuildInput(
            WEngineId("wengine:14151"), qingyi.character_id, refinement=5
        ),
        owner_capabilities=qingyi,
    )
    assert neon.rule_items[0].effects[0].result.value == Resolved(90.0)
    assert neon_r5.rule_items[0].effects[0].result.value == Resolved(145.0)

    lip_gloss_owner = registration_for("character:1401").equipment_capabilities
    lip_gloss = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:13009"), lip_gloss_owner.character_id, refinement=5),
        owner_capabilities=lip_gloss_owner,
    )
    assert len(lip_gloss.scenario_conditions) == 1
    field_anomaly = lip_gloss.scenario_conditions[0]
    assert field_anomaly.value is True
    attack_rule, target_rule = lip_gloss.rule_items
    assert target_rule.condition_ids == (field_anomaly.condition_id,)
    assert not any("target-anomaly" in str(item.condition_id) for item in lip_gloss.scenario_conditions)
    assert target_rule.effects[0].result.value == Resolved(0.25)
    attendant = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14157"), qingyi.character_id),
        owner_capabilities=qingyi,
    )
    fire_trigger = next(
        item for item in attendant.rule_items
        if item.rule_id.endswith("team-damage-per-fire-ex-stack")
    )
    assert fire_trigger.eligibility is RuleEligibility.INELIGIBLE

    miyabi = registration_for("character:1091").equipment_capabilities
    feather = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14158"), miyabi.character_id),
        owner_capabilities=miyabi,
    )
    ap_rule = next(
        item for item in feather.rule_items
        if item.rule_id.endswith("anomaly-proficiency-flat")
    )
    assert ap_rule.effects[0].result.modifier_path is (
        CalculationNode.CHARACTER_COMBAT_ANOMALY_PROFICIENCY_FLAT_BONUS
    )
    assert not any(
        effect.result.modifier_path is CalculationNode.DISORDER_TRIGGER_DAMAGE_BONUS
        for rule in feather.rule_items
        for effect in rule.effects
    )
    feather_r5 = compile_wengine(
        WEngineBuildInput(
            WEngineId("wengine:14158"), miyabi.character_id, refinement=5
        ),
        owner_capabilities=miyabi,
    )
    ap_rule_r5 = next(
        item for item in feather_r5.rule_items
        if item.rule_id.endswith("anomaly-proficiency-flat")
    )
    assert ap_rule.effects[0].result.value == Resolved(96.0)
    assert ap_rule_r5.effects[0].result.value == Resolved(135.0)
    team_rule = next(
        item for item in feather.rule_items
        if item.rule_id.endswith("team-damage-after-mutation-reaction")
    )
    assert team_rule.eligibility is RuleEligibility.INELIGIBLE
    assert team_rule.effects[0].rule.target.value == "team"
    assert team_rule.effects[0].rule.condition is None

    remielle = registration_for("character:1581").equipment_capabilities
    remielle_feather = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14158"), remielle.character_id),
        owner_capabilities=remielle,
    )
    assert all(
        item.eligibility is RuleEligibility.ELIGIBLE
        for item in remielle_feather.rule_items
    )


def test_eclipse_remains_ether_ignore_is_pellois_only_and_refinement_scoped() -> None:
    pyrois = registration_for("character:1551").equipment_capabilities
    assert SIGNATURE_WENGINE_BY_CHARACTER[pyrois.character_id] == WENGINE_ECLIPSE_REMAINS_ID
    expected = (0.16, 0.175, 0.19, 0.205, 0.22)
    for refinement, resistance_ignore in enumerate(expected, start=1):
        result = compile_wengine(
            WEngineBuildInput(
                WENGINE_ECLIPSE_REMAINS_ID,
                pyrois.character_id,
                refinement=refinement,
            ),
            owner_capabilities=pyrois,
        )
        crit_rule, eclipse_rule = result.rule_items
        assert crit_rule.eligibility is RuleEligibility.ELIGIBLE
        assert crit_rule.effects[0].result.value == Resolved(0.2)
        assert eclipse_rule.eligibility is RuleEligibility.ELIGIBLE
        assert len(eclipse_rule.effects) == 1
        assert eclipse_rule.condition_ids == (
            result.scenario_conditions[0].condition_id,
        )
        assert result.scenario_conditions[0].value is False
        effect = eclipse_rule.effects[0]
        assert effect.result.modifier_path is CalculationNode.DAMAGE_RESISTANCE_IGNORE
        assert effect.result.value == Resolved(resistance_ignore)
        element_filter = effect.rule.filters[0]
        elements = (
            element_filter.filters
            if isinstance(element_filter, AnyFilter)
            else (element_filter,)
        )
        assert {item.element for item in elements} == {Element.ETHER, Element.XUANMO}

    other_attack = registration_for("character:1521").equipment_capabilities
    wrong_owner = compile_wengine(
        WEngineBuildInput(WENGINE_ECLIPSE_REMAINS_ID, other_attack.character_id),
        owner_capabilities=other_attack,
    )
    assert wrong_owner.rule_items[0].eligibility is RuleEligibility.ELIGIBLE
    assert wrong_owner.rule_items[1].eligibility is RuleEligibility.INELIGIBLE
    assert wrong_owner.rule_items[1].effects == ()
    assert wrong_owner.scenario_conditions == ()


def test_all_registered_characters_have_explicit_scopes_and_accurate_follow_up_and_shield_capabilities() -> None:
    from core.presentation.registry import supported_character_registrations

    registrations = supported_character_registrations()
    assert registrations
    assert [
        str(reg.character_id)
        for reg in registrations
        if reg.equipment_capabilities.damage_scopes is None
    ] == []

    follow_up_owners = {
        str(reg.character_id)
        for reg in registrations
        if DamageTag.FOLLOW_UP_ATTACK in reg.equipment_capabilities.damage_tags
    }
    assert follow_up_owners == {
        "character:1301",
        "character:1351",
        "character:1361",
        "character:1381",
        "character:1391",
        "character:1411",
        "character:1451",
        "character:1661",
    }

    shield_owners = {
        str(reg.character_id)
        for reg in registrations
        if reg.equipment_capabilities.has_mechanism("shield")
    }
    assert shield_owners == {
        "character:1071",
        "character:1121",
        "character:1271",
        "character:1661",
    }

    robin_tags = registration_for("character:1661").equipment_capabilities.damage_tags
    assert DamageTag.ASSIST_FOLLOW_UP in robin_tags
    assert DamageTag.FOLLOW_UP_ATTACK in robin_tags
    for non_aftershock_id in ("character:1041", "character:1341", "character:1441"):
        tags = registration_for(non_aftershock_id).equipment_capabilities.damage_tags
        assert DamageTag.ASSIST_FOLLOW_UP in tags
        assert DamageTag.FOLLOW_UP_ATTACK not in tags


def test_wengine_cross_character_eligibility_gates_and_non_stacking_groups() -> None:
    def _compile_for(wengine_id: str, character_id: str):
        caps = registration_for(character_id).equipment_capabilities
        return compile_wengine(
            WEngineBuildInput(WEngineId(wengine_id), caps.character_id),
            owner_capabilities=caps,
        )

    def _rule_by_suffix(result, suffix: str):
        return next(item for item in result.rule_items if item.rule_id.endswith(suffix))

    # 14143 云霓孤光: Ye eligible with mingxin condition; non-Ye Attack ineligible without crashing condition_ids
    ye_14143 = _compile_for("wengine:14143", "character:1431")
    s11_14143 = _compile_for("wengine:14143", "character:1041")
    ye_veil = _rule_by_suffix(ye_14143, "veil")
    s11_veil = _rule_by_suffix(s11_14143, "veil")
    assert ye_veil.eligibility is RuleEligibility.ELIGIBLE
    assert ye_veil.condition_ids == (YE_VEIL_ACTIVE_CONDITION_ID,)
    assert s11_veil.eligibility is RuleEligibility.INELIGIBLE
    assert s11_veil.condition_ids == ()
    assert s11_14143.scenario_conditions == ()

    # 14158 空羽复归之诗: only Remielle triggers [异化]; broadened anomaly subtype & no CURRENT_OPERATOR lock
    from core.types import AllCondition, DynamicIdentity, DynamicIdentityCondition

    rem_14158 = _compile_for("wengine:14158", "character:1581")
    assert all(item.eligibility is RuleEligibility.ELIGIBLE for item in rem_14158.rule_items)
    anom_rule = _rule_by_suffix(rem_14158, "attribute-anomaly-damage")
    subtype_filter = next(
        f for f in anom_rule.effects[0].rule.filters if isinstance(f, AnyFilter)
    )
    assert {f.damage_subtype for f in subtype_filter.filters} == {
        DamageSubtype.ATTRIBUTE_ANOMALY,
        DamageSubtype.TURBULENCE,
        DamageSubtype.DISCHARGE,
    }
    for rule in rem_14158.rule_items:
        for effect in rule.effects:
            cond = effect.rule.condition
            conds = cond.conditions if isinstance(cond, AllCondition) else ((cond,) if cond else ())
            assert DynamicIdentityCondition(DynamicIdentity.CURRENT_OPERATOR) not in conds
    for non_rem in ("character:1091", "character:1561", "character:1641"):
        res = _compile_for("wengine:14158", non_rem)
        assert _rule_by_suffix(res, "anomaly-proficiency-flat").eligibility is RuleEligibility.ELIGIBLE
        assert _rule_by_suffix(res, "team-damage-after-mutation-reaction").eligibility is RuleEligibility.INELIGIBLE
        assert _rule_by_suffix(res, "attribute-anomaly-damage").eligibility is RuleEligibility.INELIGIBLE

    # 14130 嚣枪喧焰
    assert _rule_by_suffix(_compile_for("wengine:14130", "character:1301"), "defense-ignore-per-stack").eligibility is RuleEligibility.ELIGIBLE
    assert _rule_by_suffix(_compile_for("wengine:14130", "character:1041"), "defense-ignore-per-stack").eligibility is RuleEligibility.INELIGIBLE

    # 14141 狸法七变化
    for cid, am_ok, ap_ok in (
        ("character:1411", True, True),
        ("character:1491", True, False),
        ("character:1451", False, True),
        ("character:1031", False, False),
        ("character:1311", False, False),
    ):
        res = _compile_for("wengine:14141", cid)
        assert (_rule_by_suffix(res, "anomaly-mastery").eligibility is RuleEligibility.ELIGIBLE) is am_ok
        assert (_rule_by_suffix(res, "team-anomaly-proficiency").eligibility is RuleEligibility.ELIGIBLE) is ap_ok
    assert _rule_by_suffix(_compile_for("wengine:14141", "character:1411"), "team-anomaly-proficiency").non_stacking_group_id == "wengine:14141:team-anomaly-proficiency"

    # 14166 星韵流彩
    for cid, shield_ok, fu_ok in (
        ("character:1661", True, True),
        ("character:1071", True, False),
        ("character:1121", True, False),
        ("character:1271", True, False),
        ("character:1341", False, False),
        ("character:1421", False, False),
    ):
        res = _compile_for("wengine:14166", cid)
        assert (_rule_by_suffix(res, "sharp_crit").eligibility is RuleEligibility.ELIGIBLE) is shield_ok
        assert (_rule_by_suffix(res, "damage").eligibility is RuleEligibility.ELIGIBLE) is fu_ok

    # 14136 索魂影眸 (all 3 rules gated by electric follow-up, not hardcoded trigger mechanism)
    trig_14136 = _compile_for("wengine:14136", "character:1361")
    for suffix in ("defense-reduction", "soul-lock-impact", "soul-lock-max-impact"):
        assert _rule_by_suffix(trig_14136, suffix).eligibility is RuleEligibility.ELIGIBLE
        assert _rule_by_suffix(_compile_for("wengine:14136", "character:1251"), suffix).eligibility is RuleEligibility.INELIGIBLE
        assert _rule_by_suffix(_compile_for("wengine:14136", "character:1011"), suffix).eligibility is RuleEligibility.INELIGIBLE
    assert _rule_by_suffix(trig_14136, "defense-reduction").non_stacking_group_id == "wengine:14136:defense-reduction"

    # 14134 半糖雪兔 (checks generic ether-veil mechanism)
    assert _rule_by_suffix(_compile_for("wengine:14134", "character:1341"), "team-crit-damage-after-ether-veil").eligibility is RuleEligibility.ELIGIBLE
    assert _rule_by_suffix(_compile_for("wengine:14134", "character:1071"), "team-crit-damage-after-ether-veil").eligibility is RuleEligibility.INELIGIBLE
    synthetic_veil_defense = EquipmentOwnerCapabilities(
        character_id=CharacterId("character:9999"),
        role=CharacterRole.DEFENSE,
        possible_elements=frozenset({Element.ETHER}),
        skill_groups=frozenset(SkillGroup),
        damage_tags=frozenset({DamageTag.BASIC_ATTACK}),
        mechanisms=frozenset({"ether-veil"}),
    )
    synthetic_14134 = compile_wengine(
        WEngineBuildInput(WEngineId("wengine:14134"), synthetic_veil_defense.character_id),
        owner_capabilities=synthetic_veil_defense,
    )
    assert _rule_by_suffix(synthetic_14134, "team-crit-damage-after-ether-veil").eligibility is RuleEligibility.ELIGIBLE

    # 13103 聚宝箱 / 13135 裁纸刀 / 14148 昨夜来电 / 14153 辉骑面铠
    for cid in ("character:1031", "character:1311", "character:1451"):
        assert _rule_by_suffix(_compile_for("wengine:13103", cid), "all-damage-buff").eligibility is RuleEligibility.ELIGIBLE
    for cid in ("character:1411", "character:1491", "character:1131", "character:1151", "character:1211"):
        assert _rule_by_suffix(_compile_for("wengine:13103", cid), "all-damage-buff").eligibility is RuleEligibility.INELIGIBLE

    for cid in ("character:1351", "character:1361", "character:1391"):
        assert _rule_by_suffix(_compile_for("wengine:13135", cid), "follow-up-attack-damage-daze").eligibility is RuleEligibility.ELIGIBLE
    for cid in ("character:1251", "character:1011", "character:1481"):
        assert _rule_by_suffix(_compile_for("wengine:13135", cid), "follow-up-attack-damage-daze").eligibility is RuleEligibility.INELIGIBLE

    assert _rule_by_suffix(_compile_for("wengine:14148", "character:1361"), "team-crit-damage-at-max-daze-stacks").eligibility is RuleEligibility.INELIGIBLE
    assert _rule_by_suffix(_compile_for("wengine:14148", "character:1351"), "team-crit-damage-at-max-daze-stacks").eligibility is RuleEligibility.ELIGIBLE
    assert _rule_by_suffix(_compile_for("wengine:14153", "character:1531"), "physical-penetration-damage-per-stack").eligibility is RuleEligibility.ELIGIBLE
    assert _rule_by_suffix(_compile_for("wengine:14153", "character:1441"), "physical-penetration-damage-per-stack").eligibility is RuleEligibility.INELIGIBLE

    # 4.2 non_stacking_group_id on all 6 team-unique damage W-Engines, and None on self-only 14104
    assert _rule_by_suffix(_compile_for("wengine:12006", "character:1031"), "team-attack-buff").non_stacking_group_id == "wengine:12006:team-attack-buff"
    assert _rule_by_suffix(_compile_for("wengine:14131", "character:1311"), "team-damage").non_stacking_group_id == "wengine:14131:team-damage"
    assert _rule_by_suffix(_compile_for("wengine:14145", "character:1451"), "team-damage-buff").non_stacking_group_id == "wengine:14145:team-damage-buff"
    assert _rule_by_suffix(_compile_for("wengine:14149", "character:1491"), "team-damage-buff").non_stacking_group_id == "wengine:14149:team-damage-buff"
    assert _rule_by_suffix(_compile_for("wengine:14149", "character:1491"), "team-attack-buff").non_stacking_group_id == "wengine:14149:team-attack-buff"
    brimstone = _compile_for("wengine:14104", "character:1041")
    assert all(item.non_stacking_group_id is None for item in brimstone.rule_items)


def test_wearer_event_modifiers_use_team_target_and_sharpened_crit_filters() -> None:
    from core.types import DynamicIdentity, DynamicIdentityCondition, EffectTarget

    # 1.2: _wearer_modifier / _ye_rules event effects use target=TEAM + DAMAGE_DEALER
    for wengine_id, owner_id, suffix in (
        ("wengine:13009", "character:1561", "target-anomaly-damage"),
        ("wengine:14117", "character:1561", "ex-assist-damage-per-stack"),
        ("wengine:14143", "character:1431", "resistance-ignore"),
        ("wengine:14143", "character:1431", "veil"),
    ):
        caps = registration_for(owner_id).equipment_capabilities
        res = compile_wengine(WEngineBuildInput(WEngineId(wengine_id), caps.character_id), owner_capabilities=caps)
        rule = next(item for item in res.rule_items if item.rule_id.endswith(suffix))
        for effect in rule.effects:
            if effect.result.modifier_path.value.startswith("character."):
                continue
            assert effect.rule.target is EffectTarget.TEAM
            assert effect.rule.condition == DynamicIdentityCondition(DynamicIdentity.DAMAGE_DEALER)

    # 2.1: 14002 (CRIT_RATE) includes SHARPENED alongside DIRECT/PENETRATION;
    # 14116 (CRIT_DAMAGE) only targets DIRECT/PENETRATION because Vanguard/Sharpened ignores in-combat crit damage
    for wengine_id, owner_id, suffix, expected_types in (
        (
            "wengine:14116",
            "character:1161",
            "depression-target-stacks",
            {DamageType.DIRECT, DamageType.PENETRATION},
        ),
        (
            "wengine:14002",
            "character:1031",
            "target-crit-rate",
            {DamageType.DIRECT, DamageType.PENETRATION, DamageType.SHARPENED},
        ),
    ):
        caps = registration_for(owner_id).equipment_capabilities
        res = compile_wengine(WEngineBuildInput(WEngineId(wengine_id), caps.character_id), owner_capabilities=caps)
        rule = next(item for item in res.rule_items if item.rule_id.endswith(suffix))
        dtype_filter = next(
            f for f in rule.effects[0].rule.filters
            if isinstance(f, AnyFilter) and all(isinstance(inner, DamageTypeFilter) for inner in f.filters)
        )
        assert {inner.damage_type for inner in dtype_filter.filters} == expected_types

    # 2.4: 14140 十方锻星 physical-damage has no DamageType/DamageSubtype restriction
    from core.application.element_scope import element_scope_filter

    alice_caps = registration_for("character:1401").equipment_capabilities
    alice_14140 = compile_wengine(
        WEngineBuildInput(WENGINE_ALICE_ID, alice_caps.character_id),
        owner_capabilities=alice_caps,
    )
    phys_rule = next(item for item in alice_14140.rule_items if item.rule_id.endswith("physical-damage"))
    assert phys_rule.effects[0].rule.filters == (element_scope_filter(Element.PHYSICAL),)
