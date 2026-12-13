import { afterEach, expect, it, vi } from "vitest";
import { readDraft, saveDraft, draftValue } from "./sessionDraft";
import { createTeamState } from "./teamReducer";

afterEach(() => vi.unstubAllGlobals());
it("restores the current tab, including operator, equipment and explicit choices", () => {
  let text: string|null = null;
  vi.stubGlobal("sessionStorage", {getItem:()=>text, setItem:(_:string,v:string)=>{text=v;}, removeItem:()=>{text=null;}});
  const draft={teamState:createTeamState(["character:1641","character:1621"],"character:1621"),
    wengineSelections:{"character:1641":{id:"wengine:14164",refinement:3}},disabledRules:["rule:1"],windMode:"remaining"};
  expect(saveDraft(draft)).toBe(true);
  expect(readDraft()).toEqual(draft);
  expect(draftValue(readDraft(),"disabledRules",[])).toEqual(["rule:1"]);
  saveDraft({teamState:createTeamState([])});
  expect(readDraft()).toEqual({});
  text="{";
  expect(readDraft()).toEqual({});
});
it("restores one weathering switch while preserving an explicit opt-out",()=>{
  const previous = {
    teamState:createTeamState(["character:1561","character:1621"]),
    conditionValues:{"condition:character:1621:winded":false,"condition:velina:enemy-wind-weathered":false},
    explicitConditions:{"condition:character:1621:winded":false},
  };
  vi.stubGlobal("sessionStorage",{getItem:()=>JSON.stringify(previous)});
  expect(readDraft().conditionValues).toEqual({"condition:enemy:wind-weathered":false});
  expect(readDraft().explicitConditions).toEqual({"condition:enemy:wind-weathered":false});
});
it("survives unavailable storage",()=>{
  vi.stubGlobal("sessionStorage",undefined);
  expect(readDraft()).toEqual({});
  expect(saveDraft({teamState:createTeamState(["character:1611"])})).toBe(false);
});
