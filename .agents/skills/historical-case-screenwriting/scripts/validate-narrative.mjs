import {read,ids,report} from "./lib.mjs";
const s=read("units/001-客店疑云/outline/叙事信息台账.md"),errors=[],warnings=[],prefixes=["N","H","FB","P","O"],all=prefixes.flatMap(p=>ids(s,p)),seen=new Set();
for(const id of all){if(seen.has(id))errors.push("叙事编号重复："+id);seen.add(id);}
const allowed=["PLANNED","SEEDED","ACTIVE","PARTIAL","PAID_OFF","DEFERRED","DROPPED","OPEN"];
const rows=s.split(/\r?\n/).filter(x=>/^\|\s*(N|H|FB|P|O)\d{3,}\s*\|/.test(x));
if(!rows.length)errors.push("台账无条目");
for(const line of rows){const c=line.split("|").map(x=>x.trim()).filter(Boolean),id=c[0],status=c.at(-1);if(!allowed.includes(status))errors.push(id+" 状态非法："+status);if(["DEFERRED","DROPPED"].includes(status)&&!/(延期|废弃|原因|待规划)/.test(line))warnings.push(id+" 应记录延期/废弃原因");}
if(!s.includes("知情边界")||!s.includes("计划推进/回收"))warnings.push("缺少知情边界或回收计划字段");
report("叙事台账验证",errors,warnings);
