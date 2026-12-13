import type { BuildPreview, CalculationEvent, CalculationView } from "./workbenchTypes";

export type Run = {
  result: CalculationView;
  operator: string;
  operatorId: string;
  target: string;
  targetKey: string;
  move: string;
  time: string;
  builds: Record<string, BuildPreview | null>;
  elements: Record<string, string>;
  settings: Record<string, string>;
};

export function difference(value: number | null | undefined, base: number | null | undefined) {
  if (value == null || base == null || !Number.isFinite(value) || !Number.isFinite(base)) return null;
  const amount = value - base;
  return { amount, percent: base > 0 ? (amount / base) * 100 : null };
}

export function warnings(current: Run, base: Run) {
  const list: string[] = [];
  if (current.operatorId !== base.operatorId) list.push("主控");
  if (current.result.move_entry_id !== base.result.move_entry_id || current.move !== base.move)
    list.push("招式");
  if (current.targetKey !== base.targetKey) list.push("目标或场地");
  return list;
}

export function eventKey(event: CalculationEvent) {
  return JSON.stringify([
    event.semantic_id,
    event.dealer_id,
    event.damage_type,
    event.damage_subtype,
    event.element,
  ]);
}

export function changes(before: Record<string, string>, after: Record<string, string>) {
  return [...new Set([...Object.keys(before), ...Object.keys(after)])]
    .filter((k) => before[k] !== after[k])
    .map((key) => ({ key, from: before[key] ?? "—", to: after[key] ?? "—" }));
}

export function eventValue(event: CalculationEvent | undefined, mode: string) {
  const item = event?.modes[mode];
  return item?.status === "calculated" ? item.known_value : null;
}
