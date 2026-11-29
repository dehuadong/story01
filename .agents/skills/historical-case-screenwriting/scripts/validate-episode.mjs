import fs from "node:fs";
import {args,read,exists,unitDir,report} from "./lib.mjs";
const o=args(),ep=String(o.episode??"EP002").toUpperCase(),errors=[],warnings=[];
try{
 const base=unitDir(o.unit),dir=base+"scripts",outlineDir=base+"outline/分集纲要";
 if(!exists(dir))errors.push("缺少 scripts 目录");
 const scripts=exists(dir)?fs.readdirSync(dir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 const plans=exists(outlineDir)?fs.readdirSync(outlineDir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 if(scripts.length!==1)errors.push(ep+" 剧本应有且仅有一份，实际 "+scripts.length);
 if(plans.length!==1)errors.push(ep+" 分集纲要应有且仅有一份，实际 "+plans.length);
 if(!errors.length){const script=read(dir+"/"+scripts[0]),plan=read(outlineDir+"/"+plans[0]),sc=[...script.matchAll(/^###\s+(EP\d+-SC\d+)/gm)].map(x=>x[1]),planned=[...plan.matchAll(/\b(EP\d+-SC\d+)\b/g)].map(x=>x[1]);if(!sc.length)errors.push("剧本无可识别场次标题");if(new Set(sc).size!==sc.length)errors.push("剧本场次编号重复");if(planned.length&&sc.some(x=>!planned.includes(x)))warnings.push("剧本存在纲要未显式列出的场次，需人工核对");const status=(script.match(/^status:\s*(\w+)/m)||script.match(/^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)/m)||[])[1];if(!["DRAFT","REVIEW","APPROVED","FINAL","SUPERSEDED"].includes(status))errors.push("剧本状态缺失/非法："+status);if(planned.length&&sc.length!==new Set(planned).size)warnings.push("纲要场次引用数与剧本场次数不同，需人工核对");}
}catch(e){errors.push(e.message);}
report(ep+" 单集结构验证",errors,warnings);
