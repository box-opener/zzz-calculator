import { describe, expect, it } from "vitest";
import { damageRegions } from "./damageRegions";

const regionsFor = (values:Record<string,number>)=>damageRegions(
  Object.entries(values).map(([node,value])=>({node,value,read_rule:"settlement"}))
);

describe("damage region summaries",()=>{
  it("keeps the calculator's value and the defense inputs together",()=>{
    const rows=regionsFor({
      "damage.base-value":2500,"character.current.defense":1000,"damage.skill-multiplier":2.5,
      "defense.level-coefficient":794,"defense.enemy-initial":857.52,
      "defense.enemy-increase":0,"defense.enemy-reduction":0,"defense.damage-ignore":.2,
      "defense.damage-penetration-rate":0,"defense.damage-penetration-flat":0,
      "defense.enemy-current-effective":686.016,"defense.region":.53648,
    });
    expect(rows.map(r=>r.value)).toEqual([2500,.53648]);
    expect(rows[1].formula).toContain("794 ÷ (794 + 686.016)");
    expect(rows[1].sources).toContain("defense.damage-ignore");
    expect(rows[0].sources).not.toContain("character.combat.anomaly-proficiency-flat-bonus");
    expect(rows[0].formula).toContain("1,000 × 2.5");
    expect(rows.flatMap(r=>r.inputs)).toHaveLength(12);
  });
  it("separates truncated initial Force from fractional combat gains",()=>{
    const [base]=regionsFor({
      "character.initial.attack":2027,"character.initial.hp":18919,
      "character.current.attack":2027,"character.current.max-hp":22703,
      "penetration.initial-force":2499,"penetration.force-bonus":900,"penetration.force":3777.4,
      "damage.skill-multiplier":.92,"damage.base-value":3475.208,
    });
    expect(base.formula).toContain("向下取整(2,027 × 30%) + 向下取整(18,919 × 10%) = 2,499");
    expect(base.formula).toContain("(22,703 − 18,919) × 10% + 900");
    expect(base.formula).toContain("3,777.4 × 0.92");
    expect(base.inputs).toHaveLength(9);
  });
  it("explains single-hit ember gain separately from damage",()=>{
    const [gain]=regionsFor({
      "sharpened.ember-rate":.4,"sharpened.ember-bonus":.35,"sharpened.ember-gain":540,
    });
    expect(gain.value).toBe(540);
    expect(gain.formula).toBe("单次原伤害 × 0.4 × (1 + 0.35)");
    expect(gain.sources).toContain("sharpened.ember-rate");
    expect(damageRegions(gain.inputs,1000)[0].formula).toBe("1,000 × 0.4 × (1 + 0.35)");
  });
  it("shows capped ordinary crit separately from the Vanguard's second roll",()=>{
    const [ordinary]=regionsFor({"character.current.crit-rate":1.5,"character.current.crit-damage":2,"damage.standard-crit-region":3});
    expect(ordinary.formula).toContain("1 + 1 × 2");
    const [sharp]=regionsFor({"character.current.crit-rate":1.5,"sharpened.crit-damage":1.5,"sharpened.crit-region":4.375});
    expect(sharp.formula).toContain("(1 + 0.5 × 1.5)");
  });
});
