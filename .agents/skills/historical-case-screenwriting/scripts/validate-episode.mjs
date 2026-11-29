import fs from "node:fs";
import {args,read,exists,unitDir,report} from "./lib.mjs";
const o=args(),ep=String(o.episode??"EP002").toUpperCase(),errors=[],warnings=[];
const canonical=id=>{const m=id.match(/^EP0*(\d+)-SC0*(\d+)$/);return m?"EP"+String(Number(m[1])).padStart(3,"0")+"-SC"+String(Number(m[2])).padStart(3,"0"):id;};
try{
 const base=unitDir(o.unit),dir=base+"scripts",outlineDir=base+"outline/分集纲要";
 if(!exists(dir))errors.push("缺少 scripts 目录");
 const scripts=exists(dir)?fs.readdirSync(dir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 const plans=exists(outlineDir)?fs.readdirSync(outlineDir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 if(scripts.length!==1)errors.push(ep+" 剧本应有且仅有一份，实际 "+scripts.length);
 if(plans.length!==1)errors.push(ep+" 分集纲要应有且仅有一份，实际 "+plans.length);
 if(!errors.length){const script=read(dir+"/"+scripts[0]),plan=read(outlineDir+"/"+plans[0]),sc=[...script.matchAll(/^###\s+(EP\d+-SC\d+)/gm)].map(x=>canonical(x[1])),planned=[...plan.matchAll(/^###\s+(EP\d+-SC\d+)/gm)].map(x=>canonical(x[1]));if(!sc.length)errors.push("剧本无可识别场次标题");if(new Set(sc).size!==sc.length)errors.push("剧本场次编号重复");const required=[...new Set(planned)],missing=required.filter(x=>!sc.includes(x));if(missing.length)errors.push("剧本遗漏分集纲要场次："+missing.join(", "));const extras=sc.filter(x=>!required.includes(x));if(extras.length)warnings.push("剧本存在分集纲要未列出的扩展场次："+extras.join(", ")+"；需人工核对是否合理");const status=(script.match(/^status:\s*(\w+)/m)||script.match(/^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)/m)||[])[1];if(!["DRAFT","REVIEW","APPROVED","FINAL","SUPERSEDED"].includes(status))errors.push("剧本状态缺失/非法："+status);}
}catch(e){errors.push(e.message);}
report(ep+" 单集结构验证",errors,warnings);
