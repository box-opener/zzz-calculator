import { describe, expect, it } from "vitest";
import { calculationNodeLabel, formatMultiplierPercent } from "./calculationDisplay";

describe("calculation display formatting", () => {
  it("preserves useful precision for multiplier percentages", () => {
    expect(formatMultiplierPercent(0.625)).toBe("62.5%");
    expect(formatMultiplierPercent(2.0172)).toBe("201.72%");
    expect(formatMultiplierPercent(1.2607499999999998)).toBe("126.075%");
  });

  it("explains Polar Disorder's separate AP coefficient in breakdowns", () => {
    expect(calculationNodeLabel("disorder.polar.ap-coefficient"))
      .toBe("极性紊乱异常精通系数");
    expect(calculationNodeLabel("disorder.polar.multiplier")).toBe("极性紊乱倍率");
    expect(calculationNodeLabel("unknown.node")).toBe("unknown.node");
  });
});

import { readRuleLabel, cleanRuleText, ruleModifierSummary } from "./calculationDisplay";
it("labels anomaly subtypes, reading phases, and per-stack modifiers", () => {
  expect(calculationNodeLabel("anomaly.luminance.flare-ap-contribution")).toBe("耀变精通加成（乘算）");
  expect(calculationNodeLabel("anomaly.discharge.original-anomaly-multiplier")).toBe("异放基础倍率");
  expect(calculationNodeLabel("discharge.proficiency-multiplier")).toBe("异放倍率系数");
  expect(calculationNodeLabel("anomaly.discharge.total-multiplier")).toBe("异放结算倍率");
  expect(calculationNodeLabel("anomaly.turbulence.total-multiplier")).toBe("乱流结算倍率");
  expect(readRuleLabel("settlement")).toBe("结算时读取");
  expect(cleanRuleText("<color=#FFAA22>加成</color>")).toBe("加成");
  const value = ruleModifierSummary({ node: "damage.normal-bonus", operation: "add", value:.08,
    source_node:null,source_character_id:null,parameter_id:null,coefficient:null,base:null,
    threshold:null,step:null,cap:null }, 3);
  expect(value).toContain("+24%");
  expect(value).toContain("每层 8% × 3");
});
