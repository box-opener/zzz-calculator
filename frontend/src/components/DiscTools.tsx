import { useState } from "react";
import {
  selectDriveDiscSetValue,
  type DriveDiscConfig,
  type DriveDiscSlotSchema,
} from "../state/driveDiscState";
import type { DriveDiscSetInfo } from "./DriveDiscCard";
import { cleanRuleText } from "../state/calculationDisplay";
import ModalFrame from "./ModalFrame";

export function SetPicker({
  sets,
  id,
  onSelect,
  label,
  allowEmpty = false,
}: {
  sets: readonly DriveDiscSetInfo[];
  id: string;
  onSelect: (id: string) => void;
  label: string;
  allowEmpty?: boolean;
}) {
  const [search, setSearch] = useState("");
  const selected = sets.find((s) => s.set_id === id);
  const matches = sets.filter((s) => s.display_name.includes(search.trim()));
  return (
    <div className="set-picker">
      <input
        type="search"
        placeholder="搜索套装名称"
        aria-label={"搜索" + label}
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />
      <select
        aria-label={label}
        value={id}
        onChange={(e) => {
          onSelect(e.target.value);
          setSearch("");
        }}
      >
        <option value="" disabled={!allowEmpty}>
          {allowEmpty ? "空槽" : "选择套装"}
        </option>
        {sets
          .filter((s) => s.set_id === id || matches.includes(s))
          .map((s) => (
            <option key={s.set_id} value={s.set_id}>
              {s.display_name}
            </option>
          ))}
      </select>
      {search && (
        <div className="quick-row">
          {matches.length
            ? matches.map((s) => (
                <button
                  key={s.set_id}
                  className="toolbar-button"
                  type="button"
                  onClick={() => {
                    onSelect(s.set_id);
                    setSearch("");
                  }}
                >
                  {s.display_name}
                </button>
              ))
            : "没有匹配的套装"}
        </div>
      )}
      {selected && (
        <div className="set-explain">
          <p>
            <b>2 件</b> {cleanRuleText(selected.two_piece_text)}
          </p>
          <p>
            <b>4 件</b> {cleanRuleText(selected.four_piece_text)}
          </p>
        </div>
      )}
    </div>
  );
}
export function fillSets(
  schemas: DriveDiscSlotSchema[],
  discs: DriveDiscConfig[],
  four: string,
  two: string,
  slots: number[],
) {
  if (
    !four ||
    !two ||
    four === two ||
    schemas.length !== 6 ||
    new Set(slots).size !== 2 ||
    slots.length !== 2 ||
    !slots.every((n) => schemas.some((s) => s.slot === n))
  )
    throw new Error("请选择两种套装和两个位置");
  return schemas.map((s) =>
    selectDriveDiscSetValue(
      discs.find((d) => d.slot === s.slot),
      s.slot,
      slots.includes(s.slot) ? two : four,
      s,
    ),
  );
}

export function DiscTools({
  owner,
  sets,
  schemas,
  discs,
  others,
  onApply,
}: {
  owner: string;
  sets: DriveDiscSetInfo[];
  schemas: DriveDiscSlotSchema[];
  discs: DriveDiscConfig[];
  others: { name: string; id: string; discs: DriveDiscConfig[] }[];
  onApply: (value: DriveDiscConfig[]) => void;
}) {
  const [mode, setMode] = useState<"fill" | "copy" | null>(null);
  const [four, setFour] = useState("");
  const [two, setTwo] = useState("");
  const [source, setSource] = useState("");
  const [slots, setSlots] = useState([5, 6]);
  const [undo, setUndo] = useState<{ before: DriveDiscConfig[]; after: DriveDiscConfig[] } | null>(null);
  const copy = others.find((o) => o.id === source);
  const apply = (after: DriveDiscConfig[]) => {
    setUndo({ before: discs, after });
    onApply(after);
    setMode(null);
  };
  return (
    <div className="quick-row disc-tools">
      <button
        type="button"
        className="toolbar-button"
        disabled={schemas.length !== 6}
        onClick={() => setMode("fill")}
      >
        4 + 2 配装
      </button>
      <button
        type="button"
        className="toolbar-button"
        disabled={!others.length}
        onClick={() => setMode("copy")}
      >
        复制队友驱动盘
      </button>
      <button type="button" className="text-button" disabled={!discs.length} onClick={() => apply([])}>
        清空
      </button>
      {undo && JSON.stringify(undo.after) === JSON.stringify(discs) && (
        <button
          className="text-button"
          onClick={() => {
            onApply(undo.before);
            setUndo(null);
          }}
        >
          撤销批量操作
        </button>
      )}
      {mode && (
        <ModalFrame
          title={owner + (mode === "fill" ? " · 4 + 2 配装" : " · 复制驱动盘")}
          onClose={() => setMode(null)}
          footer={
            <>
              <button type="button" className="text-button" onClick={() => setMode(null)}>
                取消
              </button>
              <button
                type="button"
                className="primary-button"
                disabled={mode === "fill" ? !four || !two || two === four || slots.length !== 2 : !copy}
                onClick={() =>
                  mode === "fill"
                    ? apply(fillSets(schemas, discs, four, two, slots))
                    : copy && apply(structuredClone(copy.discs))
                }
              >
                应用到{owner}
              </button>
            </>
          }
        >
          {mode === "fill" ? (
            <>
              <p className="muted">仅更换套装，保留各槽位合法的主副词条。空槽仍需补齐词条。</p>
              <h3>四件套</h3>
              <SetPicker sets={sets} id={four} onSelect={setFour} label="四件套" />
              <h3>两件套</h3>
              <SetPicker sets={sets} id={two} onSelect={setTwo} label="两件套" />
              {four && two === four && <p className="incomplete">请选择不同套装。</p>}
              <h3>两件套位置 · {slots.length}/2</h3>
              <div className="slot-switch">
                {schemas.map(({ slot }) => (
                  <button
                    key={slot}
                    className="toolbar-button"
                    aria-pressed={slots.includes(slot)}
                    onClick={() =>
                      setSlots((prev) =>
                        prev.includes(slot) ? prev.filter((n) => n !== slot) : [...prev.slice(-1), slot],
                      )
                    }
                  >
                    {slot} 号
                  </button>
                ))}
              </div>
            </>
          ) : (
            <>
              <p className="muted">将以队友的全部驱动盘替换当前六个槽位，包含空槽。复制后可独立编辑。</p>
              <div className="quick-row">
                {others.map((o) => (
                  <button
                    className="toolbar-button"
                    key={o.id}
                    aria-pressed={source === o.id}
                    onClick={() => setSource(o.id)}
                  >
                    {o.name} · {o.discs.length} 件
                  </button>
                ))}
              </div>
            </>
          )}
        </ModalFrame>
      )}
    </div>
  );
}
