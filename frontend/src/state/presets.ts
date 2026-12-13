import {
  parseCharacterConfig,
  type CharacterConfig,
  type EquipmentValidationCatalog,
} from "./equipmentConfig";
import { createTeamState, type TeamState } from "./teamReducer";
import { validateEffectiveStats } from "./effectiveStats";

const version = "zzz-workbench-plan-v1";
export const storageKey = "zzz-workbench:plans:v1";
type Draft = Record<string, unknown>;
export type Plan = {
  schema_version: typeof version;
  name: string;
  kind: "team" | "character";
  savedAt: number;
  members: CharacterConfig[];
  operator: string;
  scene: Draft;
};
const flags = ["enemyDefenseAutomatic", "enemyIsStunned", "showEmber"];
const numeric = ["windSeconds", "enemyLevel", "enemyDefense", "enemyDamageReduction", "stunVulnerability"];
const strings = [
  "prismSource",
  "windMode",
  "windHalfTick",
  "moveEntryId",
  "enemyId",
  "enemyVariantId",
  "targetMode",
  "yanagiPolarSourceKey",
  "burniceAnomalySourceKey",
  "graceAnomalySourceKey",
  "dischargeAnomalySourceKey",
];
const lists = [
  "manualResistanceElements",
  "manualEnemyFields",
  "explicitParameterIds",
  "enabledRules",
  "disabledRules",
  "remielleSourceSlotOverrides",
];
const maps = [
  "conditionValues",
  "explicitConditions",
  "parameterValues",
  "stacks",
  "triggerActors",
  "enemyResistances",
];
const isMap = (v: unknown): v is Draft => !!v && typeof v === "object" && !Array.isArray(v);
function check(ok: unknown, message = "方案内容不完整或格式不正确"): asserts ok {
  if (!ok) throw new Error(message);
}
function selectScene(raw: Draft): Draft {
  const out: Draft = {};
  for (const k of [...flags, ...numeric, ...strings, ...lists, ...maps, "endgameSelection", "extraFields"]) {
    if (raw[k] !== undefined) out[k] = raw[k];
  }
  return out;
}
export function makePlan(name: string, members: CharacterConfig[], operator: string, scene?: Draft): Plan {
  check(name.trim(), "请填写方案名");
  return {
    schema_version: version,
    name: name.trim(),
    kind: scene ? "team" : "character",
    savedAt: Date.now(),
    members: structuredClone(members),
    operator,
    scene: scene ? structuredClone(selectScene(scene)) : {},
  };
}

export function parsePlan(raw: unknown, ids: string[], catalog: EquipmentValidationCatalog): Plan {
  check(isMap(raw) && raw.schema_version === version, "请选择本计算器导出的本地方案文件");
  check(
    typeof raw.name === "string" && raw.name.trim() && raw.name.length <= 80 && Number.isFinite(raw.savedAt),
  );
  check(raw.kind === "team" || raw.kind === "character");
  check(
    Array.isArray(raw.members) &&
      raw.members.length > 0 &&
      raw.members.length <= (raw.kind === "team" ? 3 : 1),
  );
  const members = raw.members.map((m: unknown) => {
    check(isMap(m) && typeof m.character_id === "string" && ids.includes(m.character_id), "方案包含未知角色");
    const result = parseCharacterConfig(JSON.stringify(m), m.character_id, catalog);
    check(result.ok && result.source === "v2", "角色养成或装备配置无效");
    check(
      result.config.drive_discs.every((d) => d.substats.reduce((n, s) => n + s.roll_count, 0) <= 9),
      "副词条总次数超过 9 次",
    );
    return result.config;
  });
  const owners = new Set(members.map((m) => m.character_id));
  check(
    owners.size === members.length && typeof raw.operator === "string" && owners.has(raw.operator),
    "队伍重复或主控不在队内",
  );
  check(isMap(raw.scene));
  const scene = selectScene(raw.scene);
  if (raw.kind === "team") {
    for (const k of flags) check(typeof scene[k] === "boolean");
    for (const k of numeric) check(Number.isFinite(scene[k]));
    for (const k of strings) check(scene[k] === null || typeof scene[k] === "string");
    for (const k of lists) {
      const v = scene[k];
      if (k === "remielleSourceSlotOverrides" && v === null) continue;
      check(Array.isArray(v) && v.every((item) => typeof item === "string"));
    }
    for (const k of maps) {
      const v = scene[k];
      check(isMap(v));
      for (const [field, value] of Object.entries(v)) {
        check(!["__proto__", "constructor", "prototype"].includes(field));
        if (k === "triggerActors") check(typeof value === "string" && (!value || owners.has(value)));
        else if (k === "conditionValues" || k === "explicitConditions")
          check(value === null || typeof value === "boolean");
        else check(Number.isFinite(value) || (k === "parameterValues" && value === null));
      }
    }
    check(
      typeof scene.moveEntryId === "string" &&
        scene.moveEntryId &&
        typeof scene.enemyId === "string" &&
        typeof scene.enemyVariantId === "string",
    );
    check(
      ["normal", "shiyu", "boss"].includes(String(scene.targetMode)) &&
        ["auto", "full", "remaining"].includes(String(scene.windMode)),
    );
    if (scene.targetMode !== "normal") {
      const e = scene.endgameSelection;
      check(
        isMap(e) &&
          e.mode === scene.targetMode &&
          ["season_id", "stage_id", "room_id", "target_id"].every((k) => typeof e[k] === "string"),
      );
      for (const k of ["buff_ids", "disabled_rules"])
        if (e[k] !== undefined) check(Array.isArray(e[k]) && e[k].every((i) => typeof i === "string"));
      if (e.states !== undefined) check(isMap(e.states) && Object.values(e.states).every(Number.isFinite));
    }
    if (scene.extraFields !== undefined) {
      check(isMap(scene.extraFields));
      for (const [id, fields] of Object.entries(scene.extraFields)) {
        check(
          owners.has(id) &&
            isMap(fields) &&
            Object.entries(fields).every(
              ([k, v]) =>
                /^[a-z][a-z_0-9]*$/.test(k) &&
                !["skill_levels", "core_level", "cinema_level", "potential_level"].includes(k) &&
                (typeof v === "boolean" || typeof v === "string" || Number.isFinite(v)),
            ),
        );
      }
    }
  }
  return {
    schema_version: version,
    name: raw.name,
    kind: raw.kind,
    savedAt: Number(raw.savedAt),
    members,
    operator: raw.operator,
    scene,
  };
}

export function teamDraft(plan: Plan): Draft & { teamState: TeamState } {
  const ids = plan.members.map((m) => m.character_id);
  const extra = plan.scene.extraFields as Record<string, Draft> | undefined;
  const byOwner = (read: (c: CharacterConfig) => unknown) =>
    Object.fromEntries(plan.members.map((m) => [m.character_id, read(m)]));
  return {
    ...selectScene(plan.scene),
    teamState: createTeamState(ids, plan.operator),
    initializedEquipment: ids,
    characterLevels: byOwner((m) => m.character_level),
    configs: byOwner((m) => ({ ...m.compile_config, ...extra?.[m.character_id] })),
    wengineSelections: Object.fromEntries(
      plan.members.filter((m) => m.wengine).map((m) => [m.character_id, m.wengine]),
    ),
    driveDiscSelections: byOwner((m) => m.drive_discs),
    planStats: byOwner((m) => validateEffectiveStats(m.effective_substats) ?? []),
    editedCharacterId: plan.operator,
  };
}
