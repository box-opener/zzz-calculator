import type { RuleModifier } from "./calculationDisplay";
import type { DriveDiscStatOption } from "./driveDiscState";
import type { EndgameEditor } from "./endgame";
import type { EventTraceEnvelope } from "../components/EventTraceDetails";
import type { PanelStatBreakdownValue } from "../components/PanelStatBreakdown";
import type { CharacterStatGains } from "../components/SubstatGainPanel";

export type Character = {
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

export type WEngine = {
  wengine_id: string;
  display_name: string;
  rarity: string;
  specialty: string;
  icon_key: string;
  signature_character_id: string | null;
};

export type DriveDiscSet = {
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

export type Condition = {
  condition_id: string;
  label: string;
  resolution: string;
  value: boolean | null;
  editable: boolean;
};

export type Parameter = {
  parameter_id: string;
  label: string;
  resolution: string;
  value: number | null;
  minimum: number;
  maximum: number | null;
  original_text: string;
};

export type CompileField = {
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

export type Rule = {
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

export type Move = {
  entry_id: string;
  label: string;
  damage_type: string;
  element: string | null;
  skill_group: string | null;
  damage_tags: string[];
  multiplier_relation: string;
  variants: {
    variant_id: string;
    label: string;
    multiplier: number | null;
    repeat_count: number | null;
    condition_ids: string[];
    repeat_count_parameter_id: string | null;
    parameter_value_id: string | null;
  }[];
};

export type EditorView = {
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

export type WEngineEditorView = {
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

export type DriveDiscEditorView = {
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

export type BuildPreviewStat = number | null | Record<string, number | null>;

export type BuildPreviewContribution = {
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

export type DriveDiscStatPreview = {
  stat_key: string;
  label: string;
  value_per_roll: number;
  display_value_per_roll: string;
  roll_count: number;
  total_value: number;
  display_total_value: string;
};

export type BuildPreviewDisc = {
  slot: number;
  set_id: string;
  set_name: string;
  main_stat: DriveDiscStatPreview | null;
  substats: DriveDiscStatPreview[];
  total_rolls: number;
  complete: boolean;
};

export type BuildPreview = {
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

export type AnomalyStrengthFactorView = {
  factor: string;
  value: number | null;
  source_id: string | null;
  source_label: string | null;
  owner_character_id: string | null;
  unresolved: string | null;
};

export type AnomalyEffectStrengthTraceView = {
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
  contributor_traces: {
    contributor_character_id: string;
    actual_written_buildup: number;
    trace: AnomalyEffectStrengthTraceView;
  }[];
};

export type CalculationDiagnostic = {
  diagnostic_id?: string;
  kind?: string;
  message: string;
  blocking: boolean;
  original_text?: string | null;
  candidates?: string[];
  details_only?: boolean;
};

export type CalculationEventMode = {
  ember_gain?: number | null;
  value: number | null;
  known_value: number | null;
  status: string;
  diagnostics: CalculationDiagnostic[];
  calculation_breakdown: { node: string; value: number | null; read_rule: string }[];
  anomaly_effect_strength_trace?: AnomalyEffectStrengthTraceView | null;
  anomaly_record_id?: string | null;
};

export type CalculationEvent = {
  dealer_id?: string | null;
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

export type SkillPreview = {
  rules: string[];
  conditions: string[];
  parameters: string[];
  controls: string[];
  conversions: Record<string, number>;
};

export type CalculationView = {
  turbulence_candidates?: {
    trigger_id: string;
    semantic_id: string;
    selected: boolean;
    value: number | null;
    multiplier: number | null;
  }[];
  scenario_provenance?: EndgameEditor["provenance"];
  substat_gains?: CharacterStatGains[];
  move_entry_id: string;
  display_modes?: string[];
  events: CalculationEvent[];
  totals: Record<
    string,
    {
      value: number | null;
      ember_gain?: number | null;
      complete: boolean;
      diagnostics: { message: string }[];
    }
  >;
  diagnostics: CalculationDiagnostic[];
  resolved_character_snapshots: {
    character_id: string;
    stats: Record<string, number | null | Record<string, number | null>>;
  }[];
  panel_traces: {
    recipient_character_id: string;
    effect_id: string;
    source_label: string | null;
    source_type: string | null;
    resolved_value: number;
    modifier_path: string;
  }[];
  build_provenance: {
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
  }[];
  panel_source_results?: {
    source_character_id: string;
    source_character_name: string;
    element: string;
    events: CalculationEvent[];
    totals: CalculationView["totals"];
    diagnostics: CalculationDiagnostic[];
  }[];
};
