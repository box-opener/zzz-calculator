import { calculationNodeLabel } from "./calculationDisplay";

export type DamageNode = { node:string; value:number|null; read_rule:string };
export type Region = { id:string; label:string; value:number|null; inputs:DamageNode[]; formula:string; sources:string[] };
const n = (x:number | null | undefined) => x==null ? "—" : Number(x.toFixed(5)).toLocaleString("zh-CN",{maximumFractionDigits:5});
export const regionValue = n;

// The calculator owns all settled values. These expressions only explain
// the nodes returned for the selected event and crit display mode.
export function damageRegions(nodes: readonly DamageNode[], singleHitDamage?:number|null): Region[] {
  const values = new Map(nodes.map(item=>[item.node,item.value]));
  const v = (key:string) => n(values.get(key));
  const has = (key:string)=>values.has(key);
  const groups:Region[]=[];
  const taken = new Set<string>();
  function group(id:string, label:string, inputs:string[], formula:string, sources:string[]=[]){
    if(!has(id))return;
    const keys=new Set([...inputs,id]);
    const included=nodes.filter(row=>keys.has(row.node)&&!taken.has(row.node));
    included.forEach(row=>taken.add(row.node));
    groups.push({id,label,value:values.get(id)??null,formula,inputs:included,sources:[...keys,...sources]});
  }
  const atk="character.current.attack", hp="character.current.max-hp", def="character.current.defense";
  const strength="anomaly.effect-strength", base="damage.base-value", skill="damage.skill-multiplier";
  const rate="character.current.crit-rate", cd="character.current.crit-damage";
  const force="penetration.force", prof="character.current.anomaly-proficiency";
  const attackSources=["character.combat.attack-flat-bonus","character.combat.attack-percent-bonus"];
  const hpSources=["character.combat.hp-flat-bonus","character.combat.hp-percent-bonus"];
  const defSources=["character.combat.defense-flat-bonus","character.combat.defense-percent-bonus"];
  const basis=[force,atk,def,hp,prof,"character.initial.attack","damage.settled-value"].find(has);
  const anomalyRate=["anomaly.luminance.multiplier","anomaly.discharge.total-multiplier",
    "anomaly.turbulence.total-multiplier","anomaly.attribute.multiplier","disorder.total-multiplier"].find(has);
  const polar=has("disorder.polar.multiplier");
  const formula:string[]=[];
  const initialForce="penetration.initial-force", initialHP="character.initial.hp", initialAtk="character.initial.attack";
  if(has(force)){
    const extra=has("penetration.force-bonus")?v("penetration.force-bonus"):"0";
    if(has(initialForce)){
      if((values.get(hp)??0)>(values.get(initialHP)??0)){
        formula.push(`当前生命上限 = ${v(initialHP)} + 向上取整(局内生命增量合计) = ${v(hp)}`);
      }
      formula.push(`初始贯穿力 = 向下取整(${v(initialAtk)} × 30%) + 向下取整(${v(initialHP)} × 10%) = ${v(initialForce)}`);
      formula.push(`贯穿力 = ${v(initialForce)} + (${v(atk)} − ${v(initialAtk)}) × 30% + (${v(hp)} − ${v(initialHP)}) × 10% + ${extra}`);
    } else {
      formula.push(`贯穿力 = ${v(atk)} × 30% + ${v(hp)} × 10% + ${extra}`);
    }
  }
  if(basis&&has(skill))formula.push(`${calculationNodeLabel(basis)} × 招式倍率 = ${v(basis)} × ${v(skill)}`);
  if(has(strength)&&anomalyRate){
    if(anomalyRate==="anomaly.luminance.multiplier"){
      formula.push(`耀变倍率 = ${v("anomaly.luminance.base-multiplier")} × (1 + ${v("anomaly.luminance.flare-ap-contribution")}) × ${v("anomaly.luminance.flare-cinema-multiplier")}`);
    }
    if(anomalyRate==="anomaly.discharge.total-multiplier"){
      formula.push(`异放倍率 = ${v("anomaly.discharge.original-anomaly-multiplier")} × ${v("discharge.proficiency-multiplier")}`);
    }
    if(polar) formula.push(`紊乱倍率 = ${v("disorder.base-multiplier")} + ${v("disorder.time-compensation-multiplier")} + ${v("disorder.extra-multiplier")}`);
    formula.push(`异常效果强度 × ${calculationNodeLabel(anomalyRate)} = ${v(strength)} × ${v(anomalyRate)}`+
      (has("anomaly.luminance.special-source-multiplier")?` × ${v("anomaly.luminance.special-source-multiplier")}`:"")+
      (polar?` × ${v("disorder.polar.multiplier")}${has(prof)?` + ${v(prof)} × ${v("disorder.polar.ap-coefficient")}`:""}`:""));
  }
  group(base,"伤害基值",[skill,force,initialForce,initialHP,"penetration.force-bonus",atk,hp,def,prof,strength,"damage.settled-value","character.initial.attack",
    ...nodes.filter(row=>row.node.includes("multiplier")||row.node.includes("flare-ap-")||row.node==="disorder.polar.ap-coefficient").map(row=>row.node)],
    formula.join("\n"),[...(has(atk)?attackSources:[]),...(has(hp)?hpSources:[]),...(has(def)?defSources:[]),
      ...(has(prof) || has("anomaly.luminance.flare-ap-contribution") || has("discharge.proficiency-multiplier")
        ? ["character.combat.anomaly-proficiency-flat-bonus","character.combat.anomaly-proficiency-percent-bonus"] : [])]);
  group("damage.standard-crit-region","暴击区",[rate,cd],
    `1 + 有效暴击率 × 暴击伤害\n1 + ${n(Math.min(1,Math.max(0,values.get(rate)??0)))} × ${v(cd)}（暴击率上限 100%）`);
  const cr=values.get(rate)??0;
  group("sharpened.crit-region","锐暴区",[rate,"sharpened.crit-damage"],
    `两次判定分别结算，单次上限 100%\n(1 + ${n(Math.max(0,Math.min(1,cr)))} × ${v("sharpened.crit-damage")}) × (1 + ${n(Math.max(0,Math.min(1,cr-1)))} × ${v("sharpened.crit-damage")})`);
  for(const family of ["attribute","discharge","turbulence"]){
    const id=`anomaly.${family}.crit-region`;
    const override=family==="discharge" && has("anomaly.discharge.crit-rate-override");
    const r=override?"anomaly.discharge.crit-rate-override":"anomaly.attribute.crit-rate";
    const d=override?"anomaly.discharge.crit-damage-override":"anomaly.attribute.crit-damage";
    group(id,calculationNodeLabel(id),[r,d,"anomaly.attribute.crit-rate","anomaly.attribute.crit-damage","anomaly.discharge.crit-bonus","anomaly.shared.crit-rate"],
      `1 + 有效异常暴击率 × 异常暴击伤害${has(r)&&has(d)?`\n1 + ${n(Math.max(0,Math.min(1,values.get(r)??0)))} × ${v(d)}`:"（读取异常记录）"}`);
  }
  group("damage.normal-bonus-region","普通增伤区",["character.current.element-damage-bonus","damage.normal-bonus"],
    `1 + 对应属性增伤 + 普通增伤\n1 + ${v("character.current.element-damage-bonus")} + ${v("damage.normal-bonus")}`);
  for(const [id,bonus] of [
    ["penetration.damage-bonus-region","penetration.damage-bonus"],
    ["sharpened.damage-region","sharpened.damage-bonus"],
    ["anomaly.luminance.anomaly-damage-bonus-region","anomaly.luminance.anomaly-damage-bonus"],
    ["anomaly.discharge.damage-bonus-region","anomaly.discharge.damage-bonus"],
    ["anomaly.turbulence.damage-bonus-region","anomaly.turbulence.damage-bonus"],
    ["damage.special-independent-region","damage.special-independent-region"],
  ]){
    group(id,calculationNodeLabel(id),[bonus],`1 + 适用增伤合计 = 1 + ${n((values.get(id)??1)-1)}`);
  }
  const anomalyBonusId="anomaly.attribute.damage-bonus-region";
  const anomalyExtra=has("anomaly.turbulence.damage-bonus") && !has("anomaly.turbulence.damage-bonus-region")
    ? ["anomaly.turbulence.damage-bonus","乱流增伤"] as const
    : has("anomaly.discharge.damage-bonus") && !has("anomaly.discharge.damage-bonus-region")
      ? ["anomaly.discharge.damage-bonus","异放增伤"] as const
      : null;
  group(
    anomalyBonusId,
    calculationNodeLabel(anomalyBonusId),
    anomalyExtra ? ["anomaly.attribute.damage-bonus",anomalyExtra[0]] : ["anomaly.attribute.damage-bonus"],
    anomalyExtra
      ? `1 + 属性异常增伤 + ${anomalyExtra[1]}\n1 + ${v("anomaly.attribute.damage-bonus")} + ${v(anomalyExtra[0])}`
      : `1 + 适用增伤合计 = 1 + ${n((values.get(anomalyBonusId)??1)-1)}`,
  );
  group("disorder.damage-bonus-region","紊乱增伤区",["disorder.trigger.damage-bonus","disorder.settled-contributor.damage-bonus"],
    `1 + 触发者增伤 + 被结算方增伤\n1 + ${v("disorder.trigger.damage-bonus")} + ${v("disorder.settled-contributor.damage-bonus")}`);
  const level=v("defense.level-coefficient");
  group("defense.region","防御区",nodes.filter(row=>row.node.startsWith("defense.")||row.node.includes("penetration-")).map(row=>row.node),
    `有效防御 = 初始防御 × (1 + 增防 − 减防 − 无视防御) × (1 − 穿透率) − 穿透值，最低为 0\n${v("defense.enemy-initial")} × (1 + ${v("defense.enemy-increase")} − ${v("defense.enemy-reduction")} − ${v("defense.damage-ignore")}) × (1 − ${v("defense.damage-penetration-rate")}) − ${v("defense.damage-penetration-flat")} = ${v("defense.enemy-current-effective")}\n防御区 = 等级系数 ÷ (等级系数 + 有效防御)\n${level} ÷ (${level} + ${v("defense.enemy-current-effective")})`,
    ["character.current.penetration-rate","character.current.penetration-flat"]);
  group("resistance.region","抗性区",nodes.filter(row=>row.node.startsWith("resistance.")).map(row=>row.node),
    `1 − 敌人抗性 + 无视抗性 + 抗性降低，最低为 0\n${v("resistance.enemy-initial-region")} + ${v("resistance.damage-ignore")} + ${v("resistance.enemy-reduction")}`);
  group("vulnerability.broad-region","综合易伤区",nodes.filter(row=>row.node.startsWith("vulnerability.")).map(row=>row.node),
    `(1 + 生效失衡易伤 + 常态易伤 + 招式易伤) × (1 − 敌人减伤)${has("vulnerability.veil-cap")?"，易伤受帷幕上限约束":""}\n(1 + ${v("vulnerability.effective-bonus")}) × (1 − ${v("vulnerability.enemy-damage-reduction")})`,["disorder.stun-floor"]);
  group("sharpened.ember-gain","本次烬痕（单次）",["sharpened.ember-rate","sharpened.ember-bonus"],
    `${singleHitDamage==null?"单次原伤害":n(singleHitDamage)} × ${v("sharpened.ember-rate")} × (1 + ${v("sharpened.ember-bonus")})`);
  group("disorder.arc-bounce-index","掣电弹射",[],"每次弹射按上次伤害的 50% 结算");
  const rest=nodes.filter(row=>!taken.has(row.node));
  if(rest.length)groups.push({id:"other",label:"其他结算项",value:null,inputs:rest,formula:"",sources:rest.map(r=>r.node)});
  return groups;
}
