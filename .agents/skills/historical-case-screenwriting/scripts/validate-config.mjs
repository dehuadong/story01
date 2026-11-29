import fs from "node:fs";
import {parseYaml,exists,report} from "./lib.mjs";
const errors=[],warnings=[],stages=["P0","P1","P2","P3","P4","P5","P6","P7"];
if(!exists("project/project-config.yaml"))errors.push("缺少 project/project-config.yaml");
if(!errors.length)try{
 const p=parseYaml("project/project-config.yaml");
 if(p.schema_version!==1)errors.push("project schema_version 必须为 1");
 if(!p.project?.id||!p.project?.unit_root)errors.push("project.id / project.unit_root 必填");
 if(JSON.stringify(p.conventions?.stages)!==JSON.stringify(stages))errors.push("项目阶段必须严格为 P0—P7");
 for(const dir of fs.readdirSync(p.project.unit_root,{withFileTypes:true}).filter(x=>x.isDirectory()).map(x=>p.project.unit_root+"/"+x.name)){
  const f=dir+"/unit-config.yaml";if(!exists(f)){warnings.push("单元缺少配置："+f);continue;}
  const u=parseYaml(f);if(u.schema_version!==1)errors.push(f+" schema_version 必须为 1");
  if(!stages.includes(u.workflow?.current_stage))errors.push(f+" current_stage 必须为 P0—P7");
  for(const s of stages){
   if(!["NOT_STARTED","IN_PROGRESS","REVIEW","COMPLETE","BLOCKED"].includes(u.workflow?.stage_status?.[s]))errors.push(f+" 阶段状态非法："+s);
   const a=u.approval?.[s];if(!a||!["PENDING","CONFIRMED","REVIEW","REJECTED"].includes(a.status))errors.push(f+" 缺少/非法审批记录："+s);
   if(a?.artifact&&!exists(dir+"/"+a.artifact))warnings.push(f+" 审批引用文件不存在："+a.artifact);
  }
  for(const [key,value] of Object.entries(u.paths??{}))if(typeof value!=="string"||!value)errors.push(f+" paths."+key+" 必须为非空相对路径");else if(!exists(dir+"/"+value))warnings.push(f+" 声明的路径尚不存在："+value);
  const n=u.unit?.format?.total_episodes,d=u.unit?.format?.episode_duration_minutes;
  if(n!=null&&(!Number.isInteger(n)||n<1))errors.push(f+" total_episodes 必须为正整数或 null");
  if(d!=null&&d<=0)errors.push(f+" episode_duration_minutes 必须大于 0 或 null");
 }
}catch(e){errors.push("配置解析/验证失败："+e.message);}
report("项目与单元配置验证",errors,warnings);
