import {args,read,unitDir,report} from "./lib.mjs";
const o=args(),errors=[],warnings=[];
try{
 const source=read(unitDir(o.unit)+"case/证据矩阵.md");
 const declared=source.split(/\r?\n/).map(line=>line.match(/^\|\s*((?:EV|CL|PF)\d{3,})\s*\|/)?.[1]).filter(Boolean),seen=new Set();
 for(const id of declared){if(seen.has(id))errors.push("编号重复："+id);seen.add(id);}
 const header=source.split(/\r?\n/).find(line=>/^\|/.test(line)&&/(?:EV|证据)/.test(line))??"";
 if(!/来源|取得/.test(header))warnings.push("证据表头未包含来源/取得过程字段");
 if(!/不能单独证明|局限|证明范围/.test(header))warnings.push("证据表头未包含证明边界/局限字段");
 const ev=source.split(/\r?\n/).filter(line=>/^\|\s*EV\d{3,}\s*\|/.test(line));
 if(!ev.length)errors.push("未找到 EV 条目");
 for(const line of ev){const cells=line.split("|").map(x=>x.trim()).filter(Boolean),id=cells[0];if(cells.length<5)warnings.push(id+" 字段数量不足，需补充来源、证明范围和局限");if(cells.length>=5&&!cells[4])warnings.push(id+" 未填写证明边界/局限");if(/待设计|待查|待取得|PLANNED/.test(cells.at(-1)??""))warnings.push(id+" 尚待取得/设计，不能视为已取得证据");}
 if(!source.includes("不能单独证明")&&!source.includes("证明边界"))warnings.push("需补充证据证明边界");
 if(!source.includes("线索")||!source.includes("待证明"))warnings.push("旧版矩阵未完全区分 CL、EV 与待证明命题；兼容检查不代表迁移完成");
 warnings.push("证据是否足以支持特定结论、是否存在越权推断，必须由人工/P7审查；脚本只检查字段和可识别结构");
}catch(e){errors.push(e.message);}
report("证据矩阵验证",errors,warnings);
