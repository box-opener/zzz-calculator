import { describe, it, expect } from "vitest";
import { createCharacterConfig } from "./equipmentConfig";
import { makePlan, parsePlan, teamDraft } from "./presets";

const ids = ["character:1371", "character:1451"];
const members = ids.map((id) =>
  createCharacterConfig(id, 60, "equipment-build", { core_level: 7, cinema_level: 1 }, null, [], null, [
    "crit-rate",
  ]),
);
const catalog = { wengines: [], driveDiscSets: [] };
const scene = {
  showEmber: true,
  enemyDefenseAutomatic: false,
  enemyIsStunned: true,
  windSeconds: 5,
  enemyLevel: 70,
  enemyDefense: 857.52,
  enemyDamageReduction: 0,
  stunVulnerability: 0.5,
  prismSource: "",
  windMode: "auto",
  windHalfTick: "",
  moveEntryId: "move-entry:character:1371:basic-xiaoyun-jin-1",
  enemyId: "enemy:300021",
  enemyVariantId: "11051",
  targetMode: "normal",
  yanagiPolarSourceKey: null,
  burniceAnomalySourceKey: null,
  graceAnomalySourceKey: null,
  dischargeAnomalySourceKey: null,
  manualResistanceElements: ["ether"],
  manualEnemyFields: [],
  explicitParameterIds: ["count"],
  enabledRules: ["active"],
  disabledRules: ["off"],
  remielleSourceSlotOverrides: null,
  conditionValues: { gate: false },
  explicitConditions: { gate: false },
  parameterValues: { count: 0 },
  stacks: { a: 1 },
  triggerActors: { trigger: ids[1] },
  enemyResistances: { ether: -0.2 },
  endgameSelection: null,
  extraFields: {},
};

describe("offline plans", () => {
  it("keeps the formation, operator, disabled switches and explicit zero values", () => {
    const plan = makePlan("测试", members, ids[1], {
      ...scene,
      uid: "private",
      cookie: "private",
      miyousheBuilds: { private: true },
      calculation: {},
    });
    const text = JSON.stringify(plan);
    expect(text).not.toMatch(/private|cookie|uid|miyousheBuilds|calculation/);
    const draft = teamDraft(parsePlan(JSON.parse(text), ids, catalog));
    expect(draft.teamState).toEqual({ teamCharacterIds: ids, currentOperatorId: ids[1] });
    expect(draft).toMatchObject({ ...scene, wengineSelections: {}, initializedEquipment: ids });
  });
  it("restores endgame selection together with manual enemy overrides", () => {
    const endgameSelection = {
      mode: "boss",
      season_id: "season",
      stage_id: "stage",
      room_id: "room",
      target_id: "target",
      disabled_rules: ["a"],
      buff_ids: ["b"],
      states: { c: 2 },
      enemy_overrides: { is_stunned: true },
    };
    const plan = makePlan("危局", members, ids[0], { ...scene, targetMode: "boss", endgameSelection });
    expect(teamDraft(parsePlan(plan, ids, catalog)).endgameSelection).toEqual(endgameSelection);
  });
  it("validates members and avoids re-equipping an explicitly empty slot", () => {
    const single = makePlan("角色", [members[0]], ids[0]);
    expect(parsePlan(single, ids, catalog).members[0].wengine).toBeNull();
    expect(() => parsePlan({ ...single, operator: ids[1] }, ids, catalog)).toThrow();
    expect(() => parsePlan({ ...single, members: [...members, members[0]] }, ids, catalog)).toThrow();
    expect(() =>
      parsePlan({ ...single, members: [{ ...members[0], character_level: 99 }] }, ids, catalog),
    ).toThrow();
  });
  it("rejects incomplete, duplicate or malformed teams before loading", () => {
    const plan = makePlan("测试", members, ids[0], scene);
    expect(() => parsePlan({ ...plan, scene: {} }, ids, catalog)).toThrow();
    expect(() => parsePlan({ ...plan, members: [members[0], members[0]] }, ids, catalog)).toThrow();
    expect(() =>
      parsePlan({ ...plan, scene: { ...scene, conditionValues: { x: "false" } } }, ids, catalog),
    ).toThrow();
    expect(() =>
      parsePlan({ ...plan, scene: { ...scene, triggerActors: { x: "unknown" } } }, ids, catalog),
    ).toThrow();
  });
});
