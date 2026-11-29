import {args,read,unitDir,report} from "./lib.mjs";
const o=args(),errors=[],warnings=[];
try{
 const source=read(unitDir(o.unit)+"outline/叙事信息台账.md");
 const rows=source.split(/\r?\n/).filter(line=>/^\|\s*(?:N|H|FB|P|O)\d{3,}\s*\|/.test(line)),seen=new Set();
 for(const line of rows){const c=line.split("|").map(x=>x.trim()).filter(Boolean),id=c[0],status=c.at(-1);if(seen.has(id))errors.push("叙事编号重复："+id);seen.add(id);if(!["PLANNED","SEEDED","ACTIVE","PARTIAL","PAID_OFF","DEFERRED","DROPPED","OPEN"].includes(status))errors.push(id+" 状态非法："+status);if(["DEFERRED","DROPPED"].includes(status)&&!/(延期|废弃|原因|待规划)/.test(line))warnings.push(id+" 应记录延期/废弃原因");}
 if(!rows.length)errors.push("台账无条目");
 if(!source.includes("知情边界")||!source.includes("计划推进/回收"))warnings.push("缺少知情边界或回收计划字段");
}catch(e){errors.push(e.message);}
report("叙事台账验证",errors,warnings);
