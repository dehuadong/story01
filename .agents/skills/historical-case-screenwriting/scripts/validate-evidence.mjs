import {args,read,ids,report} from "./lib.mjs";
const o=args(),f="units/001-客店疑云/case/证据矩阵.md",s=read(f),errors=[],warnings=[],all=[...ids(s,"EV"),...ids(s,"CL"),...ids(s,"PF")],seen=new Set();
for(const id of all){if(seen.has(id))errors.push("编号重复："+id);seen.add(id);}
const ev=s.split(/\r?\n/).filter(x=>/^\|\s*EV\d{3,}\s*\|/.test(x));
for(const line of ev){const id=line.match(/EV\d{3,}/)?.[0];if(/\|\s*(待设计|待查|待取得|PLANNED)\s*\|/.test(line))warnings.push(id+" 尚待取得/设计，不能视为已取得证据");}
if(!ev.length)errors.push("未找到 EV 条目");
if(!s.includes("不能单独证明")&&!s.includes("证明边界"))warnings.push("需补充证据证明边界");
if(!s.includes("线索")||!s.includes("待证明"))warnings.push("旧版矩阵未完全区分 CL 线索、EV 证据与待证明命题；兼容检查不代表迁移完成");
report("证据矩阵验证",errors,warnings);
