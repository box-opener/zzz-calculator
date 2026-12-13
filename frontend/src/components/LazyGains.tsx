import { useEffect, useState } from "react";
import SubstatGainPanel, { type CharacterStatGains } from "./SubstatGainPanel";

export default function LazyGains({
  payload,
  stale,
  operatorId,
  names,
  effective,
}: {
  payload: string;
  stale: boolean;
  operatorId: string;
  names: Record<string, string>;
  effective: Record<string, string[]>;
}) {
  const [open, setOpen] = useState(false);
  const [cache, setCache] = useState<{ key: string; results: CharacterStatGains[] } | null>(null);
  const [issue, setIssue] = useState("");
  const [retry, setRetry] = useState(0);
  const current = cache?.key === payload;
  useEffect(() => {
    if (!open || stale || current) return;
    const controller = new AbortController();
    setIssue("");
    const request = JSON.parse(payload);
    fetch("/api/v1/moves/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...request, substat_analysis: request.team_character_ids }),
      signal: controller.signal,
    })
      .then(async (r) => {
        const data = await r.json();
        if (!r.ok || !data.substat_gains)
          throw new Error(data.diagnostics?.[0]?.message ?? "词条收益计算失败");
        if (!controller.signal.aborted) setCache({ key: payload, results: data.substat_gains });
      })
      .catch((e) => {
        if (!controller.signal.aborted) setIssue(e.message);
      });
    return () => controller.abort();
  }, [payload, open, stale, current, retry]);
  return (
    <details className="lazy-gains" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary>
        副词条收益 <small>{stale ? "配置已变化" : current ? "已计算" : open ? "" : "展开计算"}</small>
      </summary>
      {open &&
        (stale ? (
          <p className="incomplete">上次收益已过期，请先更新伤害。</p>
        ) : current ? (
          <SubstatGainPanel
            results={cache.results}
            names={names}
            effective={effective}
            operatorId={operatorId}
            stale={false}
          />
        ) : issue ? (
          <p className="incomplete">
            {issue}{" "}
            <button type="button" onClick={() => setRetry((n) => n + 1)}>
              重试
            </button>
          </p>
        ) : (
          <p role="status">正在计算各队员的词条收益…</p>
        ))}
    </details>
  );
}
