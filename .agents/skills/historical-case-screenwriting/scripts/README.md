# 验证脚本
Node.js 20+；在该目录运行 npm install。然后从仓库根目录执行：

```bash
node .agents/skills/historical-case-screenwriting/scripts/validate-config.mjs
node .agents/skills/historical-case-screenwriting/scripts/validate-stage.mjs --unit 001 --stage P7
node .agents/skills/historical-case-screenwriting/scripts/validate-evidence.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-narrative.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-episode.mjs --unit 001 --episode EP002
node .agents/skills/historical-case-screenwriting/scripts/validate-final.mjs --unit 001 --episode EP002
```
退出码 0=无错误；结构错误退出码 1。WARNING 不自动阻断，但必须人工判断。脚本只检查结构、编号、路径、状态和可识别引用，不代替史料核实、证据推理与戏剧质量审查。
当前《客店疑云》矩阵为旧版 EV 汇总表，验证器采用兼容模式，不擅自将计划证据认定为已取得，也不擅自重编号。
