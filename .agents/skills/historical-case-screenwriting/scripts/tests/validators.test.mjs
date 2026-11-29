import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
const here=path.dirname(fileURLToPath(import.meta.url)),root=path.resolve(here,"../../../../../"),scripts=path.join(root,".agents/skills/historical-case-screenwriting/scripts");
function run(name,args=[],cwd=root){return spawnSync(process.execPath,[path.join(scripts,name),...args],{cwd,encoding:"utf8"});}
function fixture(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),"case-skill-"));fs.mkdirSync(path.join(dir,"units","001-fixture"),{recursive:true});return dir;}
test("项目与单元配置结构合法",()=>{const r=run("validate-config.mjs");assert.equal(r.status,0,r.stderr+r.stdout);});
test("旧版证据矩阵兼容检查不将正文引用误判为重复编号",()=>{const r=run("validate-evidence.mjs",["--unit","001"]);assert.equal(r.status,0,r.stderr+r.stdout);assert.match(r.stdout,/PASS/);});
test("重复声明的证据编号必须失败",()=>{const d=fixture(),p=path.join(d,"units/001-fixture/case");fs.mkdirSync(p,{recursive:true});fs.writeFileSync(path.join(p,"证据矩阵.md"),"| 编号 | 线索 | 待证明 |\n|---|---|---|\n| EV001 | x | y |\n| EV001 | z | q |\n");const r=run("validate-evidence.mjs",["--unit","001"],d);assert.notEqual(r.status,0);assert.match(r.stderr,/编号重复/);fs.rmSync(d,{recursive:true,force:true});});
test("叙事台账编号与状态有效",()=>{const r=run("validate-narrative.mjs",["--unit","001"]);assert.equal(r.status,0,r.stderr+r.stdout);});
test("重复叙事编号必须失败",()=>{const d=fixture(),p=path.join(d,"units/001-fixture/outline");fs.mkdirSync(p,{recursive:true});fs.writeFileSync(path.join(p,"叙事信息台账.md"),"| 编号 | 知情边界 | 计划推进/回收 | 状态 |\n|---|---|---|---|\n| H001 | 观众未知 | EP004 | SEEDED |\n| H001 | 人物未知 | EP005 | ACTIVE |\n");const r=run("validate-narrative.mjs",["--unit","001"],d);assert.notEqual(r.status,0);assert.match(r.stderr,/叙事编号重复/);fs.rmSync(d,{recursive:true,force:true});});
test("EP002单集结构可识别",()=>{const r=run("validate-episode.mjs",["--unit","001","--episode","EP002"]);assert.equal(r.status,0,r.stderr+r.stdout);});
test("剧本场次编号重复必须失败",()=>{const d=fixture(),u=path.join(d,"units/001-fixture"),sd=path.join(u,"scripts"),od=path.join(u,"outline/分集纲要");fs.mkdirSync(sd,{recursive:true});fs.mkdirSync(od,{recursive:true});fs.writeFileSync(path.join(sd,"EP003-test.md"),"- 状态：DRAFT\n### EP03-SC001 场景\n### EP03-SC001 重复场景\n");fs.writeFileSync(path.join(od,"EP003-plan.md"),"### EP003-SC001\n");const r=run("validate-episode.mjs",["--unit","001","--episode","EP003"],d);assert.notEqual(r.status,0);assert.match(r.stderr,/场次编号重复/);fs.rmSync(d,{recursive:true,force:true});});
test("分集纲要中的必要场次遗漏时必须失败",()=>{const d=fixture(),u=path.join(d,"units/001-fixture"),sd=path.join(u,"scripts"),od=path.join(u,"outline/分集纲要");fs.mkdirSync(sd,{recursive:true});fs.mkdirSync(od,{recursive:true});fs.writeFileSync(path.join(sd,"EP003-test.md"),"- 状态：DRAFT\n### EP03-SC001 场景\n");fs.writeFileSync(path.join(od,"EP003-plan.md"),"### EP003-SC001\n### EP003-SC002\n");const r=run("validate-episode.mjs",["--unit","001","--episode","EP003"],d);assert.notEqual(r.status,0);assert.match(r.stderr,/遗漏分集纲要场次/);fs.rmSync(d,{recursive:true,force:true});});
test("DRAFT剧本不能通过定稿门禁",()=>{const r=run("validate-final.mjs",["--unit","001","--episode","EP002"]);assert.notEqual(r.status,0);assert.match(r.stderr,/作者未批准/);});
