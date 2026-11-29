import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import path from "node:path";
import {fileURLToPath} from "node:url";
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,"../../../../../");
const scripts=path.join(root,".agents/skills/historical-case-screenwriting/scripts");
function run(name,args=[]){return spawnSync(process.execPath,[path.join(scripts,name),...args],{cwd:root,encoding:"utf8"});}
test("项目与单元配置可解析且阶段值合法",()=>{const r=run("validate-config.mjs");assert.equal(r.status,0,r.stderr+r.stdout);});
test("现有证据矩阵兼容检查不把旧记录误判为已取得",()=>{const r=run("validate-evidence.mjs");assert.equal(r.status,0,r.stderr+r.stdout);assert.match(r.stdout,/PASS/);});
test("叙事台账编号与状态有效",()=>{const r=run("validate-narrative.mjs");assert.equal(r.status,0,r.stderr+r.stdout);});
test("EP002场次结构可以识别",()=>{const r=run("validate-episode.mjs",["--unit","001","--episode","EP002"]);assert.equal(r.status,0,r.stderr+r.stdout);});
test("未获作者批准的DRAFT剧本不能通过定稿门禁",()=>{const r=run("validate-final.mjs");assert.notEqual(r.status,0);assert.match(r.stderr,/作者未批准/);});
