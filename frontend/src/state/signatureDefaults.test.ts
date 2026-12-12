import { describe, expect, it } from "vitest";
import { withSignatureDefaults } from "./signatureDefaults";
import { defaultEffectiveStats } from "./effectiveStats";
import { disorderDurationControl, disorderDurationExtraRuleId, isDisorderDurationParameter } from "./disorderDuration";

const characters = [{ character_id: "a", rarity: "A" }, { character_id: "s", rarity: "S" }];
const engines = [{ wengine_id: "one", signature_character_id: "s" }, { wengine_id: "two", signature_character_id: "a" }];
describe("new team members", () => {
  it("uses explicit signatures and rarity only on first selection", () => {
    expect(withSignatureDefaults(["s", "a"], new Set(), {}, characters, engines)).toEqual({
      a: { id: "two", level: 60, refinement: 5 },
      s: { id: "one", level: 60, refinement: 1 },
    });
    const imported = { s: { id: "two", level: 60, refinement: 3 } };
    expect(withSignatureDefaults(["a", "s"], new Set(["a"]), imported, characters, engines)).toEqual(imported);
    expect(defaultEffectiveStats("vanguard")).toEqual(["defense-percent", "crit-rate", "crit-damage"]);
  });
  it.each([["1641", "fire", 12, "burn"], ["1651", "electric", 13, "shock"]] as const)(
    "resolves %s's own duration without extending other characters", (id, element, maximum, rule) => {
      const parameter = { parameter_id: `parameter:character:${id}:remaining`, label: "剩余秒数", original_text: "" };
      const move = { damage_type: "disorder", element, variants: [{ parameter_value_id: parameter.parameter_id }] };
      expect(isDisorderDurationParameter(move, parameter)).toBe(true);
      expect(disorderDurationExtraRuleId(element)).toBe(`rule:character:${id}:${rule}`);
      expect(disorderDurationControl(parameter, true, false, null)).toEqual({ maximum, value: maximum });
      expect(disorderDurationControl(parameter, false, false, null)).toEqual({ maximum: 10, value: 10 });
    },
  );
});
