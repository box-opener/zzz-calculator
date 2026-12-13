import { useEffect, useMemo, useReducer, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import { version as frontendVersion } from "../package.json";
import DriveDiscCard from "./components/DriveDiscCard";
import DriveDiscTile from "./components/DriveDiscTile";
import ModalFrame from "./components/ModalFrame";
import { withSignatureDefaults } from "./state/signatureDefaults";
import { editedTeamCharacter } from "./state/workbench";
import PanelStatBreakdown, { type PanelStatBreakdownValue } from "./components/PanelStatBreakdown";
import DamageRegions from "./components/DamageRegions";
import EventTraceDetails, { type EventTraceEnvelope } from "./components/EventTraceDetails";
import NumberField from "./components/NumberField";
import WEnginePicker from "./components/WEnginePicker";
import PortraitChoice from "./components/PortraitChoice";
import MiyoushePanel from "./components/MiyoushePanel";
import EffectiveStatsPanel from './components/EffectiveStatsPanel';
import EndgamePanel from './components/EndgamePanel';
import {type TargetMode,type EndgameSelection,type EndgameEditor,type EnemyOverrides} from './state/endgame';
import SubstatGainPanel, {type CharacterStatGains} from './components/SubstatGainPanel';
import {defaultEffectiveStats, miyousheEffectiveStats, readEffectivePreferences, EFFECTIVE_STATS_STORAGE_KEY} from './state/effectiveStats';
import {enemyDefenseAtLevel, enemyStunVulnerabilityBonus, type EnemyCatalog, type EnemyVariant} from './state/enemyCatalog';
import { miyousheEffectiveStatCount, type MiyousheCharacter } from "./state/miyousheProfiles";
import {
  canAddToTeamSlot,
  calculationTeamOrder,
  createTeamState,
  isCurrentCalculationResponse,
  teamReducer,
  type CalculationGeneration,
  type TeamAction,
} from "./state/teamReducer";
import {
  conditionValuesForViews,
  conditionCheckboxChecked,
  matchingMoveVariantIndexes,
  projectMoveOptions,
  reconcileEditorState,
  refreshConditionDefault,
  resolveAuthoritativeConditionContext,
  selectMoveVariantConditions,
  stackValueForDisplay,
  type EditorState,
  type MoveVariantProjection,
} from "./state/editorState";
import {
  addDriveDiscSubstat,
  removeDriveDiscSubstat,
  replaceDriveDiscSubstat,
  selectDriveDiscSetValue,
  updateDriveDiscMainValue,
  updateDriveDiscSubstatRollCount,
  type DriveDiscConfig,
  type DriveDiscStatOption,
  type DriveDiscSubstat,
} from "./state/driveDiscState";
import {
  formatBuildContributionValue,
  formatDriveStatValue,
  formatPreviewRatio,
} from "./state/buildPreview";
import {
  characterConfigFilename,
  createCharacterConfig,
  parseCharacterConfig,
  serializeCharacterConfig,
  type CharacterConfig,
} from "./state/equipmentConfig";
import { filterCharacterCatalog, isCharacterSelectable, togglePortrait } from "./state/characterLibrary";
import { aggregateEditorViews } from "./state/editorAggregation";
import { draftValue, readDraft, saveDraft, WEATHERED } from "./state/sessionDraft";
import { calculationNodeLabel, formatMultiplierPercent, ruleModifierSummary, cleanRuleText, traceName, type RuleModifier } from "./state/calculationDisplay";
import {
  disorderDurationControl,
  disorderDurationExtraRuleId,
  isDisorderDurationParameter,
  retainKnownParameterIds,
} from "./state/disorderDuration";
import {
  defaultRemielleSourceSlots as remielleDefaultSourceSlots,
  remielleOrdinarySourceOptions as buildRemielleOrdinarySourceOptions,
  serializeRemielleSourceSlots,
} from "./state/remielleSourceSlots";
import {
  selectedYanagiAnomalySource,
  yanagiAnomalySourceOptions,
} from "./state/yanagiAnomalySource";
import {
  burniceAnomalySourceOptions,
  selectedBurniceAnomalySource,
} from "./state/burniceAnomalySource";

type Character = {
  character_id: string;
  display_name: string;
  code_name: string;
  rarity: string;
  element: string;
  specialty: string;
  image_path: string;
  image_object_position: string;
  faction: string;
};

type WEngine = {
  wengine_id: string;
  display_name: string;
  rarity: string;
  specialty: string;
  icon_key: string;
  signature_character_id: string | null;
};

type DriveDiscSet = {
  set_id: string;
  display_name: string;
  icon_path: string;
  two_piece_text: string;
  four_piece_text: string;
  two_piece_disposition: string;
  four_piece_disposition: string;
  ignored_two_piece_reason: string | null;
  ignored_four_piece_reason: string | null;
};


type Condition = {
  condition_id: string;
  label: string;
  resolution: string;
  value: boolean | null;
  editable: boolean;
};

type Parameter = {
  parameter_id: string;
  label: string;
  resolution: string;
  value: number | null;
  minimum: number;
  maximum: number | null;
  original_text: string;
};

type CompileField = {
  field_id: string;
  label: string;
  field_type: "integer" | "boolean" | "select" | "slider";
  value: boolean | number | string;
  minimum: number | null;
  maximum: number | null;
  editable: boolean;
  options: string[];
  help_text: string | null;
};

type Rule = {
  original_text: string;
  modifiers: RuleModifier[];
  rule_id: string;
  label: string;
  source_label: string;
  source_type?: string;
  eligibility?: string;
  availability: string;
  enabled_by_default: boolean;
  toggleable: boolean;
  condition_ids: string[];
  condition_not_ids: string[];
  stack: { default: number | null; minimum: number | null; maximum: number | null };
};

type Move = {
  entry_id: string;
  label: string;
  damage_type: string;
  element: string | null;
  skill_group: string | null;
  damage_tags: string[];
  multiplier_relation: string;
  variants: { variant_id: string; label: string; multiplier: number | null; repeat_count: number | null; condition_ids: string[]; repeat_count_parameter_id: string | null; parameter_value_id: string | null }[];
};

type EditorView = {
  character_id: string;
  display_name: string;
  effective_damage_element?: string | null;
  luminance_source_elements?: string[];
  anomaly_source_elements?: string[];
  reviewed_anomaly_source_elements?: string[];
  moves: Move[];
  rule_items: Rule[];
  scenario_conditions: Condition[];
  scenario_parameters: Parameter[];
  compile_config_fields: CompileField[];
  scenario_trigger_inputs: {
    input_id: string;
    label: string;
    actor_options: string[];
    selected_actor: string | null;
    rule_item_id?: string | null;
  }[];
};

type WEngineEditorView = {
  schema_version: string;
  wengine_id: string;
  equipped_character_id: string;
  display_name: string;
  rarity: string;
  specialty: string;
  rule_items: Rule[];
  scenario_conditions: Condition[];
  scenario_parameters: Parameter[];
  scenario_trigger_inputs: {
    input_id: string;
    label: string;
    actor_options: string[];
    selected_actor: string | null;
    rule_item_id?: string | null;
  }[];
  diagnostics: { diagnostic_id: string; message: string; blocking: boolean }[];
};

type DriveDiscEditorView = {
  schema_version: string;
  equipped_character_id: string;
  set_counts: { set_id: string; count: number }[];
  slot_schemas: { slot: number; main_stat_options: DriveDiscStatOption[] }[];
  substat_options: DriveDiscStatOption[];
  rule_items: Rule[];
  scenario_conditions: Condition[];
  scenario_trigger_inputs: {
    input_id: string;
    label: string;
    actor_options: string[];
    selected_actor: string | null;
    rule_item_id?: string | null;
  }[];
  diagnostics: { diagnostic_id: string; message: string; blocking: boolean }[];
};

type BuildPreviewStat = number | null | Record<string, number | null>;

type BuildPreviewContribution = {
  character_id: string;
  contribution_id: string;
  source_id: string;
  source_type: string;
  source_label: string;
  stat: string;
  layer: string;
  value: number | null;
  element: string | null;
  unresolved: string | null;
};

type DriveDiscStatPreview = {
  stat_key: string;
  label: string;
  value_per_roll: number;
  display_value_per_roll: string;
  roll_count: number;
  total_value: number;
  display_total_value: string;
};

type BuildPreviewDisc = {
  slot: number;
  set_id: string;
  set_name: string;
  main_stat: DriveDiscStatPreview | null;
  substats: DriveDiscStatPreview[];
  total_rolls: number;
  complete: boolean;
};

type BuildPreview = {
  schema_version: string;
  character_id: string;
  display_name: string;
  level: number;
  build_mode: "equipment-build";
  base_stats: Record<string, BuildPreviewStat>;
  out_of_combat_stats: Record<string, BuildPreviewStat>;
  stat_breakdown: Record<string, PanelStatBreakdownValue>;
  provenance: BuildPreviewContribution[];
  drive_discs: BuildPreviewDisc[];
  set_counts: { set_id: string; count: number }[];
  diagnostics: { diagnostic_id: string; message: string; blocking: boolean }[];
  complete: boolean;
};

type AnomalyStrengthFactorView = {
  factor: string;
  value: number | null;
  source_id: string | null;
  source_label: string | null;
  owner_character_id: string | null;
  unresolved: string | null;
};

type AnomalyEffectStrengthTraceView = {
  character_id: string;
  level: number | null;
  level_coefficient: number | null;
  anomaly_proficiency: number | null;
  anomaly_proficiency_factor: number | null;
  attack: number | null;
  element_bonus: number | null;
  normal_bonus: number | null;
  mutation: number | null;
  final_strength: number | null;
  element: string | null;
  factors: AnomalyStrengthFactorView[];
  unresolved: string | null;
  contributor_traces: { contributor_character_id: string; actual_written_buildup: number; trace: AnomalyEffectStrengthTraceView }[];
};

type CalculationDiagnostic = {
  diagnostic_id?: string;
  kind?: string;
  message: string;
  blocking: boolean;
  original_text?: string | null;
  candidates?: string[];
  details_only?: boolean;
};

type CalculationEventMode = {
  ember_gain?: number | null;
  value: number | null;
  known_value: number | null;
  status: string;
  diagnostics: CalculationDiagnostic[];
  calculation_breakdown: { node: string; value: number | null; read_rule: string }[];
  anomaly_effect_strength_trace?: AnomalyEffectStrengthTraceView | null;
  anomaly_record_id?: string | null;
};

type CalculationEvent = {
  dealer_id?:string|null;
  semantic_id: string;
  label: string;
  damage_type: string;
  damage_subtype: string | null;
  element?: string | null;
  repeat_count: number;
  crit_capability?: string;
  display_modes?: string[];
  modes: Record<string, CalculationEventMode>;
  common_application_trace: EventTraceEnvelope | null;
};

type SkillPreview = {
  rules: string[]; conditions: string[]; parameters: string[]; controls: string[];
  conversions: Record<string, number>;
};

type CalculationView = {
  turbulence_candidates?: { trigger_id: string; semantic_id: string; selected: boolean; value: number|null; multiplier: number|null }[];
  scenario_provenance?:EndgameEditor['provenance'];
  substat_gains?: CharacterStatGains[];
  move_entry_id: string;
  display_modes?: string[];
  events: CalculationEvent[];
  totals: Record<string, { value: number | null; ember_gain?:number|null; complete: boolean; diagnostics: { message: string }[] }>;
  diagnostics: CalculationDiagnostic[];
  resolved_character_snapshots: { character_id: string; stats: Record<string, number | null | Record<string, number | null>> }[];
  panel_traces: { recipient_character_id: string; effect_id: string; source_label: string | null; source_type: string | null; resolved_value: number; modifier_path: string }[];
  build_provenance: { character_id: string; contribution_id: string; source_id: string; source_type: string; source_label: string; stat: string; layer: string; value: number | null; element: string | null; unresolved: string | null }[];
  panel_source_results?: {
    source_character_id: string;
    source_character_name: string;
    element: string;
    events: CalculationEvent[];
    totals: CalculationView["totals"];
    diagnostics: CalculationDiagnostic[];
  }[];
};

const PHASE_SHIFT = "condition:remielle:phase-shift-active";
const PHASE_DAMAGE = "condition:remielle:phase-shift-damage-active";
const VIVIAN_ID = "character:1331";
const VIVIAN_DISCHARGE_ENTRY_ID = "move-entry:character:1331:discharge-current-panel";
const VIVIAN_PROPHECY_TICK_ENTRY_ID = "move-entry:character:1331:core-prophecy-tick";
const VIVIAN_PROPHECY_TICK_PARAMETER_ID = "parameter:vivian:prophecy-tick-count";
const ENEMY_RESISTANCE_FIELDS = [
  { element: "physical", label: "物理抗性" },
  { element: "fire", label: "火抗性" },
  { element: "ice", label: "冰抗性" },
  { element: "electric", label: "电抗性" },
  { element: "ether", label: "以太抗性" },
  { element: "wind", label: "风抗性" },
  { element: "luminance", label: "流明抗性" },
] as const;
type EnemyResistanceElement = typeof ENEMY_RESISTANCE_FIELDS[number]["element"];
const INITIAL_ENEMY_RESISTANCES: Record<EnemyResistanceElement, number> = {
  physical: 0,
  fire: 0,
  ice: 0,
  electric: 0,
  ether: 0,
  wind: 0,
  luminance: 0,
};

async function jsonRequest<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.diagnostics?.[0]?.message ?? `request failed: ${response.status}`);
  return payload as T;
}

function App() {
  const [characters, setCharacters] = useState<Character[]>([]);
  const [wengines, setWengines] = useState<WEngine[]>([]);
  const [driveDiscSets, setDriveDiscSets] = useState<DriveDiscSet[]>([]);
  const [draft] = useState(readDraft);
  const [draftFailed, setDraftFailed] = useState(false);
  const [teamState, dispatchTeam] = useReducer(teamReducer, draftValue(draft, "teamState", createTeamState([])));
  const [prismSource, setPrismSource] = useState(draftValue(draft, "prismSource", ""));
  const [showEmber,setShowEmber] = useState(draftValue(draft,"showEmber",true));
  const [windMode, setWindMode] = useState(draftValue(draft, "windMode", "auto"));
  const [windSeconds, setWindSeconds] = useState(draftValue(draft, "windSeconds", 5));
  const [windHalfTick, setWindHalfTick] = useState(draftValue(draft, "windHalfTick", ""));
  const { teamCharacterIds, currentOperatorId } = teamState;
  const [editorViews, setEditorViews] = useState<Record<string, EditorView | null>>({});
  const [wengineViews, setWengineViews] = useState<Record<string, WEngineEditorView | null>>({});
  const [driveDiscViews, setDriveDiscViews] = useState<Record<string, DriveDiscEditorView | null>>({});
  const [moveEntryId, setMoveEntryId] = useState(draftValue(draft,"moveEntryId", ""));
  const [configs, setConfigs] = useState<Record<string, Record<string, unknown>>>(draftValue(draft,"configs", {}));
  const [remielleSourceSlotOverrides, setRemielleSourceSlotOverrides] = useState<string[] | null>(Array.isArray(draft.remielleSourceSlotOverrides) ? draft.remielleSourceSlotOverrides as string[] : null);
  const [yanagiPolarSourceKey, setYanagiPolarSourceKey] = useState<string | null>(draftValue(draft,"yanagiPolarSourceKey", "") || null);
  const [burniceAnomalySourceKey, setBurniceAnomalySourceKey] = useState<string | null>(draftValue(draft,"burniceAnomalySourceKey", "") || null);
  const [graceAnomalySourceKey, setGraceAnomalySourceKey] = useState<string | null>(draftValue(draft,"graceAnomalySourceKey", "") || null);
  const [dischargeAnomalySourceKey, setDischargeAnomalySourceKey] = useState<string | null>(draftValue(draft,"dischargeAnomalySourceKey", "") || null);
  const [conditionValues, setConditionValues] = useState<Record<string, boolean | null>>(draftValue(draft,"conditionValues", {}));
  const [parameterValues, setParameterValues] = useState<Record<string, number | null>>(draftValue(draft,"parameterValues", {}));
  const latestParameters = useRef(parameterValues);
  latestParameters.current = parameterValues;
  const [explicitParameterIds, setExplicitParameterIds] = useState<Set<string>>(new Set(draftValue<string[]>(draft,"explicitParameterIds", [])));
  const conditionValuesRef = useRef<Record<string, boolean | null>>(conditionValues);
  const explicitConditionValuesRef = useRef<Record<string, boolean | null>>(draftValue(draft,"explicitConditions", {}));
  const [enabledRules, setEnabledRules] = useState<Set<string>>(new Set(draftValue<string[]>(draft,"enabledRules", [])));
  const [disabledRules, setDisabledRules] = useState<Set<string>>(new Set(draftValue<string[]>(draft,"disabledRules", [])));
  const [triggerActors, setTriggerActors] = useState<Record<string, string>>(draftValue(draft,"triggerActors", {}));
  const [stacks, setStacks] = useState<Record<string, number>>(draftValue(draft,"stacks", {}));
  const [characterLevels, setCharacterLevels] = useState<Record<string, number>>(draftValue(draft,"characterLevels", {}));
  const initializedEquipment = useRef(new Set(draftValue<string[]>(draft,"initializedEquipment", [])));
  const [wengineSelections, setWengineSelections] = useState<Record<string, { id: string; level: number; refinement: number }>>(draftValue(draft,"wengineSelections", {}));
  const [driveDiscSelections, setDriveDiscSelections] = useState<Record<string, DriveDiscConfig[]>>(draftValue(draft,"driveDiscSelections", {}));
  const [buildPreviews, setBuildPreviews] = useState<Record<string, BuildPreview | null>>({});
  const [enemyLevel, setEnemyLevel] = useState(draftValue(draft,"enemyLevel", 70));
  const [targetMode,setTargetMode]=useState<TargetMode>(draftValue(draft,"targetMode", 'normal'));
  const [endgameSelection,setEndgameSelection]=useState<EndgameSelection|null>(null);
  const [endgameEditor,setEndgameEditor]=useState<EndgameEditor|null>(null);
  const endgameTargetKey=useRef('');
  const [enemyCatalog, setEnemyCatalog] = useState<EnemyCatalog | null>(null);
  const [enemyId, setEnemyId] = useState(draftValue(draft,"enemyId", 'enemy:300021'));
  const [enemyVariantId, setEnemyVariantId] = useState(draftValue(draft,"enemyVariantId", '11051'));
  const [enemyQuery, setEnemyQuery] = useState('');
  const [enemyDefenseAutomatic, setEnemyDefenseAutomatic] = useState(draftValue(draft,"enemyDefenseAutomatic", true));
  const [manualResistanceElements, setManualResistanceElements] = useState<string[]>(draftValue(draft,"manualResistanceElements", []));
  const [manualEnemyFields,setManualEnemyFields]=useState<string[]>(draftValue(draft,"manualEnemyFields", []));
  const [enemyDamageReduction, setEnemyDamageReduction] = useState(draftValue(draft,"enemyDamageReduction", 0));
  const [enemyIsStunned, setEnemyIsStunned] = useState(draftValue(draft,"enemyIsStunned", false));
  const [enemyDefense, setEnemyDefense] = useState(draftValue(draft,"enemyDefense", 857));
  const [enemyResistances, setEnemyResistances] = useState(draftValue(draft,"enemyResistances", INITIAL_ENEMY_RESISTANCES));
  const [stunVulnerability, setStunVulnerability] = useState(draftValue(draft,"stunVulnerability", 0.5));
  const [rulePreview,setRulePreview] = useState<{move:string; data:SkillPreview} | null>(null);
  const [previewIssue,setPreviewIssue] = useState("");
  const [calculation, setCalculation] = useState<CalculationView | null>(null);
  const [calculatedFingerprint, setCalculatedFingerprint] = useState('');
  const [calculationContext,setCalculationContext]=useState<{operator:string;target:string;time:string}|null>(null);
  const [loading, setLoading] = useState(true);
  const [calculating, setCalculating] = useState(false);
  const [diagnostics, setDiagnostics] = useState<string[]>([]);
  const [equipmentFeedback, setEquipmentFeedback] = useState<Record<string, { kind: "success" | "error"; message: string }>>({});
  const [collapsedEquipment, setCollapsedEquipment] = useState<Record<string, boolean>>({});
  const [miyousheBuilds, setMiyousheBuilds] = useState<Record<string, { count: number | null; stats:string[]|null }>>(draftValue(draft,"miyousheBuilds", {}));
  const [effectiveOverrides, setEffectiveOverrides] = useState<Record<string,string[]>>(readEffectivePreferences);
  const [workbenchTab, setWorkbenchTab] = useState<'equipment'|'target'|'rules'>(draftValue(draft,"workbenchTab", 'equipment'));
  const [mobilePage, setMobilePage] = useState<'team'|'equipment'|'target'|'rules'|'results'>(draftValue(draft,"mobilePage", 'equipment'));
  const [editedCharacterId, setEditedCharacterId] = useState<string|null>(draftValue(draft,"editedCharacterId", "") || null);
  const [importDialogOpen, setImportDialogOpen] = useState(false);
  const [activeDisc, setActiveDisc] = useState<{owner:string;slot:number}|null>(null);
  const [activeEvent, setActiveEvent] = useState<string|null>(null);
  const [resultDetail, setResultDetail] = useState<'panels'|'snapshots'|'diagnostics'|'build'|null>(null);
  const [helpOpen, setHelpOpen] = useState(false);
  const [libraryOpen, setLibraryOpen] = useState(false);
  const [pickerSlots, setPickerSlots] = useState<string[]>(["","",""]);
  const [librarySlot, setLibrarySlot] = useState<number | null>(null);
  const [libraryQuery, setLibraryQuery] = useState("");
  const [librarySpecialty, setLibrarySpecialty] = useState("");
  const [libraryElement, setLibraryElement] = useState("");
  const [libraryFaction, setLibraryFaction] = useState("");
  const editorGeneration = useRef(0);
  const editorAbortController = useRef<AbortController | null>(null);
  const equipmentImportInputRefs = useRef<Record<string, HTMLInputElement | null>>({});
  const dragSourceTeamSlot = useRef<number | null>(null);
  const dragOrigin = useRef<{ x: number; y: number } | null>(null);
  const dragMoved = useRef(false);
  const suppressTeamSlotClick = useRef(false);
  const [draggingTeamSlot, setDraggingTeamSlot] = useState<number | null>(null);
  const calculationGeneration = useRef(0);
  const selectedEnemy = enemyCatalog?.enemies.find(e=>e.enemy_id === enemyId);
  const selectedEnemyVariant = selectedEnemy?.variants.find(v=>v.variant_id === enemyVariantId);
  const targetResistanceSource=targetMode==='normal'?selectedEnemyVariant?.damage_resistance:endgameEditor?.defaults.damage_resistance;
  const applyEndgameEnemy=(enemy:EndgameEditor['enemy'],confirmed:string[]=[],fields:string[]=[])=>{
    setEnemyId(enemy.enemy_id);setEnemyVariantId(enemy.variant_id);setEnemyLevel(enemy.level);
    setEnemyDefense(enemy.initial_defense??0);setEnemyDefenseAutomatic(false);
    setEnemyResistances({...INITIAL_ENEMY_RESISTANCES,...enemy.damage_resistance});setManualResistanceElements(confirmed);
    setManualEnemyFields(fields);
    setStunVulnerability(enemy.stun_vulnerability_bonus??0);setEnemyDamageReduction(enemy.damage_reduction);setEnemyIsStunned(enemy.is_stunned);
    calculationGeneration.current+=1;setCalculating(false);setCalculation(null);
  };
  const changeEndgame=(selection:EndgameSelection|null,editor:EndgameEditor|null)=>{
    setEndgameSelection(selection);setEndgameEditor(editor);
    if(selection && editor){
      const key=JSON.stringify([selection.mode,selection.season_id,selection.stage_id,selection.room_id,selection.target_id,selection.enemy_overrides]);
      if(key!==endgameTargetKey.current){endgameTargetKey.current=key;applyEndgameEnemy(editor.enemy,Object.keys(selection.enemy_overrides?.damage_resistance??{}),Object.keys(selection.enemy_overrides??{}));}
    }
  };
  const endgameEnemyOverrides:EnemyOverrides={};
  if(endgameEditor){
    const base=endgameEditor.defaults;
    if(enemyLevel!==base.level)endgameEnemyOverrides.level=enemyLevel;
    if(enemyDefense!==base.initial_defense && (base.initial_defense!==null || manualEnemyFields.includes('initial_defense')))endgameEnemyOverrides.initial_defense=enemyDefense;
    if(stunVulnerability!==base.stun_vulnerability_bonus && (base.stun_vulnerability_bonus!==null || manualEnemyFields.includes('stun_vulnerability_bonus')))endgameEnemyOverrides.stun_vulnerability_bonus=stunVulnerability;
    if(enemyDamageReduction!==base.damage_reduction)endgameEnemyOverrides.damage_reduction=enemyDamageReduction;
    if(enemyIsStunned!==base.is_stunned)endgameEnemyOverrides.is_stunned=enemyIsStunned;
    const resistance=Object.fromEntries(Object.entries(enemyResistances).filter(([element,value])=>element in base.damage_resistance?value!==base.damage_resistance[element]:manualResistanceElements.includes(element)));
    if(Object.keys(resistance).length)endgameEnemyOverrides.damage_resistance=resistance;
  }
  const effectiveFor = (id:string) => effectiveOverrides[id] ?? miyousheBuilds[id]?.stats
    ?? defaultEffectiveStats(characters.find(c=>c.character_id===id)?.specialty);
  const applyEnemyDefaults = (variant:EnemyVariant, level=enemyLevel) => {
    setEnemyDefenseAutomatic(true);
    setEnemyDefense(enemyDefenseAtLevel(variant,level));
    setEnemyResistances({...INITIAL_ENEMY_RESISTANCES,...variant.damage_resistance});
    setManualResistanceElements([]);
    setStunVulnerability(enemyStunVulnerabilityBonus(variant));
    setEnemyDamageReduction(0);
    setEnemyIsStunned(false);
    calculationGeneration.current += 1;
    setCalculating(false); setCalculation(null);
  };
  const selectEnemy = (id:string) => {
    const enemy=enemyCatalog?.enemies.find(e=>e.enemy_id===id);
    const variant=enemy?.variants.find(v=>v.variant_id===enemy.default_variant_id) ?? enemy?.variants[0];
    if (!variant) return;
    setEnemyId(id); setEnemyVariantId(variant.variant_id); applyEnemyDefaults(variant);
  };
  useEffect(()=>{
    if (targetMode==='normal' && enemyDefenseAutomatic && selectedEnemyVariant) setEnemyDefense(enemyDefenseAtLevel(selectedEnemyVariant,enemyLevel));
  },[enemyLevel,enemyDefenseAutomatic,selectedEnemyVariant,targetMode]);
  useEffect(()=>{
    try {localStorage.setItem(EFFECTIVE_STATS_STORAGE_KEY,JSON.stringify(effectiveOverrides));} catch { /* The current edit remains usable if storage is unavailable. */ }
  },[effectiveOverrides]);

  const commitConditionValues = (next: Record<string, boolean | null>) => {
    conditionValuesRef.current = next;
    setConditionValues(next);
  };

  const teamIds = teamCharacterIds;
  // Keep the tab draft limited to editable workbench inputs. Account profiles,
  // login credentials and calculation responses have separate lifecycles.
  const draftSelection = useRef<EndgameSelection | null>((draft.endgameSelection as EndgameSelection) ?? null);
  useEffect(() => {
    if (targetMode === "normal") draftSelection.current = null;
    else if (endgameSelection && endgameEditor) draftSelection.current = { ...endgameSelection, enemy_overrides: endgameEnemyOverrides };
    const ok = saveDraft({
      teamState, showEmber, prismSource, windMode, windSeconds, windHalfTick, remielleSourceSlotOverrides,
      moveEntryId, configs, conditionValues, parameterValues, triggerActors,
      stacks, characterLevels, wengineSelections, driveDiscSelections, enemyLevel,
      enemyId, enemyVariantId, enemyDefenseAutomatic, manualResistanceElements, manualEnemyFields,
      enemyDamageReduction, enemyIsStunned, enemyDefense, enemyResistances, stunVulnerability,
      miyousheBuilds, targetMode, workbenchTab, mobilePage, yanagiPolarSourceKey,
      burniceAnomalySourceKey, graceAnomalySourceKey, dischargeAnomalySourceKey, editedCharacterId,
      explicitConditions: explicitConditionValuesRef.current, explicitParameterIds: [...explicitParameterIds],
      enabledRules: [...enabledRules], disabledRules: [...disabledRules],
      initializedEquipment: [...initializedEquipment.current], endgameSelection: draftSelection.current,
    });
    if (draftFailed === ok) setDraftFailed(!ok);
  });
  useEffect(() => {
    if (!teamIds.length) return;
    const guard = (event: BeforeUnloadEvent) => { event.preventDefault(); event.returnValue = true; };
    window.addEventListener("beforeunload", guard);
    return () => window.removeEventListener("beforeunload", guard);
  }, [teamIds.length]);
  const remielleId = "character:1581";
  const activeRemielleCinema = Number(configs[remielleId]?.cinema_level ?? 0);
  const remielleOrdinarySourceOptions = buildRemielleOrdinarySourceOptions(
    teamIds,
    characters,
    editorViews,
    remielleId,
  );
  const defaultRemielleSourceSlots = remielleDefaultSourceSlots(
    teamIds,
    remielleOrdinarySourceOptions,
  );
  const validRemielleSourceOptions = new Set([
    "",
    ...remielleOrdinarySourceOptions.map((item) => item.key),
    ...(activeRemielleCinema >= 1 ? ["special-entry"] : []),
    ...(activeRemielleCinema >= 4 ? ["special-refill"] : []),
    ...(activeRemielleCinema >= 6 ? ["special-basic4"] : []),
  ]);
  const effectiveRemielleSourceSlots = (
    remielleSourceSlotOverrides ?? defaultRemielleSourceSlots
  ).slice(0, 3).map((value) => validRemielleSourceOptions.has(value) ? value : "");
  const yanagiAnomalySources = yanagiAnomalySourceOptions(teamIds, editorViews);
  const yanagiPolarMoveEntries = new Set([
    "move-entry:character:1221:ex-special-moonlit-flow-thrust",
    "move-entry:character:1221:ex-special-moonlit-flow-downfall",
    "move-entry:character:1221:ultimate-thunder-shadow",
  ]);
  const showYanagiPolarSource = currentOperatorId === "character:1221"
    && yanagiPolarMoveEntries.has(moveEntryId)
    && yanagiAnomalySources.length > 0;
  const nangongSelfPolarMoveEntries = new Set([
    "move-entry:character:1511:basic-charge-strike-1",
    "move-entry:character:1511:basic-charge-strike-2",
    "move-entry:character:1511:basic-charge-strike-3",
    "move-entry:character:1511:basic-charge-strike-3-cooperative",
    "move-entry:character:1511:ex-special",
    "move-entry:character:1511:quick-assist",
  ]);
  const ariaPolarMoveEntries = new Set([
    "move-entry:character:1501:basic-absolute-pitch-charge-3",
    "move-entry:character:1501:basic-absolute-pitch-charge-3-cooperative",
    "move-entry:character:1501:basic-absolute-pitch-enhanced",
  ]);
  const selectedPolarMove = editorViews[currentOperatorId]?.moves.find(
    (move) => move.entry_id === moveEntryId,
  );
  const nangongIsInTeam = teamIds.includes("character:1511");
  const nangongDanceStacks = parameterValues["parameter:character:1511:dance-all-night-stacks"] ?? 2;
  const nangongCinema = Number(configs["character:1511"]?.cinema_level ?? 0);
  const nangongExtraPolarMayTrigger = nangongDanceStacks > 0 && (
    currentOperatorId === "character:1511"
      && nangongSelfPolarMoveEntries.has(moveEntryId)
    || currentOperatorId === "character:1501"
      && ariaPolarMoveEntries.has(moveEntryId)
      && conditionValuesRef.current["condition:character:1511:aria-full-participation"] === true
  );
  const nangongChainPolarMayTrigger = selectedPolarMove?.damage_type === "direct"
    && selectedPolarMove.damage_tags.includes("chain-attack")
    && nangongCinema >= 2
    && conditionValuesRef.current["condition:character:1511:cinema2-chain-polarity-available"] === true;
  const nangongPolarMayTrigger = nangongIsInTeam
    && (nangongExtraPolarMayTrigger || nangongChainPolarMayTrigger);
  const showNangongPolarSource = nangongPolarMayTrigger
    && conditionValuesRef.current["condition:character:1511:target-has-active-anomaly"] === true
    && yanagiAnomalySources.length > 0;
  const kafkaChain = teamIds.includes("character:1651")
    && Number(configs["character:1651"]?.cinema_level ?? 0) >= 4
    && conditionValuesRef.current["condition:character:1651:chain-ready"] === true
    && conditionValuesRef.current["condition:character:1651:target-has-anomaly"] === true
    && selectedPolarMove?.skill_group === "chain-attack" && enemyIsStunned
    && moveEntryId !== "move-entry:character:1631:entry-chain";
  const showKafkaSource = kafkaChain || currentOperatorId === "character:1651"
    && yanagiAnomalySources.length > 0
    && (["arc", "chain-arc"].some(key => moveEntryId === `move-entry:character:1651:${key}`)
      || (conditionValuesRef.current["condition:character:1651:target-has-anomaly"] === true
        && ["1651004", "1651005", "1651008", "1651019", "1651013"].some(
          key => moveEntryId === `move-entry:character:1651:${key}`)));
  const showPolarSource = showYanagiPolarSource || showNangongPolarSource || showKafkaSource;
  const effectivePolarAnomalySource = selectedYanagiAnomalySource(
    yanagiAnomalySources,
    yanagiPolarSourceKey,
    showKafkaSource ? "character:1651" : showNangongPolarSource ? "character:1511" : "character:1221",
  );
  const burniceAnomalySources = burniceAnomalySourceOptions(teamIds, editorViews);
  const effectiveBurniceAnomalySource = selectedBurniceAnomalySource(
    burniceAnomalySources,
    burniceAnomalySourceKey,
  );
  const showBurniceDischargeSource = currentOperatorId === "character:1171"
    && moveEntryId === "move-entry:character:1171:special-throw"
    && burniceAnomalySources.length > 0;
  const graceAnomalySources = burniceAnomalySourceOptions(teamIds, editorViews);
  const effectiveGraceAnomalySource = selectedBurniceAnomalySource(
    graceAnomalySources,
    graceAnomalySourceKey,
    "character:1181",
  );
  const showGraceDischargeSource = currentOperatorId === "character:1181"
    && conditionValuesRef.current["condition:grace:pulse-grenade-ready"] === true
    && (moveEntryId === "move-entry:character:1181:potential1-pulse-grenade"
      || moveEntryId === "move-entry:character:1181:potential1-cycle-single-throw")
    && graceAnomalySources.length > 0;
  const dischargeAnomalySources = burniceAnomalySourceOptions(teamIds, editorViews);
  const dischargeSourceDefaultCharacterId = currentOperatorId === "character:1641" ? currentOperatorId : currentOperatorId === "character:1511"
    ? "character:1511"
    : currentOperatorId === "character:1541"
      ? "character:1541"
      : "character:1501";
  const effectiveDischargeAnomalySource = selectedBurniceAnomalySource(
    dischargeAnomalySources,
    dischargeAnomalySourceKey,
    dischargeSourceDefaultCharacterId,
  );
  const ariaThirdChargeEntries = new Set([
    "move-entry:character:1501:basic-absolute-pitch-charge-3",
    "move-entry:character:1501:basic-absolute-pitch-charge-3-cooperative",
  ]);
  const showAriaDischargeSource = currentOperatorId === "character:1501"
    && ariaThirdChargeEntries.has(moveEntryId)
    && conditionValuesRef.current["condition:aria:third-charge-anomaly-hit"] === true
    && dischargeAnomalySources.length > 0;
  const nangongChangedVoiceSelected = conditionValuesRef.current[
    "condition:character:1511:voice-changed-mode"
  ] === true;
  const showNangongDischargeSource = currentOperatorId === "character:1511"
    && moveEntryId === "move-entry:character:1511:core:voice-discharge"
    && conditionValuesRef.current["condition:character:1511:voice-discharge-ready"] === true
    && conditionValuesRef.current["condition:character:1511:target-has-active-anomaly"] === true
    && (!nangongChangedVoiceSelected || Number(configs[currentOperatorId]?.cinema_level ?? 0) >= 6 && enemyIsStunned)
    && dischargeAnomalySources.length > 0;
  const showPhoenixSource = currentOperatorId === "character:1641"
    && conditionValuesRef.current["condition:character:1641:target-has-anomaly"] === true
    && ["move-entry:character:1641:1641005", "move-entry:character:1641:1641019"].includes(moveEntryId)
    && dischargeAnomalySources.length > 0;
  const promeiaCoreHit = moveEntryId === "move-entry:character:1541:ex-judgment";
  const promeiaChainOrUltimateHit = moveEntryId === "move-entry:character:1541:chain-hanging-reckoning"
    || moveEntryId === "move-entry:character:1541:ultimate-bone-punishment";
  const showPromeiaDischargeSource = currentOperatorId === "character:1541"
    && conditionValuesRef.current["condition:character:1541:target-has-anomaly"] === true
    && (promeiaChainOrUltimateHit || promeiaCoreHit
      && conditionValuesRef.current["condition:character:1541:current-action-consumes-frost-punishment"] === true)
    && dischargeAnomalySources.length > 0;
  useEffect(() => {
    if (
      dischargeAnomalySourceKey !== null
      && !dischargeAnomalySources.some((item) => item.key === dischargeAnomalySourceKey)
    ) {
      setDischargeAnomalySourceKey(null);
    }
  }, [dischargeAnomalySourceKey, dischargeAnomalySources]);
  const requestTeam = useMemo(() => calculationTeamOrder(teamIds, currentOperatorId), [teamIds, currentOperatorId]);
  const supportingIds = requestTeam.supportingCharacterIds;
  const aggregatedEditors = useMemo(
    () => aggregateEditorViews(teamIds, editorViews, wengineViews, driveDiscViews),
    [teamIds, editorViews, wengineViews, driveDiscViews],
  );
  const allRules = aggregatedEditors.ruleItems;
  const allConditions = aggregatedEditors.conditions;
  const allParameters = aggregatedEditors.parameters;
  const allTriggers = aggregatedEditors.triggers;
  const allConfigFields = aggregatedEditors.configFields;
  const operatorMoves = editorViews[currentOperatorId]?.moves ?? [];
  const moveOptions = useMemo(
    () => projectMoveOptions(operatorMoves),
    [operatorMoves],
  );
  const selectedMove = operatorMoves.find((move) => move.entry_id === moveEntryId);
  const characterNames = Object.fromEntries(characters.map(c=>[c.character_id,c.display_name]));
  const hasSunbringer = teamIds.includes("character:1601");
  const hasWind = characters.some(c=>teamIds.includes(c.character_id) && c.element==="wind");
  const windSources = hasWind ? teamIds.flatMap(owner => (editorViews[owner]?.moves ?? [])
    .filter(move=>move.damage_type==="disorder" && move.element && move.element!=="wind")
    .map(move=>({owner, move}))) : [];
  const windSource = windSources.find(({move})=>move.entry_id===moveEntryId);
  const selectedTimeId = windSource?.move.variants[0]?.parameter_value_id;
  const windTime = allParameters.find(p=>p.parameter_id===selectedTimeId);
  const timeUnits = windTime && /半秒|half.second/i.test(windTime.label+windTime.original_text) ? 2 : 1;
  const windRemaining = windTime
    ? (parameterValues[windTime.parameter_id] ?? windTime.value ?? 0)/timeUnits + (windHalfTick === windTime.parameter_id ? 0.5 : 0)
    : windSeconds;
  const autoWeathered = !!windSource && windMode === "auto" && !(WEATHERED in explicitConditionValuesRef.current);
  // Automatic Weathering must enable the same dependent rules as manually
  // checking it, including Wind damage on a follow-up cyclone.
  const windRuleIds = new Set(allRules.filter(rule => {
    if (!windSource || rule.eligibility !== "eligible") return false;
    if (windMode !== "auto") return /:wind-triggered-turbulence-candidate$|^rule:character:(1621|1631):turbulence$/.test(rule.rule_id);
    return autoWeathered && rule.condition_ids.includes(WEATHERED)
      && rule.condition_ids.every(id=>id===WEATHERED || conditionValues[id]===true)
      && rule.condition_not_ids.every(id=>conditionValues[id]!==true);
  }).map(rule=>rule.rule_id));
  const activeRuleIds = new Set(enabledRules);
  for (const id of windRuleIds) if (!disabledRules.has(id)) activeRuleIds.add(id);
  const selectWindSource = (id: string) => {
    const source = windSources.find(s=>s.move.entry_id===id);
    if (!source) { setWindMode("auto"); return; }
    if (source.owner !== currentOperatorId) {
      applyTeamAction({type:"set-current-operator",characterId:source.owner});
    }
    setMoveEntryId(id);
    setWindMode("full");
    setCalculation(null);
  };
  const disorderDurationParameter = selectedMove?.variants
    .map((variant) => allParameters.find((parameter) => (
      variant.parameter_value_id === parameter.parameter_id
      && isDisorderDurationParameter(selectedMove, parameter)
    )))
    .find((parameter): parameter is Parameter => parameter !== undefined);
  const activeDisorderDurationExtraRuleId = disorderDurationExtraRuleId(
    selectedMove?.element ?? null,
  );
  const disorderDurationExtraEnabled = allRules.some((rule) => (
    rule.rule_id === activeDisorderDurationExtraRuleId
    && rule.availability === "available"
    && enabledRules.has(rule.rule_id)
  ));
  const selectedMoveVariantIndexes = selectedMove
    ? matchingMoveVariantIndexes(selectedMove, conditionValues)
    : [];
  const selectedMoveOption: MoveVariantProjection | undefined = selectedMove
    ? selectedMove.multiplier_relation === "mutually-exclusive-variant"
      ? selectedMoveVariantIndexes.length === 1
        ? moveOptions.find((option) => (
          option.entryId === selectedMove.entry_id
          && option.variantIndex === selectedMoveVariantIndexes[0]
        ))
        : undefined
      : moveOptions.find((option) => option.entryId === selectedMove.entry_id)
    : undefined;
  const moveSelectionIssue = teamIds.length === 0
    ? "请先添加至少一名角色"
    : !selectedMove
      ? "请选择招式"
      : selectedMove.multiplier_relation === "mutually-exclusive-variant"
        ? selectedMoveVariantIndexes.length === 1
          ? null
          : selectedMoveVariantIndexes.length === 0
            ? `${selectedMove.label}需要选择一个倍率版本`
            : `${selectedMove.label}的倍率条件冲突，请只保留一个版本`
        : null;
  const moveVariantConditionIds = useMemo(() => new Set(
    teamIds
      .flatMap((owner) => editorViews[owner]?.moves ?? [])
      .filter((move) => move.multiplier_relation === "mutually-exclusive-variant")
      .flatMap((move) => move.variants.flatMap((variant) => variant.condition_ids)),
  ), [editorViews, teamIds]);
  const visibleScenarioConditions = useMemo(() => {
    const seen = new Set<string>();
    return allConditions.filter((condition) => {
      if (!condition.editable || moveVariantConditionIds.has(condition.condition_id)) {
        return false;
      }
      if ([PHASE_SHIFT, PHASE_DAMAGE, "condition:remielle:enemy-prism-active"].includes(condition.condition_id)) return false;
      if (seen.has(condition.condition_id)) return false;
      seen.add(condition.condition_id);
      return true;
    });
  }, [allConditions, moveVariantConditionIds]);

  const loadEditors = async (
    nextTeam: string[] = teamIds,
    nextOperator = currentOperatorId,
    configSource = configs,
    conditionSource = conditionValuesRef.current,
    stateOverride: Partial<EditorState> = {},
    wengineSource = wengineSelections,
    driveDiscSource = driveDiscSelections,
    characterLevelsSource = characterLevels,
  ) => {
    const generation = editorGeneration.current + 1;
    editorGeneration.current = generation;
    editorAbortController.current?.abort();
    const abortController = new AbortController();
    editorAbortController.current = abortController;
    setLoading(true);
    const normalizedTeam = [...new Set(nextTeam)].slice(0, 3);
    const normalizedOperator = normalizedTeam.includes(nextOperator)
      ? nextOperator
      : normalizedTeam[0] ?? "";
    if (normalizedTeam.length === 0) {
      // Keep the app shell/catalog available, but issue no character-scoped
      // editor, equipment, or build-preview requests until a role is selected.
      calculationGeneration.current += 1;
      setCalculating(false);
      setEditorViews({});
      setWengineViews({});
      setDriveDiscViews({});
      setBuildPreviews({});
      setMoveEntryId("");
      setCalculation(null);
      commitConditionValues({});
      explicitConditionValuesRef.current = {};
      setParameterValues({});
      setExplicitParameterIds(new Set());
      setEnabledRules(new Set());
      setDisabledRules(new Set());
      setTriggerActors({});
      setStacks({});
      setDiagnostics([]);
      setLoading(false);
      return;
    }
    try {
      const frostbiteConditionId = `condition:enemy:frostbite-crit-damage-active:primary:${normalizedOperator}`;
      const previewConditionSource = refreshConditionDefault(
        conditionSource,
        frostbiteConditionId,
        explicitConditionValuesRef.current,
      );
      // Old drafts may contain an implicit false from the previous default.
      // Keep an explicit expiry while staying on field, reset on fresh entry.
      const windowId = `condition:drive-disc:34100:owner:${normalizedOperator.replace(":", "_")}:panel-buff-active`;
      if (normalizedOperator !== currentOperatorId || !(windowId in explicitConditionValuesRef.current)) {
        delete previewConditionSource[windowId];
        delete explicitConditionValuesRef.current[windowId];
      }
      if (previewConditionSource[PHASE_SHIFT] && !(PHASE_DAMAGE in previewConditionSource)) {
        previewConditionSource[PHASE_DAMAGE] = true;
      }
      const nextEditorViews = await Promise.all(
        normalizedTeam.map((owner) => jsonRequest<EditorView>("/api/v1/definitions/preview", {
          method: "POST",
          body: JSON.stringify({
            character_id: owner,
            team_character_ids: normalizedTeam,
            primary_character_id: normalizedOperator,
            condition_values: previewConditionSource,
            compile_config: {
              ...configSource[owner],
              ...(owner === "character:1581" ? { formation_character_ids: normalizedTeam } : {}),
              ...(["character:1621", "character:1661"].includes(owner)
                ? { character_level: characterLevelsSource[owner] ?? 60 } : {}),
            },
          }),
          signal: abortController.signal,
        })),
      );
      const authoritativeConditionContext = resolveAuthoritativeConditionContext(
        previewConditionSource,
        nextEditorViews.flatMap((view) => view.scenario_conditions),
      );
      const nextWengineViews = await Promise.all(
        normalizedTeam.map((owner) => {
          const selection = wengineSource[owner];
          if (!selection?.id) {
            return Promise.resolve(null);
          }
          return jsonRequest<WEngineEditorView>("/api/v1/wengines/preview", {
            method: "POST",
            body: JSON.stringify({
              wengine_id: selection.id,
              equipped_character_id: owner,
              team_character_ids: normalizedTeam,
              formation_character_ids: normalizedTeam,
              level: selection.level,
              refinement: selection.refinement,
              condition_context: authoritativeConditionContext,
            }),
            signal: abortController.signal,
          });
        }),
      );
      const nextDriveDiscViews = await Promise.all(
        normalizedTeam.map((owner) => {
          return jsonRequest<DriveDiscEditorView>("/api/v1/drive-discs/preview", {
            method: "POST",
            body: JSON.stringify({
              equipped_character_id: owner,
              current_operator: normalizedOperator,
              team_character_ids: normalizedTeam,
              formation_character_ids: normalizedTeam,
              discs: driveDiscSource[owner] ?? [],
              condition_context: authoritativeConditionContext,
            }),
            signal: abortController.signal,
          });
        }),
      );
      const nextBuildPreviews = await Promise.all(
        normalizedTeam.map((owner) => {
          const selection = wengineSource[owner];
          return jsonRequest<BuildPreview>("/api/v1/builds/preview", {
            method: "POST",
            body: JSON.stringify({
              character_id: owner,
              team_character_ids: normalizedTeam,
              formation_character_ids: normalizedTeam,
              level: characterLevelsSource[owner] ?? 60,
              initial_crit_enabled: !(stateOverride.disabledRules ?? disabledRules).has(`rule:${owner}:initial-crit`),
              ...(selection?.id ? {
                wengine_id: selection.id,
                wengine_level: selection.level,
                wengine_refinement: selection.refinement,
              } : {}),
              drive_discs: driveDiscSource[owner] ?? [],
            }),
            signal: abortController.signal,
          });
        }),
      );
      if (generation !== editorGeneration.current) return;
      setEditorViews(Object.fromEntries(normalizedTeam.map((owner, index) => [owner, nextEditorViews[index] ?? null])));
      setWengineViews(Object.fromEntries(normalizedTeam.map((owner, index) => [owner, nextWengineViews[index] ?? null])));
      setDriveDiscViews(Object.fromEntries(normalizedTeam.map((owner, index) => [owner, nextDriveDiscViews[index] ?? null])));
      setBuildPreviews(Object.fromEntries(normalizedTeam.map((owner, index) => [owner, nextBuildPreviews[index] ?? null])));
      const operatorView = nextEditorViews[normalizedTeam.indexOf(normalizedOperator)];
      setMoveEntryId((current) => operatorView?.moves.some((move) => move.entry_id === current) ? current : (operatorView?.moves[0]?.entry_id || ""));
      const nextConfigs = { ...configSource };
      nextEditorViews.forEach(({ character_id: owner, compile_config_fields: fields }) => {
        const next = { ...(nextConfigs[owner] ?? {}) };
        fields.forEach((field) => {
          if (field.field_id.startsWith("skill_level:")) {
            const group = field.field_id.slice("skill_level:".length);
            next.skill_levels = { ...((next.skill_levels as Record<string, number> | undefined) ?? {}), [group]: field.value };
          } else {
            next[field.field_id] = field.value;
          }
        });
        nextConfigs[owner] = next;
      });
      setConfigs(nextConfigs);
      const nextParameters = [
        ...nextEditorViews.flatMap((view) => view.scenario_parameters),
        ...nextWengineViews.flatMap((view) => view?.scenario_parameters ?? []),
      ];
      const reconciled = reconcileEditorState(
        {
          conditionValues: authoritativeConditionContext,
          parameterValues: latestParameters.current,
          enabledRules,
          disabledRules,
          triggerActors,
          stacks,
          ...stateOverride,
        },
          {
            conditions: [
              ...nextEditorViews.flatMap((view) => view.scenario_conditions),
              ...nextWengineViews.flatMap((view) => view?.scenario_conditions ?? []),
              ...nextDriveDiscViews.flatMap((view) => view?.scenario_conditions ?? []),
            ],
            parameters: nextParameters,
            rules: [
              ...nextEditorViews.flatMap((view) => view.rule_items),
              ...nextWengineViews.flatMap((view) => view?.rule_items ?? []),
              ...nextDriveDiscViews.flatMap((view) => view?.rule_items ?? []),
            ],
            triggers: [
              ...nextEditorViews.flatMap((view) => view.scenario_trigger_inputs),
              ...nextWengineViews.flatMap((view) => view?.scenario_trigger_inputs ?? []),
              ...nextDriveDiscViews.flatMap((view) => view?.scenario_trigger_inputs ?? []),
            ],
          },
        normalizedTeam,
      );
      commitConditionValues(reconciled.conditionValues);
      setParameterValues(reconciled.parameterValues);
      const knownParameterIds = new Set(nextParameters.map((parameter) => parameter.parameter_id));
      setExplicitParameterIds((current) => retainKnownParameterIds(current, knownParameterIds));
      setEnabledRules(reconciled.enabledRules);
      setDisabledRules(reconciled.disabledRules);
      setTriggerActors(reconciled.triggerActors);
      setStacks(reconciled.stacks);
    } catch (error) {
      if ((error as Error).name === "AbortError" || generation !== editorGeneration.current) return;
      setDiagnostics([(error as Error).message]);
    } finally {
      if (generation === editorGeneration.current) setLoading(false);
    }
  };

  const applyTeamAction = (action: Exclude<TeamAction, { type: "select-primary" | "select-support" }>) => {
    const next = teamReducer(teamState, action);
    if (!("teamCharacterIds" in next) || next === teamState) return;
    const nextSelections = withSignatureDefaults(
      next.teamCharacterIds, initializedEquipment.current, wengineSelections, characters, wengines,
    );
    next.teamCharacterIds.forEach(id => initializedEquipment.current.add(id));
    setWengineSelections(nextSelections);
    dispatchTeam(action);
    calculationGeneration.current += 1;
    setCalculating(false);
    setCalculation(null);
    void loadEditors(
      next.teamCharacterIds,
      next.currentOperatorId,
      configs,
      conditionValuesRef.current,
      {},
      nextSelections,
      driveDiscSelections,
      characterLevels,
    );
  };

  const loadMiyousheCharacter = (config: CharacterConfig, source: MiyousheCharacter) => {
    const id = config.character_id;
    if (!characters.some((c) => c.character_id === id)) return;
    if (librarySlot === null) return;
    const picked=togglePortrait(pickerSlots,librarySlot,id);
    const nextTeam=picked.slots.filter(Boolean);
    const nextOperator=nextTeam.includes(currentOperatorId) ? currentOperatorId : nextTeam[0];
    setPickerSlots(picked.slots);
    setLibrarySlot(picked.target);
    dispatchTeam({type:"set-roster",ids:nextTeam});
    const nextConfigs = { ...configs, [id]: { ...config.compile_config } };
    initializedEquipment.current.add(id);
    const nextWengines = { ...wengineSelections };
    if (config.wengine) nextWengines[id] = { ...config.wengine };
    else delete nextWengines[id];
    const nextDiscs = { ...driveDiscSelections, [id]: config.drive_discs };
    const nextLevels = { ...characterLevels, [id]: config.character_level };
    setConfigs(nextConfigs); setWengineSelections(nextWengines);
    setDriveDiscSelections(nextDiscs); setCharacterLevels(nextLevels);
    setMiyousheBuilds((current) => ({ ...current, [id]: {
      count: miyousheEffectiveStatCount(source.source_data),
      stats:miyousheEffectiveStats(source.source_data),
    } }));
    calculationGeneration.current += 1;
    setCalculation(null); setCalculating(false);
    void loadEditors(nextTeam, nextOperator, nextConfigs, conditionValuesRef.current, {}, nextWengines, nextDiscs, nextLevels);
  };

  const beginTeamSlotDrag = (slotIndex: number, event: ReactPointerEvent<HTMLElement>) => {
    suppressTeamSlotClick.current = false;
    if (event.pointerType === "mouse" && event.button !== 0) return;
    if (event.pointerType !== "mouse" && !(event.target instanceof Element && event.target.closest(".team-slot-art"))) return;
    dragSourceTeamSlot.current = slotIndex;
    dragOrigin.current = { x: event.clientX, y: event.clientY };
    dragMoved.current = false;
    event.currentTarget.setPointerCapture(event.pointerId);
  };

  const moveTeamSlotDrag = (event: ReactPointerEvent<HTMLElement>) => {
    const origin = dragOrigin.current;
    if (!origin || dragSourceTeamSlot.current === null) return;
    if (Math.hypot(event.clientX - origin.x, event.clientY - origin.y) > 8) {
      dragMoved.current = true;
      setDraggingTeamSlot(dragSourceTeamSlot.current);
    }
  };

  const finishTeamSlotDrag = (event: ReactPointerEvent<HTMLElement>) => {
    const sourceSlot = dragSourceTeamSlot.current;
    dragSourceTeamSlot.current = null;
    dragOrigin.current = null;
    setDraggingTeamSlot(null);
    if (sourceSlot === null) return;
    suppressTeamSlotClick.current = dragMoved.current;
    if (!dragMoved.current) return;
    const target = document
      .elementFromPoint(event.clientX, event.clientY)
      ?.closest<HTMLElement>("[data-team-slot-index]");
    const targetSlot = Number(target?.dataset.teamSlotIndex);
    if (!Number.isInteger(targetSlot) || targetSlot === sourceSlot) return;
    applyTeamAction({ type: "swap-slots", firstSlot: sourceSlot, secondSlot: targetSlot });
  };

  const cancelTeamSlotDrag = () => {
    dragSourceTeamSlot.current = null;
    dragOrigin.current = null;
    dragMoved.current = false;
    suppressTeamSlotClick.current = false;
    setDraggingTeamSlot(null);
  };

  const openCharacterLibrary = (slotIndex: number, imported=false) => {
    setImportDialogOpen(imported);
    const slots = [0,1,2].map(i=>teamIds[i] ?? "");
    setPickerSlots(slots);
    setLibrarySlot(!slots[slotIndex] ? slotIndex : teamIds.length < 3 ? teamIds.length : null);
    setLibraryQuery("");
    setLibrarySpecialty("");
    setLibraryElement("");
    setLibraryFaction("");
    setLibraryOpen(true);
  };

  const closeCharacterLibrary = () => {
    setLibraryOpen(false);
    setLibrarySlot(null);
  };

  const selectLibraryCharacter = (characterId: string) => {
    const picked=togglePortrait(pickerSlots,librarySlot,characterId);
    setPickerSlots(picked.slots);
    setLibrarySlot(picked.target);
    applyTeamAction({type:"set-roster",ids:picked.slots.filter(Boolean)});
    setLibraryQuery("");
  };

  const filteredLibraryCharacters = useMemo(() => {
    return filterCharacterCatalog(characters, {
      query: libraryQuery,
      specialty: librarySpecialty,
      element: libraryElement,
      faction: libraryFaction,
    });
  }, [characters, libraryElement, libraryFaction, libraryQuery, librarySpecialty]);

  useEffect(() => {
    Promise.all([
      jsonRequest<Character[]>("/api/v1/characters"),
      jsonRequest<WEngine[]>("/api/v1/wengines"),
      jsonRequest<DriveDiscSet[]>("/api/v1/drive-discs"),
      jsonRequest<EnemyCatalog>('/api/v1/enemies'),
    ])
      .then(([loadedCharacters, loadedWengines, loadedDriveDiscSets, loadedEnemies]) => {
        setCharacters(loadedCharacters);
        setWengines(loadedWengines);
        setDriveDiscSets(loadedDriveDiscSets);
        setEnemyCatalog(loadedEnemies);
        const guardian=loadedEnemies.enemies.find(e=>e.enemy_id==='enemy:300021');
        const variant=guardian?.variants.find(v=>v.variant_id===guardian.default_variant_id) ?? guardian?.variants[0];
        if (!draft.teamState && variant) {setEnemyVariantId(variant.variant_id); applyEnemyDefaults(variant,70);}
        const selections = withSignatureDefaults(
          teamIds, initializedEquipment.current, wengineSelections, loadedCharacters, loadedWengines,
        );
        teamIds.forEach(id => initializedEquipment.current.add(id));
        setWengineSelections(selections);
        return loadEditors(teamIds, currentOperatorId, configs, conditionValuesRef.current, {}, selections);
      })
      .catch((error: Error) => setDiagnostics([error.message]));
    // The catalog is the only initial network request; editor loading follows it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleRule = (id: string, checked: boolean) => {
    const enabled = new Set(enabledRules);
    const disabled = new Set(disabledRules);
    if (checked) { enabled.add(id); disabled.delete(id); }
    else { enabled.delete(id); disabled.add(id); }
    setEnabledRules(enabled);
    setDisabledRules(disabled);
    if (id.endsWith(":initial-crit")) {
      void loadEditors(teamIds, currentOperatorId, configs, conditionValuesRef.current,
        { enabledRules: enabled, disabledRules: disabled });
    }
  };

  const updateConfig = (characterId: string, key: string, value: unknown) => {
    const nextConfigs = { ...configs, [characterId]: { ...configs[characterId], [key]: value } };
    setConfigs(nextConfigs);
    void loadEditors(teamIds, currentOperatorId, nextConfigs, conditionValuesRef.current, {}, wengineSelections);
  };

  const updateCharacterLevel = (characterId: string, value: number) => {
    const nextLevels = { ...characterLevels, [characterId]: value };
    setCharacterLevels(nextLevels);
    void loadEditors(
      teamIds,
      currentOperatorId,
      configs,
      conditionValuesRef.current,
      {},
      wengineSelections,
      driveDiscSelections,
      nextLevels,
    );
  };

  const updateConfigField = (owner: string, field: CompileField, value: boolean | number | string) => {
    if (field.field_id.startsWith("skill_level:")) {
      const group = field.field_id.slice("skill_level:".length);
      const nextConfigs = { ...configs, [owner]: { ...configs[owner], skill_levels: { ...((configs[owner]?.skill_levels as Record<string, number> | undefined) ?? {}), [group]: Number(value) } } };
      setConfigs(nextConfigs);
      void loadEditors(teamIds, currentOperatorId, nextConfigs, conditionValuesRef.current, {}, wengineSelections);
      return;
    }
    updateConfig(owner, field.field_id, value);
  };

  const selectVariant = (entryId: string, variantIndex: number) => {
    const move = operatorMoves.find((item) => item.entry_id === entryId);
    if (!move) return;
    const next = selectMoveVariantConditions(
      conditionValuesRef.current,
      move,
      variantIndex,
      allConditions,
    );
    setMoveEntryId(entryId);
    calculationGeneration.current += 1;
    setCalculating(false);
    setCalculation(null);
    commitConditionValues(next);
    void loadEditors(teamIds, currentOperatorId, configs, next, { conditionValues: next }, wengineSelections);
  };

  const selectMoveOption = (optionKey: string) => {
    setWindMode("auto");
    const option = moveOptions.find((item) => item.optionKey === optionKey);
    if (!option) return;
    if (option.variantIndex !== null) {
      selectVariant(option.entryId, option.variantIndex);
      return;
    }
    setMoveEntryId(option.entryId);
    calculationGeneration.current += 1;
    setCalculating(false);
    setCalculation(null);
    if (option.entryId === VIVIAN_PROPHECY_TICK_ENTRY_ID) {
      setParameterValues((current) => (
        current[VIVIAN_PROPHECY_TICK_PARAMETER_ID] === undefined
        || current[VIVIAN_PROPHECY_TICK_PARAMETER_ID] === null
          ? { ...current, [VIVIAN_PROPHECY_TICK_PARAMETER_ID]: 1 }
          : current
      ));
    }
    if (option.entryId === "move-entry:character:1331:discharge-current-panel") {
      const conditionId = "condition:vivian:mutation-triggered";
      const nextConditionValues = {
        ...conditionValuesRef.current,
        [conditionId]: true,
      };
      const coreRuleIds = allRules
        .filter((rule) => (
          rule.rule_id.startsWith("rule:character:1331:core:anomaly-mutation:")
          && rule.eligibility !== "ineligible"
          && !disabledRules.has(rule.rule_id)
        ))
        .map((rule) => rule.rule_id);
      const nextEnabledRules = new Set([...enabledRules, ...coreRuleIds]);
      const nextDisabledRules = new Set(
        [...disabledRules].filter((ruleId) => !coreRuleIds.includes(ruleId)),
      );
      commitConditionValues(nextConditionValues);
      setEnabledRules(nextEnabledRules);
      setDisabledRules(nextDisabledRules);
      void loadEditors(
        teamIds,
        currentOperatorId,
        configs,
        nextConditionValues,
        {
          conditionValues: nextConditionValues,
          enabledRules: nextEnabledRules,
          disabledRules: nextDisabledRules,
        },
      );
    }
  };

  const updateWengineSelection = (
    owner: string,
    selection: { id: string; level: number; refinement: number },
  ) => {
    const nextSelections = { ...wengineSelections, [owner]: selection };
    setWengineSelections(nextSelections);
    void loadEditors(teamIds, currentOperatorId, configs, conditionValuesRef.current, {}, nextSelections);
  };

  const selectWengine = (owner: string, wengineId: string | null) => {
    if (wengineId === null) {
      const nextSelections = { ...wengineSelections };
      delete nextSelections[owner];
      setWengineSelections(nextSelections);
      void loadEditors(teamIds, currentOperatorId, configs, conditionValuesRef.current, {}, nextSelections);
      return;
    }
    updateWengineSelection(owner, {
      ...(wengineSelections[owner] ?? { level: 60, refinement: 1 }),
      id: wengineId,
    });
  };

  const updateEnemyResistance = (element: EnemyResistanceElement, value: number) => {
    setEnemyResistances((current) => ({ ...current, [element]: value }));
    setManualResistanceElements(current=>current.includes(element)?current:[...current,element]);
  };

  const exportEquipmentConfig = (owner: string) => {
    const selection = wengineSelections[owner];
    const currentCompileConfig = configs[owner] ?? {};
    const compileConfig: Record<string, unknown> = {
      core_level: currentCompileConfig.core_level ?? 7,
      cinema_level: currentCompileConfig.cinema_level ?? 0,
      ...(currentCompileConfig.skill_levels ? { skill_levels: currentCompileConfig.skill_levels } : {}),
      ...(typeof currentCompileConfig.potential_level === "number" ? { potential_level: currentCompileConfig.potential_level } : {}),
      ...(typeof currentCompileConfig.mingxin_active === "boolean" ? { mingxin_active: currentCompileConfig.mingxin_active } : {}),
      ...(typeof currentCompileConfig.entry_move_uses_linren === "boolean" ? { entry_move_uses_linren: currentCompileConfig.entry_move_uses_linren } : {}),
    };
    const config = createCharacterConfig(
      owner,
      characterLevels[owner] ?? 60,
      "equipment-build",
      compileConfig,
      selection?.id
        ? { id: selection.id, level: selection.level, refinement: selection.refinement }
        : null,
      driveDiscSelections[owner] ?? [],
      null,
      effectiveFor(owner),
    );
    const blob = new Blob([serializeCharacterConfig(config)], {
      type: "application/json;charset=utf-8",
    });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    const character = characters.find((item) => item.character_id === owner);
    anchor.href = url;
    const timestamp = new Date().toISOString().replace(/[:.]/g, "-");
    anchor.download = characterConfigFilename(character?.code_name, owner).replace(/\.json$/, `-copy-${timestamp}.json`);
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    setEquipmentFeedback((current) => ({
      ...current,
      [owner]: { kind: "success", message: "当前配置已另存为独立 JSON 文件，可重新导入使用。" },
    }));
  };

  const importEquipmentConfig = async (owner: string, file: File) => {
    try {
      const result = parseCharacterConfig(
        await file.text(),
        owner,
        {
          wengines,
          driveDiscSets,
          slotSchemas: driveDiscViews[owner]?.slot_schemas,
          substatOptions: driveDiscViews[owner]?.substat_options,
          characterSpecialty: characters.find((item) => item.character_id === owner)?.specialty,
        },
      );
      if (!result.ok) {
        setEquipmentFeedback((current) => ({
          ...current,
          [owner]: { kind: "error", message: `导入失败：${result.message}` },
        }));
        setDiagnostics([`装备配置导入失败：${result.message}`]);
        return;
      }

      if (result.config.effective_substats !== undefined) setEffectiveOverrides(current=>({...current,[owner]:result.config.effective_substats!}));

      const nextWengineSelections = { ...wengineSelections };
      if (result.wengineProvided && result.equipment.wengine) {
        nextWengineSelections[owner] = { ...result.equipment.wengine };
      } else if (result.wengineProvided) {
        // A v1/v2 explicit null means clear.  Drive-only legacy files omit
        // the weapon field and therefore deliberately retain the current one.
        delete nextWengineSelections[owner];
      }
      const nextDriveDiscSelections = {
        ...driveDiscSelections,
        [owner]: result.config.drive_discs,
      };
      const nextCharacterLevels = {
        ...characterLevels,
        ...(result.source === "v2" ? { [owner]: result.config.character_level } : {}),
      };
      const nextConfigs = {
        ...configs,
        ...(result.source === "v2" ? { [owner]: { ...result.config.compile_config } } : {}),
      };
      // Commit all imported values together, then issue one authoritative
      // editor/build refresh using the complete next state.
      setWengineSelections(nextWengineSelections);
      setDriveDiscSelections(nextDriveDiscSelections);
      setCharacterLevels(nextCharacterLevels);
      setConfigs(nextConfigs);
      setEquipmentFeedback((current) => ({
        ...current,
        [owner]: { kind: "success", message: `已导入 ${result.config.drive_discs.length} 个驱动盘${result.equipment.wengine ? "与 1 把音擎" : ""}及角色进度。` },
      }));
      setDiagnostics([]);
      void loadEditors(
        teamIds,
        currentOperatorId,
        nextConfigs,
        conditionValuesRef.current,
        {},
        nextWengineSelections,
        nextDriveDiscSelections,
        nextCharacterLevels,
      );
    } catch (error) {
      setEquipmentFeedback((current) => ({
        ...current,
        [owner]: { kind: "error", message: `导入失败：${(error as Error).message}` },
      }));
      setDiagnostics([`装备配置导入失败：${(error as Error).message}`]);
    }
  };

  const setCharacterDriveDiscs = (owner: string, nextForOwner: DriveDiscConfig[]) => {
    const nextSelections = { ...driveDiscSelections, [owner]: nextForOwner };
    setDriveDiscSelections(nextSelections);
    void loadEditors(
      teamIds,
      currentOperatorId,
      configs,
      conditionValuesRef.current,
      {},
      wengineSelections,
      nextSelections,
    );
  };

  const updateDriveDisc = (owner: string, slot: number, nextDisc: DriveDiscConfig | null) => {
    const current = driveDiscSelections[owner] ?? [];
    setCharacterDriveDiscs(owner, nextDisc
      ? [...current.filter((item) => item.slot !== slot), nextDisc].sort((a, b) => a.slot - b.slot)
      : current.filter((item) => item.slot !== slot));
  };

  const selectDriveDiscSet = (owner: string, slot: number, setId: string) => {
    if (!setId) {
      updateDriveDisc(owner, slot, null);
      return;
    }
    const schema = driveDiscViews[owner]?.slot_schemas.find((item) => item.slot === slot);
    if (!schema) return;
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    updateDriveDisc(
      owner,
      slot,
      selectDriveDiscSetValue(
        current,
        slot,
        setId,
        schema,
      ),
    );
  };

  const updateDriveDiscMain = (owner: string, slot: number, mainStat: string) => {
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    if (!current) return;
    updateDriveDisc(
      owner,
      slot,
      updateDriveDiscMainValue(
        current,
        mainStat || null,
      ),
    );
  };

  const updateDriveDiscSubstat = (owner: string, slot: number, index: number, next: DriveDiscSubstat) => {
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    if (!current) return;
    updateDriveDisc(owner, slot, replaceDriveDiscSubstat(current, index, next));
  };

  const updateDriveDiscSubstatRoll = (owner: string, slot: number, index: number, delta: number) => {
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    if (!current) return;
    updateDriveDisc(owner, slot, updateDriveDiscSubstatRollCount(current, index, delta));
  };

  const addDriveDiscSubstatRow = (owner: string, slot: number, stat: string) => {
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    if (!current || !stat) return;
    updateDriveDisc(owner, slot, addDriveDiscSubstat(current, stat));
  };

  const removeDriveDiscSubstatRow = (owner: string, slot: number, index: number) => {
    const current = driveDiscSelections[owner]?.find((item) => item.slot === slot);
    if (!current) return;
    updateDriveDisc(owner, slot, removeDriveDiscSubstat(current, index));
  };

  const buildPayloads = () => Object.fromEntries(teamIds.map((id) => {
    const selection = wengineSelections[id];
    return [id, {
      level: characterLevels[id] ?? 60,
      build_mode: "equipment-build",
      ...(selection?.id ? { wengine_id: selection.id, wengine_level: selection.level, wengine_refinement: selection.refinement } : {}),
      drive_discs: driveDiscSelections[id] ?? [],
    }];
  }));

  const calculationFingerprint = JSON.stringify({team:teamIds,operator:currentOperatorId,configs,wengineSelections,driveDiscSelections,
    targetMode,endgameSelection,endgameEnemyOverrides,
    characterLevels,enemyId,enemyVariantId,enemyLevel,enemyDefense,enemyResistances,enemyIsStunned,stunVulnerability,enemyDamageReduction,
    moveEntryId,windMode,windSeconds,windHalfTick,autoWeathered,conditionValues,parameterValues,rules:[...activeRuleIds],stacks,triggerActors,
    sources:[effectiveRemielleSourceSlots,effectivePolarAnomalySource,effectiveBurniceAnomalySource,effectiveGraceAnomalySource,effectiveDischargeAnomalySource]});

  const movePayload = () => {
      const scenarioConditionValues = conditionValuesForViews(
        conditionValuesRef.current,
        allConditions,
      );
      if (autoWeathered) scenarioConditionValues[WEATHERED] = true;
      const knownParameterIds = new Set(allParameters.map((item) => item.parameter_id));
      const requestParameterValues = Object.fromEntries(
        Object.entries(parameterValues).filter(([parameterId]) => (
          knownParameterIds.has(parameterId)
          && (
            parameterId !== disorderDurationParameter?.parameter_id
            || explicitParameterIds.has(parameterId)
          )
        )),
      );
      const luminanceSourceSlots = serializeRemielleSourceSlots(
        effectiveRemielleSourceSlots,
        remielleOrdinarySourceOptions,
        remielleId,
      );
      return {
          primary_character_id: requestTeam.primaryCharacterId,
          current_operator: currentOperatorId,
          supporting_character_ids: supportingIds,
          // The team state keeps a stable slot order for the library. The
          // calculation transport puts the current operator first because
          // Direct UI defines primary as both operator and move owner.
          team_character_ids: requestTeam.teamCharacterIds,
          // Keep the player's fixed 1-2-3 lineup for effects that reference a slot.
          formation_character_ids: requestTeam.formationCharacterIds,
          move_entry_id: moveEntryId,
          ...(windSource && windMode !== "auto" ? {
            turbulence_mode: windMode,
            ...(windMode === "remaining" ? { turbulence_remaining_seconds: windRemaining } : {}),
          } : {}),
          ...(currentOperatorId === remielleId
            ? { luminance_source_slots: luminanceSourceSlots }
            : {}),
          ...(showPolarSource && effectivePolarAnomalySource ? {
            polarity_anomaly_source: {
              source_character_id: effectivePolarAnomalySource.characterId,
              element: effectivePolarAnomalySource.element,
            },
          } : {}),
          ...(showBurniceDischargeSource && effectiveBurniceAnomalySource ? {
            burnice_anomaly_source: {
              source_character_id: effectiveBurniceAnomalySource.characterId,
              element: effectiveBurniceAnomalySource.element,
            },
          } : {}),
          ...(showGraceDischargeSource && effectiveGraceAnomalySource ? {
            grace_anomaly_source: {
              source_character_id: effectiveGraceAnomalySource.characterId,
              element: effectiveGraceAnomalySource.element,
            },
          } : {}),
          ...((showAriaDischargeSource || showNangongDischargeSource || showPromeiaDischargeSource || showPhoenixSource) && effectiveDischargeAnomalySource ? {
            discharge_anomaly_source: {
              source_character_id: effectiveDischargeAnomalySource.characterId,
              element: effectiveDischargeAnomalySource.element,
            },
          } : {}),
          compile_configs: Object.fromEntries(teamIds.map((id) => [id, {
            core_level: 7,
            cinema_level: 0,
            ...(configs[id] ?? {}),
          }])),
          condition_values: scenarioConditionValues,
          parameter_values: requestParameterValues,
          character_builds: buildPayloads(),
          ...(targetMode!=='normal' && endgameSelection?{endgame_selection:{...endgameSelection,enemy_overrides:endgameEnemyOverrides}}:{}),
          enemy: { enemy_id: enemyId, variant_id:enemyVariantId, level: enemyLevel, initial_defense: enemyDefense, damage_resistance: enemyResistances, damage_reduction: enemyDamageReduction, stun_vulnerability_bonus: stunVulnerability, is_stunned: enemyIsStunned },
          enabled_rule_item_ids: [...activeRuleIds],
          selected_trigger_inputs: Object.entries(triggerActors).filter(([, actor_id]) => actor_id).map(([input_id, actor_id]) => ({ input_id, actor_id })),
          rule_stack_counts: stacks,
        };
  };

  const previewBody = !loading && !libraryOpen && !moveSelectionIssue && (targetMode==="normal" || endgameEditor)
    ? JSON.stringify(movePayload()) : null;
  useEffect(()=>{
    if (!previewBody) return;
    const controller=new AbortController();
    setPreviewIssue("");
    const debounce=window.setTimeout(()=>{
      void jsonRequest<SkillPreview>("/api/v1/moves/rules",{
        method:"POST",body:previewBody,signal:controller.signal,
      }).then(data=>{
        if (!controller.signal.aborted) setRulePreview({move:moveEntryId,data});
      }).catch((error:Error)=>{
        if (controller.signal.aborted) return;
        setRulePreview(null);
        setPreviewIssue(error.message);
      });
    },120);
    return ()=>{controller.abort();window.clearTimeout(debounce);};
  },[previewBody,moveEntryId]);

  const preview=rulePreview?.move===moveEntryId ? rulePreview.data : null;
  const displayedRules=allRules.map(r=>windRuleIds.has(r.rule_id)
    ? {...r, availability:"available", toggleable:true} : r).filter(r=>r.eligibility!=="ineligible" && preview?.rules.includes(r.rule_id)
    && (showEmber || !r.modifiers.some(m=>m.node.startsWith("sharpened.ember-")))
    && (r.availability==="available" || r.availability==="blocked"));
  // Evelyn and Ju Fufu already expose their booleans as scenario switches.
  // Keep only compile-time selectors which can change the selected move.
  const displayedConfig = allConfigFields.filter(({owner,field})=>{
    if (isCharacterProgressField(field) || !preview) return false;
    if (field.field_id==="mingxin_active") return owner===currentOperatorId;
    if (field.field_id==="entry_move_uses_linren") return owner===currentOperatorId &&
      ["move-entry:ye:1431:ultimate-zhuyunjingting","move-entry:ye:1431:assist-zhaoying"].includes(moveEntryId);
    if (field.field_id==="current_coloured_element") return moveEntryId.includes(":broad-cyclone-")
      || preview.rules.some(rule=>rule.includes("storm-eye-broad-cyclone") || rule.endsWith("wind-triggered-turbulence-candidate"));
    return field.field_type!=="boolean";
  });
  const displayedConditions=visibleScenarioConditions.filter(c=>preview?.conditions.includes(c.condition_id)
    && (showEmber || c.condition_id!=="condition:character:1601:first")
    && !(windSource && windMode!=="auto" && c.condition_id===WEATHERED));
  const displayedParameters=allParameters.filter(p=>preview?.parameters.includes(p.parameter_id));
  const displayedTriggers=allTriggers.filter(t=>t.rule_item_id && preview?.rules.includes(t.rule_item_id));
  const flareSelected=currentOperatorId===remielleId && (
    moveEntryId.includes(":flare:") || ["basic-vertical-rainbow","basic-surprise","ultimate-chaotic-finale","special-assist-feather-dance"].some(
      k=>moveEntryId===`move-entry:character:1581:${k}`));
  const calculate = async () => {
    if (teamIds.length === 0 || !currentOperatorId || !moveEntryId || moveSelectionIssue) {
      if (moveSelectionIssue) setDiagnostics([moveSelectionIssue]);
      return;
    }
    if (targetMode!=='normal' && (!endgameSelection || !endgameEditor)){setDiagnostics(['请先完成终局场景读取。']);return;}
    if (targetMode==='normal' && !selectedEnemyVariant) {setDiagnostics(['请先选择具有完整属性的真实怪物及变体。']); return;}
    if (selectedMove?.element === 'luminance' && !('luminance' in (targetResistanceSource??{}))
      && !manualResistanceElements.includes('luminance')) {
      setDiagnostics(['Nanoka 未提供该怪物的流明抗性，请在敌人配置中输入并确认流明抗性后计算。']); return;
    }
    const calculationRequestGeneration: CalculationGeneration = {
      calculation: ++calculationGeneration.current,
      editor: editorGeneration.current,
    };
    setCalculating(true);
    setDiagnostics([]);
    try {
      const result = await jsonRequest<CalculationView>("/api/v1/moves/calculate", {
        method: "POST",
        body: JSON.stringify({...movePayload(),substat_analysis:teamIds}),
      });
      if (!isCurrentCalculationResponse(calculationRequestGeneration, {
        calculation: calculationGeneration.current,
        editor: editorGeneration.current,
      })) return;
      setCalculation(result);
      setCalculatedFingerprint(calculationFingerprint);
      setCalculationContext({operator:characters.find(character=>character.character_id===currentOperatorId)?.display_name??currentOperatorId,
        target:targetMode==='normal'?`${selectedEnemy?.display_name??enemyId} · 变体 ${enemyVariantId}`:`${targetMode==='boss'?'危局':'式舆'} · ${result.scenario_provenance?.target_name??'场地目标'}`,
        time:new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit',second:'2-digit'})});
    } catch (error) {
      if (isCurrentCalculationResponse(calculationRequestGeneration, {
        calculation: calculationGeneration.current,
        editor: editorGeneration.current,
      })) setDiagnostics([(error as Error).message]);
    } finally {
      if (calculationRequestGeneration.calculation === calculationGeneration.current) {
        setCalculating(false);
      }
    }
  };

  const selectedCurrent = characters.find((item) => item.character_id === currentOperatorId);
  const configFieldValue = (owner: string, field: CompileField) => {
    if (field.field_id.startsWith("skill_level:")) {
      const group = field.field_id.slice("skill_level:".length);
      return ((configs[owner]?.skill_levels as Record<string, number> | undefined)?.[group] ?? field.value);
    }
    return configs[owner]?.[field.field_id] ?? field.value;
  };

  const renderCompileField = (owner: string, field: CompileField) => {
    const fieldValue = configFieldValue(owner, field);
    const unit = field.field_id.includes("level") ? "级" : field.field_id.includes("stack") ? "层" : undefined;
    if (field.field_type === "boolean") {
      return <label className="check-field" key={`${owner}-${field.field_id}`}><span><strong>{field.label}</strong><small>{field.help_text ?? "编译期配置"}</small></span><input disabled={!field.editable} type="checkbox" checked={Boolean(fieldValue)} onChange={(event) => updateConfigField(owner, field, event.target.checked)} /></label>;
    }
    if (field.field_type === "select") {
      return <label className="select-field" key={`${owner}-${field.field_id}`}><span>{field.label}</span><select disabled={!field.editable} value={String(fieldValue)} onChange={(event) => updateConfigField(owner, field, Number(event.target.value))}>{field.options.map((option) => <option key={option} value={option}>{option}</option>)}</select></label>;
    }
    if (field.field_type === "slider") {
      return <label className="slider-field" key={`${owner}-${field.field_id}`}>
        <span><strong>{field.label}</strong><output>{Number(fieldValue)}</output></span>
        <input
          aria-label={field.label}
          disabled={!field.editable}
          type="range"
          min={field.minimum ?? 0}
          max={field.maximum ?? 6}
          step={1}
          value={Number(fieldValue)}
          onChange={(event) => updateConfigField(owner, field, Number(event.target.value))}
        />
        {field.help_text && <small>{field.help_text}</small>}
      </label>;
    }
    return <NumberField key={`${owner}-${field.field_id}`} label={field.label} value={Number(fieldValue)} integer min={field.minimum ?? undefined} max={field.maximum ?? undefined} unit={unit} helper={field.help_text ?? "整数配置"} disabled={!field.editable} onCommit={(value) => updateConfigField(owner, field, value)} />;
  };

  const editedId=editedTeamCharacter(teamIds,editedCharacterId,currentOperatorId);
  const calculationDisabled=teamIds.length===0||calculating||loading||!moveEntryId||Boolean(moveSelectionIssue)||(targetMode!=='normal'&&!endgameEditor);
  const showWorkbench=(tab:'equipment'|'target'|'rules')=>{setWorkbenchTab(tab);setMobilePage(tab);};
  const editCharacter=(id:string)=>{setEditedCharacterId(id);showWorkbench('equipment');};
  const changeTargetMode=(mode:TargetMode)=>{if(mode===targetMode)return;setTargetMode(mode);calculationGeneration.current+=1;setCalculating(false);setCalculation(null);endgameTargetKey.current='';setEndgameSelection(null);setEndgameEditor(null);if(mode==='normal')selectEnemy('enemy:300021');};
  useEffect(()=>{const shortcut=(event:KeyboardEvent)=>{if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)&&!document.querySelector('dialog[open]')){event.preventDefault();if(!calculationDisabled)void calculate();}};window.addEventListener('keydown',shortcut);return()=>window.removeEventListener('keydown',shortcut);});

  return (
    <main className="app-shell combat-workbench">
      <a className="skip-link" href="#configuration-section">跳至计算工作台</a>
      <header className="app-header">
        <a className="app-brand" href="#configuration-section" aria-label="绝区零计算器"><img className="app-logo" src="/brand/zzz-calculator-logo-wide.png" alt="ZZZ Calculator · 绝区零伤害计算器"/><span>ZZZ CALCULATOR / COMBAT LAB</span></a>
        <nav className="section-navigation" aria-label="主导航"><a href="#team-section" onClick={()=>setMobilePage('team')}>队伍与面板</a><a href="#configuration-section" onClick={()=>showWorkbench('equipment')}>构筑工作台</a><a href="#calculation-section" onClick={()=>setMobilePage('results')}>伤害与收益 ↗</a></nav>
        <div className="header-tools"><span className="header-status"><span className="status-dot"/>v{frontendVersion} · 真实数据</span><button type="button" className="text-button" onClick={()=>setHelpOpen(true)}>使用说明 ⓘ</button></div>
      </header>
      <section className="workspace-intro"><div><p className="eyebrow">NEW ERIDU / THEORYCRAFTING WORKSPACE</p><h1>每一份伤害，都有迹可循<span>。</span></h1><p>配置队伍与装备，探索词条收益，追溯每一次招式结算。</p></div><div className="workspace-meta"><span><small>工作区状态</small>{teamIds.length} 位队员 · 独立编辑副本</span><span><small>数据环境</small>正式数据{enemyCatalog?.source_version?` · ${enemyCatalog.source_version}`:''}</span></div></section>
      <div className="workbench-grid" data-mobile-page={mobilePage}>
        <aside className="team-sidebar" aria-label="队伍与实时面板">
        <section className="glass-card roster-panel" id="team-section">
          <div className="section-heading"><div><p className="eyebrow">01 / TEAM BUILDER</p><h2>我的队伍</h2><p className="roster-hint">点击设为主控，拖动或箭头调整顺序。</p></div><span className="counter">{teamIds.length}/3</span></div>
          {draftFailed && <p className="incomplete">当前标签页无法保存草稿，请在刷新前导出配置。</p>}
          <div className="team-slot-grid" onPointerCancel={cancelTeamSlotDrag} onPointerMove={moveTeamSlotDrag} onPointerUp={finishTeamSlotDrag}>
            {Array.from({ length: 3 }, (_, slotIndex) => {
              const id = teamIds[slotIndex];
              const character = characters.find((item) => item.character_id === id);
              if (!id || !character) {
                return <button className="team-slot team-slot-empty" data-team-slot-index={slotIndex} disabled={!canAddToTeamSlot(slotIndex, teamIds.length)} key={`empty-${slotIndex}`} onClick={() => openCharacterLibrary(slotIndex)} type="button">
                  <span className="team-slot-plus" aria-hidden="true">＋</span>
                  <strong>添加角色</strong>
                  <small>第 {slotIndex + 1} 个队伍槽位</small>
                </button>;
              }
              const isOperator = id === currentOperatorId;
              return <article
                aria-grabbed={draggingTeamSlot === slotIndex}
                className={`team-slot team-slot-filled ${isOperator ? "team-slot-operator" : ""} ${draggingTeamSlot === slotIndex ? "team-slot-dragging" : ""}`}
                data-team-slot-index={slotIndex}
                key={id}
              >
                <button className="team-slot-select" type="button" aria-label={`选择${character.display_name}为主控`} aria-pressed={isOperator}
                  onPointerDown={(event) => beginTeamSlotDrag(slotIndex, event)}
                  onClick={(event) => {
                    if (event.detail > 0 && suppressTeamSlotClick.current) { suppressTeamSlotClick.current = false; return; }
                    suppressTeamSlotClick.current = false;
                    applyTeamAction({ type: "set-current-operator", characterId: id });
                    setEditedCharacterId(id);
                  }}>
                <span className="team-slot-art">
                  <img alt={character.display_name} draggable={false} src={character.image_path} style={{ objectPosition: character.image_object_position }} />
                  <span className="rarity">{character.rarity}</span>
                  {isOperator && <span className="operator-badge">当前操作</span>}
                  <span className="team-slot-drag-hint" aria-hidden="true">⠿ 拖动交换</span>
                </span>
                <span className="team-slot-copy"><strong>{character.display_name}</strong><small>{specialtyLabel(character.specialty)} · {elementLabel(character.element)}</small></span>
                </button>
                <div className="team-slot-actions">
                  <button className="secondary-button team-slot-edit" aria-label={`编辑${character.display_name}装备，不切换主控`} type="button" onClick={()=>editCharacter(id)}>编辑</button>
                  <button className="secondary-button" onClick={() => openCharacterLibrary(slotIndex)} type="button">组队</button>
                  <button className="secondary-button team-slot-move" disabled={slotIndex===0} aria-label={`将${character.display_name}前移一位`} type="button" onClick={()=>applyTeamAction({type:'swap-slots',firstSlot:slotIndex,secondSlot:slotIndex-1})}>↑</button>
                  <button className="secondary-button team-slot-move" disabled={slotIndex===teamIds.length-1} aria-label={`将${character.display_name}后移一位`} type="button" onClick={()=>applyTeamAction({type:'swap-slots',firstSlot:slotIndex,secondSlot:slotIndex+1})}>↓</button>
                  <button aria-label={`从队伍移除${character.display_name}`} className="secondary-button team-slot-remove" onClick={() => applyTeamAction({ type: "remove-character", characterId: id })} type="button">×</button>
                </div>
              </article>;
            })}
          </div>
          {selectedCurrent && <div className="selection-summary"><span className="eyebrow">CURRENT OPERATOR</span><strong>{selectedCurrent.display_name}</strong><span className="muted">{selectedCurrent.character_id} · {supportingIds.length} 名支援角色</span></div>}
          <button className="secondary-button roster-import" type="button" onClick={()=>openCharacterLibrary(teamIds.length < 3 ? teamIds.length : teamIds.indexOf(currentOperatorId), true)}>↓ 从米游社加载角色</button>
        </section>
          <div className="glass-card sidebar-panel">
          <LivePanel
            teamIds={teamIds}
            currentOperatorId={currentOperatorId}
            characters={characters}
            editorViews={editorViews}
            previews={buildPreviews}
            loading={loading}
          />
          </div>
          <p className="workspace-note">米游社资料只读。队伍草稿保存在当前标签页。</p>
        </aside>
        <section className="glass-card configuration-panel" id="configuration-section">
          <div className="workbench-tabs" role="tablist" aria-label="配置类型">{([{id:'equipment',label:'角色装备',icon:'◇'},{id:'target',label:'敌人与场地',icon:'◎'},{id:'rules',label:'场景与规则',icon:'☷'}] as const).map((tab,index,tabs)=><button type="button" role="tab" id={`tab-${tab.id}`} aria-selected={workbenchTab===tab.id} aria-controls={`${tab.id==='equipment'?'equipment':tab.id==='target'?'target':'rules'}-section`} tabIndex={workbenchTab===tab.id?0:-1} key={tab.id} onClick={()=>showWorkbench(tab.id)} onKeyDown={event=>{const next=event.key==='ArrowRight'?(index+1)%tabs.length:event.key==='ArrowLeft'?(index+tabs.length-1)%tabs.length:event.key==='Home'?0:event.key==='End'?tabs.length-1:null;if(next!==null){event.preventDefault();showWorkbench(tabs[next].id);document.getElementById(`tab-${tabs[next].id}`)?.focus();}}}><span aria-hidden="true">{tab.icon}</span>{tab.label}</button>)}</div>
        <section className="build-panel workbench-tabpanel" id="equipment-section" role="tabpanel" aria-labelledby="tab-equipment" hidden={workbenchTab!=='equipment'}>
          <div className="editor-character-tabs" role="group" aria-label="选择要编辑的角色，不改变主控">{teamIds.map(id=><button type="button" aria-pressed={editedId===id} key={id} onClick={()=>setEditedCharacterId(id)}>{characters.find(character=>character.character_id===id)?.display_name??id}<small>{id===currentOperatorId?'主控':'支援'}</small></button>)}</div>
          <div className="build-character-fields">
            {teamIds.length === 0
              ? <div className="empty-team-hint"><strong>构筑从一名角色开始</strong><p>添加队伍角色，或加载已保存的米游社资料。</p><div className="empty-team-actions"><button className="primary-button" type="button" onClick={()=>openCharacterLibrary(0)}>添加角色</button><button className="secondary-button" type="button" onClick={()=>openCharacterLibrary(teamIds.length < 3 ? teamIds.length : teamIds.indexOf(currentOperatorId), true)}>加载米游社资料</button></div></div>
              : teamIds.filter(id=>id===editedId).map((id) => {
              const driveView = driveDiscViews[id];
              const selectedDiscs = driveDiscSelections[id] ?? [];
              const preview = buildPreviews[id];
              const character = characters.find((item) => item.character_id === id);
              const selectedWengine = wengines.find((item) => item.wengine_id === wengineSelections[id]?.id);
              const feedback = equipmentFeedback[id];
              const roleLabel = id === currentOperatorId ? "主控角色" : "支援角色";
              const collapsed = collapsedEquipment[id] ?? false;
              const imported = miyousheBuilds[id];
              const progressFields = editorViews[id]?.compile_config_fields.filter(isCharacterProgressField) ?? [];
              return (
                <article className="build-character build-character-equipment" key={id}>
                  <header className="build-character-heading">
                    <div className="build-character-identity">
                      {character ? <img alt="" src={character.image_path} style={{ objectPosition: character.image_object_position }} /> : <span className="build-character-avatar">?</span>}
                      <div>
                        <span className="build-character-role">{roleLabel} · 编辑副本</span>
                        <strong>{character?.display_name ?? id}</strong>
                        <small>{character ? `${specialtyLabel(character.specialty)} · ${elementLabel(character.element)}` : id}</small>
                      </div>
                    </div>
                    <div className="equipment-tools">
                      <button className="toolbar-button equipment-collapse" type="button" aria-expanded={!collapsed} aria-controls={`equipment-details-${id}`} onClick={() => setCollapsedEquipment((current) => ({ ...current, [id]: !collapsed }))}>{collapsed ? "展开装备配置 ▾" : "折叠装备配置 ▴"}</button>
                      <>

                      <button className="toolbar-button" type="button" onClick={() => equipmentImportInputRefs.current[id]?.click()}>
                        <span aria-hidden="true">↓</span> 导入配置
                      </button>
                      <button className="toolbar-button" type="button" onClick={() => exportEquipmentConfig(id)}>
                        <span aria-hidden="true">↑</span> 另存配置
                      </button>
                      <input
                        ref={(element) => { equipmentImportInputRefs.current[id] = element; }}
                        className="sr-only"
                        type="file"
                        accept="application/json,.json"
                        aria-label={`${character?.display_name ?? id}装备配置文件`}
                        onChange={(event) => {
                          const file = event.currentTarget.files?.[0];
                          event.currentTarget.value = "";
                          if (file) void importEquipmentConfig(id, file);
                        }}
                      />
                      </>
                    </div>
                  </header>
                  <EffectiveStatsPanel discs={selectedDiscs} selected={effectiveFor(id)} specialty={character?.specialty}
                    officialCount={imported?.count} collapsed={collapsed}
                    sourceLabel={effectiveOverrides[id] !== undefined ? '自定义方案' : imported?.stats !== null && imported?.stats !== undefined ? '米游社默认方案' : imported ? '未读取到方案 · 当前使用职业预设，可自行修改' : '职业预设 · 可自行修改'}
                    onChange={stats=>setEffectiveOverrides(current=>({...current,[id]:stats}))}
                    onReset={()=>setEffectiveOverrides(current=>{const next={...current};delete next[id];return next;})}/>
                  {feedback && <p role="status" className={`equipment-feedback ${feedback.kind}`}>{feedback.kind === "success" ? "✓" : "!"} {feedback.message}</p>}
                  {collapsed && <dl className="equipment-compact-summary">
                    <div><dt>角色等级</dt><dd>{characterLevels[id] ?? 60} 级</dd></div>
                    <div><dt>影画层数</dt><dd>{String(configs[id]?.cinema_level ?? 0)} 层</dd></div>
                    <div className="equipment-compact-wengine"><dt>音擎</dt><dd>{selectedWengine?.display_name ?? "未装备"}</dd></div>
                    <div><dt>精炼</dt><dd>{selectedWengine ? `${wengineSelections[id]?.refinement ?? 1} 阶` : "—"}</dd></div>
                  </dl>}
                  <div id={`equipment-details-${id}`} hidden={collapsed}>
                  <div className="subsection-heading"><h3>角色养成</h3><span className="subsection-badge">装备与技能等级</span></div>
                  <div className="character-progress-layout">
                  <div className="build-level-strip">
                    <NumberField
                      label="角色等级"
                      value={characterLevels[id] ?? 60}
                      integer
                      min={1}
                      max={60}
                      unit="级"
                      helper="可编辑范围 1–60"
                      onCommit={(value) => updateCharacterLevel(id, value)}
                    />
                  </div>

                  <div className="character-growth-fields">{progressFields.filter(field=>["core_level","cinema_level","potential_level"].includes(field.field_id)).map(field=>renderCompileField(id,field))}</div>
                  </div>
                  {progressFields.some(field=>field.field_id.startsWith("skill_level:"))&&<details className="character-progress-config"><summary>技能等级</summary><div className="character-progress-grid">{progressFields.filter(field=>field.field_id.startsWith("skill_level:")).map(field=>renderCompileField(id,field))}</div></details>}

                  <div className="equipment-build-details">
                    <div className="subsection-heading"><div><span className="eyebrow">W-ENGINE</span><h3>音擎</h3></div><span className="subsection-badge">音擎构筑</span></div>
                    <div className="wengine-fields">
                      <div className="wengine-selection-field"><div className="select-field wengine-select"><span>音擎</span><WEnginePicker engines={wengines} characterId={id} specialty={character?.specialty} selectedId={wengineSelections[id]?.id} specialtyLabel={specialtyLabel} onSelect={(wengineId) => selectWengine(id, wengineId)} /></div>{selectedWengine && selectedWengine.specialty !== character?.specialty && <small className="wengine-specialty-warning">职业与音擎专精不匹配，仅基础属性和主词条生效。</small>}</div>
                      <NumberField label="音擎等级" value={wengineSelections[id]?.level ?? 60} integer min={60} max={60} unit="级" helper="当前构筑等级上限" readOnly />
                      <NumberField label="精炼" value={wengineSelections[id]?.refinement ?? 1} integer min={1} max={5} unit="阶" helper="范围 1–5 阶" onCommit={(value) => updateWengineSelection(id, { ...(wengineSelections[id] ?? { id: "", level: 60 }), refinement: value })} />
                    </div>
                  </div>

                  <div className="drive-disc-section-wrap">
                    <div className="subsection-heading drive-disc-area-heading"><div><span className="eyebrow">DRIVE DISCS</span><h3>驱动盘</h3></div><div className="drive-disc-area-actions"><span className="subsection-badge">6 个槽位</span><button className="toolbar-button" type="button" disabled={selectedDiscs.length === 0} onClick={() => setCharacterDriveDiscs(id, [])}>清除全部驱动盘</button></div></div>
                    <div className="drive-disc-grid">
                      {(driveView?.slot_schemas ?? []).map((schema) => {
                        const disc = selectedDiscs.find((item) => item.slot === schema.slot);
                        const discPreview = preview?.drive_discs.find((item) => item.slot === schema.slot);
                        return <DriveDiscTile key={`${id}-disc-${schema.slot}`} ownerName={character?.display_name??id} schema={schema} disc={disc} preview={discPreview} sets={driveDiscSets} options={driveView?.substat_options??[]} formatValue={formatDriveValue} onEdit={()=>setActiveDisc({owner:id,slot:schema.slot})}/>;
                      })}
                    </div>
                    {driveView && driveView.set_counts.length > 0 && <div className="drive-set-summary"><span className="drive-set-summary-label">套装统计</span>{driveView.set_counts.map((item) => <span key={item.set_id}>{driveDiscSets.find((set) => set.set_id === item.set_id)?.display_name ?? item.set_id} ×{item.count}</span>)}</div>}
                  </div>
                  </div>
                </article>
              );
            })}
          </div>
          <p className="workspace-note">修改装备自动更新局外预览；伤害需手动计算。当前配置为独立编辑副本。</p>
        </section>
          <section className="target-section workbench-tabpanel" id="target-section" role="tabpanel" aria-labelledby="tab-target" hidden={workbenchTab!=='target'}>
          <div className="section-heading compact"><div><p className="eyebrow">TARGET & FIELD</p><h2>敌人与场地</h2></div></div>
          <div className="target-mode-cards" role="group" aria-label="计算模式">{([{id:'normal',name:'普通怪物',note:'真实怪物 · 自由调整'},{id:'shiyu',name:'式舆防卫战',note:'选择期数与上下半场'},{id:'boss',name:'危局强袭战',note:'Boss 与场地增益'}] as const).map(item=><button type="button" key={item.id} aria-pressed={targetMode===item.id} onClick={()=>changeTargetMode(item.id)}><strong>{item.name}</strong><small>{item.note}</small></button>)}</div>
          {targetMode!=='normal' && <EndgamePanel visibleRules={preview?.rules ?? []} visibleControls={preview?.controls ?? []} initialSelection={draftSelection.current} mode={targetMode} enemyOverrides={endgameEnemyOverrides} teamPayload={{primary_character_id:currentOperatorId,team_character_ids:teamIds,compile_configs:Object.fromEntries(teamIds.map(id=>[id,{core_level:7,cinema_level:0,...configs[id]}]))}} onChange={changeEndgame}/>}
          {targetMode==='normal' && <>
          <div className="enemy-picker">
            <label><span>搜索怪物</span><input value={enemyQuery} onChange={e=>setEnemyQuery(e.target.value)} placeholder="怪物名称、阵营或 ID"/></label>
            <label><span>目标怪物</span><select value={enemyId} onChange={e=>selectEnemy(e.target.value)}>{enemyCatalog?.enemies.filter(e=>e.variants.length && (e.enemy_id===enemyId || `${e.display_name} ${e.faction??''} ${e.enemy_id}`.toLowerCase().includes(enemyQuery.trim().toLowerCase()))).map(e=><option key={e.enemy_id} value={e.enemy_id}>{e.display_name} · {e.enemy_id.split(':')[1]}</option>)}</select></label>
            <label><span>怪物变体</span><select value={enemyVariantId} onChange={e=>{const variant=selectedEnemy?.variants.find(v=>v.variant_id===e.target.value);if(variant){setEnemyVariantId(variant.variant_id);applyEnemyDefaults(variant);}}}>{selectedEnemy?.variants.map(v=><option key={v.variant_id} value={v.variant_id}>变体 {v.variant_id}{v.variant_id===selectedEnemy.default_variant_id?'（默认）':''}</option>)}</select></label>
            <p className="control-section-hint">{selectedEnemy?.faction} · {selectedEnemy?.rank} · Nanoka 正式版 {enemyCatalog?.source_version}{selectedEnemy?.page_url && <> · <a href={selectedEnemy.page_url} target="_blank" rel="noreferrer">查看怪物资料</a></>}</p>
            <div className="enemy-picker-actions"><label className="effective-stat-option"><input type="checkbox" checked={enemyDefenseAutomatic} onChange={e=>setEnemyDefenseAutomatic(e.target.checked)}/>防御随怪物等级自动更新</label><button className="secondary-button" type="button" disabled={!selectedEnemyVariant} onClick={()=>selectedEnemyVariant && applyEnemyDefaults(selectedEnemyVariant)}>恢复怪物默认属性</button></div>
          </div>
          </>}
          {targetMode!=='normal' && endgameEditor && <button className="secondary-button" type="button" onClick={()=>applyEndgameEnemy(endgameEditor.defaults)}>恢复场地目标默认属性</button>}
          <div className="target-fields">
            <NumberField label="等级" value={enemyLevel} integer min={1} max={80} unit="级" helper="敌人等级 1–80" onCommit={setEnemyLevel} />
            <NumberField label="防御力" value={targetMode!=='normal' && endgameEditor?.defaults.initial_defense===null && !manualEnemyFields.includes('initial_defense')?null:enemyDefenseAutomatic || targetMode!=='normal' && enemyDefense===endgameEditor?.defaults.initial_defense?Number(enemyDefense.toFixed(4)):enemyDefense} min={0} helper={targetMode!=='normal' && endgameEditor?.defaults.initial_defense===null && !manualEnemyFields.includes('initial_defense')?'源未提供，请明确填写':targetMode!=='normal' && enemyDefense===endgameEditor?.defaults.initial_defense?'本期房间目标的默认防御':enemyDefenseAutomatic?'按怪物等级成长曲线读取':'手动调整值'} onCommit={value=>{setEnemyDefenseAutomatic(false);setEnemyDefense(value);setManualEnemyFields(current=>[...new Set([...current,'initial_defense'])]);}} />
            {ENEMY_RESISTANCE_FIELDS.map(({ element, label }) => <NumberField key={element} label={label} value={enemyResistances[element]} unit="%" displayAsPercent helper={targetResistanceSource && element in targetResistanceSource?'怪物伤害抗性 · 可手动调整':'源未提供 · 手动输入值'} onCommit={(value) => updateEnemyResistance(element, value)} />)}
            <NumberField label="失衡易伤加成" value={targetMode!=='normal' && endgameEditor?.defaults.stun_vulnerability_bonus===null && !manualEnemyFields.includes('stun_vulnerability_bonus')?null:stunVulnerability} unit="%" displayAsPercent helper={targetMode!=='normal' && endgameEditor?.defaults.stun_vulnerability_bonus===null && !manualEnemyFields.includes('stun_vulnerability_bonus')?'源未提供，请明确填写':'额外易伤，50% 对应总倍率 1.5×'} onCommit={value=>{setStunVulnerability(value);setManualEnemyFields(current=>[...new Set([...current,'stun_vulnerability_bonus'])]);}} />
            <NumberField label="减易伤" value={enemyDamageReduction} unit="%" displayAsPercent helper="目标减伤 · 按百分比输入" onCommit={setEnemyDamageReduction} />
            <label className="check-field"><span>当前处于失衡</span><input type="checkbox" checked={enemyIsStunned} onChange={(event) => setEnemyIsStunned(event.target.checked)} /></label>
          </div>
          <p className="target-resistance-note">烈霜、玄墨、凛刃分别沿用冰、以太、物理抗性。</p>
          {targetResistanceSource && !('luminance' in targetResistanceSource) && <p className="target-resistance-note">源数据未提供流明抗性，流明伤害计算前需手动确认。<button className="secondary-button" type="button" onClick={()=>setManualResistanceElements(current=>current.includes('luminance')?current:[...current,'luminance'])}>{manualResistanceElements.includes('luminance')?'已确认流明抗性':'确认当前流明抗性输入'}</button></p>}
          </section>
        <section className="controls-panel workbench-tabpanel" id="rules-section" role="tabpanel" aria-labelledby="tab-rules" hidden={workbenchTab!=='rules'}>
          <div className="section-heading"><div><p className="eyebrow">03 / SCENARIO</p><h2>场景与规则</h2></div>{loading && <span className="muted">读取中…</span>}</div>
          <p className="skill-scope" aria-live="polite">{previewIssue ? `暂时无法筛选：${previewIssue}` : !selectedMove ? "请先选择招式" : !preview || loading ? "正在核对当前招式…" : `${selectedMove.label} · ${displayedRules.length} 项相关规则`}</p>
          <div className="config-field-grid">{displayedConfig.map(({ owner, field }) => renderCompileField(owner, field))}</div>
          {displayedConditions.length > 0 && <div className="control-list"><div className="section-heading compact"><div><p className="eyebrow">CHARACTER STATES</p><h2>角色状态</h2><p className="control-section-hint">只显示可直接理解的独立状态；招式倍率在右侧招式下拉框中选择。</p></div></div>{displayedConditions.map((condition) => <label className="toggle-row" key={condition.condition_id}><span><strong>{condition.label}</strong><small>{condition.resolution==="user-selected"?"手动选择":"配置决定"} · 影响相关规则</small></span><input type="checkbox" checked={condition.condition_id === WEATHERED && autoWeathered || conditionCheckboxChecked(condition.condition_id, condition.value, conditionValues)} onChange={(event) => { explicitConditionValuesRef.current[condition.condition_id] = event.target.checked; const next = { ...conditionValuesRef.current, [condition.condition_id]: event.target.checked }; commitConditionValues(next); void loadEditors(teamIds, currentOperatorId, configs, next, { conditionValues: next }); }} /></label>)}</div>}
          {(preview?.conditions.includes(PHASE_DAMAGE) || preview?.conditions.includes(PHASE_SHIFT)) && <label className="select-field prism-control">
            <span>蕾米埃尔 · 曙色颂·转辉（E）</span>
            <select aria-label="相变时流与全队增伤" value={conditionValues[PHASE_SHIFT] ? "active" : conditionValues[PHASE_DAMAGE] ? "lingering" : "inactive"}
              onChange={e=>{
                const selected = { [PHASE_SHIFT]: e.target.value === "active", [PHASE_DAMAGE]: e.target.value !== "inactive" };
                Object.assign(explicitConditionValuesRef.current, selected);
                const next = {...conditionValuesRef.current, ...selected};
                commitConditionValues(next);
                void loadEditors(teamIds,currentOperatorId,configs,next,{conditionValues:next});
              }}>
              <option value="inactive">尚未进入或增伤已过期</option>
              <option value="active">相变时流中 · 全队增伤生效</option>
              <option value="lingering">已退出 · 进入后仍在60秒内</option>
            </select>
            <small>全队普通增伤随特殊技等级提升。{activeRemielleCinema >= 1 ? "一影的队友属性异常增伤仅在相变时流中生效。" : "再次进入时刷新60秒。"}</small>
          </label>}
          {preview?.conditions.includes("condition:remielle:enemy-prism-active") && <label className="select-field prism-control">
            <span>幻色来源 · 流明积蓄点</span>
            <select aria-label="幻色来源" value={conditionValues["condition:remielle:enemy-prism-active"] ? prismSource || "active" : ""}
              onChange={e=>{
                const id="condition:remielle:enemy-prism-active";
                setPrismSource(e.target.value);
                explicitConditionValuesRef.current[id]=Boolean(e.target.value);
                const next={...conditionValuesRef.current,[id]:Boolean(e.target.value)};
                commitConditionValues(next);
                void loadEditors(teamIds,currentOperatorId,configs,next,{conditionValues:next});
              }}>
              <option value="">未施加或已过期</option>
              <option value="basic4">普通攻击·蹁跹第四段结束后（1 点）</option>
              <option value="ex">强化特殊技·曙色颂结束后（2 点）</option>
              <option value="chain">连携技·交叠舞步结束后（2 点）</option>
              <option value="phase">相变时流期间的自主攻击已施加积蓄点</option>
              <option value="active">目标已有幻色</option>
              <option value="lingering">幻色消失后 8 秒内</option>
            </select>
            <small>按本次结算前的状态选择。额外能力生效且达到二影时，异常角色的属性异常与耀变无视 15% 防御。</small>
          </label>}
          {flareSelected && <div className="control-list remielle-source-slots">
            <div className="section-heading compact"><div><p className="eyebrow">VIRTUAL VOID SOURCES</p><h2>虚曜来源槽</h2><p className="control-section-hint">最多选择三个来源；普通来源读取队友当前面板，特殊来源使用蕾米埃尔自身快照。留空表示没有该来源。</p></div></div>
            {effectiveRemielleSourceSlots.map((value, index) => <label className="select-field" key={`remielle-source-slot-${index}`}>
              <span>来源 {index + 1}</span>
              <select value={value} onChange={(event) => setRemielleSourceSlotOverrides((current) => {
                const next = [...(current ?? defaultRemielleSourceSlots)];
                next[index] = event.target.value;
                return next;
              })}>
                <option value="">空槽</option>
                {remielleOrdinarySourceOptions.map((item) => <option key={item.key} value={item.key}>
                  普通虚曜 · {item.characterName} · {elementLabel(item.element)}
                </option>)}
                {activeRemielleCinema >= 1 && <option value="special-entry">特殊虚曜 · 入场来源</option>}
                {activeRemielleCinema >= 4 && <option value="special-refill">特殊虚曜 · 影画4补充</option>}
                {activeRemielleCinema >= 6 && <option value="special-basic4">特殊虚曜 · 普攻第四段来源（25%）</option>}
              </select>
            </label>)}
          </div>}
          {showPolarSource && <div className="control-list yanagi-polar-source">
            <div className="section-heading compact"><div><p className="eyebrow">POLAR DISORDER SOURCE</p><h2>{showKafkaSource ? "掣电与极性紊乱来源" : "本次极性紊乱来源"}</h2><p className="control-section-hint">选择队伍中一条当前普通异常记录；普通异常事件本身不会自动触发极性紊乱。</p></div></div>
            <label className="select-field"><span>异常来源</span><select value={effectivePolarAnomalySource?.key ?? ""} onChange={(event) => setYanagiPolarSourceKey(event.target.value || null)}>
              {yanagiAnomalySources.map((option) => <option key={option.key} value={option.key}>
                {characters.find((character) => character.character_id === option.characterId)?.display_name ?? option.characterId} · {elementLabel(option.element)}
              </option>)}
            </select></label>
          </div>}
          {showBurniceDischargeSource && <div className="control-list yanagi-polar-source">
            <div className="section-heading compact"><div><p className="eyebrow">BURNICE DISCHARGE SOURCE</p><h2>灼热抛接异放来源</h2><p className="control-section-hint">选择当前队伍中的一条异常记录；默认使用柏妮思自身灼烧。来源按当前面板结算，不切换操作角色。</p></div></div>
            <label className="select-field"><span>异常来源</span><select value={effectiveBurniceAnomalySource?.key ?? ""} onChange={(event) => setBurniceAnomalySourceKey(event.target.value || null)}>
              {burniceAnomalySources.map((option) => <option key={option.key} value={option.key}>
                {characters.find((character) => character.character_id === option.characterId)?.display_name ?? option.characterId} · {elementLabel(option.element)}
              </option>)}
            </select></label>
          </div>}
          {showGraceDischargeSource && <div className="control-list yanagi-polar-source">
            <div className="section-heading compact"><div><p className="eyebrow">GRACE DISCHARGE SOURCE</p><h2>脉冲手雷异放来源</h2><p className="control-section-hint">选择当前队伍的一条异常记录；默认使用格莉丝自身感电。来源按当前面板结算，不切换操作角色。</p></div></div>
            <label className="select-field"><span>异常来源</span><select value={effectiveGraceAnomalySource?.key ?? ""} onChange={(event) => setGraceAnomalySourceKey(event.target.value || null)}>
              {graceAnomalySources.map((option) => <option key={option.key} value={option.key}>
                {characters.find((character) => character.character_id === option.characterId)?.display_name ?? option.characterId} · {elementLabel(option.element)}
              </option>)}
            </select></label>
          </div>}
          {(showAriaDischargeSource || showNangongDischargeSource || showPromeiaDischargeSource || showPhoenixSource) && <div className="control-list yanagi-polar-source">
            <div className="section-heading compact"><div><p className="eyebrow">DISCHARGE SOURCE</p><h2>异放原异常来源</h2><p className="control-section-hint">选择一条当前队伍的普通异常记录，默认使用触发者自身属性。来源按当前面板结算。</p></div></div>
            <label className="select-field"><span>原异常来源</span><select value={effectiveDischargeAnomalySource?.key ?? ""} onChange={(event) => setDischargeAnomalySourceKey(event.target.value || null)}>
              {dischargeAnomalySources.map((option) => <option key={option.key} value={option.key}>
                {characters.find((character) => character.character_id === option.characterId)?.display_name ?? option.characterId} · {elementLabel(option.element)}
              </option>)}
            </select></label>
          </div>}
          {displayedParameters.length > 0 && <div className="parameter-list"><div className="section-heading compact"><div><p className="eyebrow">SCENARIO PARAMETERS</p><h2>次数与数值输入</h2></div></div><div className="parameter-field-grid">{displayedParameters.map((parameter) => {
            const isSelectedDisorderDuration = disorderDurationParameter?.parameter_id === parameter.parameter_id;
            const durationControl = isSelectedDisorderDuration
              ? disorderDurationControl(
                parameter,
                disorderDurationExtraEnabled,
                explicitParameterIds.has(parameter.parameter_id),
                parameterValues[parameter.parameter_id] !== undefined
                  ? parameterValues[parameter.parameter_id]
                  : parameter.value,
                selectedMove?.element === "ice:lieshuang" ? 20 : 10,
              )
              : null;
            const currentValue = durationControl
              ? durationControl.value
              : (parameterValues[parameter.parameter_id] !== undefined ? parameterValues[parameter.parameter_id] : parameter.value);
            const maximum = durationControl?.maximum ?? parameter.maximum;
            return <NumberField key={parameter.parameter_id} label={parameter.label} value={currentValue} integer min={parameter.minimum} max={maximum ?? undefined} unit={parameter.parameter_id.includes("count") || parameter.parameter_id.includes("repeat") ? "次" : undefined} helper={parameter.resolution==="user-selected"?"手动输入":"配置决定"} placeholder={currentValue === null ? "未指定" : undefined} onCommit={(value) => { if (parameter.parameter_id === selectedTimeId) setWindHalfTick(""); setExplicitParameterIds((current) => new Set([...current, parameter.parameter_id])); setParameterValues((current) => ({ ...current, [parameter.parameter_id]: value })); }} />;
          })}</div></div>}
          <details className="rule-disclosure" hidden={!displayedRules.length} open><summary>技能与装备规则 <small>{displayedRules.length} 项</small></summary><div className="rule-list">{displayedRules.map((rule) => <div className={`rule-row ${rule.availability !== "available" ? "disabled" : ""}`} key={rule.rule_id}><div className="rule-description">
              <strong>{rule.label}</strong>
              <small>{rule.source_label !== rule.label && rule.source_label + " · "}{rule.eligibility === "ineligible" ? "适用条件未满足" : rule.availability === "available" ? "可用" : "条件未满足"}</small>
              {rule.rule_id.startsWith("rule:drive-disc:34100:") && <small>
                {rule.eligibility === "ineligible"
                  ? (rule.rule_id.endsWith(":luminance-anomaly") ? "需要四件套，且装备者自身为流明属性" : "需要装备四件套")
                  : rule.condition_ids.length === 0 ? "后台持续生效"
                  : rule.availability === "available" ? "进场或切为主控后 15 秒内"
                  : "请在角色状态中开启「谶羽之誓·进场或切为主控后仍在15秒内」"}
              </small>}
              {rule.modifiers?.map((m,i) => <div className="rule-value" key={i}>{ruleModifierSummary(m, stacks[rule.rule_id] ?? rule.stack.default,
                allParameters.find(p=>p.parameter_id===m.parameter_id)?.label,
                characters.find(c=>c.character_id===m.source_character_id)?.display_name)}
                {m.effect_id && preview?.conversions[m.effect_id] != null &&
                  <b className="conversion-result">{enabledRules.has(rule.rule_id) ? "当前转化" : "启用后可转化"} · {ruleModifierSummary({...m,value:preview.conversions[m.effect_id]},stacks[rule.rule_id] ?? rule.stack.default)}</b>}
              </div>)}
              {preview?.conversions[rule.rule_id] != null && <b className="conversion-result">{enabledRules.has(rule.rule_id) ? "当前转化" : "启用后可转化"} · 暴击率 +{formatMultiplierPercent(preview.conversions[rule.rule_id])}</b>}
              {rule.original_text && <details><summary>技能或装备原文</summary><p>{cleanRuleText(rule.original_text)}</p></details>}
            </div><input aria-label={rule.label} disabled={!rule.toggleable} type="checkbox" checked={activeRuleIds.has(rule.rule_id)} onChange={(event) => toggleRule(rule.rule_id, event.target.checked)} />{rule.stack.minimum !== null && <NumberField className="stack-field" label="层数" unit="层" integer min={rule.stack.minimum} max={rule.stack.maximum ?? undefined} value={stackValueForDisplay(stacks[rule.rule_id], rule.stack.default, rule.stack.minimum)} helper={`范围 ${rule.stack.minimum}–${rule.stack.maximum ?? "∞"}`} onCommit={(value) => setStacks((current) => ({ ...current, [rule.rule_id]: value }))} />}</div>)}</div></details>
          {displayedTriggers.length > 0 && <><div className="section-heading compact"><div><p className="eyebrow">TRIGGER FACTS</p><h2>场景触发</h2><p className="control-section-hint">需要明确入场角色的 Effect 会在这里显示；留空时计算 trace 会标记为 blocked。</p></div></div><div className="trigger-field-grid">{displayedTriggers.map((trigger) => { const selectedActor = triggerActors[trigger.input_id]; return <label className={`trigger-field ${selectedActor ? "trigger-field-selected" : "trigger-field-missing"}`} key={trigger.input_id}><span>{trigger.label}</span><select value={selectedActor ?? ""} onChange={(event) => setTriggerActors((current) => { const next = { ...current }; if (event.target.value) next[trigger.input_id] = event.target.value; else delete next[trigger.input_id]; return next; })}><option value="">未指定</option>{trigger.actor_options.map((actor) => <option key={actor} value={actor}>{characters.find((item) => item.character_id === actor)?.display_name ?? actor}</option>)}</select><small>{selectedActor ? `已指定：${characters.find((item) => item.character_id === selectedActor)?.display_name ?? selectedActor}` : "⚠ 需要指定入场角色"}</small></label>; })}</div></>}
        </section>

        </section>
        <section className="glass-card result-panel" id="calculation-section">
          <div className="section-heading"><div><p className="eyebrow">03 / DAMAGE ANALYSIS</p><h2>招式结算</h2></div><span className="subsection-badge">{selectedCurrent?.display_name??'待配置'}</span></div>
          <label className="move-select"><span>{selectedCurrent?.display_name??'当前主控'} · 当前主控招式</span><select disabled={teamIds.length === 0} value={selectedMoveOption?.optionKey ?? ""} onChange={(event) => selectMoveOption(event.target.value)}><option value="" disabled>{moveSelectionIssue ?? "请选择招式"}</option>{moveOptions.map((option) => <option key={option.optionKey} value={option.optionKey}>{option.label}</option>)}</select></label>
          {hasSunbringer && <label className="ember-switch">
            <input type="checkbox" checked={showEmber} onChange={e=>setShowEmber(e.target.checked)}/>
            显示本次烬痕积攒量 <small>单独列出，不计入伤害</small>
          </label>}
          {hasWind && <section className="wind-query">
            <label className="select-field"><span>乱流试算 · 非风异常来源</span>
              <select disabled={loading} aria-label="乱流试算" value={windMode==="auto"?"":windSource?.move.entry_id??""} onChange={e=>selectWindSource(e.target.value)}>
                <option value="">按当前招式和场景规则结算</option>
                {windSources.map(({owner,move})=><option key={move.entry_id} value={move.entry_id}>
                  {characterNames[owner]} · {elementLabel(move.element!)}属性乱流
                </option>)}
              </select>
            </label>
            {!windSources.length ? <small>添加一名有普通紊乱入口的非风队员即可试算。</small>
              : !windSource || windMode==="auto" ? <small>选择异常来源可切换主控并直接试算乱流。普通紊乱默认按风化结算，取消勾选「目标当前处于风化状态」可关闭自动替换。</small>
              : <>
                <label className="select-field"><span>触发顺序</span><select value={windMode} onChange={e=>setWindMode(e.target.value)}>
                  <option value="full">先风化，再施加非风异常 · 满持续时间</option>
                  <option value="remaining">先非风异常，再风化 · 按剩余时间</option>
                </select></label>
                {windMode==="remaining" && <NumberField label="非风异常剩余时间" unit="秒" min={0}
                  max={windTime?.maximum!=null ? windTime.maximum/timeUnits : undefined}
                  value={windRemaining} disabled={loading}
                  onCommit={v=>{
                    if (!windTime) {setWindSeconds(v);return;}
                    setWindHalfTick(timeUnits===1 && v%1>=0.5 ? windTime.parameter_id : "");
                    setExplicitParameterIds(current=>new Set([...current,windTime.parameter_id]));
                    setParameterValues(current=>({...current,[windTime.parameter_id]:Math.floor(v*timeUnits)}));
                  }} />}
                <small>只计入伤害最高的一名风角色。可在结果中比较候选。</small>
              </>}
          </section>}
          {moveSelectionIssue && <p className="control-section-hint">⚠ {moveSelectionIssue}；未发送计算请求。</p>}
          <button className="primary-button calculate-button" disabled={calculationDisabled} onClick={calculate} type="button"><span>{calculating?'计算中…':'ϟ 计算伤害'}</span><kbd>Ctrl / ⌘ ↵</kbd></button>
          {calculation ? (
            <div className="calculation-output">
              {calculationContext&&<div className="calculation-context"><span>{calculationContext.operator} / {calculationContext.time}</span><small>{calculation.events.length} 个事件</small></div>}
              {calculation.scenario_provenance && <p className="control-section-hint">本次结果：{calculation.scenario_provenance.mode==='boss'?'危局':'式舆'} {calculation.scenario_provenance.season_id} · {calculation.scenario_provenance.room_name} · {calculation.scenario_provenance.target_name}</p>}
              {calculatedFingerprint!==calculationFingerprint && <p className="incomplete">配置已变化，请重新计算以更新伤害与词条收益。</p>}
              <div className="totals-grid">
                {(calculation.display_modes ?? ["non-crit", "expected", "full-crit"]).map((mode) => (
                  <div className={`total-card ${mode === "expected" ? "total-card-expected" : ""}`} key={mode}>
                    <small>{({ "non-crit": "不暴击", expected: "期望伤害", "full-crit": "满暴击" } as Record<string, string>)[mode] ?? mode}</small>
                    <div className="hit-amount"><strong>{formatNumber(calculation.totals[mode]?.value)}</strong>
                      {hasSunbringer && showEmber && <EmberGain value={calculation.totals[mode]?.ember_gain} />}
                    </div>
                    <span className={calculation.totals[mode]?.complete ? "complete" : "incomplete"}>
                      {calculation.totals[mode]?.complete ? "完整结算" : "部分结算"}
                    </span>
                  </div>
                ))}
              </div>
              {!!calculation.turbulence_candidates?.length && <details className="wind-query" open>
                <summary>乱流候选对比 · 仅最高值计入总计</summary>
                {calculation.turbulence_candidates.map(item=><div key={item.semantic_id} className="wind-candidate">
                  <strong>{characterNames[item.trigger_id]}{item.selected?" · 已计入":""}</strong>
                  <span>{item.multiplier===null?"倍率待定":formatMultiplierPercent(item.multiplier)}</span>
                  <b>{formatNumber(item.value)}</b>
                </div>)}
              </details>}
              {calculationContext&&<p className="result-target-note">◎ {calculationContext.target}</p>}
              {calculation.substat_gains && <SubstatGainPanel results={calculation.substat_gains} names={Object.fromEntries(characters.map(c=>[c.character_id,c.display_name]))}
                operatorId={currentOperatorId} effective={Object.fromEntries(teamIds.map(id=>[id,effectiveFor(id)]))} stale={calculatedFingerprint !== calculationFingerprint}/>}
              <div className="event-list"><div className="section-heading compact"><h2>伤害事件与计算依据</h2><span className="subsection-badge">{calculation.events.length} 个事件</span></div>
                {calculation.events.map((event) => {
                  const periodicAnomaly = event.damage_type === "anomaly"
                    && event.damage_subtype === "attribute-anomaly"
                    && event.repeat_count > 1;
                  const preferred=event.modes.expected??event.modes[event.display_modes?.[0]??'non-crit'];
                  return <article className="event-card" key={event.semantic_id}>
                    <button type="button" className="event-row" onClick={()=>setActiveEvent(event.semantic_id)}><span><strong>{event.label.replace(/来源槽 slot-(\d+)/g, "第 $1 个来源槽")}</strong><small>{event.element?elementLabel(event.element):'属性未标注'} · ×{event.repeat_count} · {preferred?.status==='calculated'?'完整结算':'部分结算'}</small></span><span className="hit-amount"><b>{formatNumber(preferred?.known_value)}</b>
                      {hasSunbringer && showEmber && <EmberGain value={preferred?.ember_gain} />}
                    </span><span aria-hidden="true">↗</span></button>
                    {activeEvent===event.semantic_id&&<ModalFrame drawer title={event.label.replace(/来源槽 slot-(\d+)/g, "第 $1 个来源槽")} subtitle={`${traceName(event.damage_subtype ?? event.damage_type)} · 重复 ${event.repeat_count} 次`} onClose={()=>setActiveEvent(null)}>
                      {calculatedFingerprint!==calculationFingerprint&&<p className="incomplete">配置已变化，此处为上次计算的事件。</p>}
                    <div className="event-values">
                      {(event.display_modes ?? ["non-crit", "expected", "full-crit"]).map((mode) => {
                        const modeResult = event.modes[mode];
                        return <span key={mode}>
                          <small>{({'expected':'期望','non-crit':'不暴击','full-crit':'满暴击'} as Record<string,string>)[mode]??mode} · {modeResult?.status==='calculated'?'完整结算':'部分结算'}{event.repeat_count > 1 ? " · 合计" : ""}</small>
                          <b>{formatNumber(modeResult?.known_value)}</b>
                          {hasSunbringer && showEmber && <EmberGain value={modeResult?.ember_gain} />}
                          {periodicAnomaly && modeResult?.value !== null && modeResult?.value !== undefined
                            && <small className="event-per-tick">每跳 {formatNumber(modeResult.value)}</small>}
                        </span>;
                      })}
                    </div>
                    <DamageRegions showEmber={showEmber} modes={event.modes} displayModes={event.display_modes}
                      dealer={event.dealer_id ?? currentOperatorId} panels={calculation.panel_traces}
                      trace={event.common_application_trace}>
                      {event.damage_subtype === "luminance" && <FlareFormula event={event} />}
                      {dischargeMultiplierSummary(event) && <p className="discharge-multiplier-summary">{dischargeMultiplierSummary(event)}</p>}
                      <AnomalyStrengthDetails event={event} names={characterNames} />
                    </DamageRegions>
                    <details className="event-details">
                      <summary>完整规则匹配与诊断</summary>
                      {event.common_application_trace && <EventTraceDetails
                        trace={event.common_application_trace}
                        rules={allRules}
                        conditions={allConditions}
                        conditionValues={conditionValuesRef.current}
                        enabledRuleIds={enabledRules}
                        formatNumber={formatNumber}
                        isEquipmentSource={isEquipmentSource}
                      />}
                      {Object.entries(event.modes).flatMap(([mode, item]) => item.diagnostics.map((diagnostic, index) => (
                        <p className="inline-diagnostic" key={`${mode}-${index}`}>{traceName(mode)} · {diagnostic.message}</p>
                      )))}
                    </details>
                    </ModalFrame>}
                  </article>;
                })}
              </div>
          {calculation && calculation.build_provenance.length > 0 && <><button type="button" className="result-detail-button" onClick={()=>setResultDetail('build')}>构筑来源明细 <small>{calculation.build_provenance.length} 项 ↗</small></button>{resultDetail==='build'&&<ModalFrame drawer title="构筑来源明细" onClose={()=>setResultDetail(null)}><div className="trace-list provenance-details">{teamIds.map((owner) => { const traces = calculation.build_provenance.filter((trace) => trace.character_id === owner); return traces.length > 0 && <div className="provenance-character-group" key={owner}><h4>{characters.find((item) => item.character_id === owner)?.display_name ?? owner}</h4>{traces.map((trace) => <div className="trace-row" key={trace.contribution_id}><span>{trace.source_label}</span><strong>{trace.value === null ? "?" : `+${formatNumber(trace.value)}`}</strong><small>{traceName(trace.stat)} · {traceName(trace.layer)}</small></div>)}</div>; })}</div></ModalFrame>}</>}
              <VivianPanelSourceResults results={(calculation.panel_source_results ?? []).filter(
                (source) => calculation.move_entry_id !== VIVIAN_DISCHARGE_ENTRY_ID || source.source_character_id !== VIVIAN_ID,
              )} />
              {calculation.panel_traces.length > 0 && <><button type="button" className="result-detail-button" onClick={()=>setResultDetail('panels')}>局内加成来源 <small>{calculation.panel_traces.length} 项 ↗</small></button>{resultDetail==='panels'&&<ModalFrame drawer title="局内加成来源" onClose={()=>setResultDetail(null)}><div className="trace-list provenance-details">
                {calculation.panel_traces.map((trace) => <div className="trace-row" key={`${trace.effect_id}-${trace.recipient_character_id}`}>
                  <span>{characterNames[trace.recipient_character_id] ?? "队友"}</span><strong>+{formatNumber(trace.resolved_value)}</strong>
                  <small>{trace.source_label ?? "面板加成"} · {calculationNodeLabel(trace.modifier_path)}</small>
                </div>)}
              </div></ModalFrame>}</>}
              {calculation.resolved_character_snapshots.length > 0 && <><button type="button" className="result-detail-button" onClick={()=>setResultDetail('snapshots')}>结算面板快照 <small>{calculation.resolved_character_snapshots.length} 名 ↗</small></button>{resultDetail==='snapshots'&&<ModalFrame drawer title="结算面板快照" onClose={()=>setResultDetail(null)}><div className="trace-list provenance-details">
                {calculation.resolved_character_snapshots.map((snapshot) => <div className="snapshot-row" key={snapshot.character_id}>
                  <strong>{characterNames[snapshot.character_id] ?? "代理人"}</strong>
                  <span>攻击力 {formatNumber(typeof snapshot.stats.attack === "number" ? snapshot.stats.attack : null)}</span>
                  <span>暴击率 {formatNumber(typeof snapshot.stats.crit_rate === "number" ? snapshot.stats.crit_rate : null)}</span>
                  <span>属性增伤 {formatElementBonus(snapshot.stats.element_damage_bonus, editorViews[snapshot.character_id]?.effective_damage_element ?? characters.find((character) => character.character_id === snapshot.character_id)?.element)}</span>
                </div>)}
              </div></ModalFrame>}</>}
              <button type="button" className="result-detail-button" onClick={()=>setResultDetail('diagnostics')}>本次诊断与说明 <small>{calculation.diagnostics.length} 项 ↗</small></button>
              {resultDetail==='diagnostics'&&<ModalFrame drawer title="本次诊断与说明" onClose={()=>setResultDetail(null)}>{calculation.diagnostics.length?<CalculationDiagnosticList diagnostics={calculation.diagnostics}/>:<p className="complete">本次计算没有额外诊断。</p>}</ModalFrame>}
            </div>
          ) : (
            <div className="empty-state">
              <span className="empty-icon">◈</span>
              <strong>{teamIds.length === 0 ? "先配置队伍角色" : "选择招式后开始结算"}</strong>
              <p className="muted">{teamIds.length === 0 ? "请从左侧角色槽位添加至少一名角色。" : "结果、派生事件和白盒说明将由计算内核返回。"}</p>
            </div>
          )}
        </section>
      </div>
      <nav className="mobile-workbench-nav" aria-label="移动工作台导航">{([{id:'team',label:'队伍',icon:'◫'},{id:'equipment',label:'装备',icon:'◇'},{id:'target',label:'目标',icon:'◎'},{id:'rules',label:'状态',icon:'☷'},{id:'results',label:'结算',icon:'ϟ'}] as const).map(item=><button type="button" aria-pressed={mobilePage===item.id} key={item.id} onClick={()=>{if(item.id==='equipment'||item.id==='target'||item.id==='rules')showWorkbench(item.id);else setMobilePage(item.id);window.scrollTo({top:0,behavior:'smooth'});}}><span aria-hidden="true">{item.icon}</span>{item.label}</button>)}</nav>
      {libraryOpen && <ModalFrame wide explicitExit title="组建队伍"
        subtitle={librarySlot===null?"已满员。再次点击已选头像即可移出角色。":`点击头像配置第 ${librarySlot+1} 位，再次点击可取消选择。`}
        onClose={closeCharacterLibrary}>
        <div className="picker-controls">
          <div className="picker-slots">
            {[0,1,2].map(slot=>{
              const member=characters.find(c=>c.character_id===pickerSlots[slot]);
              return <button key={slot} type="button" aria-label={member ? `移除${member.display_name}` : `配置第 ${slot+1} 位`}
                aria-pressed={slot===librarySlot} onClick={()=>member ? selectLibraryCharacter(member.character_id) : setLibrarySlot(slot)}>
                <span>0{slot+1}</span>
                {member ? <img src={member.image_path} alt={member.display_name} style={{objectPosition:member.image_object_position}}/> : <b>＋</b>}
                <strong>{member?.display_name ?? "待选择"}</strong>
              </button>;
            })}
          </div>
          <div className="picker-sources">
            <button type="button" aria-pressed={!importDialogOpen} onClick={()=>setImportDialogOpen(false)}>手动配置</button>
            <button type="button" aria-pressed={importDialogOpen} onClick={()=>setImportDialogOpen(true)}>米游社角色</button>
          </div>
        </div>
        {importDialogOpen ? <MiyoushePanel defaultExpanded ready={characters.length>0&&wengines.length>0&&driveDiscSets.length>0}
          catalog={{wengines,driveDiscSets}} supportedCharacterIds={characters.map(character=>character.character_id)}
          team={pickerSlots} onRemove={selectLibraryCharacter} portraits={characters}
          onLoad={(config,source)=>{loadMiyousheCharacter(config,source);setEditedCharacterId(config.character_id);showWorkbench("equipment");}}/> : <>
            <div className="character-library-filters">
              <label><span>搜索角色</span><input value={libraryQuery} onChange={(event) => setLibraryQuery(event.target.value)} placeholder="名称、职业、属性或阵营" /></label>
              <label><span>职业</span><select value={librarySpecialty} onChange={(event) => setLibrarySpecialty(event.target.value)}><option value="">全部职业</option>{Array.from(new Set(characters.map((item) => item.specialty))).map((specialty) => <option key={specialty} value={specialty}>{specialtyLabel(specialty)}</option>)}</select></label>
              <label><span>属性</span><select value={libraryElement} onChange={(event) => setLibraryElement(event.target.value)}><option value="">全部属性</option>{Array.from(new Set(characters.map((item) => item.element))).map((element) => <option key={element} value={element}>{elementLabel(element)}</option>)}</select></label>
              <label><span>阵营</span><select value={libraryFaction} onChange={(event) => setLibraryFaction(event.target.value)}><option value="">全部阵营</option>{Array.from(new Set(characters.map((item) => item.faction))).filter(Boolean).map((faction) => <option key={faction} value={faction}>{faction}</option>)}</select></label>
            </div>
            <div className="portrait-grid" aria-live="polite">
              {filteredLibraryCharacters.map(character=><PortraitChoice key={character.character_id}
                character={character} detail={`${specialtyLabel(character.specialty)} · ${elementLabel(character.element)}`}
                slot={pickerSlots.indexOf(character.character_id)}
                disabled={!isCharacterSelectable(character.character_id,teamIds)}
                onPick={()=>selectLibraryCharacter(character.character_id)}/>)}
              {filteredLibraryCharacters.length===0 && <div className="library-empty">没有符合筛选条件的角色。</div>}
            </div>
        </>}
      </ModalFrame>}
      {activeDisc&&teamIds.includes(activeDisc.owner)&&(()=>{const id=activeDisc.owner;const schema=driveDiscViews[id]?.slot_schemas.find(item=>item.slot===activeDisc.slot);if(!schema)return null;const driveView=driveDiscViews[id];const disc=driveDiscSelections[id]?.find(item=>item.slot===schema.slot);const discPreview=buildPreviews[id]?.drive_discs.find(item=>item.slot===schema.slot);return <ModalFrame drawer title={`${characters.find(character=>character.character_id===id)?.display_name??id} · ${schema.slot}号驱动盘`} subtitle="编辑立即更新当前副本与局外预览。" onClose={()=>setActiveDisc(null)} footer={<><span>本地角色资料保持导入时的配置</span><button type="button" className="primary-button" onClick={()=>setActiveDisc(null)}>完成</button></>}>
<DriveDiscCard
                          key={`${id}-disc-${schema.slot}`}
                          schema={schema}
                          disc={disc}
                          preview={discPreview}
                          driveDiscSets={driveDiscSets}
                          substatOptions={driveView?.substat_options ?? []}
                          diagnostics={driveView?.diagnostics ?? []}
                          onSelectSet={(setId) => selectDriveDiscSet(id, schema.slot, setId)}
                          onRemoveDisc={() => updateDriveDisc(id, schema.slot, null)}
                          onUpdateMain={(mainStat) => updateDriveDiscMain(id, schema.slot, mainStat)}
                          onUpdateSubstat={(index, next) => updateDriveDiscSubstat(id, schema.slot, index, next)}
                          onUpdateRoll={(index, delta) => updateDriveDiscSubstatRoll(id, schema.slot, index, delta)}
                          onRemoveSubstat={(index) => removeDriveDiscSubstatRow(id, schema.slot, index)}
                          onAddSubstat={(stat) => addDriveDiscSubstatRow(id, schema.slot, stat)}
                          formatValue={formatDriveValue}
                        />
        </ModalFrame>;})()}
      {helpOpen&&<ModalFrame title="工作台使用说明" onClose={()=>setHelpOpen(false)}>
        <ol className="help-steps"><li><strong>配置队伍</strong><p>点击头像连续选人，再点已选头像即可取消。点击“完成组队”退出。队伍中点击头像切换主控，拖动或用箭头调整顺序。</p></li><li><strong>调整构筑与目标</strong><p>有效词条随当前驱动盘重新统计。点击驱动盘卡片编辑；在敌人与场地页选择真实怪物或终局期数。</p></li><li><strong>计算与比较</strong><p>装备改动自动更新局外面板，伤害需点击计算。收益比较仅增加一条词条，不修改装备。</p></li><li><strong>保留配置</strong><p>米游社本地资料只读，再次导入会覆盖该账号资料。刷新当前标签页可恢复队伍和配置。长期保存请分别导出角色与终局场景。</p></li></ol>
      </ModalFrame>}
      {diagnostics.length > 0 && <section className="diagnostics glass-card"><p className="eyebrow">DIAGNOSTICS</p>{diagnostics.map((message) => <div className="diagnostic" key={message}><strong>API</strong><span>{message}</span></div>)}</section>}
      <footer className="workbench-footer"><span>ZZZ / COMBAT LAB</span><span>装备预览与伤害结算分别更新 · 配置可导出保存</span></footer>
    </main>
  );
}

function EmberGain({value}: {value?:number|null}) {
  return <span className="ember-gain">烬痕 {value==null ? "—" : `+${formatNumber(value)}`}</span>;
}

function FlareFormula({event}: {event: CalculationEvent}) {
  const values = Object.fromEntries((event.modes.expected?.calculation_breakdown ?? []).map(n=>[n.node, n.value]));
  const base = values["anomaly.luminance.base-multiplier"];
  const bonus = values["anomaly.luminance.flare-ap-contribution"];
  const cinema = values["anomaly.luminance.flare-cinema-multiplier"];
  const total = values["anomaly.luminance.multiplier"];
  if (base == null || bonus == null || cinema == null || total == null) return null;
  return <p className="discharge-multiplier-summary">
    耀变倍率 {formatMultiplierPercent(base)} × (1 + {formatMultiplierPercent(bonus)}){cinema !== 1 && ` × ${cinema}`} = {formatMultiplierPercent(total)}
  </p>;
}

function dischargeMultiplierSummary(event: CalculationEvent): string | null {
  if (event.damage_subtype !== "discharge") return null;
  const breakdown = event.modes.expected?.calculation_breakdown ?? [];
  const valueFor = (node: string) => breakdown.find((item) => item.node === node)?.value;
  const sourceTickMultiplier = valueFor("anomaly.discharge.original-anomaly-multiplier");
  const dischargeMultiplier = valueFor("discharge.proficiency-multiplier");
  const totalMultiplier = valueFor("anomaly.discharge.total-multiplier");
  if (typeof sourceTickMultiplier !== "number"
    || typeof dischargeMultiplier !== "number"
    || typeof totalMultiplier !== "number"
    || !Number.isFinite(sourceTickMultiplier)
    || !Number.isFinite(dischargeMultiplier)
    || !Number.isFinite(totalMultiplier)) return null;
  if (event.semantic_id.startsWith("event:character:1641:")) return `固定异放倍率 ${formatMultiplierPercent(totalMultiplier)}`;
  return `原异常每跳 ${formatMultiplierPercent(sourceTickMultiplier)} × 异放倍率 ${formatMultiplierPercent(dischargeMultiplier)} = 结算倍率 ${formatMultiplierPercent(totalMultiplier)}`;
}

function CalculationDiagnosticList({
  diagnostics,
}: {
  diagnostics: CalculationDiagnostic[];
}) {
  const unique = [...new Map(
    diagnostics.map((item) => [
      `${item.diagnostic_id ?? ""}:${item.message}:${item.blocking}`,
      item,
    ]),
  ).values()];
  const detailsOnly = unique.filter((item) => !item.blocking && item.details_only === true);
  const visible = unique.filter((item) => !detailsOnly.includes(item));
  if (visible.length === 0 && detailsOnly.length === 0) return null;
  return <>
    {visible.length > 0 && <div className="diagnostic-list">{visible.map((item, index) => <div className="diagnostic" key={`${item.diagnostic_id ?? item.message}-${index}`}><strong>{item.blocking ? "无法结算" : "说明"}</strong><span>{item.message}</span></div>)}</div>}
    {detailsOnly.length > 0 && <details className="calculation-notes">
      <summary><strong>计算说明</strong><small>{detailsOnly.length} 条</small></summary>
      <div className="calculation-note-list">{detailsOnly.map((item, index) => <article className="calculation-note" key={`${item.diagnostic_id ?? item.message}-${index}`}>
        <strong>{calculationNoteTitle(item.diagnostic_id)}</strong>
        <p>{item.message}</p>
        {item.original_text && <small>来源原文：{item.original_text}</small>}
        {item.candidates && item.candidates.length > 0 && <small>候选：{item.candidates.join("；")}</small>}
      </article>)}</div>
    </details>}
  </>;
}

function calculationNoteTitle(diagnosticId: string | undefined): string {
  return ({
    "unsupported:character:1331:core:prophecy-timing": "预言跳数",
    "unsupported:character:1331:core:feather-resource-sequence": "当前飞羽与护羽状态",
    "wengine:wengine:14133:result-scope": "专武异常精通层数",
  } as Record<string, string>)[diagnosticId ?? ""] ?? "静态计算说明";
}

function VivianPanelSourceResults({ results }: { results: NonNullable<CalculationView["panel_source_results"]> }) {
  if (results.length === 0) return null;
  return <section className="trace-list vivian-panel-source-results">
    <div className="section-heading compact"><div><p className="eyebrow">VIVIAN ANOMALY MUTATION</p><h3>薇薇安异放 · 来源角色面板</h3><p className="control-section-hint">按每名当前上场角色的面板分别结算，不并入上方招式总计。</p></div></div>
    <div className="vivian-panel-source-grid">{results.map((source) => <article className="vivian-panel-source-card" key={`${source.source_character_id}-${source.element}`}>
      <div className="vivian-panel-source-heading"><strong>薇薇安异放 · {source.source_character_name}/{elementLabel(source.element)}</strong><span className={source.totals.expected?.complete ? "complete" : "incomplete"}>{source.totals.expected?.complete ? "complete" : "partial"}</span></div>
      <div className="vivian-panel-source-total"><span>异放合计</span><strong>{formatNumber(source.totals.expected?.value)}</strong></div>
      {source.events.map((event) => <div className="vivian-panel-source-event" key={event.semantic_id}>
        <div className="vivian-panel-source-row"><span>{event.label.replace(/来源槽 slot-(\d+)/g, "第 $1 个来源槽")}</span><strong>{formatNumber(event.modes.expected?.known_value)}</strong></div>
        {dischargeMultiplierSummary(event) && <small className="discharge-multiplier-summary">{dischargeMultiplierSummary(event)}</small>}
      </div>)}
      <CalculationDiagnosticList diagnostics={[
        ...source.diagnostics,
        ...source.events.flatMap((event) => Object.values(event.modes).flatMap((mode) => mode.diagnostics)),
      ]} />
    </article>)}</div>
  </section>;
}

function formatNumber(value: number | null | undefined) {
  return value === null || value === undefined ? "—" : new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 2 }).format(value);
}

function elementLabel(element: string) {
  return ({ physical: "物理", ether: "以太", electric: "电", ice: "冰", fire: "火", wind: "风", "ice:lieshuang": "烈霜", "ether:xuanmo": "玄墨", "physical:linren": "凛刃", luminance: "流明" } as Record<string, string>)[element] ?? element;
}

function specialtyLabel(specialty: string) {
  return ({ vanguard: "锋御", attack: "强攻", anomaly: "异常", support: "支援", stun: "击破", rupture: "命破", defense: "防护" } as Record<string, string>)[specialty] ?? specialty;
}

function isCharacterProgressField(field: CompileField) {
  return field.field_id === "core_level"
    || field.field_id === "cinema_level"
    || field.field_id === "potential_level"
    || field.field_id.startsWith("skill_level:");
}

type LivePanelProps = {
  teamIds: string[];
  currentOperatorId: string | null;
  characters: Character[];
  editorViews: Record<string, EditorView | null>;
  previews: Record<string, BuildPreview | null>;
  loading: boolean;
};

const LIVE_PANEL_STATS: { key: string; label: string; ratio?: boolean }[] = [
  { key: "hp", label: "生命值" },
  { key: "attack", label: "攻击力" },
  { key: "defense", label: "防御力" },
  { key: "impact", label: "冲击力" },
  { key: "crit_rate", label: "暴击率", ratio: true },
  { key: "crit_damage", label: "暴击伤害", ratio: true },
  { key: "anomaly_proficiency", label: "异常精通" },
  { key: "anomaly_mastery", label: "异常掌控" },
  { key: "penetration_flat", label: "穿透值" },
  { key: "penetration_rate", label: "穿透率", ratio: true },
  { key: "penetration_force", label: "贯穿力" },
  { key: "energy_regen", label: "能量自动回复" },
];

function LivePanel({ teamIds, currentOperatorId, characters, editorViews, previews, loading }: LivePanelProps) {
  const [sourceId,setSourceId]=useState<string|null>(null);
  return <section className="live-panel" aria-label="实时局外面板">
    <div className="section-heading compact live-panel-heading">
      <div><p className="eyebrow">LIVE OUT-OF-COMBAT PANEL</p><h2>实时局外面板</h2><p className="live-panel-subtitle">当前队伍的最终局外属性与来源</p></div>
      <span className={`live-update-status ${loading ? "updating" : "synced"}`} aria-live="polite">{teamIds.length === 0 ? "待配置" : loading ? "更新中…" : "已同步"}</span>
    </div>
    <div className="live-panel-list">
      {teamIds.length === 0
        ? <div className="empty-team-hint">添加角色后显示其局外面板与属性来源。</div>
        : teamIds.map((id, teamIndex) => {
        const preview = previews[id];
        const stats = preview?.out_of_combat_stats;
        const character = characters.find((item) => item.character_id === id);
        const damageElement = editorViews[id]?.effective_damage_element ?? character?.element;
        const status = preview
          ? (preview.complete ? "已解析" : "配置未完成")
          : "等待解析";
        const statusClass = preview?.complete === false ? "incomplete" : preview ? "complete" : "neutral";
        const readStat = (key: string, ratio = false) => {
          const value = numericPreviewStat(stats?.[key]);
          return formatPanelValue(value, ratio);
        };
        const elementValue = stats?.element_damage_bonus;
        return <details open={id===currentOperatorId} className={`live-panel-card live-panel-card-${teamIndex} ${preview?.complete === false ? "live-panel-card-incomplete" : ""}`} key={id}>
          <summary className="live-panel-card-heading">
            <div className="live-panel-character">
              {character ? <img alt="" src={character.image_path} style={{ objectPosition: character.image_object_position }} /> : <span className="live-panel-avatar">?</span>}
              <div><strong>{character?.display_name ?? id}</strong><small>{id === currentOperatorId ? "主控角色" : "支援角色"}{damageElement ? ` · ${elementLabel(damageElement)}` : ""}</small></div>
            </div>
            <span className="live-panel-summary-atk">ATK {readStat("attack")}</span>
          </summary>
          <span className={`live-panel-status ${statusClass}`}>{status}</span>
          <div className="live-panel-featured-grid">
            <div className="live-panel-stat live-panel-featured-stat"><span>攻击力</span><strong>{readStat("attack")}</strong><PanelStatBreakdown value={preview?.stat_breakdown?.attack} /><small>ATK</small></div>
            <div className="live-panel-stat live-panel-featured-stat"><span>暴击率</span><strong>{readStat("crit_rate", true)}</strong><small>CRIT RATE</small></div>
            <div className="live-panel-stat live-panel-featured-stat"><span>暴击伤害</span><strong>{readStat("crit_damage", true)}</strong><small>CRIT DMG</small></div>
            <div className="live-panel-stat live-panel-featured-stat live-panel-element-bonuses"><span>属性增伤</span><strong>{formatElementBonus(elementValue as Record<string, number | null> | null, damageElement)}</strong><small>ELEMENT BONUS</small></div>
          </div>
          <div className="live-panel-secondary-grid">
            {LIVE_PANEL_STATS.filter(({ key }) => !["attack", "crit_rate", "crit_damage"].includes(key)
              && (key !== "penetration_force" || character?.specialty === "rupture"))
              .map(({ key, label, ratio }) => <div className="live-panel-stat" key={key}><span>{label}</span><strong>{readStat(key, ratio)}</strong><PanelStatBreakdown value={preview?.stat_breakdown?.[key]} /></div>)}
          </div>
          <button type="button" className="text-button live-panel-source-button" onClick={()=>setSourceId(id)}>查看属性来源 <small>{preview ? `${preview.provenance.length} 项 ↗` : "等待解析"}</small></button>
          {sourceId===id&&<ModalFrame drawer title={`${character?.display_name??id} · 属性来源`} subtitle="当前局外属性的基础值、装备贡献与解析说明。" onClose={()=>setSourceId(null)}>
            <div className="provenance-list">
              {preview ? preview.provenance.map((item) => <div className="provenance-row" key={item.contribution_id}>
                <span>{item.source_label}</span><strong>{formatBuildContributionValue(item)}</strong><small>{item.stat}{item.element ? ` · ${item.element}` : ""}</small>
              </div>) : <div className="provenance-row"><span>角色基础属性</span><strong>等待解析</strong><small>由角色等级与装备构筑生成</small></div>}
            </div>
          </ModalFrame>}
        </details>;
      })}
    </div>
  </section>;
}

function numericPreviewStat(value: BuildPreviewStat | undefined): number | "" {
  return typeof value === "number" ? value : "";
}

function formatPanelValue(value: number | "" | undefined, ratio = false) {
  if (value === "" || value === undefined) return "—";
  return ratio ? formatPreviewRatio(value) : formatNumber(value);
}

function formatDriveValue(stat: string, value: number) {
  return formatDriveStatValue(stat, value);
}

function formatElementBonus(value: number | Record<string, number | null> | null, element?: string) {
  if (!value || typeof value !== "object" || !element) return "—";
  const amount = value[element];
  return typeof amount === "number" ? `${formatNumber(amount * 100)}%` : "—";
}

function isEquipmentSource(sourceType: string | null | undefined) {
  return sourceType === "weapon" || sourceType === "drive-disc";
}

function AnomalyStrengthDetails({ event,names }: { event: CalculationView["events"][number]; names:Record<string,string> }) {
  const trace = event.modes.expected?.anomaly_effect_strength_trace;
  const isAnomaly = event.damage_type === "anomaly" || event.damage_type === "disorder" || Boolean(trace);
  if (!isAnomaly) return null;
  if (!trace) {
    return <div className="anomaly-strength-details anomaly-strength-missing"><strong>异常强度来源</strong><span>当前异常记录未提供原始因子，仅展示已保存的异常强度。</span></div>;
  }
  return <div className="anomaly-strength-details">
    <div className="anomaly-strength-heading"><strong>异常效果强度来源</strong><span>{trace.unresolved ?? names[trace.character_id] ?? "来自实际结算来源"}</span></div>
    {trace.contributor_traces.length > 0
      ? <div className="anomaly-strength-contributors">{trace.contributor_traces.map((item) => <div className="anomaly-strength-contributor" key={`${item.contributor_character_id}-${item.actual_written_buildup}`}><strong>{names[item.contributor_character_id] ?? "异常贡献者"}</strong><small>实际写入 {formatNumber(item.actual_written_buildup)}</small><AnomalyStrengthFormula names={names} trace={item.trace} /></div>)}</div>
      : <AnomalyStrengthFormula names={names} trace={trace} />}
  </div>;
}

function AnomalyStrengthFormula({ trace,names }: { trace: AnomalyEffectStrengthTraceView; names: Record<string,string> }) {
  return <div className="anomaly-strength-formula">
    <p>公式：等级系数 × 异常精通/100 × (1 + 对应属性增伤 + 适用普通增伤) × 攻击力 × 异化系数</p>
    <div className="anomaly-strength-values">
      <span><small>角色等级</small><b>{trace.level === null ? "未提供" : `${trace.level}级`}</b></span>
      <span><small>等级系数</small><b>{formatNumber(trace.level_coefficient)}</b></span>
      <span><small>有效异常精通</small><b>{formatNumber(trace.anomaly_proficiency)}</b></span>
      <span><small>精通区</small><b>{formatNumber(trace.anomaly_proficiency_factor)}</b></span>
      <span><small>有效攻击力</small><b>{formatNumber(trace.attack)}</b></span>
      <span><small>对应属性增伤</small><b>{formatRatioOrMissing(trace.element_bonus)}</b></span>
      <span><small>普通增伤区</small><b>{formatRatioOrMissing(trace.normal_bonus)}</b></span>
      <span><small>异化系数</small><b>{formatNumber(trace.mutation)}</b></span>
      <span><small>最终强度</small><b>{formatNumber(trace.final_strength)}</b></span>
    </div>
    {trace.factors.length > 0 && <div className="anomaly-strength-sources">{trace.factors.map((factor, index) => <div className="anomaly-strength-source" key={`${factor.factor}-${factor.source_id ?? index}`}><span>{traceName(factor.source_label ?? factor.factor)}</span><strong>{factor.value === null ? "未提供" : formatNumber(factor.value)}</strong><small>{names[factor.owner_character_id ?? ""] ?? traceName(factor.factor)}{factor.unresolved ? ` · ${factor.unresolved}` : ""}</small></div>)}</div>}
  </div>;
}

function formatRatioOrMissing(value: number | null) {
  return value === null ? "未提供" : `${formatNumber(value * 100)}%`;
}

export default App;
