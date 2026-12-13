export function formatMultiplierPercent(value: number): string {
  return `${new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 6 }).format(value * 100)}%`;
}

const CALCULATION_NODE_LABELS: Readonly<Record<string, string>> = {
  "character.base.attack": "角色基础攻击力",
  "character.white.attack": "攻击力白值",
  "character.initial.hp": "初始生命值",
  "character.initial.attack": "初始攻击力",
  "character.initial.defense": "初始防御力",
  "character.initial.impact": "初始冲击力",
  "character.initial.crit-rate": "初始暴击率",
  "character.initial.crit-damage": "初始暴击伤害",
  "character.initial.anomaly-mastery": "初始异常掌控",
  "character.initial.anomaly-proficiency": "初始异常精通",
  "character.initial.penetration-rate": "初始穿透率",
  "character.initial.penetration-flat": "初始穿透值",
  "character.initial.energy-regen": "初始能量自动回复",
  "character.current.max-hp": "当前生命值上限",
  "character.current.attack": "当前攻击力",
  "character.current.defense": "当前防御力",
  "character.current.impact": "当前冲击力",
  "character.current.crit-rate": "当前暴击率",
  "character.current.crit-damage": "当前暴击伤害",
  "character.current.anomaly-mastery": "当前异常掌控",
  "character.current.anomaly-proficiency": "当前异常精通",
  "character.current.penetration-rate": "当前穿透率",
  "character.current.penetration-flat": "当前穿透值",
  "character.current.energy-regen": "当前能量自动回复",
  "character.current.element-damage-bonus": "对应属性增伤",
  "character.combat.hp-percent-bonus": "局内生命值百分比",
  "character.combat.hp-flat-bonus": "局内固定生命值",
  "character.combat.attack-percent-bonus": "局内攻击力百分比",
  "character.combat.attack-flat-bonus": "局内固定攻击力",
  "character.combat.defense-percent-bonus": "局内防御力百分比",
  "character.combat.defense-flat-bonus": "局内固定防御力",
  "character.combat.impact-percent-bonus": "局内冲击力百分比",
  "character.combat.impact-flat-bonus": "局内固定冲击力",
  "character.combat.anomaly-mastery-percent-bonus": "局内异常掌控百分比",
  "character.combat.anomaly-mastery-flat-bonus": "局内固定异常掌控",
  "character.combat.anomaly-proficiency-percent-bonus": "局内异常精通百分比",
  "character.combat.anomaly-proficiency-flat-bonus": "局内固定异常精通",
  "character.combat.energy-regen-percent-bonus": "局内回能百分比",
  "character.combat.energy-regen-flat-bonus": "局内固定回能",
  "damage.skill-multiplier": "招式倍率",
  "damage.base-value": "伤害基值（防御前）",
  "damage.settled-value": "已结算伤害",
  "damage.standard-crit-region": "普通暴击区",
  "sharpened.ember-rate": "烬痕转化比例",
  "sharpened.ember-bonus": "烬痕积攒加成",
  "sharpened.ember-stored": "已有烬痕量",
  "sharpened.ember-detonation": "烬灭结算比例",
  "sharpened.ember-gain": "本次积攒烬痕（单次）",
  "sharpened.ember-damage": "烬灭额外扣血",
  "sharpened.crit-damage": "锐暴伤害加成",
  "sharpened.crit-region": "锐化暴击区（含二次判定）",
  "sharpened.damage-bonus": "锐化伤害加成",
  "sharpened.damage-region": "锐化增伤区",
  "damage.normal-bonus": "普通增伤",
  "damage.normal-bonus-region": "普通增伤区",
  "damage.special-independent-region": "特殊独立增伤区",
  "anomaly.attack-level-coefficient": "异常攻击等级系数",
  "anomaly.proficiency-region": "异常精通区",
  "anomaly.mutation-coefficient": "异化系数",
  "anomaly.record.penetration-rate": "异常记录穿透率",
  "anomaly.record.penetration-flat": "异常记录穿透值",
  "discharge.proficiency-multiplier": "异放精通倍率",
  "anomaly.effect-strength": "所选异常记录强度",
  "anomaly.attribute.multiplier": "属性异常倍率",
  "anomaly.shared.crit-rate": "共享异常暴击率",
  "anomaly.attribute.crit-rate": "属性异常暴击率",
  "anomaly.attribute.crit-damage": "属性异常暴击伤害",
  "anomaly.attribute.duration-bonus": "异常持续时间加成",
  "anomaly.attribute.crit-region": "异常暴击区",
  "anomaly.attribute.damage-bonus": "异常伤害加成",
  "anomaly.attribute.damage-bonus-region": "异常增伤区",
  "anomaly.discharge.original-anomaly-multiplier": "异放来源异常倍率",
  "anomaly.discharge.multiplier": "异放倍率",
  "anomaly.discharge.total-multiplier": "异放结算倍率",
  "anomaly.discharge.crit-bonus": "异放额外暴击伤害",
  "anomaly.discharge.crit-region": "异放暴击区",
  "anomaly.discharge.crit-rate-override": "异放独立暴击率",
  "anomaly.discharge.crit-damage-override": "异放独立暴击伤害",
  "anomaly.discharge.damage-bonus": "异放伤害加成",
  "anomaly.discharge.damage-bonus-region": "异放增伤区",
  "anomaly.turbulence.base-multiplier": "乱流基础倍率",
  "anomaly.turbulence.time-compensation-multiplier": "乱流剩余时间补偿",
  "anomaly.turbulence.extra-multiplier": "乱流额外倍率",
  "anomaly.turbulence.total-multiplier": "乱流结算倍率",
  "anomaly.turbulence.crit-region": "乱流暴击区",
  "anomaly.turbulence.damage-bonus": "乱流伤害加成",
  "anomaly.turbulence.damage-bonus-region": "乱流增伤区",
  "anomaly.luminance.base-multiplier": "耀变基础倍率",
  "anomaly.luminance.multiplier": "耀变结算倍率",
  "anomaly.luminance.flare-ap-contribution": "耀变精通加成（乘算）",
  "anomaly.luminance.flare-cinema-multiplier": "耀变影画倍率",
  "anomaly.luminance.special-source-multiplier": "特殊虚曜来源倍率",
  "anomaly.luminance.special-source-penetration-rate": "特殊虚曜穿透率",
  "anomaly.luminance.special-source-penetration-flat": "特殊虚曜穿透值",
  "anomaly.luminance.anomaly-damage-bonus": "耀变异常伤害加成",
  "anomaly.luminance.anomaly-damage-bonus-region": "耀变异常增伤区",
  "disorder.arc-bounce-index": "掣电弹射序号",
  "disorder.stun-floor": "紊乱失衡易伤下限",
  "disorder.base-multiplier": "紊乱基础倍率",
  "disorder.time-compensation-multiplier": "剩余时间补偿倍率",
  "disorder.extra-multiplier": "紊乱额外倍率",
  "disorder.total-multiplier": "紊乱倍率合计",
  "disorder.trigger.damage-bonus": "紊乱触发者增伤",
  "disorder.settled-contributor.damage-bonus": "被结算异常贡献者增伤",
  "disorder.damage-bonus-region": "紊乱增伤区",
  "disorder.polar.multiplier": "极性紊乱倍率",
  "disorder.polar.additional-equivalent-multiplier": "极性紊乱附加等效倍率",
  "disorder.polar.ap-coefficient": "极性紊乱异常精通系数",
  "penetration.force": "贯穿力",
  "penetration.force-bonus": "贯穿力加成",
  "penetration.damage-bonus": "贯穿伤害加成",
  "penetration.damage-bonus-region": "贯穿增伤区",
  "defense.level-coefficient": "防御等级系数",
  "defense.enemy-initial": "敌人初始防御力",
  "defense.enemy-increase": "敌人防御提升",
  "defense.enemy-reduction": "敌人防御降低",
  "defense.damage-ignore": "无视防御",
  "defense.damage-penetration-rate": "穿透率",
  "defense.damage-penetration-flat": "穿透值",
  "defense.enemy-current-effective": "敌人当前有效防御力",
  "defense.region": "防御区",
  "resistance.enemy-initial-region": "初始抗性区",
  "resistance.damage-ignore": "无视抗性",
  "resistance.enemy-reduction": "敌人抗性降低",
  "resistance.region": "抗性区",
  "vulnerability.enemy-stun": "失衡易伤加成",
  "vulnerability.enemy-normal": "常态易伤",
  "vulnerability.enemy-move": "招式易伤",
  "vulnerability.additive-region": "易伤加算区",
  "vulnerability.effective-stun": "生效失衡易伤",
  "vulnerability.effective-bonus": "实际易伤加成",
  "vulnerability.veil-cap": "帷幕易伤上限",
  "vulnerability.enemy-damage-reduction": "敌人减伤",
  "vulnerability.reduction-region": "减伤区",
  "vulnerability.broad-region": "综合易伤区",
  "daze.skill-multiplier": "招式失衡倍率",
  "daze.resistance-region": "失衡抗性区",
  "daze.outgoing-bonus": "造成失衡值加成",
  "daze.outgoing-region": "造成失衡值乘区",
  "daze.incoming-bonus": "受到失衡值加成",
  "daze.incoming-region": "受到失衡值乘区",
  "daze.value": "失衡值",
  "daze.disorder-impact-level-coefficient": "紊乱冲击力等级系数",
  "daze.disorder-impact-strength": "紊乱冲击力强度",
  "daze.disorder-weighted-impact-strength": "加权冲击力强度",
  "daze.disorder-multiplier": "紊乱失衡倍率",
  "daze.disorder-value": "紊乱失衡值",
  "anomaly-buildup.efficiency": "异常积蓄效率",
  "anomaly-buildup.mastery-region": "异常掌控区",
  "anomaly-buildup.skill-base": "招式基础积蓄值",
  "anomaly-buildup.increase": "积蓄值提升",
  "anomaly-buildup.reduction": "积蓄值降低",
  "anomaly-buildup.bonus-region": "异常积蓄增幅区",
  "anomaly-buildup.resistance": "异常积蓄抗性",
  "anomaly-buildup.resistance-region": "异常积蓄抗性区",
  "anomaly-buildup.actual-value": "实际积蓄值",
  "energy.initial-auto-regen": "初始自动回能",
  "energy.recovery-efficiency": "能量回复效率",
  "energy.auto-regen-flat": "固定自动回能",
  "energy.current-auto-regen": "当前自动回能",
};

export function calculationNodeLabel(node: string): string {
  return CALCULATION_NODE_LABELS[node] ?? node;
}

const READ_RULES: Record<string, string> = {
  live: "实时读取", initial: "局外初始值", settlement: "结算时读取",
  "effect-trigger": "效果触发时", "anomaly-buildup": "异常积蓄时",
  "anomaly-trigger": "异常触发时", inherited: "继承来源记录",
};
export function readRuleLabel(rule: string) { return READ_RULES[rule] ?? rule; }

export type RuleModifier = {
  node: string; operation: string; value: number | null;
  source_node: string | null; source_character_id: string | null; parameter_id: string | null;
  coefficient: number | null; base: number | null; threshold: number | null; step: number | null; cap: number | null;
};

export function ruleModifierSummary(m: RuleModifier, stack: number | null,
  parameterLabel?: string, ownerName?: string) {
  const flat = /flat|^character\.(initial|current)\.(attack|defense|impact|hp|max-hp|energy-regen|anomaly-mastery|anomaly-proficiency)$|duration-bonus|bounce-index|ember-stored|^penetration\.force/.test(m.node);
  const value = (v: number) => flat ? Number(v.toFixed(6)).toLocaleString("zh-CN", {maximumFractionDigits: 6}) : formatMultiplierPercent(v);
  const label = calculationNodeLabel(m.node);
  if (m.value !== null) {
    if (m.operation === "multiply") return `${label} ×${m.value}`;
    const number = m.value * (stack ?? 1);
    const sign = m.operation === "add" ? (number >= 0 ? "+" : "") : "设为 ";
    return `${label} ${sign}${value(number)}${stack === null ? "" : `（每层 ${value(m.value)} × ${stack}）`}`;
  }
  if (m.coefficient === null) return `${label} · 数值待确定`;
  const source = m.source_node ? [ownerName, calculationNodeLabel(m.source_node)].filter(Boolean).join(" ") : parameterLabel ?? "场景数值";
  const adjusted = m.threshold ? `max(0, ${source} − ${m.threshold})` : source;
  const interval = m.step ? ` ÷ ${m.step}` : "";
  const base = m.base ? `${value(m.base)} + ` : "";
  const cap = m.cap !== null ? `，上限 ${value(m.cap)}` : "";
  return `${label} + ${base}${adjusted}${interval} × ${value(m.coefficient)}${cap}`;
}

export function cleanRuleText(text: string): string {
  return text.replace(/<[^>]+>/g, "").replace(/\\n/g, "\n").trim();
}

const TRACE_NAMES: Record<string, string> = {
  "white-value": "白值", "out-of-combat-percent": "局外百分比", "out-of-combat-flat": "局外固定值",
  "direct-ratio": "直接比例加成", "manual-panel": "手填面板",
  "level-coefficient": "等级系数", "anomaly-proficiency": "异常精通", "element-bonus": "属性增伤",
  "normal-bonus": "普通增伤", mutation: "异化系数", "mutation-additive": "异化系数加成",
  "element-damage-bonus": "属性增伤", hp: "生命值", attack: "攻击力", defense: "防御力", impact: "冲击力",
  "crit-rate":"暴击率", "crit-damage":"暴击伤害", "anomaly-mastery":"异常掌控",
  "penetration-rate":"穿透率", "penetration-flat":"穿透值", "energy-regen":"能量自动回复",
  direct:"直接攻击伤害", anomaly:"异常伤害", "attribute-anomaly":"属性异常伤害",
  turbulence:"乱流", luminance:"耀变", discharge:"异放", disorder:"紊乱", "polar-disorder":"极性紊乱",
  penetration:"贯穿伤害", sharpened:"锐化伤害", arc:"掣电",
  expected:"期望", "non-crit":"不暴击", "full-crit":"满暴击",
};
export function traceName(key: string) {
  return TRACE_NAMES[key] ?? CALCULATION_NODE_LABELS[key] ?? key;
}
