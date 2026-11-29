import fs from "node:fs";
import {args,read,exists,unitDir,parseYaml,report} from "./lib.mjs";
const o=args(),ep=String(o.episode??"EP002").toUpperCase(),errors=[],warnings=[];
try{
 const base=unitDir(o.unit),outlineDir=base+"outline/分集纲要",scriptDir=base+"scripts",reviewDir=base+"reviews",u=parseYaml(base+"unit-config.yaml");
 for(const f of ["project/project-config.yaml",base+"unit-config.yaml",base+"case/证据矩阵.md",base+"outline/叙事信息台账.md"])if(!exists(f))errors.push("缺少定稿必需文件："+f);
 for(const stage of ["P5","P6"])if(u.approval?.[stage]?.status!=="CONFIRMED")errors.push(stage+" 阶段尚未获作者确认，不能进入定稿");
 const scripts=exists(scriptDir)?fs.readdirSync(scriptDir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[],plans=exists(outlineDir)?fs.readdirSync(outlineDir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 if(scripts.length!==1)errors.push("目标剧本应有且仅有一份，实际 "+scripts.length);
 if(plans.length!==1)errors.push("目标分集纲要应有且仅有一份，实际 "+plans.length);
 if(scripts.length===1){const content=read(scriptDir+"/"+scripts[0]),status=(content.match(/^status:\s*(\w+)/m)||content.match(/^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)/m)||[])[1];if(!["APPROVED","FINAL"].includes(status))errors.push("剧本状态为 "+(status??"未标记")+"，作者未批准不得定稿");}
 const reviews=exists(reviewDir)?fs.readdirSync(reviewDir).filter(f=>f.startsWith(ep+"-")&&f.endsWith(".md")):[];
 if(!reviews.length)warnings.push("未找到对应审查报告");
 for(const f of reviews){const content=read(reviewDir+"/"+f),blocks=content.split(/(?=^###\s+R\d+)/m);for(const b of blocks){if(/(?:严重程度|等级)：\s*(?:CRITICAL|HIGH)/.test(b)){if(/状态：\s*(?:OPEN|UNRESOLVED|未关闭)/.test(b))errors.push("存在未关闭的 CRITICAL/HIGH 审查项："+(b.match(/^###\s+(R\d+)/m)?.[1]??f));else if(!/状态：/.test(b))warnings.push("历史审查项未结构化记录状态，需人工核对："+(b.match(/^###\s+(R\d+)/m)?.[1]??f));}}}
 warnings.push("自动验证不能判断证据证明力、历史准确性、人物动机与戏剧效果，仍需 P7 人工审查");
}catch(e){errors.push(e.message);}
report(ep+" 定稿门禁",errors,warnings);
