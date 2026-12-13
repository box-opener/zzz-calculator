import { useState } from "react";
import type { BuildPreview, BuildPreviewStat, Character, EditorView } from "../state/workbenchTypes";
import {
  formatBuildContributionValue,
  formatPreviewNumber as formatNumber,
  formatPreviewRatio,
} from "../state/buildPreview";
import { stats as LIVE_PANEL_STATS, statName, coreStats } from "./PanelComparison";
import PanelStatBreakdown from "./PanelStatBreakdown";
import ModalFrame from "./ModalFrame";

export function elementLabel(element: string) {
  return (
    (
      {
        physical: "物理",
        ether: "以太",
        electric: "电",
        ice: "冰",
        fire: "火",
        wind: "风",
        "ice:lieshuang": "烈霜",
        "ether:xuanmo": "玄墨",
        "physical:linren": "凛刃",
        luminance: "流明",
      } as Record<string, string>
    )[element] ?? element
  );
}

type LivePanelProps = {
  teamIds: string[];
  currentOperatorId: string | null;
  characters: Character[];
  editorViews: Record<string, EditorView | null>;
  previews: Record<string, BuildPreview | null>;
  loading: boolean;
};

export default function LivePanel({
  teamIds,
  currentOperatorId,
  characters,
  editorViews,
  previews,
  loading,
}: LivePanelProps) {
  const [sourceId, setSourceId] = useState<string | null>(null);
  return (
    <section className="live-panel" aria-label="实时局外面板">
      <div className="section-heading compact live-panel-heading">
        <div>
          <p className="eyebrow">LIVE OUT-OF-COMBAT PANEL</p>
          <h2>实时局外面板</h2>
          <p className="live-panel-subtitle">当前队伍的最终局外属性与来源</p>
        </div>
        <span className={`live-update-status ${loading ? "updating" : "synced"}`} aria-live="polite">
          {teamIds.length === 0 ? "待配置" : loading ? "更新中…" : "已同步"}
        </span>
      </div>
      <div className="live-panel-list">
        {teamIds.length === 0 ? (
          <div className="empty-team-hint">添加角色后显示其局外面板与属性来源。</div>
        ) : (
          teamIds.map((id, teamIndex) => {
            const preview = previews[id];
            const stats = preview?.out_of_combat_stats;
            const character = characters.find((item) => item.character_id === id);
            const damageElement = editorViews[id]?.effective_damage_element ?? character?.element;
            const status = preview ? (preview.complete ? "已解析" : "配置未完成") : "等待解析";
            const statusClass = preview?.complete === false ? "incomplete" : preview ? "complete" : "neutral";
            const readStat = (key: string, ratio = false) => {
              const value = numericPreviewStat(stats?.[key]);
              return formatPanelValue(value, ratio);
            };
            const elementValue = stats?.element_damage_bonus;
            return (
              <details
                open={id === currentOperatorId}
                className={`live-panel-card live-panel-card-${teamIndex} ${preview?.complete === false ? "live-panel-card-incomplete" : ""}`}
                key={id}
              >
                <summary className="live-panel-card-heading">
                  <div className="live-panel-character">
                    {character ? (
                      <img
                        alt=""
                        src={character.image_path}
                        style={{ objectPosition: character.image_object_position }}
                      />
                    ) : (
                      <span className="live-panel-avatar">?</span>
                    )}
                    <div>
                      <strong>{character?.display_name ?? id}</strong>
                      <small>
                        {id === currentOperatorId ? "主控角色" : "支援角色"}
                        {damageElement ? ` · ${elementLabel(damageElement)}` : ""}
                      </small>
                    </div>
                  </div>
                  <span className="live-panel-summary-atk">
                    {coreStats(character, editorViews[id]?.rule_items).map((k) => (
                      <span key={k}>
                        {statName(k)} {readStat(k, LIVE_PANEL_STATS.find((s) => s.key === k)?.ratio)}
                      </span>
                    ))}
                  </span>
                </summary>
                <span className={`live-panel-status ${statusClass}`}>{status}</span>
                <div className="live-panel-featured-grid">
                  <div className="live-panel-stat live-panel-featured-stat">
                    <span>攻击力</span>
                    <strong>{readStat("attack")}</strong>
                    <PanelStatBreakdown value={preview?.stat_breakdown?.attack} />
                    <small>基础面板</small>
                  </div>
                  <div className="live-panel-stat live-panel-featured-stat">
                    <span>暴击率</span>
                    <strong>{readStat("crit_rate", true)}</strong>
                    <small>局外</small>
                  </div>
                  <div className="live-panel-stat live-panel-featured-stat">
                    <span>暴击伤害</span>
                    <strong>{readStat("crit_damage", true)}</strong>
                    <small>局外</small>
                  </div>
                  <div className="live-panel-stat live-panel-featured-stat live-panel-element-bonuses">
                    <span>属性增伤</span>
                    <strong>
                      {formatElementBonus(
                        elementValue as Record<string, number | null> | null,
                        damageElement,
                      )}
                    </strong>
                    <small>对应属性</small>
                  </div>
                </div>
                <div className="live-panel-secondary-grid">
                  {LIVE_PANEL_STATS.filter(
                    ({ key }) =>
                      !["attack", "crit_rate", "crit_damage"].includes(key) &&
                      (key !== "penetration_force" || character?.specialty === "rupture"),
                  ).map(({ key, label, ratio }) => (
                    <div className="live-panel-stat" key={key}>
                      <span>{label}</span>
                      <strong>{readStat(key, ratio)}</strong>
                      <PanelStatBreakdown value={preview?.stat_breakdown?.[key]} />
                    </div>
                  ))}
                </div>
                <button
                  type="button"
                  className="text-button live-panel-source-button"
                  onClick={() => setSourceId(id)}
                >
                  查看属性来源 <small>{preview ? `${preview.provenance.length} 项 ↗` : "等待解析"}</small>
                </button>
                {sourceId === id && (
                  <ModalFrame
                    drawer
                    title={`${character?.display_name ?? id} · 属性来源`}
                    subtitle="当前局外属性的基础值、装备贡献与解析说明。"
                    onClose={() => setSourceId(null)}
                  >
                    <div className="provenance-list">
                      {preview ? (
                        preview.provenance.map((item) => (
                          <div className="provenance-row" key={item.contribution_id}>
                            <span>{item.source_label}</span>
                            <strong>{formatBuildContributionValue(item)}</strong>
                            <small>
                              {statName(item.stat)}
                              {item.element ? ` · ${elementLabel(item.element)}` : ""}
                            </small>
                          </div>
                        ))
                      ) : (
                        <div className="provenance-row">
                          <span>角色基础属性</span>
                          <strong>等待解析</strong>
                          <small>由角色等级与装备构筑生成</small>
                        </div>
                      )}
                    </div>
                  </ModalFrame>
                )}
              </details>
            );
          })
        )}
      </div>
    </section>
  );
}

function numericPreviewStat(value: BuildPreviewStat | undefined): number | "" {
  return typeof value === "number" ? value : "";
}

function formatPanelValue(value: number | "" | undefined, ratio = false) {
  if (value === "" || value === undefined) return "—";
  return ratio ? formatPreviewRatio(value) : formatNumber(value);
}

function formatElementBonus(value: number | Record<string, number | null> | null, element?: string) {
  if (!value || typeof value !== "object" || !element) return "—";
  const amount = value[element] ?? value[element.split(":")[0]];
  return typeof amount === "number" ? `${formatNumber(amount * 100)}%` : "—";
}
