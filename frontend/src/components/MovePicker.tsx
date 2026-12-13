import type { MoveVariantProjection } from "../state/editorState";

const groups: Record<string, string> = {
  "basic-attack": "普通攻击",
  dodge: "闪避",
  assist: "支援",
  "special-attack": "特殊技",
  "chain-attack": "连携与终结",
  ultimate: "连携与终结",
};
export function groupMoves(
  moves: readonly { entry_id: string; skill_group: string | null; damage_type: string }[],
  options: MoveVariantProjection[],
) {
  const labels = new Map(
    moves.map((m) => [
      m.entry_id,
      ["anomaly", "disorder"].includes(m.damage_type)
        ? "异常与衍生"
        : (groups[m.skill_group ?? ""] ?? "异常与衍生"),
    ]),
  );
  return [...new Set([...Object.values(groups), "异常与衍生"])]
    .map((label) => ({
      label,
      items: options.filter((o) => (labels.get(o.entryId) ?? "异常与衍生") === label),
    }))
    .filter((g) => g.items.length);
}
export default function MovePicker({
  moves,
  options,
  name,
  value,
  onChange,
  issue,
}: {
  moves: Parameters<typeof groupMoves>[0];
  options: MoveVariantProjection[];
  name: string;
  value: string;
  onChange: (v: string) => void;
  issue: string | null;
}) {
  return (
    <label className="move-select">
      <span>{name} · 当前主控招式</span>
      <select value={value} disabled={!options.length} onChange={(e) => onChange(e.target.value)}>
        <option value="" disabled>
          {issue ?? "请选择招式"}
        </option>
        {groupMoves(moves, options).map((g) => (
          <optgroup key={g.label} label={g.label}>
            {g.items.map((o) => (
              <option key={o.optionKey} value={o.optionKey}>
                {o.label}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
    </label>
  );
}
