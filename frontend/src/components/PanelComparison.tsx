import { useState } from "react";
import type { Character, Rule } from "../state/workbenchTypes";
import type { Run } from "../state/comparison";
import { formatPreviewNumber as num, formatPreviewRatio as ratio } from "../state/buildPreview";
import { calculationNodeLabel } from "../state/calculationDisplay";

export const statsList = [
  ["hp", "生命值"],
  ["attack", "攻击力"],
  ["defense", "防御力"],
  ["impact", "冲击力"],
  ["crit_rate", "暴击率"],
  ["crit_damage", "暴击伤害"],
  ["anomaly_proficiency", "异常精通"],
  ["anomaly_mastery", "异常掌控"],
  ["penetration_flat", "穿透值"],
  ["penetration_rate", "穿透率"],
  ["penetration_force", "贯穿力"],
  ["energy_regen", "能量自动回复"],
  ["element_damage_bonus", "属性增伤"],
];
const ratios = new Set(["crit_rate", "crit_damage", "penetration_rate", "element_damage_bonus"]);
export const stats = statsList.map(([key, label]) => ({ key, label, ratio: ratios.has(key) }));
export function statName(key: string) {
  const name = key.replaceAll("-", "_");
  return stats.find((s) => s.key === name)?.label ?? "其他属性";
}
export function coreStats(c?: Character, rules: Rule[] = []): string[] {
  const pairs: Record<string, string[]> = {
    vanguard: ["defense", "crit_rate"],
    rupture: ["penetration_force", "hp"],
    anomaly: ["anomaly_proficiency", "anomaly_mastery"],
    stun: ["impact", "attack"],
    defense: ["defense", "hp"],
    attack: ["attack", "crit_rate", "crit_damage"],
  };
  if (c?.specialty === "support") {
    const converted = rules
      .filter((r) => r.eligibility !== "ineligible")
      .flatMap((r) => r.modifiers)
      .filter((m) => m?.source_character_id === c.character_id)
      .map((m) => m.source_node?.split(".").at(-1)?.replaceAll("-", "_").replace("max_hp", "hp"))
      .filter((key): key is string => !!key && stats.some((s) => s.key === key));
    return [...new Set([...converted, "attack", "energy_regen"])].slice(0, 2);
  }
  return pairs[c?.specialty ?? ""] ?? ["attack", "energy_regen"];
}
function read(value: number | null | Record<string, number | null> | undefined, element: string) {
  return typeof value === "object" && value != null
    ? (value[element] ?? value[element.split(":")[0]])
    : value;
}
function sourcesFor(key: string, path: string) {
  const suffix = key.replaceAll("_", "-");
  return (
    path === "character.current." + suffix ||
    path === "character.combat." + suffix + "-percent-bonus" ||
    path === "character.combat." + suffix + "-flat-bonus" ||
    (key === "hp" && path === "character.current.max-hp")
  );
}

export default function PanelComparison({
  run,
  characters,
  stale,
}: {
  run: Run;
  characters: Character[];
  stale: boolean;
}) {
  const [focus, setFocus] = useState(run.operatorId);
  const { result, builds } = run;
  const snap =
    result.resolved_character_snapshots.find((s) => s.character_id === focus) ??
    result.resolved_character_snapshots[0];
  const owner = snap.character_id;
  const character = characters.find((c) => c.character_id === owner);
  const initial = builds[owner]?.out_of_combat_stats;
  const events = result.events.filter((e) => e.dealer_id === owner);
  const order = coreStats(character);

  const forceEvents = events.filter((e) => e.damage_type === "penetration");
  const force = forceEvents
    .map((e) => e.modes.expected?.calculation_breakdown.find((n) => n.node === "penetration.force")?.value)
    .filter((v): v is number => v != null);
  const eventStats = [
    "character.current.crit-rate",
    "character.current.crit-damage",
    "sharpened.crit-damage",
    "anomaly.attribute.crit-rate",
    "anomaly.attribute.crit-damage",
    "penetration.force",
  ];
  return (
    <div className="panel-compare">
      {stale && <p className="incomplete">配置已变化，以下为上次结算。</p>}
      <div className="quick-row">
        {result.resolved_character_snapshots.map((s) => (
          <button
            key={s.character_id}
            className="toolbar-button"
            aria-pressed={s.character_id === owner}
            onClick={() => setFocus(s.character_id)}
          >
            {characters.find((c) => c.character_id === s.character_id)?.display_name}
          </button>
        ))}
      </div>
      <p className="muted">点击属性查看变化来源。招式限定增益见下方事件。</p>
      <div className="stat-line stat-head">
        <span>属性</span>
        <span>局外</span>
        <span>局内</span>
        <span>变化</span>
      </div>
      {[...new Set([...order, ...stats.map((s) => s.key)])]
        .filter((k) => k !== "penetration_force" || character?.specialty === "rupture")
        .map((k) => {
          const isForce = k === "penetration_force";
          const a = read(initial?.[k], run.elements[owner]);
          const b = isForce
            ? new Set(force).size === 1
              ? force[0]
              : null
            : read(snap.stats[k], run.elements[owner]);
          const delta = a != null && b != null ? b - a : null;
          const fmt = ratios.has(k) ? ratio : num;
          const sources = result.panel_traces.filter(
            (s) => s.recipient_character_id === owner && sourcesFor(k, s.modifier_path),
          );
          return (
            <details key={owner + k} className="stat-detail">
              <summary className="stat-line">
                <span>{statName(k)}</span>
                <span>{fmt(a)}</span>
                <strong>{fmt(b)}</strong>
                <span className={delta == null || Math.abs(delta) < 1e-9 ? "" : delta > 0 ? "gain" : "loss"}>
                  {delta == null || Math.abs(delta) < 1e-9 ? "—" : (delta > 0 ? "+" : "") + fmt(delta)}
                </span>
              </summary>
              {sources.map((s, i) => (
                <p key={i}>
                  {s.source_label ?? "面板加成"} · {s.resolved_value > 0 ? "+" : ""}
                  {fmt(s.resolved_value)}
                </p>
              ))}
              {k === "hp" && !!sources.length && <p>局内生命增量合计向上取整。</p>}
              {isForce && forceEvents.length > 0 && (
                <>
                  <p>初始贯穿力 + 局内攻击力增量 × 30% + 生命值增量 × 10% + 额外贯穿力</p>
                  {forceEvents[0].common_application_trace?.applied_modifiers
                    .filter((m) => m.modifier_path === "penetration.force-bonus")
                    .map((m) => (
                      <p key={m.effect_id}>
                        {m.source_label ?? "额外贯穿力"} · +{num(m.value)}
                      </p>
                    ))}
                </>
              )}
              {isForce ? (
                <p>初始攻击与生命贡献分别向下取整。局内值取自本次贯穿事件，无事件或多种取值时不合并。</p>
              ) : (
                !sources.length && (
                  <p>
                    {delta != null && Math.abs(delta) < 1e-9 ? "局内面板无变化" : "没有单独的面板加成记录"}
                  </p>
                )
              )}
            </details>
          );
        })}
      <h3>各事件实际使用值 · 期望模式</h3>
      {!events.length && <p className="muted">该角色本次没有独立伤害事件。</p>}
      {events.map((e) => (
        <div key={e.semantic_id} className="event-stats">
          <strong>{e.label}</strong>
          {e.modes.expected?.calculation_breakdown
            .filter((n) => eventStats.includes(n.node))
            .map((n) => (
              <span key={n.node}>
                {calculationNodeLabel(n.node)}　
                {n.node === "penetration.force" ? num(n.value) : ratio(n.value)}
              </span>
            ))}
        </div>
      ))}
    </div>
  );
}
