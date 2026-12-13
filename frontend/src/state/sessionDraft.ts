import { createTeamState, type TeamState } from "./teamReducer";

export const DRAFT_KEY = "zzz-workbench:session:v1";
type Draft = Record<string, unknown>;

export const WEATHERED = "condition:enemy:wind-weathered";
const oldWeatheringKeys = [
  "condition:velina:enemy-wind-weathered",
  "condition:character:1621:winded",
  "condition:character:1631:winded",
];

// Migrate both current values and explicit choices. An implicit old default
// must not override the automatic weathering default on ordinary Disorder.
function migrateWeathering(values: Record<string, unknown> | undefined) {
  if (!values || typeof values !== "object") return;
  if (!(WEATHERED in values) && oldWeatheringKeys.some(key=>typeof values[key]==="boolean")) {
    values[WEATHERED] = oldWeatheringKeys.some(key=>values[key]===true);
  }
  for (const key of oldWeatheringKeys) delete values[key];
}

export function readDraft(): Draft {
  try {
    const saved = JSON.parse(sessionStorage.getItem(DRAFT_KEY) ?? "null");
    if (!saved || !Array.isArray(saved.teamState?.teamCharacterIds)) return {};
    const ids = saved.teamState.teamCharacterIds;
    if (!ids.length || ids.length > 3 || new Set(ids).size !== ids.length
      || !ids.every((id: unknown) => typeof id === "string" && /^character:\d+$/.test(id))) return {};
    migrateWeathering(saved.conditionValues);
    migrateWeathering(saved.explicitConditions);
    return { ...saved, teamState: createTeamState(ids, saved.teamState.currentOperatorId) };
  } catch { return {}; }
}

export function draftValue<T>(draft: Draft, key: string, fallback: T): T {
  const value = draft[key];
  if (value == null || typeof value !== typeof fallback || Array.isArray(value) !== Array.isArray(fallback)) return fallback;
  return value as T;
}

export function saveDraft(draft: Draft & { teamState: TeamState }): boolean {
  try {
    if (!draft.teamState.teamCharacterIds.length) sessionStorage.removeItem(DRAFT_KEY);
    else sessionStorage.setItem(DRAFT_KEY, JSON.stringify(draft));
    return true;
  } catch { return false; }
}
