import { useRef, useState } from "react";
import ModalFrame from "./ModalFrame";
import { makePlan, parsePlan, storageKey, teamDraft, type Plan } from "../state/presets";
import type { CharacterConfig, EquipmentValidationCatalog } from "../state/equipmentConfig";
import type { TeamState } from "../state/teamReducer";

type Props = {
  team: TeamState;
  names: Record<string, string>;
  catalog: EquipmentValidationCatalog;
  getCharacter: (owner: string) => CharacterConfig;
  scene: () => Record<string, unknown>;
  loadTeam: (draft: ReturnType<typeof teamDraft>) => void;
  loadCharacter: (m: CharacterConfig) => void;
  busy: boolean;
  sceneReady: boolean;
};
function download(plan: Plan) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(plan, null, 2)], { type: "application/json" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "ZZZ-" + plan.name.replace(/[^\p{L}\p{N} _-]/gu, "_") + ".json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
export default function Plans(props: Props) {
  const [open, setOpen] = useState(false);
  const [rows, setRows] = useState<Plan[]>([]);
  const [name, setName] = useState("");
  const [owner, setOwner] = useState("");
  const [issue, setIssue] = useState("");
  const [notice, setNotice] = useState("");
  const file = useRef<HTMLInputElement>(null);
  const { team, names, catalog } = props;
  const ids = team.teamCharacterIds;
  const parse = (raw: unknown) => parsePlan(raw, Object.keys(names), catalog);
  function run(action: () => void) {
    setIssue("");
    setNotice("");
    try {
      action();
    } catch (error) {
      setIssue((error as Error).message);
    }
  }
  function read() {
    const plans = JSON.parse(localStorage.getItem(storageKey) ?? "[]");
    if (!Array.isArray(plans)) throw new Error("本地方案数据损坏");
    return plans.map(parse);
  }
  function store(plans: Plan[]) {
    try {
      localStorage.setItem(storageKey, JSON.stringify(plans));
    } catch {
      throw new Error("无法写入浏览器本地存储，请导出文件保存");
    }
    setRows(plans);
  }
  function save(plan: Plan) {
    const list = read();
    if (list.some((p) => p.name === plan.name) && !window.confirm("覆盖同名方案「" + plan.name + "」？"))
      return;
    store([plan, ...list.filter((p) => p.name !== plan.name)]);
    setName("");
    setNotice("已保存「" + plan.name + "」");
  }
  function collect(character: string) {
    const members = (character ? [character] : ids).map(props.getCharacter);
    const title =
      name.trim() || members.map((m) => names[m.character_id]).join(" · ") + (character ? "构筑" : "队伍");
    return parse(
      makePlan(title, members, character || team.currentOperatorId, character ? undefined : props.scene()),
    );
  }
  function apply(plan: Plan) {
    if (plan.kind === "team") {
      props.loadTeam(teamDraft(plan));
    } else {
      if (!ids.includes(plan.operator)) throw new Error("请先将" + names[plan.operator] + "加入队伍");
      props.loadCharacter(plan.members[0]);
    }
    setOpen(false);
  }
  return (
    <>
      <button
        className="secondary-button plans-entry"
        type="button"
        onClick={() => {
          setOpen(true);
          setOwner("");
          setRows([]);
          run(() => setRows(read()));
        }}
      >
        本地方案 <span>保存 / 切换</span>
      </button>
      {open && (
        <ModalFrame
          title="本地方案"
          subtitle="方案保存在当前浏览器，可导出到其他设备。加载会替换当前编辑内容。"
          onClose={() => setOpen(false)}
        >
          <div className="plans">
            <div className="plan-fields">
              <select aria-label="保存范围" value={owner} onChange={(e) => setOwner(e.target.value)}>
                <option value="">整队与场景</option>
                {ids.map((id) => (
                  <option key={id} value={id}>
                    {names[id]} · 角色构筑
                  </option>
                ))}
              </select>
              <input
                value={name}
                aria-label="方案名称"
                maxLength={60}
                onChange={(e) => setName(e.target.value)}
                placeholder="方案名称，留空使用角色名"
              />
            </div>
            <div className="quick-row">
              <button
                className="primary-button"
                disabled={props.busy || !ids.length || (!owner && !props.sceneReady)}
                onClick={() => run(() => save(collect(owner)))}
              >
                保存方案
              </button>
              <button
                className="toolbar-button"
                disabled={props.busy || !ids.length || !props.sceneReady}
                onClick={() => run(() => download(collect("")))}
              >
                导出整队
              </button>
              <button className="toolbar-button" disabled={props.busy} onClick={() => file.current?.click()}>
                导入方案
              </button>
              <input
                hidden
                type="file"
                accept=".json,application/json"
                aria-label="导入方案文件"
                ref={file}
                onChange={async (e) => {
                  const f = e.target.files?.[0];
                  e.target.value = "";
                  if (!f) return;
                  try {
                    if (f.size > 2000000) throw new Error();
                    const raw = JSON.parse(await f.text());
                    run(() => save(parse(raw)));
                  } catch {
                    setIssue("无法读取，请使用本地方案导出的 JSON 文件。");
                  }
                }}
              />
            </div>
            <p className="muted">
              整队包含站位、主控、招式、装备、目标和规则。单角色方案只更新该角色的构筑。导入后点「加载」应用。
            </p>
            {issue && (
              <p role="alert" className="incomplete">
                {issue}
              </p>
            )}
            {notice && (
              <p className="gain" role="status">
                {notice}
              </p>
            )}
            {rows.length === 0 && !issue && <p>还没有保存的方案。</p>}
            {rows.map((plan) => (
              <article key={plan.name}>
                <strong>{plan.name}</strong>
                <small>
                  {plan.kind === "team" ? "整队" : "构筑"} ·{" "}
                  {plan.members
                    .map(
                      (m) =>
                        names[m.character_id] +
                        (plan.kind === "team" && m.character_id === plan.operator ? "（主控）" : ""),
                    )
                    .join(" / ")}
                </small>
                <div className="quick-row">
                  <button
                    className="toolbar-button"
                    disabled={props.busy}
                    onClick={() => run(() => apply(plan))}
                  >
                    加载
                  </button>
                  <button className="text-button" onClick={() => run(() => download(plan))}>
                    导出
                  </button>
                  <button
                    className="text-button"
                    onClick={() =>
                      run(() => {
                        if (window.confirm("删除「" + plan.name + "」？"))
                          store(read().filter((p) => p.name !== plan.name));
                      })
                    }
                  >
                    删除
                  </button>
                </div>
              </article>
            ))}
          </div>
        </ModalFrame>
      )}
    </>
  );
}
