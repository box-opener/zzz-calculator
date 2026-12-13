import { useState, type ReactNode } from "react";
import { damageRegions, regionValue, type DamageNode } from "../state/damageRegions";
import { calculationNodeLabel, readRuleLabel, traceName } from "../state/calculationDisplay";
import type { EventTraceEnvelope } from "./EventTraceDetails";

type Props = {
  showEmber?:boolean;
  modes:Record<string,{calculation_breakdown:DamageNode[];value:number|null}>;
  displayModes?:string[];
  trace:EventTraceEnvelope|null;
  panels:{recipient_character_id:string;source_label:string|null;modifier_path:string;resolved_value:number}[];
  dealer?:string|null;
  children?:ReactNode;
};

export default function DamageRegions({modes,displayModes,trace,panels,dealer,children,showEmber=true}:Props) {
  const [mode,setMode]=useState("expected");
  const current=modes[mode]??modes.expected;
  const regions=damageRegions(current?.calculation_breakdown??[],current?.value).filter(r=>showEmber || r.id!=="sharpened.ember-gain");
  const sources=trace?[...trace.applied_modifiers,...trace.event_multiplier_modifiers,...trace.event_stat_modifiers]:[];
  return <div className="region-list">
    <div className="region-title"><strong>乘区明细</strong>
      {displayModes && displayModes.length>1 && <select aria-label="明细暴击模式" value={mode} onChange={e=>setMode(e.target.value)}>
        {displayModes.map(key=><option value={key} key={key}>{traceName(key)}</option>)}
      </select>}
    </div>
    {regions.map(region=>{
      const applied=sources.filter(m=>region.sources.includes(m.modifier_path));
      const panel=panels.filter(p=>p.recipient_character_id===dealer && region.sources.includes(p.modifier_path));
      return <details className="damage-region" key={region.id}>
        <summary><span>{region.label}</span><b>{region.value==null?"—":regionValue(region.value)}</b></summary>
        {region.formula && <p className="region-formula">{region.formula} = {regionValue(region.value)}</p>}
        <div className="region-inputs">{region.inputs.map((item,index)=>
          <div key={index}><span>{calculationNodeLabel(item.node)}</span><small>{readRuleLabel(item.read_rule)}</small><b>{regionValue(item.value)}</b></div>
        )}</div>
        {(applied.length>0||panel.length>0) && <div className="region-sources"><strong>生效来源</strong>
          {applied.map((m,i)=><div key={i}><span>{m.source_label ?? "场景基础值"} · {calculationNodeLabel(m.modifier_path)}</span><b>{m.operation==="multiply"?"×":(m.value??0)>0?"+":""}{regionValue(m.value)}</b></div>)}
          {panel.map((m,i)=><div key={i}><span>{m.source_label??"角色面板"} · {calculationNodeLabel(m.modifier_path)}</span><b>{m.resolved_value>0?"+":""}{regionValue(m.resolved_value)}</b></div>)}
        </div>}
        {region.id==="damage.base-value" && children}
      </details>;
    })}
    {!regions.length && <p className="incomplete">该事件暂无可结算的乘区，请查看下方诊断。</p>}
  </div>;
}
