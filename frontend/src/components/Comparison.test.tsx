import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { changes, difference, eventKey, warnings, type Run } from "../state/comparison";
import { ResultSummary } from "./Comparison";
import { groupMoves } from "./MovePicker";
import { projectMoveOptions } from "../state/editorState";
import { fillSets } from "./DiscTools";
import { coreStats, statName } from "./PanelComparison";
import type { CalculationEvent, Character } from "../state/workbenchTypes";

describe("comparison boundaries", () => {
  const run = (value: number, complete = true) =>
    ({
      operatorId: "c1",
      move: "普攻",
      targetKey: "t",
      operator: "主控",
      target: "目标",
      time: "12:00",
      settings: {},
      elements: {},
      builds: {},
      result: {
        move_entry_id: "move",
        display_modes: ["expected"],
        totals: { expected: { value, complete, ember_gain: value / 2, diagnostics: [] } },
        events: [],
        diagnostics: [],
        panel_traces: [],
        build_provenance: [],
        resolved_character_snapshots: [],
      },
    }) satisfies Run;
  it("never divides by zero or substitutes zero for an unresolved value", () => {
    expect(difference(120, 100)).toEqual({ amount: 20, percent: 20 });
    expect(difference(4, 0)).toEqual({ amount: 4, percent: null });
    expect(difference(null, 2)).toBeNull();
    expect(difference(Number.NaN, 1)).toBeNull();
  });
  it("compares Ember independently, suppressing stale or incomplete comparisons", () => {
    function summary(stale: boolean, complete: boolean) {
      return renderToStaticMarkup(
        <ResultSummary base={run(100)} run={run(120, complete)} stale={stale} setBase={() => {}} showEmber />,
      );
    }
    expect(summary(false, true)).toContain("+20% · +20");
    expect(summary(false, true)).toContain("+20% · +10");
    expect(summary(false, false)).not.toContain("+20%");
    expect(summary(true, true)).not.toContain("+20%");
  });
  it("checks semantic identities, mismatched conditions and deleted settings", () => {
    const event = { semantic_id: "e", dealer_id: "c1", damage_type: "direct" } as CalculationEvent;
    expect(eventKey({ ...event, dealer_id: "c2" })).not.toBe(eventKey(event));
    expect(warnings({ ...run(2), move: "闪避", targetKey: "b" }, run(1))).toEqual(["招式", "目标或场地"]);
    expect(changes({ 音擎: "a", 影画: "0" }, { 影画: "0" })).toEqual([{ key: "音擎", from: "a", to: "—" }]);
  });
});

describe("equipment and moves", () => {
  it("retains mutually exclusive variants and separates derived events", () => {
    const variant = (label: string) => ({ label, condition_ids: [] });
    const basic = {
      label: "普攻",
      entry_id: "basic",
      skill_group: "basic-attack",
      damage_type: "direct",
      multiplier_relation: "mutually-exclusive-variant",
      variants: [variant("甲"), variant("乙")],
    };
    const moves = [
      { ...basic, entry_id: "dot", damage_type: "anomaly", multiplier_relation: "single" },
      basic,
    ];
    const groups = groupMoves(moves, projectMoveOptions(moves));
    expect(groups.map((g) => g.label)).toEqual(["普通攻击", "异常与衍生"]);
    expect(groups[0].items.map((o) => o.variantIndex)).toEqual([0, 1]);
  });
  it("replaces only the set identities and keeps valid rolls on each disc", () => {
    const schemas = Array.from({ length: 6 }, (_, i) => ({
      slot: i + 1,
      main_stat_options: [{ stat_key: "hp-flat", label: "生命", value_per_roll: 1 }],
    }));
    const original = {
      slot: 1,
      set_id: "old",
      main_stat: "hp-flat",
      substats: [{ stat: "crit-rate", roll_count: 3 }],
    };
    const next = fillSets(schemas, [original], "a", "b", [2, 5]);
    expect(next.map((d) => d.set_id)).toEqual(["a", "b", "a", "a", "b", "a"]);
    expect(next[0].substats).toEqual(original.substats);
    expect(original.set_id).toBe("old");
    expect(() => fillSets(schemas, [], "a", "a", [1, 2])).toThrow();
    expect(() => fillSets(schemas, [], "a", "b", [1, 1])).toThrow();
  });
  it("selects the main stats by specialty and localizes provenance keys", () => {
    expect(coreStats({ specialty: "rupture" } as Character)[0]).toBe("penetration_force");
    expect(coreStats({ specialty: "vanguard" } as Character)[0]).toBe("defense");
    expect(coreStats({ specialty: "anomaly" } as Character)[0]).toBe("anomaly_proficiency");
    expect(statName("element-damage-bonus")).toBe("属性增伤");
  });
});
