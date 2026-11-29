import {read,exists,report} from "./lib.mjs";
const ep="EP002",base="units/001-客店疑云/",errors=[],warnings=[];
for(const f of ["project/project-config.yaml",base+"unit-config.yaml",base+"case/证据矩阵.md",base+"outline/叙事信息台账.md",base+"outline/分集纲要/EP002-少了一箱.md"])if(!exists(f))errors.push("缺少定稿必需文件："+f);
const script=base+"scripts/EP002-少了一箱-剧本.md",review=base+"reviews/EP002-第二集剧本审查.md";
if(!exists(script))errors.push("找不到剧本");else{const status=(read(script).match(/^status:\s*(\w+)/m)||[])[1];if(!["APPROVED","FINAL"].includes(status))errors.push("剧本状态为 "+(status??"未标记")+"，作者未批准不得定稿");}
if(!exists(review))warnings.push("未找到审查报告");else if(/严重程度：\s*(CRITICAL|HIGH)/.test(read(review))&&!/状态：\s*(FIXED|ACCEPTED)/.test(read(review)))errors.push("审查报告可能仍有未关闭的 CRITICAL/HIGH 问题");
warnings.push("自动验证不能判断证据证明力、历史准确性、人物动机与戏剧效果，仍需 P7 人工审查");
report(ep+" 定稿门禁",errors,warnings);
