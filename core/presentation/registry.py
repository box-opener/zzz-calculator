"""Presentation-owned registry for supported reviewed character compilers."""

from __future__ import annotations

from .base_stats import initial_crit_conversion
from core.application.characters import live34

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any, Callable

from core.application.characters.astra import (
    AstraCompileConfig,
    compile_astra,
    load_raw_record as load_astra_raw_record,
)
from core.application.characters.alice import (
    AliceCompileConfig,
    compile_alice,
    load_raw_record as load_alice_raw_record,
)
from core.application.characters.anby import (
    ANBY_ID,
    AnbyCompileConfig,
    compile_anby,
    load_raw_record as load_anby_raw_record,
)
from core.application.characters.soldier0_anby import (
    SOLDIER0_ANBY_ID,
    SOLDIER0_ANBY_REVIEWED_MAPPING,
    Soldier0AnbyCompileConfig,
    compile_soldier0_anby,
    load_raw_record as load_soldier0_anby_raw_record,
)
from core.application.characters.yuzuha import (
    YuzuhaCompileConfig,
    compile_yuzuha,
    load_raw_record as load_yuzuha_raw_record,
)
from core.application.characters.trigger import (
    TriggerCompileConfig,
    compile_trigger,
    load_raw_record as load_trigger_raw_record,
)
from core.application.characters.miyabi import (
    MiyabiCompileConfig,
    MIYABI_ID,
    compile_miyabi,
    load_raw_record as load_miyabi_raw_record,
)
from core.application.characters.yixuan import (
    YIXUAN_ID,
    YixuanCompileConfig,
    compile_yixuan,
    load_raw_record as load_yixuan_raw_record,
)
from core.application.characters.yanagi import (
    YANAGI_ID,
    YanagiCompileConfig,
    compile_yanagi,
    load_raw_record as load_yanagi_raw_record,
)
from core.application.characters.lucia import (
    LUCIA_ID,
    LuciaCompileConfig,
    compile_lucia,
    load_raw_record as load_lucia_raw_record,
)
from core.application.characters.dialyn import (
    DIALYN_ID,
    DialynCompileConfig,
    compile_dialyn,
    load_raw_record as load_dialyn_raw_record,
)
from core.application.characters.vivian import (
    VIVIAN_ID,
    VivianCompileConfig,
    compile_vivian,
    load_raw_record as load_vivian_raw_record,
)
from core.application.characters.zhao import (
    ZHAO_ID,
    ZhaoCompileConfig,
    compile_zhao,
    load_raw_record as load_zhao_raw_record,
)
from core.application.characters.qingyi import (
    QINGYI_ID,
    QingyiCompileConfig,
    compile_qingyi,
    load_raw_record as load_qingyi_raw_record,
)
from core.application.characters.nekomata import (
    NEKOMATA_ID,
    NekomataCompileConfig,
    compile_nekomata,
    load_raw_record as load_nekomata_raw_record,
)
from core.application.characters.corin import (
    CORIN_ID,
    CorinCompileConfig,
    compile_corin,
    load_raw_record as load_corin_raw_record,
)
from core.application.characters.billy import (
    BILLY_ID,
    BillyCompileConfig,
    compile_billy,
    load_raw_record as load_billy_raw_record,
)
from core.application.characters.koleda import (
    KOLEDA_ID,
    KoledaCompileConfig,
    compile_koleda,
    load_raw_record as load_koleda_raw_record,
)
from core.application.characters.anton import (
    ANTON_ID,
    ANTON_REVIEWED_MAPPING,
    AntonCompileConfig,
    compile_anton,
    load_raw_record as load_anton_raw_record,
)
from core.application.characters.ben import (
    BEN_REVIEWED_MAPPING,
    BenCompileConfig,
    compile_ben,
    load_raw_record as load_ben_raw_record,
)
from core.application.characters.burnice import (
    BURNICE_ID,
    BurniceCompileConfig,
    compile_burnice,
    load_raw_record as load_burnice_raw_record,
)
from core.application.characters.grace import (
    GRACE_ID,
    GraceCompileConfig,
    compile_grace,
    load_raw_record as load_grace_raw_record,
)
from core.application.characters.ellen import (
    ELLEN_ID,
    EllenCompileConfig,
    compile_ellen,
    load_raw_record as load_ellen_raw_record,
)
from core.application.characters.harumasa import (
    HARUMASA_ID,
    HARUMASA_JULEI_TAG_SCOPE_MECHANISM,
    HarumasaCompileConfig,
    compile_harumasa,
    load_raw_record as load_harumasa_raw_record,
)
from core.application.characters.rina import (
    RINA_ID,
    RinaCompileConfig,
    compile_rina,
    load_raw_record as load_rina_raw_record,
)
from core.application.characters.zhu_yuan import (
    ZHU_YUAN_ID,
    ZhuYuanCompileConfig,
    compile_zhu_yuan,
    load_raw_record as load_zhu_yuan_raw_record,
)
from core.application.characters.jane_doe import (
    JANE_DOE_ID,
    JaneDoeCompileConfig,
    compile_jane_doe,
    load_raw_record as load_jane_doe_raw_record,
)
from core.application.characters.soukaku import (
    SOUKAKU_ID,
    SoukakuCompileConfig,
    compile_soukaku,
    load_raw_record as load_soukaku_raw_record,
)
from core.application.characters.lycaon import (
    LYCAON_ID,
    LycaonCompileConfig,
    compile_lycaon,
    load_raw_record as load_lycaon_raw_record,
)
from core.application.characters.seth import (
    SETH_ID,
    SethCompileConfig,
    compile_seth,
    load_raw_record as load_seth_raw_record,
)
from core.application.characters.yinhu import (
    YINHU_ID,
    YinhuCompileConfig,
    compile_yinhu,
    load_raw_record as load_yinhu_raw_record,
)
from core.application.characters.manato import (
    MANATO_ID,
    MANATO_REVIEWED_MAPPING,
    ManatoCompileConfig,
    compile_manato,
    load_raw_record as load_manato_raw_record,
)
from core.application.characters.banyue import (
    BANYUE_ID,
    BANYUE_REVIEWED_MAPPING,
    BanYueCompileConfig,
    compile_banyue,
    load_raw_record as load_banyue_raw_record,
)
from core.application.characters.aria import (
    ARIA_ID,
    ARIA_REVIEWED_MAPPING,
    AriaCompileConfig,
    compile_aria,
    load_raw_record as load_aria_raw_record,
)
from core.application.characters.nangongyu import (
    NANGONGYU_ID,
    NANGONGYU_REVIEWED_MAPPING,
    NangongYuCompileConfig,
    compile_nangongyu,
    load_raw_record as load_nangongyu_raw_record,
)
from core.application.characters.cissia import (
    CISSIA_ID,
    CISSIA_REVIEWED_MAPPING,
    CissiaCompileConfig,
    compile_cissia,
    load_raw_record as load_cissia_raw_record,
)
from core.application.characters.starlight_billy import (
    STARLIGHT_BILLY_ID,
    STARLIGHT_BILLY_REVIEWED_MAPPING,
    StarlightBillyCompileConfig,
    compile_starlight_billy,
    load_raw_record as load_starlight_billy_raw_record,
)
from core.application.characters.sigrid import (
    SIGRID_ID,
    SIGRID_REVIEWED_MAPPING,
    SigridCompileConfig,
    compile_sigrid,
    load_raw_record as load_sigrid_raw_record,
)
from core.application.characters.promeia import (
    PROMEIA_ID,
    PROMEIA_REVIEWED_MAPPING,
    PromeiaCompileConfig,
    compile_promeia,
    load_raw_record as load_promeia_raw_record,
)
from core.application.characters.pyrois import (
    PYROIS_ID,
    PYROIS_REVIEWED_MAPPING,
    PyroisCompileConfig,
    compile_pyrois,
    load_raw_record as load_pyrois_raw_record,
)
from core.application.characters.norma import (
    NORMA_ID,
    NORMA_REVIEWED_MAPPING,
    NormaCompileConfig,
    compile_norma,
    load_raw_record as load_norma_raw_record,
)
from core.application.characters.seed import (
    SEED_ID,
    SEED_REVIEWED_MAPPING,
    SeedCompileConfig,
    compile_seed,
)
from core.application.characters.seed.compiler import (
    load_raw_record as load_seed_raw_record,
)
from core.application.characters.sunna import (
    SUNNA_ID,
    SUNNA_REVIEWED_MAPPING,
    SunnaCatGazeTriggerer,
    SunnaCompileConfig,
    compile_sunna,
    load_raw_record as load_sunna_raw_record,
)
from core.application.characters.piper import (
    PIPER_ID,
    PiperCompileConfig,
    compile_piper,
    load_raw_record as load_piper_raw_record,
)
from core.application.characters.pulchra import (
    PULCHRA_ID,
    PulchraCompileConfig,
    compile_pulchra,
    load_raw_record as load_pulchra_raw_record,
)
from core.application.characters.hugo import (
    HUGO_ID,
    HugoCompileConfig,
    compile_hugo,
    load_raw_record as load_hugo_raw_record,
)
from core.application.characters.orphie_magus import (
    ORPHIE_MAGUS_ID,
    OrphieMagusCompileConfig,
    compile_orphie_magus,
    load_raw_record as load_orphie_magus_raw_record,
)
from core.application.characters.evelyn import (
    EvelynCompileConfig,
    compile_evelyn,
    load_raw_record as load_evelyn_raw_record,
)
from core.application.characters.evelyn.config import EVELYN_ID
from core.application.characters.lucy import (
    LUCY_ID,
    LucyCompileConfig,
    compile_lucy,
    load_raw_record as load_lucy_raw_record,
)
from core.application.characters.ju_fufu import (
    JU_FUFU_ID,
    JU_FUFU_REVIEWED_MAPPING,
    JuFufuCompileConfig,
    compile_ju_fufu,
    load_raw_record as load_ju_fufu_raw_record,
)
from core.application.characters.lighter import (
    LIGHTER_ID,
    LighterCompileConfig,
    compile_lighter,
    load_raw_record as load_lighter_raw_record,
)
from core.application.characters.koleda.reviewed import BEN_ID
from core.application.characters.caesar import (
    CAESAR_ID,
    CaesarCompileConfig,
    compile_caesar,
    load_raw_record as load_caesar_raw_record,
)
from core.application.characters.nicole import (
    NICOLE_ID,
    NicoleCompileConfig,
    compile_nicole,
    load_raw_record as load_nicole_raw_record,
)
from core.application.characters.soldier11 import (
    SOLDIER11_ID,
    Soldier11CompileConfig,
    compile_soldier11,
    load_raw_record as load_soldier11_raw_record,
)
from core.application.characters.yidhari import (
    YIDHARI_ID,
    YidhariCompileConfig,
    compile_yidhari,
    load_raw_record as load_yidhari_raw_record,
)
from core.application.characters.remielle.reviewed import phase_damage_defaults
from core.application.characters.remielle import (
    REMIELLE_ID,
    RemielleCompileConfig,
    compile_remielle,
    load_raw_record as load_remielle_raw_record,
)
from core.application.characters.velina import (
    VELINA_ID,
    VelinaCompileConfig,
    compile_velina,
    load_raw_record as load_velina_raw_record,
)
from core.application.characters.definition import CharacterCalculationDefinition
from core.application.characters.ye_shunguang import (
    YeShunguangCompileConfig,
    compile_ye_shunguang,
    load_raw_record as load_ye_raw_record,
)
from core.application.characters.config import CharacterSkillLevel
from core.types import (
    CharacterId,
    CharacterRole,
    DamageTag,
    Element,
    EquipmentDamageScope,
    EquipmentOwnerCapabilities,
    SkillGroup,
)
from core.application.scenario import CalculationScenario, CURRENT_INFUSION, WIND_WEATHERED
from core.application.equipment import (
    compile_drive_discs,
    compile_wengine,
    load_drive_disc_raw_record,
    load_wengine_raw_record,
    stable_set_id,
)
from core.application.build.assembler import assemble_build
from core.types import (
    BuildMode,
    DriveDiscBuildInput,
    DriveDiscSlot,
    DriveDiscStatKey,
    DriveDiscSubstatRoll,
    EquippedDriveDisc,
    CharacterBuildDefinition,
    CharacterSnapshot,
    Resolved,
    DRIVE_DISC_MAIN_STAT_VALUES,
    DRIVE_DISC_SUBSTAT_VALUES,
    WEngineBuildInput,
    WEngineId,
)

from core.data.loader import load_character_record

from .catalog import CharacterCatalogItem
from .character_editor import CompileConfigFieldView, MoveVariantView, MoveView
from .base_stats import character_base_stat_contributions, character_base_stats
from .build_preview import (
    BuildPreviewView,
    DriveDiscPreviewView,
    DriveDiscStatPreviewView,
    out_of_combat_penetration_force,
    out_of_combat_stat_breakdown,
)
from .calculation import BuildContributionView, panel_snapshot_view
from .calculation import build_contribution_view
from .diagnostics import diagnostic_view
from .assembler import SCHEMA_VERSION
from .drive_disc_display import display_drive_disc_value, drive_disc_stat_label
from .frostbite import frostbite_crit_damage_controls


VIVIAN_DISCHARGE_SELECTION_ENTRY_ID = "move-entry:character:1331:discharge-current-panel"
VIVIAN_PROPHECY_TICK_SELECTION_ENTRY_ID = (
    "move-entry:character:1331:core-prophecy-tick"
)
FROSTBITE_ELIGIBLE_ELEMENTS = frozenset({Element.ICE, Element.LIESHUANG})


@dataclass(frozen=True, slots=True)
class CharacterPresentationRegistration:
    character_id: CharacterId
    catalog: CharacterCatalogItem
    role: CharacterRole
    base_element: Element
    compile_definition: Callable[
        [Mapping[str, Any], Sequence[CharacterId], bool], CharacterCalculationDefinition
    ]
    config_fields: Callable[
        [Mapping[str, Any], Sequence[CharacterId]], tuple[CompileConfigFieldView, ...]
    ]
    equipment_capabilities: EquipmentOwnerCapabilities


def _slider_field(
    field_id: str,
    label: str,
    value: int,
    minimum: int,
    maximum: int,
    help_text: str,
) -> CompileConfigFieldView:
    return CompileConfigFieldView(
        field_id=field_id,
        label=label,
        field_type="slider",
        value=value,
        minimum=minimum,
        maximum=maximum,
        help_text=help_text,
    )


def _scopes(
    *items: tuple[Element, SkillGroup | None, tuple[DamageTag, ...]],
) -> frozenset[EquipmentDamageScope]:
    return frozenset(
        EquipmentDamageScope(element, group, frozenset(tags))
        for element, group, tags in items
    )


def _scoped_capabilities(
    *,
    character_id: CharacterId,
    role: CharacterRole,
    damage_scopes: frozenset[EquipmentDamageScope],
    possible_elements: frozenset[Element] | None = None,
    mechanisms: frozenset[str] = frozenset(),
    native_element: Element | None = None,
) -> EquipmentOwnerCapabilities:
    return EquipmentOwnerCapabilities(
        character_id=character_id,
        role=role,
        possible_elements=(
            possible_elements
            if possible_elements is not None
            else frozenset(scope.element for scope in damage_scopes)
        ),
        skill_groups=frozenset(
            scope.skill_group for scope in damage_scopes if scope.skill_group is not None
        ),
        damage_tags=frozenset(
            tag for scope in damage_scopes for tag in scope.damage_tags
        ),
        mechanisms=mechanisms,
        damage_scopes=damage_scopes,
        native_element=native_element,
    )


def _physical_attack_equipment_capabilities(
    character_id: CharacterId,
) -> EquipmentOwnerCapabilities:
    return EquipmentOwnerCapabilities(
        character_id=character_id,
        role=CharacterRole.ATTACK,
        possible_elements=frozenset({Element.PHYSICAL}),
        skill_groups=frozenset(
            {
                SkillGroup.BASIC_ATTACK,
                SkillGroup.DODGE,
                SkillGroup.SPECIAL_ATTACK,
                SkillGroup.CHAIN_ATTACK,
                SkillGroup.ULTIMATE,
                SkillGroup.ASSIST,
            }
        ),
        damage_tags=frozenset(
            {
                DamageTag.BASIC_ATTACK,
                DamageTag.DASH_ATTACK,
                DamageTag.DODGE_COUNTER,
                DamageTag.SPECIAL_ATTACK,
                DamageTag.EX_SPECIAL_ATTACK,
                DamageTag.CHAIN_ATTACK,
                DamageTag.ULTIMATE,
                DamageTag.ASSIST,
            }
        ),
        damage_scopes=frozenset(
            {
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.BASIC_ATTACK,
                    frozenset({DamageTag.BASIC_ATTACK}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.DODGE,
                    frozenset({DamageTag.DASH_ATTACK}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.DODGE,
                    frozenset({DamageTag.DODGE_COUNTER}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.SPECIAL_ATTACK,
                    frozenset({DamageTag.SPECIAL_ATTACK}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.SPECIAL_ATTACK,
                    frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.CHAIN_ATTACK,
                    frozenset({DamageTag.CHAIN_ATTACK}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.ULTIMATE,
                    frozenset({DamageTag.ULTIMATE}),
                ),
                EquipmentDamageScope(
                    Element.PHYSICAL,
                    SkillGroup.ASSIST,
                    frozenset({DamageTag.ASSIST}),
                ),
            }
        ),
    )


def _anton_equipment_capabilities() -> EquipmentOwnerCapabilities:
    scopes = frozenset(
        EquipmentDamageScope(
            spec.element,
            spec.skill_group,
            spec.damage_tags,
        )
        for spec in ANTON_REVIEWED_MAPPING.moves
    )
    return EquipmentOwnerCapabilities(
        character_id=ANTON_ID,
        role=CharacterRole.ATTACK,
        possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
        skill_groups=frozenset(spec.skill_group for spec in ANTON_REVIEWED_MAPPING.moves),
        damage_tags=frozenset(
            tag for spec in ANTON_REVIEWED_MAPPING.moves for tag in spec.damage_tags
        ),
        damage_scopes=scopes,
    )


def _ben_equipment_capabilities() -> EquipmentOwnerCapabilities:
    scopes = frozenset(
        EquipmentDamageScope(
            spec.element,
            spec.skill_group,
            spec.damage_tags,
        )
        for spec in BEN_REVIEWED_MAPPING.moves
    )
    return EquipmentOwnerCapabilities(
        character_id=BEN_ID,
        role=CharacterRole.DEFENSE,
        possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
        skill_groups=frozenset(spec.skill_group for spec in BEN_REVIEWED_MAPPING.moves),
        damage_tags=frozenset(
            tag for spec in BEN_REVIEWED_MAPPING.moves for tag in spec.damage_tags
        ),
        damage_scopes=scopes,
        mechanisms=frozenset({"shield"}),
        native_element=Element.FIRE,
    )


def _koleda_equipment_capabilities(
    character_id: CharacterId,
) -> EquipmentOwnerCapabilities:
    scopes = {
        EquipmentDamageScope(
            Element.PHYSICAL,
            SkillGroup.BASIC_ATTACK,
            frozenset({DamageTag.BASIC_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.BASIC_ATTACK,
            frozenset({DamageTag.BASIC_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.PHYSICAL,
            SkillGroup.DODGE,
            frozenset({DamageTag.DASH_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.DODGE,
            frozenset({DamageTag.DODGE_COUNTER}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.SPECIAL_ATTACK,
            frozenset({DamageTag.SPECIAL_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.SPECIAL_ATTACK,
            frozenset({DamageTag.EX_SPECIAL_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.CHAIN_ATTACK,
            frozenset({DamageTag.CHAIN_ATTACK}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.ULTIMATE,
            frozenset({DamageTag.ULTIMATE}),
        ),
        EquipmentDamageScope(
            Element.FIRE,
            SkillGroup.ASSIST,
            frozenset({DamageTag.ASSIST}),
        ),
    }
    return EquipmentOwnerCapabilities(
        character_id=character_id,
        role=CharacterRole.STUN,
        possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
        skill_groups=frozenset(
            {
                SkillGroup.BASIC_ATTACK,
                SkillGroup.DODGE,
                SkillGroup.SPECIAL_ATTACK,
                SkillGroup.CHAIN_ATTACK,
                SkillGroup.ULTIMATE,
                SkillGroup.ASSIST,
            }
        ),
        damage_tags=frozenset(
            {
                DamageTag.BASIC_ATTACK,
                DamageTag.DASH_ATTACK,
                DamageTag.DODGE_COUNTER,
                DamageTag.SPECIAL_ATTACK,
                DamageTag.EX_SPECIAL_ATTACK,
                DamageTag.CHAIN_ATTACK,
                DamageTag.ULTIMATE,
                DamageTag.ASSIST,
            }
        ),
        damage_scopes=frozenset(scopes),
    )


def _boolean_field(
    field_id: str,
    label: str,
    value: bool,
    help_text: str,
    *,
    editable: bool = True,
) -> CompileConfigFieldView:
    return CompileConfigFieldView(
        field_id=field_id,
        label=label,
        field_type="boolean",
        value=value,
        editable=editable,
        help_text=help_text,
    )


def _ye_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "叶瞬光核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "叶瞬光影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        _boolean_field(
            "mingxin_active",
            "当前处于明心境",
            bool(values.get("mingxin_active", False)),
            "STATIC 场景语义，改变后重新编译",
        ),
        _boolean_field(
            "entry_move_uses_linren",
            "入场招式结算为凛刃",
            bool(values.get("entry_move_uses_linren", False)),
            "STATIC 属性结算语义，独立于明心境",
        ),
        *_skill_level_fields(values),
    )


def _astra_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "耀嘉音核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "耀嘉音影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _alice_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "爱丽丝核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "爱丽丝影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _miyabi_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "雅核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "雅影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _yixuan_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "仪玄核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "仪玄影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _lucia_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "卢西娅核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "卢西娅影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _dialyn_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "琉音核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "琉音影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _vivian_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "薇薇安核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "薇薇安影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _zhao_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "照核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "照影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _qingyi_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "青衣核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "青衣影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _yuzuha_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "柚叶核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "柚叶影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _trigger_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "扳机核心等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "扳机影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _anby_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "安比核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "安比影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "A级角色默认按6影配置；已解锁影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _nekomata_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "猫又核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级；将与选定潜能曲线组合",
        ),
        _slider_field(
            "cinema_level",
            "猫又影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级",
        ),
        _slider_field(
            "potential_level",
            "猫又潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能0为基础记录；潜能1解锁潜能招式与核心效果，潜能2–6使用对应源数值。",
        ),
        *_skill_level_fields(values),
    )


def _corin_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "可琳核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "可琳影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _billy_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "比利核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "比利影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _koleda_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "珂蕾妲核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "珂蕾妲影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        _slider_field(
            "potential_level",
            "珂蕾妲潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "0为基础配置；1解锁源中潜能招式和状态；2–6读取对应潜能的队伍暴击伤害文本。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _anton_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "安东核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "安东影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _ben_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "本核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "本影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _soukaku_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "苍角核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "苍角影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _lycaon_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "莱卡恩核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "莱卡恩影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        _slider_field(
            "potential_level",
            "莱卡恩潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "0为基础形态；潜能1解锁源中列出的围猎机制与冰舞支援，潜能2–6提升后台围猎冲击力",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _seth_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "赛斯核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前持盾角色获得异常精通；持盾状态按每名队员分别选择。",
        ),
        _slider_field(
            "cinema_level",
            "赛斯影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _yinhu_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "潘引壶核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "通窍贯穿力按潘引壶初始攻击力和当前核心等级计算。",
        ),
        _slider_field(
            "cinema_level",
            "潘引壶影画",
            int(values.get("cinema_level", 6)),
            0,
            6,
            "A级代理人的默认影画为6；3影与5影技能等级增加仍受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _manato_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "真斗核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "真斗影画",
            int(values.get("cinema_level", 6)),
            0,
            6,
            "A级代理人的默认影画为6；3影与5影技能等级增加仍受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _banyue_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "般岳核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "般岳影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人的默认影画为0；3影与5影技能等级增加受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _seed_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "席德核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "正兵按队伍中其他强攻代理人的初始攻击力自动判定；多候选需要可比的初始面板。",
        ),
        _slider_field(
            "cinema_level",
            "席德影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人的默认影画为0；3影与5影技能等级增加仍受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _aria_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "爱芮核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "爱芮影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人的默认影画为0；3影与5影技能等级增加受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _aria_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(ARIA_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == ARIA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role in {
            CharacterRole.SUPPORT,
            CharacterRole.STUN,
            CharacterRole.ANOMALY,
        }:
            return True
        teammate_camp = load_character_record(str(character_id)).get("camp", {})
        if isinstance(teammate_camp, Mapping) and own_camps.intersection(
            str(value) for value in teammate_camp.values()
        ):
            return True
    return False


def _sunna_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "千夏核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级。",
        ),
        _slider_field(
            "cinema_level",
            "千夏影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人的默认影画为0；3影与5影技能等级提升受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _sunna_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(SUNNA_ID)
    return any(
        character_id != SUNNA_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and (
            registration.role is CharacterRole.ATTACK
            or bool(own_camps.intersection(_nanoka_camp_ids(character_id)))
        )
        for character_id in team_ids
    )


def _compile_sunna(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    triggerers = tuple(
        SunnaCatGazeTriggerer(
            character_id=character_id,
            role=registration.role,
            element=(
                registration.equipment_capabilities.native_element
                or registration.base_element
            ),
        )
        for character_id in team_ids
        if character_id != SUNNA_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.ATTACK, CharacterRole.ANOMALY}
    )
    config = SunnaCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=(
            _sunna_additional_ability_eligibility(team_ids)
        ),
        cat_gaze_triggerers=triggerers,
    )
    return compile_sunna(
        config,
        load_sunna_raw_record(load_character_record(str(SUNNA_ID))),
    )


def _piper_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "派派核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前动力层数由独立0–20/30层输入控制；不模拟旋转命中与持续时间。",
        ),
        _slider_field(
            "cinema_level",
            "派派影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _pulchra_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "波可娜核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心等级；当前支持的伤害倍率不随该等级变化。",
        ),
        _slider_field(
            "cinema_level",
            "波可娜影画",
            int(values.get("cinema_level", 6)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _hugo_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "雨果核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前队伍中其他击破角色数由编队计算；暗渊回响等战斗状态单独选择。",
        ),
        _slider_field(
            "cinema_level",
            "雨果影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _orphie_magus_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "奥菲丝&「鬼火」核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "准星聚焦等战斗状态单独选择；初始能量加成读取各接收者的局外面板。",
        ),
        _slider_field(
            "cinema_level",
            "奥菲丝&「鬼火」影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _evelyn_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    cinema = int(values.get("cinema_level", 0))
    fields: list[CompileConfigFieldView] = [
        _slider_field(
            "core_level",
            "伊芙琳核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "牵缠禁制期间的暴击率增益按当前状态选择；不模拟10秒延续。",
        ),
        _slider_field(
            "cinema_level",
            "伊芙琳影画",
            cinema,
            0,
            6,
            "已解锁的影画等级",
        ),
        _boolean_field(
            "constraint_crit_active",
            "牵缠禁制暴击率增益当前生效",
            bool(values.get("constraint_crit_active", False)),
            "包含状态退出后的10秒延续；不模拟状态触发或剩余时间。",
        ),
    ]
    if cinema >= 1:
        fields.append(
            _boolean_field(
                "target_imprisoned",
                "当前目标处于禁锢状态",
                bool(values.get("target_imprisoned", False)),
                "1影无视防御只作用于伊芙琳对当前禁锢目标造成的伤害。",
            )
        )
    if cinema >= 4:
        fields.append(
            _boolean_field(
                "cinema4_shield_active",
                "4影护盾当前持有",
                bool(values.get("cinema4_shield_active", False)),
                "只按当前护盾状态应用暴击伤害；不模拟护盾触发或数值。",
            )
        )
    if cinema >= 6:
        fields.append(
            _boolean_field(
                "cinema6_shadow_edge_active",
                "6影弦影绝锋当前生效",
                bool(values.get("cinema6_shadow_edge_active", False)),
                "已选单次普通攻击、冲刺攻击、特殊技或强化特殊技命中时生成一次375%火属性连携追加伤害；不累计20秒/16次历史。",
            )
        )
    fields.extend(_skill_level_fields(values, default_level=12))
    return tuple(fields)


def _lucy_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "露西核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "露西影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _lighter_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "莱特核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "莱特影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _caesar_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "凯撒核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "凯撒影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _nicole_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "妮可核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "妮可影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "A级角色默认按6影配置；已解锁影画等级",
        ),
        *_skill_level_fields(values, default_level=16),
    )


def _soldier11_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "11号核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "11号影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        _slider_field(
            "potential_level",
            "11号潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能0为基础；潜能1解锁潜能招式，潜能2–6提升额外能力暴击伤害。",
        ),
        *_skill_level_fields(values),
    )


def _yidhari_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "伊德海莉核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "伊德海莉影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _yanagi_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "月城柳核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "月城柳影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级",
        ),
        *_skill_level_fields(values),
    )


def _remielle_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "蕾米埃尔核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级",
        ),
        _slider_field(
            "cinema_level",
            "蕾米埃尔影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        *_skill_level_fields(values),
    )


def _velina_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "维琳娜核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；初始能量回复被动读取初始面板。",
        ),
        _slider_field(
            "cinema_level",
            "维琳娜影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级",
        ),
        _slider_field(
            "current_coloured_element",
            "当前广域气旋属性：0风、1物理、2火、3电、4冰、5以太",
            int(values.get("current_coloured_element", 0)),
            0,
            5,
            "染色气旋只结算选中属性，不与风属性单跳相加。",
        ),
        *_skill_level_fields(values),
    )


def _burnice_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "柏妮思核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；余烬倍率按所选等级计算。",
        ),
        _slider_field(
            "cinema_level",
            "柏妮思影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁的影画等级；C3/C5技能等级提升会按实际等级生效。",
        ),
        _slider_field(
            "potential_level",
            "柏妮思潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1解锁强化招式；潜能2–6读取初始能量回复增益。",
        ),
        *_skill_level_fields(values),
    )


def _nekomata_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    nekomata_camps = {
        str(value)
        for value in load_character_record(str(NEKOMATA_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == NEKOMATA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.PHYSICAL:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and nekomata_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_nekomata(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = NekomataCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, strict),
        additional_ability_eligible=_nekomata_additional_ability_eligibility(
            team_ids
        ),
    )
    return compile_nekomata(
        config,
        load_nekomata_raw_record(
            load_character_record(str(NEKOMATA_ID)),
            potential_level=config.potential_level,
        ),
    )


def _corin_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(CORIN_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == CORIN_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.PHYSICAL:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_corin(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = CorinCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_corin_additional_ability_eligibility(team_ids),
    )
    return compile_corin(
        config,
        load_corin_raw_record(load_character_record(str(CORIN_ID))),
    )


def _billy_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(BILLY_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == BILLY_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.PHYSICAL:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_billy(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = BillyCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_billy_additional_ability_eligibility(team_ids),
    )
    return compile_billy(
        config,
        load_billy_raw_record(load_character_record(str(BILLY_ID))),
    )


def _koleda_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
    potential_level: int,
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(KOLEDA_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == KOLEDA_ID:
            continue
        # Koleda's source explicitly names Ben as a cooperating teammate.  Ben
        # is next in the requested implementation queue, so preserve his actual
        # stable character ID without fabricating a temporary role registration.
        if character_id == BEN_ID:
            return True
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.base_element is Element.FIRE:
            return True
        if registration.role is CharacterRole.RUPTURE:
            return True
        if potential_level >= 1 and registration.role is CharacterRole.VANGUARD:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_koleda(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = KoledaCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, strict),
        additional_ability_eligible=_koleda_additional_ability_eligibility(
            team_ids,
            _integer_with_default(values, "potential_level", 0, strict),
        ),
        ben_in_team=BEN_ID in team_ids,
    )
    return compile_koleda(
        config,
        load_koleda_raw_record(
            load_character_record(str(KOLEDA_ID)),
            potential_level=config.potential_level,
        ),
        non_vanguard_recipients=tuple(i for i in team_ids if _REGISTRATIONS[i].role != CharacterRole.VANGUARD),
    )


def _anton_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(ANTON_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == ANTON_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.ELECTRIC:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _ben_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_record = load_character_record(str(BEN_ID))
    own_camps = {
        str(value) for value in own_record.get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == BEN_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.FIRE:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_anton(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = AntonCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_anton_additional_ability_eligibility(team_ids),
    )
    return compile_anton(
        config,
        load_anton_raw_record(load_character_record(str(ANTON_ID))),
    )


def _compile_ben(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = BenCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_ben_additional_ability_eligibility(team_ids),
    )
    return compile_ben(
        config,
        load_ben_raw_record(load_character_record(str(BEN_ID))),
    )


def _soukaku_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(SOUKAKU_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == SOUKAKU_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.ICE:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_soukaku(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = SoukakuCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_soukaku_additional_ability_eligibility(
            team_ids
        ),
    )
    return compile_soukaku(
        config,
        load_soukaku_raw_record(load_character_record(str(SOUKAKU_ID))),
    )


def _lycaon_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
    potential_level: int,
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(LYCAON_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == LYCAON_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None:
            if registration.base_element is Element.ICE:
                return True
            if potential_level >= 1 and registration.role is CharacterRole.ANOMALY:
                return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_lycaon(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = LycaonCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, strict),
        additional_ability_eligible=_lycaon_additional_ability_eligibility(
            team_ids,
            _integer_with_default(values, "potential_level", 0, strict),
        ),
    )
    return compile_lycaon(
        config,
        load_lycaon_raw_record(
            load_character_record(str(LYCAON_ID)),
            potential_level=config.potential_level,
        ),
    )


def _seth_additional_ability_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(SETH_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == SETH_ID:
            continue
        try:
            raw = load_character_record(str(character_id))
        except ValueError:
            continue
        element_map = raw.get("element_type", {})
        elements = (
            {str(value) for value in element_map.values()}
            if isinstance(element_map, Mapping)
            else set()
        )
        camps = raw.get("camp", {})
        camp_values = (
            {str(value) for value in camps.values()}
            if isinstance(camps, Mapping)
            else set()
        )
        registration = _REGISTRATIONS.get(character_id)
        if (
            "电属性" in elements
            or (registration is not None and registration.base_element is Element.ELECTRIC)
            or bool(own_camps.intersection(camp_values))
        ):
            return True
    return False


def _compile_seth(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    recipients = tuple(dict.fromkeys((SETH_ID, *team_ids)))
    recipient_names = tuple(
        (character_id, _REGISTRATIONS[character_id].catalog.display_name)
        for character_id in recipients
        if character_id in _REGISTRATIONS
    )
    config = SethCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_seth_additional_ability_eligibility(team_ids),
        shield_recipient_ids=recipients,
        shield_recipient_names=recipient_names,
    )
    return compile_seth(
        config,
        load_seth_raw_record(load_character_record(str(SETH_ID))),
    )


def _yinhu_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(YINHU_ID)
    for character_id in team_ids:
        if character_id == YINHU_ID or character_id not in _REGISTRATIONS:
            continue
        if _REGISTRATIONS[character_id].role is CharacterRole.RUPTURE:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_yinhu(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    recipients = tuple(
        dict.fromkeys(character_id for character_id in team_ids if character_id != YINHU_ID)
    )
    recipient_names = tuple(
        (character_id, _REGISTRATIONS[character_id].catalog.display_name)
        for character_id in recipients
        if character_id in _REGISTRATIONS
    )
    config = YinhuCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 6, strict),
        additional_ability_eligible=_yinhu_additional_ability_eligibility(team_ids),
        penetration_recipient_ids=recipients,
        penetration_recipient_names=recipient_names,
    )
    return compile_yinhu(
        config,
        load_yinhu_raw_record(load_character_record(str(YINHU_ID))),
    )


def _manato_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != MANATO_ID
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.SUPPORT, CharacterRole.STUN}
        for character_id in team_ids
    )


def _compile_manato(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_manato(
        ManatoCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 6, strict),
            additional_ability_eligible=(
                _manato_additional_ability_eligibility(team_ids)
            ),
        ),
        load_manato_raw_record(load_character_record(str(MANATO_ID))),
    )


def _banyue_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != BANYUE_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.SUPPORT, CharacterRole.STUN}
        for character_id in team_ids
    )


def _compile_banyue(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = BanYueCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_banyue_additional_ability_eligibility(team_ids),
    )
    return compile_banyue(
        config,
        load_banyue_raw_record(load_character_record(str(BANYUE_ID))),
    )


def _seed_attack_teammates(
    team_ids: Sequence[CharacterId],
) -> tuple[CharacterId, ...]:
    return tuple(
        dict.fromkeys(
            character_id
            for character_id in team_ids
            if character_id != SEED_ID
            and (registration := _REGISTRATIONS.get(character_id)) is not None
            and registration.role is CharacterRole.ATTACK
        )
    )


def seed_attack_teammates(
    team_character_ids: Sequence[str | CharacterId],
) -> tuple[CharacterId, ...]:
    """Return Seed's other Attack teammates in stable team order."""

    return _seed_attack_teammates(
        tuple(CharacterId(str(item)) for item in team_character_ids)
    )


def _compile_seed_definition(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool,
    *,
    resolved_partner_id: CharacterId | None = None,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    candidates = _seed_attack_teammates(team_ids)
    if resolved_partner_id is not None:
        resolved_partner_id = CharacterId(str(resolved_partner_id))
        if resolved_partner_id not in candidates:
            raise ValueError(
                "resolved Seed Core partner must be another Attack teammate"
            )
        partner_id = resolved_partner_id
        unresolved = False
    elif len(candidates) == 1:
        partner_id = candidates[0]
        unresolved = False
    else:
        partner_id = None
        unresolved = len(candidates) > 1
    return compile_seed(
        SeedCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=bool(candidates),
            partner_character_id=partner_id,
            partner_selection_unresolved=unresolved,
            partner_candidate_ids=candidates if unresolved else (),
        ),
        load_seed_raw_record(load_character_record(str(SEED_ID))),
    )


def _compile_seed(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    return _compile_seed_definition(values, team_ids, strict)


def _compile_aria(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_aria(
        AriaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _aria_additional_ability_eligibility(team_ids)
            ),
        ),
        load_aria_raw_record(load_character_record(str(ARIA_ID))),
    )


def _nangongyu_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "南宫羽核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级。",
        ),
        _slider_field(
            "cinema_level",
            "南宫羽影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人的默认影画为0；3影与5影技能等级提升受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _nangongyu_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(NANGONGYU_ID)
    return any(
        character_id != NANGONGYU_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and (
            registration.role is CharacterRole.ANOMALY
            or bool(own_camps.intersection(_nanoka_camp_ids(character_id)))
        )
        for character_id in team_ids
    )


def _compile_nangongyu(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    aria_in_team = CharacterId("character:1501") in team_ids
    return compile_nangongyu(
        NangongYuCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _nangongyu_additional_ability_eligibility(team_ids)
            ),
            aria_in_team=aria_in_team,
        ),
        load_nangongyu_raw_record(load_character_record(str(NANGONGYU_ID))),
    )


def _cissia_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "希希芙核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级。初始能量自动回复加成按连续数值计算。",
        ),
        _slider_field(
            "cinema_level",
            "希希芙影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人默认影画为0；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _cissia_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    """Cissia's Additional Ability accepts another Stun or Electric agent."""

    return any(
        character_id != CISSIA_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and (
            registration.role is CharacterRole.STUN
            or registration.base_element is Element.ELECTRIC
        )
        for character_id in team_ids
    )


def _compile_cissia(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_cissia(
        CissiaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _cissia_additional_ability_eligibility(team_ids)
            ),
        ),
        load_cissia_raw_record(load_character_record(str(CISSIA_ID))),
    )


def _promeia_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "普罗米娅核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级；初始异常掌控按初始面板计算。",
        ),
        _slider_field(
            "cinema_level",
            "普罗米娅影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人默认影画为0；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _promeia_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != PROMEIA_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.ANOMALY, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_promeia(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_promeia(
        PromeiaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _promeia_additional_ability_eligibility(team_ids)
            ),
        ),
        load_promeia_raw_record(load_character_record(str(PROMEIA_ID))),
    )


def _pyrois_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "佩洛伊斯核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级。",
        ),
        _slider_field(
            "cinema_level",
            "佩洛伊斯影画",
            int(values.get("cinema_level", 0)),
            0,
            5,
            "影画6尚未公开；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _pyrois_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != PYROIS_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.STUN, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_pyrois(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_pyrois(
        PyroisCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _pyrois_additional_ability_eligibility(team_ids)
            ),
        ),
        load_pyrois_raw_record(load_character_record(str(PYROIS_ID))),
    )


def _norma_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "诺姆核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级；初始暴击率条件按初始面板计算。",
        ),
        _slider_field(
            "cinema_level",
            "诺姆影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人默认影画为0；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _norma_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(NORMA_ID)
    for character_id in team_ids:
        if character_id == NORMA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role in {CharacterRole.ATTACK, CharacterRole.RUPTURE}:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_norma(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_norma(
        NormaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _norma_additional_ability_eligibility(team_ids)
            ),
        ),
        load_norma_raw_record(load_character_record(str(NORMA_ID))),
    )


def _starlight_billy_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "星徽·比利核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级。",
        ),
        _slider_field(
            "cinema_level",
            "星徽·比利影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "S级代理人默认影画为0；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _starlight_billy_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != STARLIGHT_BILLY_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role
        in {CharacterRole.STUN, CharacterRole.DEFENSE, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_starlight_billy(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_starlight_billy(
        StarlightBillyCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _starlight_billy_additional_ability_eligibility(team_ids)
            ),
        ),
        load_starlight_billy_raw_record(
            load_character_record(str(STARLIGHT_BILLY_ID))
        ),
    )


def _sigrid_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    cinema = int(values.get("cinema_level", 0))
    fields: list[CompileConfigFieldView] = [
        _slider_field(
            "core_level",
            "希格莉德核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "核心被动等级。暴击率增益与[巡空枪势]状态分别按当前状态选择。",
        ),
        _slider_field(
            "cinema_level",
            "希格莉德影画",
            cinema,
            0,
            6,
            "S级代理人默认0影；3影与5影技能等级提升包含终结技并受16级上限约束。",
        ),
    ]
    fields.extend(_skill_level_fields(values, default_level=12))
    return tuple(fields)


def _ju_fufu_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    cinema_level = int(values.get("cinema_level", 0))
    fields: list[CompileConfigFieldView] = [
        _slider_field(
            "core_level",
            "橘福福核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "虎啸基础暴伤、连携/终结伤害提升和福福冲击力按当前核心等级读取。",
        ),
        _slider_field(
            "cinema_level",
            "橘福福影画",
            cinema_level,
            0,
            6,
            "S级代理人默认0影；3影与5影技能等级提升包括终结技并受16级上限约束。",
        ),
        _boolean_field(
            "tiger_roar_active",
            "虎啸增益当前生效",
            bool(values.get("tiger_roar_active", False)),
            "按当前虎啸状态计算团队暴伤、连携/终结伤害及福福冲击力；不模拟资源或持续时间。",
        ),
    ]
    if cinema_level >= 1:
        fields.append(
            _boolean_field(
                "c1_target_debuff_active",
                "当前目标仍带有福福连携技施加的失衡易伤提升",
                bool(values.get("c1_target_debuff_active", False)),
                "仅当当前目标实际处于失衡状态时生效；不推断持续时间或目标切换。",
            )
        )
    fields.extend(_skill_level_fields(values, default_level=12))
    return tuple(fields)


def _sigrid_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != SIGRID_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.STUN, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_sigrid(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset(
            {
                "core_level",
                "cinema_level",
                "skill_levels",
            }
        ),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    cinema_level = _integer_with_default(values, "cinema_level", 0, strict)
    return compile_sigrid(
        SigridCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=cinema_level,
            additional_ability_eligible=(
                _sigrid_additional_ability_eligibility(team_ids)
            ),
        ),
        load_sigrid_raw_record(load_character_record(str(SIGRID_ID))),
    )


def _ju_fufu_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != JU_FUFU_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.ATTACK, CharacterRole.RUPTURE}
        for character_id in team_ids
    )


def _compile_ju_fufu(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset(
            {
                "core_level",
                "cinema_level",
                "skill_levels",
                "tiger_roar_active",
                "c1_target_debuff_active",
            }
        ),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_ju_fufu(
        JuFufuCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _ju_fufu_additional_ability_eligibility(team_ids)
            ),
            tiger_roar_active=values.get("tiger_roar_active", False),
            c1_target_debuff_active=values.get("c1_target_debuff_active", False),
        ),
        load_ju_fufu_raw_record(load_character_record(str(JU_FUFU_ID))),
    )


def _compile_seed_with_resolved_partner(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    resolved_partner_id: CharacterId,
) -> CharacterCalculationDefinition:
    """Recompile Seed after Initial panels uniquely resolve its Core partner."""

    return _compile_seed_definition(
        values,
        team_ids,
        False,
        resolved_partner_id=resolved_partner_id,
    )


def compile_seed_with_resolved_partner(
    values: Mapping[str, Any],
    team_character_ids: Sequence[str | CharacterId],
    resolved_partner_id: str | CharacterId,
) -> CharacterCalculationDefinition:
    """Compile Seed after a unique highest Initial ATK partner is known."""

    return _compile_seed_with_resolved_partner(
        values,
        tuple(CharacterId(str(item)) for item in team_character_ids),
        CharacterId(str(resolved_partner_id)),
    )


def _piper_additional_ability_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(PIPER_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == PIPER_ID:
            continue
        try:
            raw = load_character_record(str(character_id))
        except ValueError:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None:
            if registration.base_element is Element.PHYSICAL or registration.role is CharacterRole.ANOMALY:
                return True
        element_map = raw.get("element_type", {})
        elements = (
            {str(value) for value in element_map.values()}
            if isinstance(element_map, Mapping)
            else set()
        )
        camps = raw.get("camp", {})
        camp_values = (
            {str(value) for value in camps.values()}
            if isinstance(camps, Mapping)
            else set()
        )
        if "物理" in elements or bool(own_camps.intersection(camp_values)):
            return True
        try:
            role = raw.get("weapon_type", {})
            if isinstance(role, Mapping) and "异常" in {str(value) for value in role.values()}:
                return True
        except TypeError:
            pass
    return False


def _pulchra_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(PULCHRA_ID)
    for character_id in team_ids:
        if character_id == PULCHRA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role in {
            CharacterRole.ATTACK,
            CharacterRole.RUPTURE,
        }:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_piper(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = PiperCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_piper_additional_ability_eligibility(team_ids),
    )
    return compile_piper(
        config,
        load_piper_raw_record(load_character_record(str(PIPER_ID))),
    )


def _compile_pulchra(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = PulchraCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 6, strict),
        additional_ability_eligible=_pulchra_additional_ability_eligibility(team_ids),
    )
    return compile_pulchra(
        config,
        load_pulchra_raw_record(load_character_record(str(PULCHRA_ID))),
    )


def _hugo_stun_teammate_count(team_ids: Sequence[CharacterId]) -> int:
    count = 0
    for character_id in team_ids:
        if character_id == HUGO_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.role is CharacterRole.STUN:
            count += 1
    return min(count, 2)


def _hugo_additional_ability_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    for character_id in team_ids:
        if character_id == HUGO_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role is CharacterRole.STUN or registration.base_element in {
            Element.ICE,
            Element.LIESHUANG,
        }:
            return True
    return False


def _compile_hugo(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = HugoCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        stun_teammate_count=_hugo_stun_teammate_count(team_ids),
        additional_ability_eligible=_hugo_additional_ability_eligibility(team_ids),
    )
    return compile_hugo(
        config,
        load_hugo_raw_record(load_character_record(str(HUGO_ID))),
    )


def _lucy_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(LUCY_ID)
    for character_id in team_ids:
        if character_id == LUCY_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.base_element is Element.FIRE:
            return True
        if registration.role is CharacterRole.RUPTURE:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_lucy(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_lucy(
        LucyCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_lucy_additional_ability_eligibility(team_ids),
        ),
        load_lucy_raw_record(load_character_record(str(LUCY_ID))),
    )


def _lighter_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(LIGHTER_ID)
    for character_id in team_ids:
        if character_id == LIGHTER_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role is CharacterRole.ATTACK:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_lighter(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_lighter(
        LighterCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_lighter_additional_ability_eligibility(team_ids),
        ),
        load_lighter_raw_record(load_character_record(str(LIGHTER_ID))),
    )


def _caesar_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(CAESAR_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == CAESAR_ID:
            continue
        raw = load_character_record(str(character_id))
        raw_stats = raw.get("stats", {})
        tags = raw_stats.get("tags", ()) if isinstance(raw_stats, Mapping) else ()
        if isinstance(tags, (list, tuple)) and "AidTypeParry" in tags:
            return True
        camps = raw.get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_caesar(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = CaesarCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_caesar_additional_ability_eligibility(team_ids),
    )
    return compile_caesar(
        config,
        load_caesar_raw_record(load_character_record(str(CAESAR_ID))),
    )


def _nicole_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    nicole_camps = {
        str(value)
        for value in load_character_record(str(NICOLE_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == NICOLE_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.ETHER:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and nicole_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_nicole(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_nicole(
        NicoleCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_nicole_additional_ability_eligibility(
                team_ids
            ),
        ),
        load_nicole_raw_record(load_character_record(str(NICOLE_ID))),
    )


def _soldier11_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = {
        str(value)
        for value in load_character_record(str(SOLDIER11_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == SOLDIER11_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.base_element is Element.FIRE:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and own_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_soldier11(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = Soldier11CompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, False),
        additional_ability_eligible=_soldier11_additional_ability_eligibility(
            team_ids
        ),
    )
    return compile_soldier11(
        config,
        load_soldier11_raw_record(
            load_character_record(str(SOLDIER11_ID)),
            potential_level=config.potential_level,
        ),
    )


def _yidhari_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != YIDHARI_ID
        and character_id in _REGISTRATIONS
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.STUN, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_yidhari(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = YidhariCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_yidhari_additional_ability_eligibility(
            team_ids
        ),
    )
    return compile_yidhari(
        config,
        load_yidhari_raw_record(load_character_record(str(YIDHARI_ID))),
    )


def _yanagi_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    for character_id in team_ids:
        if character_id == YANAGI_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if (
            registration.role is CharacterRole.ANOMALY
            or registration.base_element is Element.ELECTRIC
        ):
            return True
    return False


def _compile_yanagi(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_yanagi(
        YanagiCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _yanagi_additional_ability_eligibility(team_ids)
            ),
        ),
        load_yanagi_raw_record(load_character_record(str(YANAGI_ID))),
    )


def _remielle_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    remielle_camps = _nanoka_camp_ids(REMIELLE_ID)
    for character_id in team_ids:
        if character_id == REMIELLE_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.role is CharacterRole.ANOMALY:
            return True
        if remielle_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_remielle(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset(
            {"core_level", "cinema_level", "skill_levels", "formation_character_ids"}
        ),
    )


    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    raw_slots = values.get("formation_character_ids")
    formation_known = raw_slots is not None
    if raw_slots is not None and not isinstance(raw_slots, (list, tuple)):
        raise ValueError("formation_character_ids must be an ordered array or null")
    slots = (
        tuple(CharacterId(str(item)) for item in raw_slots)
        if raw_slots is not None
        else ()
    )
    if raw_slots is not None and (
        len(set(slots)) != len(slots) or set(slots) != set(team_ids)
    ):
        raise ValueError(
            "formation_character_ids must contain each active teammate exactly once"
        )
    damage_element = Element.LUMINANCE
    damage_element_known = len(team_ids) == 1
    if raw_slots is None and len(team_ids) == 2:
        next_character_id = next(item for item in team_ids if item != REMIELLE_ID)
        next_element = _REGISTRATIONS[next_character_id].base_element
        damage_element = (
            Element.LUMINANCE
            if next_element is Element.LUMINANCE
            else next_element
        )
        damage_element_known = True
    if formation_known:
        if REMIELLE_ID not in slots:
            raise ValueError("formation must contain Remielle")
        if len(slots) == 1:
            damage_element_known = True
        else:
            next_character_id = slots[(slots.index(REMIELLE_ID) + 1) % len(slots)]
            next_element = _REGISTRATIONS[next_character_id].base_element
            damage_element = (
                Element.LUMINANCE
                if next_element is Element.LUMINANCE
                else next_element
            )
            damage_element_known = True
    anomaly_count = sum(
        1
        for character_id in team_ids
        if character_id in _REGISTRATIONS
        and _REGISTRATIONS[character_id].role is CharacterRole.ANOMALY
    )
    return compile_remielle(
        RemielleCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _remielle_additional_ability_eligibility(team_ids)
            ),
            anomaly_team_count=max(1, anomaly_count),
            damage_element=damage_element,
            damage_element_known=damage_element_known,
        ),
        load_remielle_raw_record(load_character_record(str(REMIELLE_ID))),
    )


def _velina_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    for character_id in team_ids:
        if character_id == VELINA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if (
            registration.role is CharacterRole.ANOMALY
            or registration.base_element is Element.WIND
        ):
            return True
    return False


def _compile_velina(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset(
            {
                "core_level",
                "cinema_level",
                "skill_levels",
                "current_coloured_element",
            }
        ),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    color_key = _integer_with_default(values, "current_coloured_element", 0, False)
    color_elements = {
        0: None,
        1: Element.PHYSICAL,
        2: Element.FIRE,
        3: Element.ELECTRIC,
        4: Element.ICE,
        5: Element.ETHER,
    }
    if color_key not in color_elements:
        raise ValueError("current_coloured_element must be between 0 and 5")
    return compile_velina(
        VelinaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _velina_additional_ability_eligibility(team_ids)
            ),
            current_coloured_element=color_elements[color_key],
        ),
        load_velina_raw_record(load_character_record(str(VELINA_ID))),
    )

def _anby_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    anby_camps = {
        str(value)
        for value in load_character_record(str(ANBY_ID)).get("camp", {}).values()
    }
    for character_id in team_ids:
        if character_id == ANBY_ID:
            continue
        registration = _REGISTRATIONS[character_id]
        if registration.base_element is Element.ELECTRIC:
            return True
        camps = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camps, Mapping) and anby_camps.intersection(
            str(value) for value in camps.values()
        ):
            return True
    return False


def _compile_anby(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_anby(
        AnbyCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_anby_additional_ability_eligibility(
                team_ids
            ),
        ),
        load_anby_raw_record(load_character_record(str(ANBY_ID))),
    )


def _soldier0_anby_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != SOLDIER0_ANBY_ID
        and character_id in _REGISTRATIONS
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.STUN, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_soldier0_anby(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    potential_level = _integer_with_default(values, "potential_level", 0, strict)
    config = Soldier0AnbyCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=potential_level,
        additional_ability_eligible=(
            _soldier0_anby_additional_ability_eligibility(team_ids)
        ),
    )
    raw = load_soldier0_anby_raw_record(
        load_character_record(str(SOLDIER0_ANBY_ID)),
        potential_level=potential_level,
    )
    return compile_soldier0_anby(config, raw)


def _soldier0_anby_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "零号·安比核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "角色核心被动等级；来源未支持的能量与触发时序不在计算面板中。",
        ),
        _slider_field(
            "cinema_level",
            "零号·安比影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级。",
        ),
        _slider_field(
            "potential_level",
            "零号·安比潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能0使用基础技能曲线；潜能1–6按Nanoka逐级筛选技能参数和核心描述。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


_SKILL_GROUP_LABELS = {
    SkillGroup.BASIC_ATTACK: "普通攻击",
    SkillGroup.DODGE: "闪避",
    SkillGroup.SPECIAL_ATTACK: "特殊技",
    SkillGroup.CHAIN_ATTACK: "连携技",
    SkillGroup.ASSIST: "支援技",
    SkillGroup.ULTIMATE: "终结技",
}


def _skill_level_fields(
    values: Mapping[str, Any],
    *,
    default_level: int = 12,
) -> tuple[CompileConfigFieldView, ...]:
    selected = values.get("skill_levels", {})
    if selected is None:
        selected = {}
    if not isinstance(selected, Mapping):
        raise ValueError("skill_levels must be an object keyed by SkillGroup")
    return tuple(
        CompileConfigFieldView(
            field_id=f"skill_level:{group.value}",
            label=f"{_SKILL_GROUP_LABELS[group]}基础等级（不含3/5影）",
            field_type="select",
            value=int(selected.get(group.value, default_level)),
            minimum=1,
            maximum=16,
            options=("12", "14", "16"),
            help_text="基础等级；3影、5影各提升2级后用于计算，实际等级最高16。",
        )
        for group in (
            SkillGroup.BASIC_ATTACK,
            SkillGroup.DODGE,
            SkillGroup.SPECIAL_ATTACK,
            SkillGroup.CHAIN_ATTACK,
            SkillGroup.ASSIST,
            SkillGroup.ULTIMATE,
        )
    )


def _skill_levels(values: Mapping[str, Any]) -> tuple[CharacterSkillLevel, ...]:
    selected = values.get("skill_levels", {})
    if selected is None:
        return ()
    if not isinstance(selected, Mapping):
        raise ValueError("skill_levels must be an object keyed by SkillGroup")
    levels = []
    for key, value in selected.items():
        try:
            group = SkillGroup(str(key))
        except ValueError as exc:
            raise ValueError(f"unknown skill group in skill_levels: {key}") from exc
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"skill level must be an integer: {key}")
        levels.append(CharacterSkillLevel(group, value))
    return tuple(levels)


def _allowed(values: Mapping[str, Any], allowed: frozenset[str]) -> None:
    unknown = set(values) - allowed
    if unknown:
        raise ValueError(f"unknown compile config fields: {sorted(unknown)}")


def _required(values: Mapping[str, Any], required: frozenset[str]) -> None:
    missing = required - set(values)
    if missing:
        raise ValueError(f"missing compile config fields: {sorted(missing)}")


def _integer(values: Mapping[str, Any], field_id: str) -> int:
    value = values[field_id]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"compile config field {field_id} must be an integer")
    return value


def _boolean(values: Mapping[str, Any], field_id: str) -> bool:
    value = values[field_id]
    if not isinstance(value, bool):
        raise ValueError(f"compile config field {field_id} must be a boolean")
    return value


def _integer_with_default(
    values: Mapping[str, Any], field_id: str, default: int, strict: bool
) -> int:
    return (
        _integer(values, field_id)
        if strict
        else _integer({field_id: values.get(field_id, default)}, field_id)
    )


def _boolean_with_default(
    values: Mapping[str, Any], field_id: str, default: bool, strict: bool
) -> bool:
    return (
        _boolean(values, field_id)
        if strict
        else _boolean({field_id: values.get(field_id, default)}, field_id)
    )


def _compile_ye(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset(
            {
                "core_level",
                "cinema_level",
                "mingxin_active",
                "entry_move_uses_linren",
                "skill_levels",
            }
        ),
    )
    if strict:
        _required(
            values,
            frozenset(
                {
                    "core_level",
                    "cinema_level",
                    "mingxin_active",
                    "entry_move_uses_linren",
                }
            ),
        )
    return compile_ye_shunguang(
        YeShunguangCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            mingxin_active=_boolean_with_default(
                values, "mingxin_active", False, strict
            ),
            entry_move_uses_linren=_boolean_with_default(
                values, "entry_move_uses_linren", False, strict
            ),
        ),
        load_ye_raw_record(load_character_record("character:1431")),
    )


def _astra_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    return any(
        _REGISTRATIONS[character_id].role
        in {CharacterRole.ATTACK, CharacterRole.ANOMALY, CharacterRole.RUPTURE}
        for character_id in team_ids
        if character_id != CharacterId("character:1311")
    )


def _compile_astra(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_astra(
        AstraCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_astra_eligibility(team_ids),
        ),
        load_astra_raw_record(load_character_record("character:1311")),
    )


def _alice_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    return any(
        _REGISTRATIONS[character_id].role
        in {CharacterRole.ANOMALY, CharacterRole.SUPPORT}
        for character_id in team_ids
        if character_id != CharacterId("character:1401")
    )


def _yuzuha_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    yuzuha_id = CharacterId("character:1411")
    own_camps = _nanoka_camp_ids(yuzuha_id)
    for character_id in team_ids:
        if character_id == yuzuha_id:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role is CharacterRole.ANOMALY:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _trigger_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    return any(
        character_id != CharacterId("character:1361")
        and (
            _REGISTRATIONS[character_id].role is CharacterRole.ATTACK
            or _REGISTRATIONS[character_id].base_element is Element.ELECTRIC
        )
        for character_id in team_ids
    )


def _compile_alice(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_alice(
        AliceCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_alice_eligibility(team_ids),
        ),
        load_alice_raw_record(load_character_record("character:1401")),
    )


def _compile_yuzuha(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_yuzuha(
        YuzuhaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_yuzuha_eligibility(team_ids),
        ),
        load_yuzuha_raw_record(load_character_record("character:1411")),
    )


def _compile_trigger(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_trigger(
        TriggerCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_trigger_eligibility(team_ids),
        ),
        load_trigger_raw_record(load_character_record("character:1361")),
    )


def _miyabi_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    faction = "对空洞特别行动部第六课"
    for character_id in team_ids:
        if character_id == MIYABI_ID:
            continue
        registration = _REGISTRATIONS[character_id]
        if registration.role in {CharacterRole.SUPPORT, CharacterRole.ANOMALY}:
            return True
        camp = load_character_record(str(character_id)).get("camp", {})
        if isinstance(camp, Mapping) and faction in {
            str(value) for value in camp.values()
        }:
            return True
    return False


def _compile_miyabi(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_miyabi(
        MiyabiCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_miyabi_additional_ability_eligibility(
                team_ids
            ),
        ),
        load_miyabi_raw_record(load_character_record(str(MIYABI_ID))),
    )


def _yixuan_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != YIXUAN_ID
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.STUN, CharacterRole.SUPPORT, CharacterRole.DEFENSE}
        for character_id in team_ids
    )


def _compile_yixuan(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_yixuan(
        YixuanCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _yixuan_additional_ability_eligibility(team_ids)
            ),
        ),
        load_yixuan_raw_record(load_character_record(str(YIXUAN_ID))),
    )


def _orphie_magus_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    for character_id in team_ids:
        if character_id == ORPHIE_MAGUS_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.role in {
            CharacterRole.STUN,
            CharacterRole.SUPPORT,
        }:
            return True
    return False


def _compile_orphie_magus(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    recipients = tuple(dict.fromkeys((ORPHIE_MAGUS_ID, *team_ids)))
    config = OrphieMagusCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_orphie_magus_additional_ability_eligibility(
            team_ids
        ),
        focus_recipient_ids=recipients,
    )
    return compile_orphie_magus(
        config,
        load_orphie_magus_raw_record(
            load_character_record(str(ORPHIE_MAGUS_ID))
        ),
    )


def _evelyn_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != EVELYN_ID
        and character_id in _REGISTRATIONS
        and _REGISTRATIONS[character_id].role in {CharacterRole.STUN, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_evelyn(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    allowed = frozenset(
        {
            "core_level",
            "cinema_level",
            "skill_levels",
            "constraint_crit_active",
            "target_imprisoned",
            "cinema4_shield_active",
            "cinema6_shadow_edge_active",
        }
    )
    _allowed(values, allowed)
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = EvelynCompileConfig(
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        skill_levels=_skill_levels(values),
        additional_ability_eligible=_evelyn_additional_ability_eligibility(team_ids),
        constraint_crit_active=_boolean_with_default(values, "constraint_crit_active", False, strict),
        target_imprisoned=_boolean_with_default(values, "target_imprisoned", False, strict),
        cinema4_shield_active=_boolean_with_default(values, "cinema4_shield_active", False, strict),
        cinema6_shadow_edge_active=_boolean_with_default(values, "cinema6_shadow_edge_active", False, strict),
    )
    return compile_evelyn(
        config,
        load_evelyn_raw_record(load_character_record(str(EVELYN_ID))),
    )


def _lucia_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != LUCIA_ID
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.RUPTURE, CharacterRole.STUN}
        for character_id in team_ids
    )


def _compile_lucia(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_lucia(
        LuciaCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _lucia_additional_ability_eligibility(team_ids)
            ),
        ),
        load_lucia_raw_record(load_character_record(str(LUCIA_ID))),
    )


def _dialyn_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    return any(
        character_id != DIALYN_ID
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.ATTACK, CharacterRole.RUPTURE}
        for character_id in team_ids
    )


def _compile_dialyn(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels", "formation_character_ids"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    raw_slots = values.get("formation_character_ids")
    formation_order_known = raw_slots is not None
    if raw_slots is not None and not isinstance(raw_slots, (list, tuple)):
        raise ValueError("formation_character_ids must be an ordered array or null")
    slots = (
        tuple(CharacterId(str(item)) for item in raw_slots)
        if raw_slots is not None
        else ()
    )
    if raw_slots is not None and (
        len(set(slots)) != len(slots) or set(slots) != set(team_ids)
    ):
        raise ValueError("formation_character_ids must contain each active teammate exactly once")
    previous_teammate_id = None
    previous_teammate_role = None
    if formation_order_known and DIALYN_ID in slots:
        dialyn_slot = slots.index(DIALYN_ID)
        previous_slot = (dialyn_slot - 1) % 3
        if previous_slot < len(slots):
            previous_teammate_id = slots[previous_slot]
            previous_teammate_role = _REGISTRATIONS[previous_teammate_id].role
    return compile_dialyn(
        DialynCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=_dialyn_eligibility(team_ids),
            after_sound_eligible=any(item != DIALYN_ID for item in team_ids),
            previous_teammate_id=previous_teammate_id,
            previous_teammate_role=previous_teammate_role,
            previous_teammate_order_known=formation_order_known,
        ),
        load_dialyn_raw_record(load_character_record(str(DIALYN_ID))),
    )


def _vivian_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != VIVIAN_ID
        and character_id in _REGISTRATIONS
        and (
            _REGISTRATIONS[character_id].role is CharacterRole.ANOMALY
            or _REGISTRATIONS[character_id].base_element is Element.ETHER
        )
        for character_id in team_ids
    )


def _compile_vivian(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_vivian(
        VivianCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _vivian_additional_ability_eligibility(team_ids)
            ),
        ),
        load_vivian_raw_record(load_character_record(str(VIVIAN_ID))),
    )


def _zhao_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != ZHAO_ID
        and character_id in _REGISTRATIONS
        and _REGISTRATIONS[character_id].role
        in {CharacterRole.ATTACK, CharacterRole.ANOMALY, CharacterRole.SUPPORT}
        for character_id in team_ids
    )


def _compile_zhao(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_zhao(
        ZhaoCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _zhao_additional_ability_eligibility(team_ids)
            ),
        ),
        load_zhao_raw_record(load_character_record(str(ZHAO_ID))),
    )


def _nanoka_camp_ids(character_id: CharacterId) -> frozenset[str]:
    raw = load_character_record(str(character_id))
    camps = raw.get("camp", {})
    if not isinstance(camps, Mapping):
        return frozenset()
    return frozenset(str(key) for key in camps)


def _qingyi_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    qingyi_camps = _nanoka_camp_ids(QINGYI_ID)
    for character_id in team_ids:
        if character_id == QINGYI_ID or character_id not in _REGISTRATIONS:
            continue
        if _REGISTRATIONS[character_id].role is CharacterRole.ATTACK:
            return True
        if qingyi_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_qingyi(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    return compile_qingyi(
        QingyiCompileConfig(
            skill_levels=_skill_levels(values),
            core_level=_integer_with_default(values, "core_level", 7, strict),
            cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
            additional_ability_eligible=(
                _qingyi_additional_ability_eligibility(team_ids)
            ),
        ),
        load_qingyi_raw_record(load_character_record(str(QINGYI_ID))),
    )


def _burnice_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(BURNICE_ID)
    for character_id in team_ids:
        if character_id == BURNICE_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.role is CharacterRole.ANOMALY:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _compile_burnice(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(
        values,
        frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}),
    )
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = BurniceCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, False),
        additional_ability_eligible=_burnice_additional_ability_eligibility(team_ids),
    )
    return compile_burnice(
        config,
        load_burnice_raw_record(
            load_character_record(str(BURNICE_ID)),
            potential_level=config.potential_level,
        ),
    )


def _grace_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
    potential_level: int,
) -> bool:
    own_camps = _nanoka_camp_ids(GRACE_ID)
    for character_id in team_ids:
        if character_id == GRACE_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.base_element is Element.ELECTRIC:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
        if potential_level >= 1 and registration.role is CharacterRole.ANOMALY:
            return True
    return False


def _grace_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "格莉丝核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；核心资源和异常积蓄细节只按当前静态条件表示。",
        ),
        _slider_field(
            "cinema_level",
            "格莉丝影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能提升按实际技能等级生效。",
        ),
        _slider_field(
            "potential_level",
            "格莉丝潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1解锁循环特殊技与额外手雷；潜能2–6为电能强化状态。",
        ),
        *_skill_level_fields(values),
    )


def _ellen_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
    potential_level: int,
) -> bool:
    own_camps = _nanoka_camp_ids(ELLEN_ID)
    for character_id in team_ids:
        if character_id == ELLEN_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.base_element is Element.ICE:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
        if potential_level >= 1 and registration.role is CharacterRole.STUN:
            return True
    return False


def _ellen_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "艾莲核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；充能、快蓄和能量历史不模拟。",
        ),
        _slider_field(
            "cinema_level",
            "艾莲影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际等级计算。",
        ),
        _slider_field(
            "potential_level",
            "艾莲潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1解锁冰刃浪与霜锋；潜能2–6提升额外能力。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_ellen(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    potential_level = _integer_with_default(values, "potential_level", 0, False)
    config = EllenCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=potential_level,
        additional_ability_eligible=_ellen_additional_ability_eligibility(team_ids, potential_level),
    )
    return compile_ellen(
        config,
        load_ellen_raw_record(
            load_character_record(str(ELLEN_ID)),
            potential_level=config.potential_level,
        ),
    )


def _harumasa_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    for character_id in team_ids:
        if character_id == HARUMASA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is not None and registration.role in {
            CharacterRole.STUN,
            CharacterRole.ANOMALY,
        }:
            return True
    return False


def _harumasa_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "悠真核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；电壶、电囚等资源与层数历史不回放。",
        ),
        _slider_field(
            "cinema_level",
            "悠真影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际技能等级计算。",
        ),
        _slider_field(
            "potential_level",
            "悠真潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1开启冲刺攻击·飞弦·斩、逐雷及强化特殊技·地网·巡弋。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_harumasa(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    potential_level = _integer_with_default(values, "potential_level", 0, False)
    config = HarumasaCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=potential_level,
        additional_ability_eligible=_harumasa_additional_ability_eligibility(team_ids),
    )
    return compile_harumasa(
        config,
        load_harumasa_raw_record(
            load_character_record(str(HARUMASA_ID)),
            potential_level=config.potential_level,
        ),
    )


def _harumasa_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    return any(
        character_id != HARUMASA_ID
        and (registration := _REGISTRATIONS.get(character_id)) is not None
        and registration.role in {CharacterRole.STUN, CharacterRole.ANOMALY}
        for character_id in team_ids
    )


def _harumasa_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "悠真核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；锋芒和电囚等资源/层数历史不回放。",
        ),
        _slider_field(
            "cinema_level",
            "悠真影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际等级生效。",
        ),
        _slider_field(
            "potential_level",
            "悠真潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1开启飞弦·斩、逐雷及强化特殊技·地网·巡弋；潜能2–6为当前状态增益。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_harumasa(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    potential_level = _integer_with_default(values, "potential_level", 0, False)
    config = HarumasaCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=potential_level,
        additional_ability_eligible=_harumasa_additional_ability_eligibility(team_ids),
    )
    return compile_harumasa(
        config,
        load_harumasa_raw_record(
            load_character_record(str(HARUMASA_ID)),
            potential_level=config.potential_level,
        ),
    )


def _rina_additional_ability_eligibility(team_ids: Sequence[CharacterId]) -> bool:
    own_camps = _nanoka_camp_ids(RINA_ID)
    for character_id in team_ids:
        if character_id == RINA_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.base_element is Element.ELECTRIC:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _rina_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "丽娜核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；邦布指派、返回与能量时间轴不回放。",
        ),
        _slider_field(
            "cinema_level",
            "丽娜影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际技能等级计算。",
        ),
        _slider_field(
            "potential_level",
            "丽娜潜能等级",
            int(values.get("potential_level", 0)),
            0,
            6,
            "潜能1增加午夜清扫与邦布当前状态；潜能2–6提高核心增益期间的团队面板。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_rina(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    potential_level = _integer_with_default(values, "potential_level", 0, False)
    config = RinaCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=potential_level,
        additional_ability_eligible=_rina_additional_ability_eligibility(team_ids),
    )
    return compile_rina(
        config,
        load_rina_raw_record(
            load_character_record(str(RINA_ID)),
            potential_level=config.potential_level,
        ),
    )


def _zhu_yuan_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(ZHU_YUAN_ID)
    for character_id in team_ids:
        if character_id == ZHU_YUAN_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role is CharacterRole.SUPPORT:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _zhu_yuan_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "朱鸢核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；强化霰弹数量、装填和累积历史不回放。",
        ),
        _slider_field(
            "cinema_level",
            "朱鸢影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际技能等级计算。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_zhu_yuan(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = ZhuYuanCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        additional_ability_eligible=_zhu_yuan_additional_ability_eligibility(team_ids),
    )
    return compile_zhu_yuan(
        config,
        load_zhu_yuan_raw_record(load_character_record(str(ZHU_YUAN_ID))),
    )


def _jane_doe_additional_ability_eligibility(
    team_ids: Sequence[CharacterId],
) -> bool:
    own_camps = _nanoka_camp_ids(JANE_DOE_ID)
    for character_id in team_ids:
        if character_id == JANE_DOE_ID:
            continue
        registration = _REGISTRATIONS.get(character_id)
        if registration is None:
            continue
        if registration.role is CharacterRole.ANOMALY:
            return True
        if own_camps.intersection(_nanoka_camp_ids(character_id)):
            return True
    return False


def _jane_doe_fields(
    values: Mapping[str, Any],
    _team_ids: Sequence[CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    return (
        _slider_field(
            "core_level",
            "简核心被动等级",
            int(values.get("core_level", 7)),
            1,
            7,
            "当前核心等级；狂热心流、异常积蓄和触发历史不回放。",
        ),
        _slider_field(
            "cinema_level",
            "简影画",
            int(values.get("cinema_level", 0)),
            0,
            6,
            "已解锁影画等级；3/5影技能等级提升按实际技能等级计算。",
        ),
        _slider_field(
            "potential_level",
            "简潜能",
            int(values.get("potential_level", 0)),
            0,
            6,
            "当前潜能等级；不回放狂热心流或额外萨霍夫跳使用次数。",
        ),
        *_skill_level_fields(values, default_level=12),
    )


def _compile_jane_doe(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = JaneDoeCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, False),
        additional_ability_eligible=_jane_doe_additional_ability_eligibility(team_ids),
    )
    return compile_jane_doe(
        config,
        load_jane_doe_raw_record(load_character_record(str(JANE_DOE_ID))),
    )


def _compile_grace(
    values: Mapping[str, Any],
    team_ids: Sequence[CharacterId],
    strict: bool = True,
) -> CharacterCalculationDefinition:
    _allowed(values, frozenset({"core_level", "cinema_level", "potential_level", "skill_levels"}))
    if strict:
        _required(values, frozenset({"core_level", "cinema_level"}))
    config = GraceCompileConfig(
        skill_levels=_skill_levels(values),
        core_level=_integer_with_default(values, "core_level", 7, strict),
        cinema_level=_integer_with_default(values, "cinema_level", 0, strict),
        potential_level=_integer_with_default(values, "potential_level", 0, False),
        additional_ability_eligible=_grace_additional_ability_eligibility(
            team_ids,
            _integer_with_default(values, "potential_level", 0, False),
        ),
    )
    return compile_grace(
        config,
        load_grace_raw_record(
            load_character_record(str(GRACE_ID)),
            potential_level=config.potential_level,
        ),
    )


_REGISTRATIONS: dict[CharacterId, CharacterPresentationRegistration] = {
    YIDHARI_ID: CharacterPresentationRegistration(
        character_id=YIDHARI_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1051",
            display_name="伊德海莉",
            rarity="S",
            element="ice",
            specialty="rupture",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.RUPTURE,
        base_element=Element.ICE,
        compile_definition=_compile_yidhari,
        config_fields=_yidhari_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=YIDHARI_ID,
            role=CharacterRole.RUPTURE,
            possible_elements=frozenset({Element.ICE}),
            mechanisms=frozenset({"rupture-krakens-cradle"}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset(
                            {DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK}
                        ),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP}),
                    ),
                }
            ),
        ),
    ),
    REMIELLE_ID: CharacterPresentationRegistration(
        character_id=REMIELLE_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1581",
            display_name="蕾米埃尔",
            rarity="S",
            element="luminance",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.LUMINANCE,
        compile_definition=_compile_remielle,
        config_fields=_remielle_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=REMIELLE_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.LUMINANCE,
            possible_elements=frozenset({Element.LUMINANCE}),
            mechanisms=frozenset({"remielle-luminance-flare"}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset(
                            {DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK}
                        ),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                    EquipmentDamageScope(
                        Element.LUMINANCE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP}),
                    ),
                }
            ),
        ),
    ),
    VELINA_ID: CharacterPresentationRegistration(
        character_id=VELINA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1561",
            display_name="维琳娜",
            rarity="S",
            element="wind",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
            code_name="Velina",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.WIND,
        compile_definition=_compile_velina,
        config_fields=_velina_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=VELINA_ID,
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset({Element.WIND}),
            mechanisms=frozenset({"velina-wind-weathering", "velina-turbulence"}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.WIND,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    SOLDIER11_ID: CharacterPresentationRegistration(
        character_id=SOLDIER11_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1041",
            display_name="「11号」",
            rarity="S",
            element="fire",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.FIRE,
        compile_definition=_compile_soldier11,
        config_fields=_soldier11_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=SOLDIER11_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset(
                            {DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK}
                        ),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP}),
                    ),
                }
            ),
        ),
    ),
    NICOLE_ID: CharacterPresentationRegistration(
        character_id=NICOLE_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1031",
            display_name="妮可",
            rarity="A",
            element="ether",
            specialty="support",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.ETHER,
        compile_definition=_compile_nicole,
        config_fields=_nicole_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=NICOLE_ID,
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.ETHER, Element.PHYSICAL}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP})),
                }
            ),
        ),
    ),
    NEKOMATA_ID: CharacterPresentationRegistration(
        character_id=NEKOMATA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1021",
            display_name="猫又",
            rarity="S",
            element="physical",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_nekomata,
        config_fields=_nekomata_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=NEKOMATA_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP})),
                }
            ),
        ),
    ),
    CORIN_ID: CharacterPresentationRegistration(
        character_id=CORIN_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1061",
            display_name="可琳",
            rarity="A",
            element="physical",
            specialty="attack",
            image_path="/characters/IconRole09.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_corin,
        config_fields=_corin_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=CORIN_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL}),
            skill_groups=frozenset(
                {
                    SkillGroup.BASIC_ATTACK,
                    SkillGroup.DODGE,
                    SkillGroup.SPECIAL_ATTACK,
                    SkillGroup.CHAIN_ATTACK,
                    SkillGroup.ULTIMATE,
                    SkillGroup.ASSIST,
                }
            ),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    CAESAR_ID: CharacterPresentationRegistration(
        character_id=CAESAR_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1071",
            display_name="凯撒",
            rarity="S",
            element="physical",
            specialty="defense",
            image_path="/characters/IconRole25.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.DEFENSE,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_caesar,
        config_fields=_caesar_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=CAESAR_ID,
            role=CharacterRole.DEFENSE,
            possible_elements=frozenset({Element.PHYSICAL}),
            mechanisms=frozenset({"shield"}),
            skill_groups=frozenset(
                {
                    SkillGroup.BASIC_ATTACK,
                    SkillGroup.DODGE,
                    SkillGroup.SPECIAL_ATTACK,
                    SkillGroup.CHAIN_ATTACK,
                    SkillGroup.ULTIMATE,
                    SkillGroup.ASSIST,
                }
            ),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    BILLY_ID: CharacterPresentationRegistration(
        character_id=BILLY_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1081",
            display_name="比利",
            rarity="A",
            element="physical",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_billy,
        config_fields=_billy_fields,
        equipment_capabilities=_physical_attack_equipment_capabilities(BILLY_ID),
    ),
    KOLEDA_ID: CharacterPresentationRegistration(
        character_id=KOLEDA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1101",
            display_name="珂蕾妲",
            rarity="S",
            element="fire",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.FIRE,
        compile_definition=_compile_koleda,
        config_fields=_koleda_fields,
        equipment_capabilities=_koleda_equipment_capabilities(KOLEDA_ID),
    ),
    ANTON_ID: CharacterPresentationRegistration(
        character_id=ANTON_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1111",
            display_name="安东",
            rarity="A",
            element="electric",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_anton,
        config_fields=_anton_fields,
        equipment_capabilities=_anton_equipment_capabilities(),
    ),
    BEN_ID: CharacterPresentationRegistration(
        character_id=BEN_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1121",
            display_name="本",
            rarity="A",
            element="fire",
            specialty="defense",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.DEFENSE,
        base_element=Element.FIRE,
        compile_definition=_compile_ben,
        config_fields=_ben_fields,
        equipment_capabilities=_ben_equipment_capabilities(),
    ),
    SOUKAKU_ID: CharacterPresentationRegistration(
        character_id=SOUKAKU_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1131",
            display_name="苍角",
            rarity="A",
            element="ice",
            specialty="support",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.ICE,
        compile_definition=_compile_soukaku,
        config_fields=_soukaku_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=SOUKAKU_ID,
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.PHYSICAL, Element.ICE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    LYCAON_ID: CharacterPresentationRegistration(
        character_id=LYCAON_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1141",
            display_name="莱卡恩",
            rarity="S",
            element="ice",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.ICE,
        compile_definition=_compile_lycaon,
        config_fields=_lycaon_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=LYCAON_ID,
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.PHYSICAL, Element.ICE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ICE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    SETH_ID: CharacterPresentationRegistration(
        character_id=SETH_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1271",
            display_name="赛斯",
            rarity="A",
            element="electric",
            specialty="defense",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.DEFENSE,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_seth,
        config_fields=_seth_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=SETH_ID,
            role=CharacterRole.DEFENSE,
            possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
            mechanisms=frozenset({"shield"}),
            native_element=Element.ELECTRIC,
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ELECTRIC, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    PIPER_ID: CharacterPresentationRegistration(
        character_id=PIPER_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1281",
            display_name="派派",
            rarity="A",
            element="physical",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_piper,
        config_fields=_piper_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=PIPER_ID,
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset({Element.PHYSICAL}),
            native_element=Element.PHYSICAL,
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    PULCHRA_ID: CharacterPresentationRegistration(
        character_id=PULCHRA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1351",
            display_name="波可娜",
            code_name="Pulchra",
            rarity="A",
            element="physical",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_pulchra,
        config_fields=_pulchra_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=PULCHRA_ID,
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.PHYSICAL}),
            native_element=Element.PHYSICAL,
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    HUGO_ID: CharacterPresentationRegistration(
        character_id=HUGO_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1291",
            display_name="雨果",
            rarity="S",
            element="ice",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ICE,
        compile_definition=_compile_hugo,
        config_fields=_hugo_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=HUGO_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL, Element.ICE}),
            native_element=Element.ICE,
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ICE, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ICE, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ICE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ICE, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.ICE, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ICE, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ICE, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    ORPHIE_MAGUS_ID: CharacterPresentationRegistration(
        character_id=ORPHIE_MAGUS_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1301",
            display_name="奥菲丝&「鬼火」",
            rarity="S",
            element="fire",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
            code_name="Orphie & Magus",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.FIRE,
        compile_definition=_compile_orphie_magus,
        config_fields=_orphie_magus_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=ORPHIE_MAGUS_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            native_element=Element.FIRE,
            damage_scopes=_scopes(
                (Element.FIRE, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.FIRE, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.FIRE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.FIRE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.FIRE, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.FIRE, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.FIRE, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.FIRE, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    EVELYN_ID: CharacterPresentationRegistration(
        character_id=EVELYN_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1321",
            display_name="伊芙琳",
            rarity="S",
            element="fire",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
            code_name="Evelyn",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.FIRE,
        compile_definition=_compile_evelyn,
        config_fields=_evelyn_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=EVELYN_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            native_element=Element.FIRE,
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.FIRE, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.FIRE, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.FIRE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.FIRE, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.FIRE, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.FIRE, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.FIRE, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    LUCY_ID: CharacterPresentationRegistration(
        character_id=LUCY_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1151",
            display_name="露西",
            rarity="A",
            element="fire",
            specialty="support",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.FIRE,
        compile_definition=_compile_lucy,
        config_fields=_lucy_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=LUCY_ID,
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    LIGHTER_ID: CharacterPresentationRegistration(
        character_id=LIGHTER_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1161",
            display_name="莱特",
            rarity="S",
            element="fire",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.FIRE,
        compile_definition=_compile_lighter,
        config_fields=_lighter_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=LIGHTER_ID,
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    CharacterId("character:1011"): CharacterPresentationRegistration(
        character_id=ANBY_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1011",
            display_name="安比",
            rarity="A",
            element="electric",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_anby,
        config_fields=_anby_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=ANBY_ID,
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
            mechanisms=frozenset({"anby-counter-energy", "anby-cinema6-charges"}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset(
                            {DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK}
                        ),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP}),
                    ),
                }
            ),
        ),
    ),
    SOLDIER0_ANBY_ID: CharacterPresentationRegistration(
        character_id=SOLDIER0_ANBY_ID,
        catalog=CharacterCatalogItem(
            character_id=str(SOLDIER0_ANBY_ID),
            display_name="零号·安比",
            rarity="S",
            element="electric",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_soldier0_anby,
        config_fields=_soldier0_anby_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=SOLDIER0_ANBY_ID,
            role=CharacterRole.ATTACK,
            possible_elements=frozenset({Element.ELECTRIC}),
            skill_groups=frozenset(
                spec.skill_group for spec in SOLDIER0_ANBY_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for spec in SOLDIER0_ANBY_REVIEWED_MAPPING.moves
                for tag in spec.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    spec.element,
                    spec.skill_group,
                    spec.damage_tags,
                )
                for spec in SOLDIER0_ANBY_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    CharacterId("character:1311"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1311"),
        catalog=CharacterCatalogItem(
            character_id="character:1311",
            display_name="耀嘉音",
            rarity="S",
            element="ether",
            specialty="support",
            image_path="/characters/IconRole36.webp",
            image_object_position="50% 20%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.ETHER,
        compile_definition=_compile_astra,
        config_fields=_astra_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1311"),
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.ETHER}),
            damage_scopes=_scopes(
                (Element.ETHER, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ETHER, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK, DamageTag.TREMOLO)),
                (Element.ETHER, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ETHER, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.TREMOLO)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK, DamageTag.TREMOLO)),
                (Element.ETHER, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ETHER, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP)),
                (Element.ETHER, None, (DamageTag.CLUSTER,)),
            ),
        ),
    ),
    CharacterId("character:1431"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1431"),
        catalog=CharacterCatalogItem(
            character_id="character:1431",
            display_name="叶瞬光",
            rarity="S",
            element="physical",
            specialty="attack",
            image_path="/characters/IconRole55.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_ye,
        config_fields=_ye_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1431"),
            role=CharacterRole.ATTACK,
            native_element=Element.PHYSICAL,
            possible_elements=frozenset({Element.PHYSICAL, Element.LINREN}),
            mechanisms=frozenset({"ether-veil"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.LINREN, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.LINREN, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.LINREN, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.LINREN, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.LINREN, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.LINREN, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    CharacterId("character:1401"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1401"),
        catalog=CharacterCatalogItem(
            character_id="character:1401",
            display_name="爱丽丝",
            rarity="S",
            element="physical",
            specialty="anomaly",
            image_path="/characters/IconRole46.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_alice,
        config_fields=_alice_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1401"),
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset({Element.PHYSICAL}),
            mechanisms=frozenset({"alice-polar-assault", "alice-physical-anomaly"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    CharacterId("character:1411"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1411"),
        catalog=CharacterCatalogItem(
            character_id="character:1411",
            display_name="浮波柚叶",
            rarity="S",
            element="physical",
            specialty="support",
            image_path="/characters/IconRole47.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_yuzuha,
        config_fields=_yuzuha_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1411"),
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.PHYSICAL}),
            mechanisms=frozenset({"yuzuha-tanuki-wish"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    YINHU_ID: CharacterPresentationRegistration(
        character_id=YINHU_ID,
        catalog=CharacterCatalogItem(
            character_id=str(YINHU_ID),
            display_name="潘引壶",
            rarity="A",
            element="physical",
            specialty="defense",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.DEFENSE,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_yinhu,
        config_fields=_yinhu_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=YINHU_ID,
            role=CharacterRole.DEFENSE,
            possible_elements=frozenset({Element.PHYSICAL}),
            native_element=Element.PHYSICAL,
            mechanisms=frozenset({"yinhu-tongqiao"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    MANATO_ID: CharacterPresentationRegistration(
        character_id=MANATO_ID,
        catalog=CharacterCatalogItem(
            character_id=str(MANATO_ID),
            display_name="真斗",
            rarity="A",
            element="fire",
            specialty="rupture",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.RUPTURE,
        base_element=Element.FIRE,
        compile_definition=_compile_manato,
        config_fields=_manato_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=MANATO_ID,
            role=CharacterRole.RUPTURE,
            possible_elements=frozenset(
                move.element for move in MANATO_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"manato-ember-heart"}),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in MANATO_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    BANYUE_ID: CharacterPresentationRegistration(
        character_id=BANYUE_ID,
        catalog=CharacterCatalogItem(
            character_id=str(BANYUE_ID),
            display_name="般岳",
            rarity="S",
            element="fire",
            specialty="rupture",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.RUPTURE,
        base_element=Element.FIRE,
        compile_definition=_compile_banyue,
        config_fields=_banyue_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=BANYUE_ID,
            role=CharacterRole.RUPTURE,
            possible_elements=frozenset(
                move.element for move in BANYUE_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in BANYUE_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in BANYUE_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            mechanisms=frozenset({"rupture-vajra"}),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in BANYUE_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    SEED_ID: CharacterPresentationRegistration(
        character_id=SEED_ID,
        catalog=CharacterCatalogItem(
            character_id=str(SEED_ID),
            display_name="「席德」",
            rarity="S",
            element="electric",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_seed,
        config_fields=_seed_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=SEED_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ELECTRIC,
            possible_elements=frozenset(
                move.element for move in SEED_REVIEWED_MAPPING.moves
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in SEED_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    SUNNA_ID: CharacterPresentationRegistration(
        character_id=SUNNA_ID,
        catalog=CharacterCatalogItem(
            character_id=str(SUNNA_ID),
            display_name="千夏",
            rarity="S",
            element="physical",
            specialty="support",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_sunna,
        config_fields=_sunna_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=SUNNA_ID,
            role=CharacterRole.SUPPORT,
            native_element=Element.PHYSICAL,
            possible_elements=frozenset(
                move.element for move in SUNNA_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in SUNNA_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in SUNNA_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in SUNNA_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"ether-veil"}),
        ),
    ),
    ARIA_ID: CharacterPresentationRegistration(
        character_id=ARIA_ID,
        catalog=CharacterCatalogItem(
            character_id=str(ARIA_ID),
            display_name="爱芮",
            rarity="S",
            element="ether",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ETHER,
        compile_definition=_compile_aria,
        config_fields=_aria_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=ARIA_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.ETHER,
            possible_elements=frozenset(
                {
                    Element.ETHER,
                    Element.ELECTRIC,
                    Element.FIRE,
                    Element.PHYSICAL,
                    Element.ICE,
                    Element.WIND,
                }
            ),
            skill_groups=frozenset(
                move.skill_group for move in ARIA_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in ARIA_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            mechanisms=frozenset({"anomaly-soul-in-shell"}),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in ARIA_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    NANGONGYU_ID: CharacterPresentationRegistration(
        character_id=NANGONGYU_ID,
        catalog=CharacterCatalogItem(
            character_id=str(NANGONGYU_ID),
            display_name="南宫羽",
            rarity="S",
            element="ether",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.ETHER,
        compile_definition=_compile_nangongyu,
        config_fields=_nangongyu_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=NANGONGYU_ID,
            role=CharacterRole.STUN,
            native_element=Element.ETHER,
            possible_elements=frozenset(
                {
                    Element.ETHER,
                    Element.ELECTRIC,
                    Element.FIRE,
                    Element.PHYSICAL,
                    Element.ICE,
                    Element.WIND,
                }
            ),
            skill_groups=frozenset(
                move.skill_group for move in NANGONGYU_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in NANGONGYU_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in NANGONGYU_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"nangongyu-voice-discharge", "nangongyu-polar-disorder"}),
        ),
    ),
    CISSIA_ID: CharacterPresentationRegistration(
        character_id=CISSIA_ID,
        catalog=CharacterCatalogItem(
            character_id=str(CISSIA_ID),
            display_name="希希芙",
            rarity="S",
            element="electric",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_cissia,
        config_fields=_cissia_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=CISSIA_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ELECTRIC,
            possible_elements=frozenset(
                move.element for move in CISSIA_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in CISSIA_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in CISSIA_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in CISSIA_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"cissia-bone-erosion"}),
        ),
    ),
    STARLIGHT_BILLY_ID: CharacterPresentationRegistration(
        character_id=STARLIGHT_BILLY_ID,
        catalog=CharacterCatalogItem(
            character_id=str(STARLIGHT_BILLY_ID),
            display_name="星徽·比利",
            rarity="S",
            element="physical",
            specialty="rupture",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.RUPTURE,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_starlight_billy,
        config_fields=_starlight_billy_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=STARLIGHT_BILLY_ID,
            role=CharacterRole.RUPTURE,
            native_element=Element.PHYSICAL,
            possible_elements=frozenset(
                move.element for move in STARLIGHT_BILLY_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in STARLIGHT_BILLY_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in STARLIGHT_BILLY_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in STARLIGHT_BILLY_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    SIGRID_ID: CharacterPresentationRegistration(
        character_id=SIGRID_ID,
        catalog=CharacterCatalogItem(
            character_id=str(SIGRID_ID),
            display_name="希格莉德",
            rarity="S",
            element="ice",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ICE,
        compile_definition=_compile_sigrid,
        config_fields=_sigrid_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=SIGRID_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ICE,
            possible_elements=frozenset(
                move.element for move in SIGRID_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in SIGRID_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in SIGRID_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in SIGRID_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    JU_FUFU_ID: CharacterPresentationRegistration(
        character_id=JU_FUFU_ID,
        catalog=CharacterCatalogItem(
            character_id=str(JU_FUFU_ID),
            display_name="橘福福",
            rarity="S",
            element="fire",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.FIRE,
        compile_definition=_compile_ju_fufu,
        config_fields=_ju_fufu_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=JU_FUFU_ID,
            role=CharacterRole.STUN,
            native_element=Element.FIRE,
            possible_elements=frozenset(
                move.element for move in JU_FUFU_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in JU_FUFU_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in JU_FUFU_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in JU_FUFU_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    PROMEIA_ID: CharacterPresentationRegistration(
        character_id=PROMEIA_ID,
        catalog=CharacterCatalogItem(
            character_id=str(PROMEIA_ID),
            display_name="普罗米娅",
            rarity="S",
            element="ice",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ICE,
        compile_definition=_compile_promeia,
        config_fields=_promeia_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=PROMEIA_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.ICE,
            possible_elements=frozenset(
                move.element for move in PROMEIA_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in PROMEIA_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in PROMEIA_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in PROMEIA_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"promeia-frost-discharge"}),
        ),
    ),
    PYROIS_ID: CharacterPresentationRegistration(
        character_id=PYROIS_ID,
        catalog=CharacterCatalogItem(
            character_id=str(PYROIS_ID),
            display_name="佩洛伊斯",
            rarity="S",
            element="ether",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ETHER,
        compile_definition=_compile_pyrois,
        config_fields=_pyrois_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=PYROIS_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ETHER,
            possible_elements=frozenset(
                move.element for move in PYROIS_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in PYROIS_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in PYROIS_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(
                    move.element,
                    move.skill_group,
                    move.damage_tags,
                )
                for move in PYROIS_REVIEWED_MAPPING.moves
            ),
        ),
    ),
    NORMA_ID: CharacterPresentationRegistration(
        character_id=NORMA_ID,
        catalog=CharacterCatalogItem(
            character_id=str(NORMA_ID),
            display_name="诺姆",
            rarity="S",
            element="fire",
            specialty="stun",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.FIRE,
        compile_definition=_compile_norma,
        config_fields=_norma_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=NORMA_ID,
            role=CharacterRole.STUN,
            native_element=Element.FIRE,
            possible_elements=frozenset(
                move.element for move in NORMA_REVIEWED_MAPPING.moves
            ),
            skill_groups=frozenset(
                move.skill_group for move in NORMA_REVIEWED_MAPPING.moves
            ),
            damage_tags=frozenset(
                tag
                for move in NORMA_REVIEWED_MAPPING.moves
                for tag in move.damage_tags
            ),
            damage_scopes=frozenset(
                EquipmentDamageScope(move.element, move.skill_group, move.damage_tags)
                for move in NORMA_REVIEWED_MAPPING.moves
            ),
            mechanisms=frozenset({"norma-technical-gap", "norma-en-ni-barrage"}),
        ),
    ),
    CharacterId("character:1361"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1361"),
        catalog=CharacterCatalogItem(
            character_id="character:1361",
            display_name="「扳机」",
            rarity="S",
            element="electric",
            specialty="stun",
            image_path="/characters/IconRole39.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_trigger,
        config_fields=_trigger_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1361"),
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.ELECTRIC, Element.PHYSICAL}),
            mechanisms=frozenset({"trigger-follow-up", "trigger-sniper-stance"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK, DamageTag.FOLLOW_UP_ATTACK)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.ELECTRIC, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ELECTRIC, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ELECTRIC, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    CharacterId("character:1091"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1091"),
        catalog=CharacterCatalogItem(
            character_id="character:1091",
            display_name="雅",
            rarity="S",
            element="ice",
            specialty="anomaly",
            image_path="/characters/IconRole13.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ICE,
        compile_definition=_compile_miyabi,
        config_fields=_miyabi_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1091"),
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset(
                {Element.ICE, Element.LIESHUANG, Element.PHYSICAL}
            ),
            mechanisms=frozenset({"miyabi-icefire", "miyabi-frostburn-break"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.LIESHUANG, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.LIESHUANG, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.LIESHUANG, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.LIESHUANG, SkillGroup.SPECIAL_ATTACK, (DamageTag.EX_SPECIAL_ATTACK,)),
                (Element.LIESHUANG, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.LIESHUANG, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.LIESHUANG, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    YANAGI_ID: CharacterPresentationRegistration(
        character_id=YANAGI_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1221",
            display_name="月城柳",
            rarity="S",
            element="electric",
            specialty="anomaly",
            image_path="/characters/IconRole31.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_yanagi,
        config_fields=_yanagi_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=YANAGI_ID,
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset({Element.ELECTRIC, Element.PHYSICAL}),
            skill_groups=frozenset(
                {
                    SkillGroup.BASIC_ATTACK,
                    SkillGroup.DODGE,
                    SkillGroup.SPECIAL_ATTACK,
                    SkillGroup.CHAIN_ATTACK,
                    SkillGroup.ULTIMATE,
                    SkillGroup.ASSIST,
                }
            ),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
        ),
    ),
    CharacterId("character:1371"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1371"),
        catalog=CharacterCatalogItem(
            character_id="character:1371",
            display_name="仪玄",
            rarity="S",
            element="ether",
            specialty="rupture",
            image_path="/characters/IconRole44.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.RUPTURE,
        base_element=Element.ETHER,
        compile_definition=_compile_yixuan,
        config_fields=_yixuan_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1371"),
            role=CharacterRole.RUPTURE,
            possible_elements=frozenset({Element.ETHER, Element.XUANMO}),
            mechanisms=frozenset({"yixuan-penetration"}),
            damage_scopes=_scopes(
                (Element.XUANMO, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.XUANMO, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.XUANMO, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.XUANMO, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.XUANMO, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.XUANMO, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.XUANMO, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.XUANMO, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
            ),
        ),
    ),
    CharacterId("character:1451"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1451"),
        catalog=CharacterCatalogItem(
            character_id="character:1451",
            display_name="卢西娅",
            rarity="S",
            element="ether",
            specialty="support",
            image_path="/characters/IconRole50.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.ETHER,
        compile_definition=_compile_lucia,
        config_fields=_lucia_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1451"),
            role=CharacterRole.SUPPORT,
            possible_elements=frozenset({Element.ETHER}),
            mechanisms=frozenset({"lucia-dream-song", "lucia-ether-curtain", "ether-veil"}),
            damage_scopes=_scopes(
                (Element.ETHER, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ETHER, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ETHER, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.ETHER, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ETHER, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP)),
                (Element.ETHER, None, (DamageTag.FOLLOW_UP_ATTACK,)),
            ),
        ),
    ),
    CharacterId("character:1481"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1481"),
        catalog=CharacterCatalogItem(
            character_id="character:1481",
            display_name="琉音",
            rarity="S",
            element="physical",
            specialty="stun",
            image_path="/characters/IconRole54.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_dialyn,
        config_fields=_dialyn_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1481"),
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.PHYSICAL}),
            mechanisms=frozenset({"dialyn-good-review", "dialyn-after-sound"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.PHYSICAL, SkillGroup.ASSIST, (DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP)),
            ),
        ),
    ),
    CharacterId("character:1331"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1331"),
        catalog=CharacterCatalogItem(
            character_id="character:1331",
            display_name="薇薇安",
            rarity="S",
            element="ether",
            specialty="anomaly",
            image_path="/characters/IconRole41.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ETHER,
        compile_definition=_compile_vivian,
        config_fields=_vivian_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1331"),
            role=CharacterRole.ANOMALY,
            possible_elements=frozenset({Element.ETHER, Element.XUANMO, Element.PHYSICAL}),
            mechanisms=frozenset({"vivian-prophecy", "vivian-discharge"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ETHER, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.PHYSICAL, SkillGroup.DODGE, (DamageTag.DASH_ATTACK,)),
                (Element.ETHER, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ETHER, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.ETHER, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ETHER, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.ETHER, SkillGroup.ASSIST, (DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP)),
            ),
        ),
    ),
    CharacterId("character:1341"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1341"),
        catalog=CharacterCatalogItem(
            character_id="character:1341",
            display_name="照",
            rarity="S",
            element="ice",
            specialty="defense",
            image_path="/characters/IconRole56.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.DEFENSE,
        base_element=Element.ICE,
        compile_definition=_compile_zhao,
        config_fields=_zhao_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1341"),
            role=CharacterRole.DEFENSE,
            native_element=Element.ICE,
            possible_elements=frozenset({Element.ICE, Element.PHYSICAL}),
            mechanisms=frozenset({"zhao-ether-curtain", "ether-veil", "zhao-frostbite", "zhao-charged-max-hp"}),
            damage_scopes=_scopes(
                (Element.PHYSICAL, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ICE, SkillGroup.BASIC_ATTACK, (DamageTag.BASIC_ATTACK,)),
                (Element.ICE, SkillGroup.DODGE, (DamageTag.DODGE_COUNTER,)),
                (Element.ICE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK,)),
                (Element.ICE, SkillGroup.SPECIAL_ATTACK, (DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK)),
                (Element.ICE, SkillGroup.CHAIN_ATTACK, (DamageTag.CHAIN_ATTACK,)),
                (Element.ICE, SkillGroup.ULTIMATE, (DamageTag.ULTIMATE,)),
                (Element.ICE, SkillGroup.ASSIST, (DamageTag.ASSIST,)),
                (Element.ICE, SkillGroup.ASSIST, (DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP)),
            ),
        ),
    ),
    CharacterId("character:1251"): CharacterPresentationRegistration(
        character_id=CharacterId("character:1251"),
        catalog=CharacterCatalogItem(
            character_id="character:1251",
            display_name="青衣",
            rarity="S",
            element="electric",
            specialty="stun",
            image_path="/characters/IconRole29.webp",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.STUN,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_qingyi,
        config_fields=_qingyi_fields,
        equipment_capabilities=_scoped_capabilities(
            character_id=CharacterId("character:1251"),
            role=CharacterRole.STUN,
            possible_elements=frozenset({Element.ELECTRIC, Element.PHYSICAL}),
            mechanisms=frozenset({"qingyi-flashover", "qingyi-subjugation"}),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset(
                            {DamageTag.SPECIAL_ATTACK, DamageTag.EX_SPECIAL_ATTACK}
                        ),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                    EquipmentDamageScope(
                        Element.ELECTRIC,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST, DamageTag.ASSIST_FOLLOW_UP}),
                    ),
                }
            ),
        ),
    ),
    BURNICE_ID: CharacterPresentationRegistration(
        character_id=BURNICE_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1171",
            display_name="柏妮思",
            rarity="S",
            element="fire",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.FIRE,
        compile_definition=_compile_burnice,
        config_fields=_burnice_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=BURNICE_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.FIRE,
            possible_elements=frozenset({Element.PHYSICAL, Element.FIRE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(
                        Element.PHYSICAL,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.BASIC_ATTACK,
                        frozenset({DamageTag.BASIC_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DASH_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.DODGE,
                        frozenset({DamageTag.DODGE_COUNTER}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.SPECIAL_ATTACK,
                        frozenset({DamageTag.EX_SPECIAL_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.CHAIN_ATTACK,
                        frozenset({DamageTag.CHAIN_ATTACK}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ULTIMATE,
                        frozenset({DamageTag.ULTIMATE}),
                    ),
                    EquipmentDamageScope(
                        Element.FIRE,
                        SkillGroup.ASSIST,
                        frozenset({DamageTag.ASSIST}),
                    ),
                }
            ),
            mechanisms=frozenset({"burnice-ember", "burnice-fuel-state"}),
        ),
    ),
    GRACE_ID: CharacterPresentationRegistration(
        character_id=GRACE_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1181",
            display_name="格莉丝",
            rarity="S",
            element="electric",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_grace,
        config_fields=_grace_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=GRACE_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.ELECTRIC,
            possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
            mechanisms=frozenset({"grace-electric-energy", "grace-potential-pulse"}),
        ),
    ),
    ELLEN_ID: CharacterPresentationRegistration(
        character_id=ELLEN_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1191",
            display_name="艾莲",
            rarity="S",
            element="ice",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ICE,
        compile_definition=_compile_ellen,
        config_fields=_ellen_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=ELLEN_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ICE,
            possible_elements=frozenset({Element.PHYSICAL, Element.ICE}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.ICE, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
        ),
    ),
    HARUMASA_ID: CharacterPresentationRegistration(
        character_id=HARUMASA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1201",
            display_name="悠真",
            rarity="S",
            element="electric",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            image_object_position="50% 18%",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_harumasa,
        config_fields=_harumasa_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=HARUMASA_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ELECTRIC,
            possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
            mechanisms=frozenset({HARUMASA_JULEI_TAG_SCOPE_MECHANISM}),
        ),
    ),
    RINA_ID: CharacterPresentationRegistration(
        character_id=RINA_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1211",
            display_name="丽娜",
            rarity="S",
            element="electric",
            specialty="support",
            image_path="/characters/portrait-placeholder.svg",
            code_name="Rina",
        ),
        role=CharacterRole.SUPPORT,
        base_element=Element.ELECTRIC,
        compile_definition=_compile_rina,
        config_fields=_rina_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=RINA_ID,
            role=CharacterRole.SUPPORT,
            native_element=Element.ELECTRIC,
            possible_elements=frozenset({Element.PHYSICAL, Element.ELECTRIC}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.ELECTRIC, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
        ),
    ),
    ZHU_YUAN_ID: CharacterPresentationRegistration(
        character_id=ZHU_YUAN_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1241",
            display_name="朱鸢",
            rarity="S",
            element="ether",
            specialty="attack",
            image_path="/characters/portrait-placeholder.svg",
            code_name="Zhu Yuan",
        ),
        role=CharacterRole.ATTACK,
        base_element=Element.ETHER,
        compile_definition=_compile_zhu_yuan,
        config_fields=_zhu_yuan_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=ZHU_YUAN_ID,
            role=CharacterRole.ATTACK,
            native_element=Element.ETHER,
            possible_elements=frozenset({Element.PHYSICAL, Element.ETHER}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                    EquipmentDamageScope(Element.ETHER, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
        ),
    ),
    JANE_DOE_ID: CharacterPresentationRegistration(
        character_id=JANE_DOE_ID,
        catalog=CharacterCatalogItem(
            character_id="character:1261",
            display_name="简",
            rarity="S",
            element="physical",
            specialty="anomaly",
            image_path="/characters/portrait-placeholder.svg",
            code_name="Jane",
        ),
        role=CharacterRole.ANOMALY,
        base_element=Element.PHYSICAL,
        compile_definition=_compile_jane_doe,
        config_fields=_jane_doe_fields,
        equipment_capabilities=EquipmentOwnerCapabilities(
            character_id=JANE_DOE_ID,
            role=CharacterRole.ANOMALY,
            native_element=Element.PHYSICAL,
            possible_elements=frozenset({Element.PHYSICAL}),
            skill_groups=frozenset(SkillGroup),
            damage_tags=frozenset(
                {
                    DamageTag.BASIC_ATTACK,
                    DamageTag.DASH_ATTACK,
                    DamageTag.DODGE_COUNTER,
                    DamageTag.SPECIAL_ATTACK,
                    DamageTag.EX_SPECIAL_ATTACK,
                    DamageTag.CHAIN_ATTACK,
                    DamageTag.ULTIMATE,
                    DamageTag.ASSIST,
                }
            ),
            damage_scopes=frozenset(
                {
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.BASIC_ATTACK, DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.BASIC_ATTACK, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.DODGE, frozenset({DamageTag.DODGE_COUNTER})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.SPECIAL_ATTACK, frozenset({DamageTag.EX_SPECIAL_ATTACK, DamageTag.DASH_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.CHAIN_ATTACK, frozenset({DamageTag.CHAIN_ATTACK})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ULTIMATE, frozenset({DamageTag.ULTIMATE})),
                    EquipmentDamageScope(Element.PHYSICAL, SkillGroup.ASSIST, frozenset({DamageTag.ASSIST})),
                }
            ),
        ),
    ),


}


def _release_registration(owner):
    name, role, element = live34.AGENTS[owner]
    moves = live34.mapping(owner).moves

    def fields(values, team_ids):
        return (
            _slider_field("core_level", f"{name}核心被动等级", int(values.get("core_level",7)),
                          1,7,"选择核心被动等级，基础面板使用60级满突破数值。"),
            _slider_field("cinema_level", f"{name}影画", int(values.get("cinema_level",0)),
                          0,6,"三影和五影各提升两级技能，最高16级。"),
            *_skill_level_fields(values,default_level=12),
        )

    def compile_definition(values, team_ids, strict=True):
        _allowed(values,frozenset({"core_level","cinema_level","skill_levels","character_level"}))
        if strict:
            _required(values,frozenset({"core_level","cinema_level"}))
        cfg=live34.Config(_integer_with_default(values,"core_level",7,strict),
                          _integer_with_default(values,"cinema_level",0,strict),_skill_levels(values),
                          _integer_with_default(values,"character_level",60,False))
        others=[_REGISTRATIONS[i] for i in team_ids if i != owner]
        return live34.compile_agent(owner,load_character_record(owner),cfg,
            {r.role for r in others},{r.base_element for r in others},
            any(_nanoka_camp_ids(owner) & _nanoka_camp_ids(r.character_id) for r in others),
            [r.character_id for r in others if r.role == CharacterRole.STUN],
            {i for i in team_ids if _REGISTRATIONS[i].base_element == Element.WIND})

    return CharacterPresentationRegistration(
        character_id=owner, role=role, base_element=element,
        catalog=CharacterCatalogItem(character_id=owner,display_name=name,rarity="S",
            element=element.value,specialty=role.value,
            image_path=f"/characters/{owner.split(':')[-1]}.png",image_object_position="50% 18%"),
        compile_definition=compile_definition,config_fields=fields,
        equipment_capabilities=EquipmentOwnerCapabilities(character_id=owner,role=role,native_element=element,
            possible_elements=frozenset({element}),
            skill_groups=frozenset(m.skill_group for m in moves if m.skill_group),
            damage_tags=frozenset(t for m in moves for t in m.damage_tags),
            mechanisms=frozenset({"shield"}) if owner == CharacterId("character:1661") else frozenset(),
            damage_scopes=frozenset(EquipmentDamageScope(element,m.skill_group,m.damage_tags) for m in moves)),
    )


_REGISTRATIONS.update({owner: _release_registration(CharacterId(owner)) for owner in live34.AGENTS})


def _drive_stat_preview(
    stat: DriveDiscStatKey,
    value_per_roll: float,
    roll_count: int,
) -> DriveDiscStatPreviewView:
    total = value_per_roll * roll_count
    return DriveDiscStatPreviewView(
        stat_key=stat.value,
        label=drive_disc_stat_label(stat),
        value_per_roll=value_per_roll,
        display_value_per_roll=display_drive_disc_value(stat, value_per_roll),
        roll_count=roll_count,
        total_value=total,
        display_total_value=display_drive_disc_value(stat, total),
    )


def _base_provenance(
    character_id: CharacterId,
    display_name: str,
    base_stats,
) -> tuple[BuildContributionView, ...]:
    source_id = f"{character_id}:base-stats"
    values = {
        "hp": base_stats.hp,
        "attack": base_stats.attack,
        "defense": base_stats.defense,
        "impact": base_stats.impact,
        "crit_rate": base_stats.crit_rate,
        "crit_damage": base_stats.crit_damage,
        "anomaly_mastery": base_stats.anomaly_mastery,
        "anomaly_proficiency": base_stats.anomaly_proficiency,
        "penetration_rate": base_stats.penetration_rate,
        "penetration_flat": base_stats.penetration_flat,
        "energy_regen": base_stats.energy_regen,
    }
    result = []
    for stat, value in values.items():
        numeric = float(value.value) if isinstance(value, Resolved) else None
        unresolved = value.notes if hasattr(value, "notes") else None
        result.append(
            BuildContributionView(
                character_id=str(character_id),
                contribution_id=f"{source_id}:{stat}",
                source_id=source_id,
                source_type="character",
                source_label=f"{display_name}·角色基础",
                stat=stat,
                layer="base-value",
                value=numeric,
                element=None,
                unresolved=unresolved,
            )
        )
    for element, value in base_stats.element_damage_bonus.items():
        numeric = float(value.value) if isinstance(value, Resolved) else None
        unresolved = value.notes if hasattr(value, "notes") else None
        result.append(
            BuildContributionView(
                character_id=str(character_id),
                contribution_id=f"{source_id}:element-damage:{element.value}",
                source_id=source_id,
                source_type="character",
                source_label=f"{display_name}·角色基础",
                stat="element_damage_bonus",
                layer="base-value",
                value=numeric,
                element=element.value,
                unresolved=unresolved,
            )
        )
    return tuple(result)


def _drive_disc_preview_views(
    resolution,
) -> tuple[DriveDiscPreviewView, ...]:
    result = []
    for disc in sorted(resolution.build_input.discs, key=lambda item: int(item.slot)):
        raw = load_drive_disc_raw_record(disc.set_id)
        main = (
            _drive_stat_preview(
                disc.main_stat,
                DRIVE_DISC_MAIN_STAT_VALUES[disc.main_stat],
                1,
            )
            if disc.main_stat is not None
            else None
        )
        substats = tuple(
            _drive_stat_preview(
                item.stat,
                DRIVE_DISC_SUBSTAT_VALUES[item.stat],
                item.roll_count,
            )
            for item in disc.substats
        )
        result.append(
            DriveDiscPreviewView(
                slot=int(disc.slot),
                set_id=str(disc.set_id),
                set_name=raw.name,
                main_stat=main,
                substats=substats,
                total_rolls=disc.total_roll_count,
                complete=disc.complete,
            )
        )
    return tuple(result)


def supported_character_registrations() -> (
    tuple[CharacterPresentationRegistration, ...]
):
    return tuple(_REGISTRATIONS.values())


def equipment_capabilities_for_definition(
    definition: CharacterCalculationDefinition,
) -> EquipmentOwnerCapabilities:
    """Resolve equipment damage scopes from a compiled character's actual moves."""

    registration = registration_for(definition.character_id)
    capabilities = registration.equipment_capabilities
    if definition.character_id == SOLDIER0_ANBY_ID:
        scopes = frozenset(
            EquipmentDamageScope(
                template.ref.element,
                template.ref.skill_group,
                template.ref.damage_tags,
            )
            for template in definition.damage_event_templates
            if template.ref.element is not None
        )
        return replace(
            capabilities,
            possible_elements=frozenset(item.element for item in scopes),
            skill_groups=frozenset(
                item.skill_group for item in scopes if item.skill_group is not None
            ),
            damage_tags=frozenset(
                tag for item in scopes for tag in item.damage_tags
            ),
            damage_scopes=scopes,
        )
    if definition.character_id != REMIELLE_ID or not capabilities.damage_scopes:
        return capabilities
    flow_elements = frozenset(
        entry.main_damage_event.element
        for entry in definition.move_entries
        if entry.main_damage_event.element is not None
    )
    if not flow_elements:
        return capabilities
    return replace(
        capabilities,
        possible_elements=flow_elements,
        damage_scopes=frozenset(
            replace(scope, element=element)
            for scope in capabilities.damage_scopes
            for element in flow_elements
        ),
    )


def equipment_capabilities_for_scene(
    character_id: str | CharacterId,
    team_character_ids: Sequence[str | CharacterId],
    formation_character_ids: Sequence[str | CharacterId] | None = None,
) -> EquipmentOwnerCapabilities:
    owner = CharacterId(str(character_id))
    registration = registration_for(owner)
    if owner != REMIELLE_ID:
        return registration.equipment_capabilities
    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids)
    values: dict[str, Any] = {"core_level": 7, "cinema_level": 0}
    if formation_character_ids is not None:
        values["formation_character_ids"] = tuple(
            str(item) for item in formation_character_ids
        )
    definition = compile_registered_definition(
        owner,
        values,
        team_ids,
        strict=False,
    )
    return equipment_capabilities_for_definition(definition)


def registration_for(
    character_id: str | CharacterId,
) -> CharacterPresentationRegistration:
    try:
        return _REGISTRATIONS[CharacterId(str(character_id))]
    except KeyError as exc:
        raise ValueError(f"unsupported character_id: {character_id}") from exc


def compile_registered_definition(
    character_id: str | CharacterId,
    values: Mapping[str, Any],
    team_character_ids: Sequence[str | CharacterId],
    *,
    strict: bool = True,
) -> CharacterCalculationDefinition:
    registration = registration_for(character_id)
    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids)
    if any(item not in _REGISTRATIONS for item in team_ids):
        raise ValueError("team contains an unsupported character")
    return registration.compile_definition(values, team_ids, strict)


def effective_character_damage_element(
    definition: CharacterCalculationDefinition,
) -> Element:
    """Return a character's current element without inferring it from one move."""

    if definition.character_id == REMIELLE_ID:
        elements = tuple(
            entry.main_damage_event.element
            for entry in definition.move_entries
            if entry.main_damage_event.element is not None
        )
        if elements and all(item is elements[0] for item in elements):
            return elements[0]
    return definition.base_element


def element_enables_frostbite_crit_damage(element: Element) -> bool:
    return element in FROSTBITE_ELIGIBLE_ELEMENTS


def config_fields_for(
    character_id: str | CharacterId,
    values: Mapping[str, Any],
    team_character_ids: Sequence[str | CharacterId],
) -> tuple[CompileConfigFieldView, ...]:
    registration = registration_for(character_id)
    return registration.config_fields(
        values,
        tuple(CharacterId(str(item)) for item in team_character_ids),
    )


def normalize_weathering(values):
    """Read old saved condition keys without duplicating an enemy state."""
    result = dict(values)
    legacy = (
        "condition:velina:enemy-wind-weathered",
        "condition:character:1621:winded",
        "condition:character:1631:winded",
    )
    for element, condition in CURRENT_INFUSION.items():
        old = f"condition:character:1621:current-{element.value}"
        if old in result:
            result.setdefault(condition.condition_id, result.pop(old))
    previous = [result.pop(key) for key in legacy if key in result]
    if any(v is not None and not isinstance(v, bool) for v in previous):
        raise ValueError("wind weathering condition must be boolean or null")
    if previous:
        result.setdefault(WIND_WEATHERED.condition_id, any(previous))
    return result


def build_registered_editor_view(
    character_id: str | CharacterId,
    config_values: Mapping[str, Any],
    team_character_ids: Sequence[str | CharacterId],
    condition_values: Mapping[str, bool | None] | None = None,
    *,
    primary_character_id: str | CharacterId | None = None,
):
    """Compile and build an editor view without putting role semantics in HTTP."""

    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids)
    primary = CharacterId(
        str(primary_character_id)
        if primary_character_id is not None
        else str(team_ids[0] if team_ids else character_id)
    )
    if primary not in team_ids:
        raise ValueError("primary_character_id must be in team_character_ids")
    definition = compile_registered_definition(
        character_id,
        config_values,
        team_ids,
        strict=False,
    )
    if CharacterId(str(character_id)) == primary:
        primary_element = effective_character_damage_element(definition)
        team_elements = [
            registration_for(member).base_element
            for member in team_ids
            if member != primary
        ]
        if (
            any(
                element_enables_frostbite_crit_damage(element)
                for element in team_elements
            )
            or element_enables_frostbite_crit_damage(primary_element)
        ):
            frostbite_condition, frostbite_rule = frostbite_crit_damage_controls(
                primary,
                primary_element,
            )
            definition = replace(
                definition,
                rule_items=(*definition.rule_items, frostbite_rule),
                scenario_conditions=(
                    *definition.scenario_conditions,
                    frostbite_condition,
                ),
            )
    if condition_values is not None and not isinstance(condition_values, Mapping):
        raise ValueError("condition_values must be an object")
    selected = normalize_weathering(condition_values or {})
    if definition.character_id == REMIELLE_ID:
        selected = phase_damage_defaults(selected)
    scenario_conditions = tuple(
        (
            condition
            if condition.resolution.value == "static"
            else replace(
                condition,
                value=selected.get(str(condition.condition_id), condition.value),
            )
        )
        for condition in definition.scenario_conditions
    )
    scenario = CalculationScenario(
        scenario_id="preview",
        current_operator=CharacterId(str(character_id)),
        conditions=scenario_conditions,
        parameters=definition.scenario_parameters,
    )
    from .assembler import build_character_editor_view

    view = build_character_editor_view(
        definition,
        scenario=scenario,
        team_character_ids=team_ids,
        compile_config_fields=config_fields_for(
            character_id,
            config_values,
            team_ids,
        ),
    )
    if definition.character_id == VIVIAN_ID:
        view = replace(
            view,
            moves=(
                *view.moves,
                MoveView(
                    entry_id=VIVIAN_DISCHARGE_SELECTION_ENTRY_ID,
                    move_id=None,
                    label="异放（薇薇安当前面板）",
                    damage_type="disorder",
                    element="ether",
                    skill_group=None,
                    damage_tags=(),
                    multiplier_relation="complete",
                    variants=(
                        MoveVariantView(
                            variant_id="variant:character:1331:discharge-current-panel",
                            label="来源异放倍率",
                            parameter_name="当前面板来源",
                            multiplier=None,
                            condition_ids=(),
                            repeat_count=None,
                            repeat_count_parameter_id=None,
                            parameter_value_id=None,
                        ),
                    ),
                    condition_ids=(),
                    diagnostics=(),
                ),
            ),
        )
    return view


def build_registered_wengine_editor_view(
    wengine_id: str,
    equipped_character_id: str | CharacterId,
    team_character_ids: Sequence[str | CharacterId] = (),
    *,
    level: int = 60,
    refinement: int = 1,
    condition_context: Mapping[str, bool | None] | None = None,
    condition_values: Mapping[str, bool | None] | None = None,
    formation_character_ids: Sequence[str | CharacterId] | None = None,
):
    """Build an editor view for a concrete W-Engine/owner instance."""

    owner = CharacterId(str(equipped_character_id))
    registration = registration_for(owner)
    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids) or (owner,)
    if owner not in team_ids:
        raise ValueError("equipped W-Engine owner must be in team_character_ids")
    if len(set(team_ids)) != len(team_ids):
        raise ValueError("team_character_ids must be unique")
    if condition_context is not None and condition_values is not None:
        if dict(condition_context) != dict(condition_values):
            raise ValueError("condition_context and condition_values disagree")
    supplied_context = (
        condition_context if condition_context is not None else condition_values
    )
    if supplied_context is None:
        raw_values: Mapping[str, bool | None] = {}
    elif not isinstance(supplied_context, Mapping):
        raise ValueError("condition_values must be an object")
    else:
        raw_values = supplied_context
    resolution = compile_wengine(
        WEngineBuildInput(
            WEngineId(str(wengine_id)),
            owner,
            level=level,
            refinement=refinement,
        ),
        owner_capabilities=equipment_capabilities_for_scene(
            owner,
            team_ids,
            formation_character_ids,
        ),
    )
    known_conditions = {item.condition_id for item in resolution.scenario_conditions}
    selected_values = {
        str(condition_id): value
        for condition_id, value in raw_values.items()
        if str(condition_id) in {str(item) for item in known_conditions}
    }
    if any(
        value is not None and not isinstance(value, bool)
        for value in raw_values.values()
    ):
        raise ValueError("W-Engine scenario conditions must be boolean or null")
    conditions = tuple(
        (
            condition
            if condition.resolution.value == "static"
            else replace(
                condition,
                value=selected_values.get(str(condition.condition_id), condition.value),
            )
        )
        for condition in resolution.scenario_conditions
    )
    scenario = CalculationScenario(
        scenario_id="wengine-preview",
        current_operator=owner,
        conditions=conditions,
    )
    from .assembler import build_wengine_editor_view

    return build_wengine_editor_view(
        resolution,
        scenario=scenario,
        team_character_ids=team_ids,
        condition_context=raw_values,
    )


def build_registered_drive_disc_editor_view(
    equipped_character_id: str | CharacterId,
    discs: Sequence[Mapping[str, object]],
    *,
    team_character_ids: Sequence[str | CharacterId] = (),
    current_operator: str | CharacterId | None = None,
    condition_context: Mapping[str, bool | None] | None = None,
    formation_character_ids: Sequence[str | CharacterId] | None = None,
):
    """Build an owner-qualified editor view for one six-slot configuration."""

    owner = CharacterId(str(equipped_character_id))
    operator = owner if current_operator is None else CharacterId(str(current_operator))
    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids) or (owner,)
    if owner not in team_ids or len(set(team_ids)) != len(team_ids):
        raise ValueError("Drive Disc owner must belong to a unique active team")
    if operator not in team_ids:
        raise ValueError("current_operator must belong to the active team")
    parsed = _parse_drive_disc_inputs(discs)
    resolution = compile_drive_discs(
        DriveDiscBuildInput(owner, parsed),
        current_operator=operator,
        owner_capabilities=equipment_capabilities_for_scene(
            owner,
            team_ids,
            formation_character_ids,
        ),
    )
    raw_context = dict(condition_context or {})
    if any(
        value is not None and not isinstance(value, bool)
        for value in raw_context.values()
    ):
        raise ValueError("Drive Disc scenario conditions must be boolean or null")
    conditions = tuple(
        (
            replace(
                item,
                value=raw_context.get(str(item.condition_id), item.value),
            )
            if item.resolution.value == "user-selected"
            else item
        )
        for item in resolution.scenario_conditions
    )
    scenario = CalculationScenario(
        scenario_id="drive-disc-preview",
        current_operator=operator,
        conditions=conditions,
    )
    from .assembler import build_drive_disc_editor_view

    return build_drive_disc_editor_view(
        resolution,
        scenario=scenario,
        team_character_ids=team_ids,
        condition_context=raw_context,
    )


def build_registered_build_preview(
    character_id: str | CharacterId,
    *,
    team_character_ids: Sequence[str | CharacterId] = (),
    formation_character_ids: Sequence[str | CharacterId] | None = None,
    level: int = 60,
    wengine_id: str | None = None,
    wengine_level: int = 60,
    wengine_refinement: int = 1,
    discs: Sequence[Mapping[str, object]] = (),
    initial_crit_enabled: bool = True,
):
    """Assemble one live equipment panel through the production pipeline.

    This is deliberately the only presentation entry point that knows how a
    character, W-Engine, and partial Drive Disc input become a panel.  It
    never executes combat rules: conditional rule items are returned by the
    existing equipment editor endpoints and remain separate from this static
    panel preview.
    """

    owner = CharacterId(str(character_id))
    registration = registration_for(owner)
    team_ids = tuple(CharacterId(str(item)) for item in team_character_ids) or (owner,)
    base_stats = character_base_stats(owner, level=level)
    contributions: list[BuildStatContribution] = []
    contributions.extend(character_base_stat_contributions(owner))
    diagnostics = []
    if wengine_id:
        wengine = compile_wengine(
            WEngineBuildInput(
                WEngineId(str(wengine_id)),
                owner,
                level=int(wengine_level),
                refinement=int(wengine_refinement),
            ),
            owner_capabilities=equipment_capabilities_for_scene(
                owner,
                team_ids,
                formation_character_ids,
            ),
        )
        contributions.extend(wengine.contributions)
        diagnostics.extend(wengine.diagnostics)

    parsed_discs = _parse_drive_disc_inputs(discs)
    drive_resolution = compile_drive_discs(
        DriveDiscBuildInput(owner, parsed_discs),
        owner_capabilities=equipment_capabilities_for_scene(
            owner,
            team_ids,
            formation_character_ids,
        ),
    )
    contributions.extend(drive_resolution.contributions)
    diagnostics.extend(drive_resolution.diagnostics)

    assembled = assemble_build(
        CharacterBuildDefinition(
            character_id=owner,
            level=level,
            mode=BuildMode.EQUIPMENT_BUILD,
            base_stats=base_stats,
            contributions=tuple(contributions),
            initial_crit_conversion=initial_crit_conversion(owner) if initial_crit_enabled else 0.0,
        ),
    )
    diagnostics.extend(assembled.diagnostics)
    diagnostic_views = tuple(
        diagnostic_view(item) for item in dict.fromkeys(diagnostics)
    )
    display_name = registration.catalog.display_name
    base_stats = assembled.base_stats
    base_snapshot = panel_snapshot_view(CharacterSnapshot(owner, level, base_stats))
    current_snapshot = panel_snapshot_view(assembled.character_snapshot)
    out_of_combat_stats = dict(current_snapshot.stats)
    if registration.role is CharacterRole.RUPTURE:
        out_of_combat_stats["penetration_force"] = out_of_combat_penetration_force(
            assembled.character_snapshot
        )
    provenance = (
        *_base_provenance(owner, display_name, base_stats),
        *(build_contribution_view(item) for item in assembled.provenance),
    )
    complete = (
        assembled.complete
        and drive_resolution.complete
        and not any(item.blocking for item in diagnostics)
    )
    return BuildPreviewView(
        schema_version=SCHEMA_VERSION,
        character_id=str(owner),
        display_name=display_name,
        level=level,
        build_mode=BuildMode.EQUIPMENT_BUILD.value,
        base_stats=base_snapshot.stats,
        out_of_combat_stats=out_of_combat_stats,
        stat_breakdown=out_of_combat_stat_breakdown(assembled),
        provenance=provenance,
        drive_discs=_drive_disc_preview_views(drive_resolution),
        set_counts=tuple(
            {"set_id": str(set_id), "count": count}
            for set_id, count in drive_resolution.set_counts
        ),
        diagnostics=diagnostic_views,
        complete=complete,
    )


def _parse_drive_disc_inputs(
    raw_value: Sequence[Mapping[str, object]],
) -> tuple[EquippedDriveDisc, ...]:
    parsed = []
    for raw in raw_value:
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
                    int(str(item.get("roll_count", 0))),
                )
            )
        raw_main_stat = raw.get("main_stat")
        main_stat = (
            None
            if raw_main_stat is None or str(raw_main_stat) == ""
            else DriveDiscStatKey(str(raw_main_stat))
        )
        parsed.append(
            EquippedDriveDisc(
                slot=DriveDiscSlot(int(str(raw.get("slot", 0)))),
                set_id=stable_set_id(
                    str(raw.get("set_id", "")).removeprefix("drive-disc:")
                ),
                main_stat=main_stat,
                substats=tuple(substats),
            )
        )
    return tuple(parsed)


__all__ = [
    "CharacterPresentationRegistration",
    "compile_registered_definition",
    "config_fields_for",
    "build_registered_editor_view",
    "build_registered_drive_disc_editor_view",
    "build_registered_build_preview",
    "build_registered_wengine_editor_view",
    "registration_for",
    "supported_character_registrations",
    "equipment_capabilities_for_definition",
    "equipment_capabilities_for_scene",
]
