import {args,read,unitDir,report} from "./lib.mjs";
const o=args(),errors=[],warnings=[],through=String(o["through-episode"]??"").toUpperCase(),current=Number(through.match(/^EP0*(\d+)$/)?.[1]??0);
try{
 const source=read(unitDir(o.unit)+"outline/叙事信息台账.md");
 const rows=source.split(/\r?\n/).filter(line=>/^\|\s*(?:N|H|FB|P|O)\d{3,}\s*\|/.test(line)),seen=new Set();
 for(const line of rows){
  const c=line.split("|").map(x=>x.trim()).filter(Boolean),id=c[0],status=c.at(-1),plan=c[7]??"";
  if(seen.has(id))errors.push("叙事编号重复："+id);seen.add(id);
  if(!["PLANNED","SEEDED","ACTIVE","PARTIAL","PAID_OFF","DEFERRED","DROPPED","OPEN"].includes(status))errors.push(id+" 状态非法："+status);
  if(["DEFERRED","DROPPED"].includes(status)&&!/(延期|废弃|原因|待规划)/.test(line))warnings.push(id+" 应记录延期/废弃原因");
  const target=Number(plan.match(/EP0*(\d+)/)?.[1]??0),flexible=/(或后续|待规划|后续调查集)/.test(plan);
  if(current&&target&&target<current&&!flexible&&!["PAID_OFF","DEFERRED","DROPPED"].includes(status))errors.push(id+" 已超过计划回收集 EP"+String(target).padStart(3,"0")+"，当前检查至 "+through+"，尚未回收或延期");
  if(current&&target===current&&!["PAID_OFF","DEFERRED","DROPPED"].includes(status))warnings.push(id+" 计划在当前集兑现，需确认本集实际是否完成");
 }
 if(!rows.length)errors.push("台账无条目");
 if(!source.includes("知情边界")||!source.includes("计划推进/回收"))warnings.push("缺少知情边界或回收计划字段");
}catch(e){errors.push(e.message);}
report("叙事台账验证",errors,warnings);
