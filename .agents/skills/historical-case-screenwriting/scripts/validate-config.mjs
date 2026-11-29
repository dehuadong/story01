import {parseYaml,exists,report} from "./lib.mjs";
const errors=[],warnings=[];
for(const f of ["project/project-config.yaml","units/001-客店疑云/unit-config.yaml"])if(!exists(f))errors.push("缺少配置："+f);
if(!errors.length)try{
 const p=parseYaml("project/project-config.yaml"),u=parseYaml("units/001-客店疑云/unit-config.yaml"),stages=["P0","P1","P2","P3","P4","P5","P6","P7"];
 if(p.schema_version!==1||u.schema_version!==1)errors.push("schema_version 必须为 1");
 if(!p.project?.id||!p.project?.unit_root)errors.push("project.id / project.unit_root 必填");
 if(JSON.stringify(p.conventions?.stages)!==JSON.stringify(stages))errors.push("项目阶段必须严格为 P0—P7");
 if(!stages.includes(u.workflow?.current_stage))errors.push("current_stage 必须为 P0—P7");
 for(const s of stages){
  if(!["NOT_STARTED","IN_PROGRESS","REVIEW","COMPLETE","BLOCKED"].includes(u.workflow?.stage_status?.[s]))errors.push("非法阶段状态："+s);
  const a=u.approval?.[s];if(!a||!["PENDING","CONFIRMED","REVIEW","REJECTED"].includes(a.status))errors.push("缺少/非法审批记录："+s);
  if(a?.artifact&&!exists("units/001-客店疑云/"+a.artifact))warnings.push("审批引用文件不存在："+a.artifact);
 }
 const n=u.unit?.format?.total_episodes,d=u.unit?.format?.episode_duration_minutes;
 if(n!=null&&(!Number.isInteger(n)||n<1))errors.push("total_episodes 必须为正整数或 null");
 if(d!=null&&d<=0)errors.push("episode_duration_minutes 必须大于 0 或 null");
}catch(e){errors.push("YAML 解析失败："+e.message);}
report("配置验证",errors,warnings);
