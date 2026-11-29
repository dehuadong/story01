import {args,parseYaml,exists,unitDir,report} from "./lib.mjs";
const o=args(),s=o.stage??"",errors=[],warnings=[];
if(!/^P[0-7]$/.test(s))errors.push("必须指定 --stage P0—P7");
let base="";
try{base=unitDir(o.unit);}catch(e){errors.push(e.message);}
if(base&&!exists(base+"unit-config.yaml"))errors.push("缺少 unit-config.yaml");
if(!errors.length){const u=parseYaml(base+"unit-config.yaml"),need={P0:["source/原案资料.md"],P1:["source/原案资料.md"],P2:["source/原案资料.md"],P3:["case/案件真实经过.md","case/证据矩阵.md"],P4:["outline/故事纲要.md","outline/叙事信息台账.md"],P5:["outline/全剧结构.md","outline/分集纲要"],P6:["scripts"],P7:["reviews"]}[s];for(const p of need)if(!exists(base+p))errors.push(s+" 缺少产物："+p);if(s!==u.workflow.current_stage)warnings.push("配置当前阶段为 "+u.workflow.current_stage+"，本次验证 "+s);if(["NOT_STARTED","BLOCKED"].includes(u.workflow.stage_status?.[s]))errors.push("阶段状态不允许交付");if(s==="P6"&&u.approval?.P5?.status!=="CONFIRMED")errors.push("P6 正式剧本创作前，P5 全剧结构/分集规划必须先获作者确认");if(s==="P7"&&!["REVIEW","CONFIRMED"].includes(u.approval?.P6?.status))errors.push("P7 审查前，P6 剧本必须至少进入 REVIEW");}
report("阶段 "+s+" 验证",errors,warnings);
