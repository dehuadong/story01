import {args,read,unitDir,report} from "./lib.mjs";
const o=args(),errors=[],warnings=[];
try{
 const source=read(unitDir(o.unit)+"case/证据矩阵.md");
 const declared=source.split(/\r?\n/).map(line=>line.match(/^\|\s*((?:EV|CL|PF)\d{3,})\s*\|/)?.[1]).filter(Boolean),seen=new Set();
 for(const id of declared){if(seen.has(id))errors.push("编号重复："+id);seen.add(id);}
 const ev=source.split(/\r?\n/).filter(line=>/^\|\s*EV\d{3,}\s*\|/.test(line));
 if(!ev.length)errors.push("未找到 EV 条目");
 for(const line of ev){const id=line.match(/EV\d{3,}/)?.[0];if(/\|\s*(待设计|待查|待取得|PLANNED)\s*\|/.test(line))warnings.push(id+" 尚待取得/设计，不能视为已取得证据");}
 if(!source.includes("不能单独证明")&&!source.includes("证明边界"))warnings.push("需补充证据证明边界");
 if(!source.includes("线索")||!source.includes("待证明"))warnings.push("旧版矩阵未完全区分 CL、EV 与待证明命题；兼容检查不代表迁移完成");
}catch(e){errors.push(e.message);}
report("证据矩阵验证",errors,warnings);
