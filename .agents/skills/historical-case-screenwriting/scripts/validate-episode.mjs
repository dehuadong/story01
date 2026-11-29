import fs from "node:fs";
import {args,read,exists,report} from "./lib.mjs";
const o=args(),ep=String(o.episode??"EP002").toUpperCase(),base="units/001-客店疑云/",errors=[],warnings=[],dir=base+"scripts";
if(!exists(dir))errors.push("缺少 scripts 目录");
const candidates=exists(dir)?fs.readdirSync(dir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
if(candidates.length!==1)errors.push(ep+" 剧本应有且仅有一份，实际 "+candidates.length);
const outline=base+"outline/分集纲要/"+ep+"-少了一箱.md";
if(!exists(outline))errors.push("缺少分集纲要："+outline);
if(!errors.length){const script=read(dir+"/"+candidates[0]),plan=read(outline),sc=[...script.matchAll(/^###\s+(EP\d+-SC\d+)/gm)].map(x=>x[1]),planned=[...plan.matchAll(/\b(EP\d+-SC\d+)\b/g)].map(x=>x[1]);if(!sc.length)errors.push("剧本无可识别场次标题");if(new Set(sc).size!==sc.length)errors.push("剧本场次编号重复");if(planned.length&&sc.some(x=>!planned.includes(x)))warnings.push("剧本存在纲要未显式列出的场次，需人工核对");const status=(script.match(/^status:\s*(\w+)/m)||[])[1];if(!["DRAFT","REVIEW","APPROVED","FINAL","SUPERSEDED"].includes(status))errors.push("剧本状态缺失/非法："+status);if(planned.length&&sc.length!==new Set(planned).size)warnings.push("纲要场次引用数与剧本场次数不同，需人工核对");}
report(ep+" 单集结构验证",errors,warnings);
