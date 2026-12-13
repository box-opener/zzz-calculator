import { useState } from "react";
import type { Run } from "../state/comparison";
import { changes, difference, eventKey, eventValue, warnings } from "../state/comparison";
import { damageRegions } from "../state/damageRegions";
import { formatPreviewNumber as num } from "../state/buildPreview";
import { traceName } from "../state/calculationDisplay";
import ModalFrame from "./ModalFrame";

type Amount = number | null | undefined;
function signed(n: number) {
  return (n > 0 ? "+" : "") + num(n);
}
export function Delta({ value, base }: { value: Amount; base: Amount }) {
  const d = difference(value, base);
  if (!d) return null;
  return (
    <span className={"delta " + (d.amount > 0 ? "gain" : d.amount < 0 ? "loss" : "")}>
      {d.amount === 0
        ? "持平"
        : d.percent == null
          ? signed(d.amount)
          : signed(d.percent) + "% · " + signed(d.amount)}
    </span>
  );
}

function Pair({ label, from, to }: { label: string; from: Amount; to: Amount }) {
  return (
    <div className="pair">
      <strong>{label}</strong>
      <span>
        {num(from)} → {num(to)}
      </span>
      <Delta base={from} value={to} />
    </div>
  );
}

export function Comparison({
  run,
  base,
  choose,
  stale,
  showEmber,
}: {
  run: Run;
  base: Run | null;
  choose: (run: Run | null) => void;
  stale: boolean;
  showEmber: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState("expected");
  const mismatch = base ? warnings(run, base) : [];
  const complete = Object.values(run.result.totals).some((t) => t.complete && t.value != null);
  const modes = run.result.display_modes ?? Object.keys(run.result.totals);
  const key = modes.includes(mode) ? mode : modes[0];
  const total = run.result.totals[key],
    initial = base?.result.totals[key];
  const comparable = !!initial?.complete && total?.complete && !stale;
  const previous = new Map(base?.result.events.map((e) => [eventKey(e), e]));
  const settings = base ? changes(base.settings, run.settings) : [];
  return (
    <div className="baseline">
      <div className="quick-row">
        <button
          type="button"
          disabled={stale || !complete || base === run}
          className="toolbar-button"
          onClick={() => choose(run)}
        >
          {base === run ? "已设为基准" : base ? "更新基准" : "设为基准"}
        </button>
        {base && (
          <>
            <button className="text-button" type="button" disabled={stale} onClick={() => setOpen(true)}>
              对比详情 ↗
            </button>
            <button
              type="button"
              className="text-button"
              onClick={() => {
                choose(null);
                setOpen(false);
              }}
            >
              清除基准
            </button>
          </>
        )}
      </div>
      {base && (
        <small>
          基准 · {base.operator} · {base.move} · {base.time}
        </small>
      )}
      {!!mismatch.length && <p className="incomplete">{mismatch.join("、")}不同，差值包含场景变化。</p>}
      {base && open && (
        <ModalFrame
          wide
          title="伤害对比"
          subtitle="左侧为基准，右侧为当前结算。各项差值均相对基准计算。"
          onClose={() => setOpen(false)}
        >
          <div className="compare-body">
            {[base, run].map((item, index) => (
              <p key={index}>
                <b>
                  {index ? "当前" : "基准"} · {item.operator} · {item.move}
                </b>
                　{item.target} · {item.time}
              </p>
            ))}
            <div className="gain-mode-switch">
              {modes.map((m) => (
                <button type="button" key={m} aria-pressed={m === key} onClick={() => setMode(m)}>
                  {traceName(m)}
                </button>
              ))}
            </div>
            <h3>配置变化 · {settings.length}</h3>
            {settings.map((c) => (
              <div className="pair" key={c.key}>
                <strong>{c.key}</strong>
                <span>
                  {c.from} → {c.to}
                </span>
              </div>
            ))}
            {!comparable ? (
              <p className="incomplete">当前模式存在部分结算、缺失或过期数据，暂不计算提升。</p>
            ) : (
              <>
                <h3>整招合计</h3>
                <Pair label="伤害" from={initial.value} to={total.value} />
                {showEmber && <Pair label="本次烬痕" from={initial.ember_gain} to={total.ember_gain} />}
                <h3>伤害事件与乘区</h3>
                {run.result.events.map((e) => {
                  const old = previous.get(eventKey(e));
                  const before = damageRegions(old?.modes[key]?.calculation_breakdown ?? []);
                  const after = damageRegions(e.modes[key]?.calculation_breakdown ?? []);
                  const rows = new Map(before.map((r) => [r.id, r]));
                  return (
                    <details
                      className="compare-event"
                      key={eventKey(e)}
                      open={run.result.events.length === 1}
                    >
                      <summary>
                        <Pair
                          label={(old ? "" : "新增 · ") + e.label + " ×" + e.repeat_count}
                          from={eventValue(old, key)}
                          to={eventValue(e, key)}
                        />
                      </summary>
                      {old && old.repeat_count !== e.repeat_count && (
                        <Pair label="重复次数" from={old.repeat_count} to={e.repeat_count} />
                      )}
                      {after
                        .filter((r) => showEmber || r.id !== "sharpened.ember-gain")
                        .map((r) => (
                          <Pair key={r.id} label={r.label} from={rows.get(r.id)?.value} to={r.value} />
                        ))}
                      {before
                        .filter(
                          (r) =>
                            !after.some((a) => a.id === r.id) &&
                            (showEmber || r.id !== "sharpened.ember-gain"),
                        )
                        .map((r) => (
                          <Pair key={r.id} label={r.label} from={r.value} to={null} />
                        ))}
                    </details>
                  );
                })}
                {base.result.events
                  .filter((e) => !run.result.events.some((a) => eventKey(a) === eventKey(e)))
                  .map((e) => (
                    <Pair key={eventKey(e)} label={"移除 · " + e.label} from={eventValue(e, key)} to={null} />
                  ))}
              </>
            )}
          </div>
        </ModalFrame>
      )}
    </div>
  );
}

export function EmberGain({ value }: { value?: number | null }) {
  return <span className="ember-gain">烬痕 {value == null ? "—" : `+${num(value)}`}</span>;
}

export function ResultSummary({
  run,
  base,
  stale,
  showEmber,
  setBase,
}: {
  run: Run;
  base: Run | null;
  stale: boolean;
  showEmber: boolean;
  setBase: (value: Run | null) => void;
}) {
  const calculation = run.result;
  return (
    <>
      <div className={"totals-grid" + (stale ? " stale" : "")} aria-live="polite">
        {(calculation.display_modes ?? ["non-crit", "expected", "full-crit"]).map((mode) => {
          const t = calculation.totals[mode],
            prev = base?.result.totals[mode];
          const compare = !stale && t?.complete && prev?.complete && base !== run;
          return (
            <div className={`total-card ${mode === "expected" ? "total-card-expected" : ""}`} key={mode}>
              <small>{mode === "expected" ? "期望伤害" : traceName(mode)}</small>
              <div className="hit-amount">
                <strong>{num(t?.value)}</strong>
                {showEmber && <EmberGain value={t?.ember_gain} />}
              </div>
              {compare && <Delta base={prev?.value} value={t?.value} />}
              {compare && showEmber && !!(prev?.ember_gain || t.ember_gain) && (
                <small>
                  烬痕 <Delta base={prev?.ember_gain} value={t.ember_gain} />
                </small>
              )}
              {(!t?.complete || stale) && (
                <span className="incomplete">{stale ? "上次结果" : "部分结算"}</span>
              )}
            </div>
          );
        })}
      </div>
      <Comparison run={run} base={base} stale={stale} choose={setBase} showEmber={showEmber} />
    </>
  );
}
