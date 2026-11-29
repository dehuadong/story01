# 验证脚本
Node.js 20+；在本目录执行 npm install。验证命令从仓库根目录执行：

```bash
node .agents/skills/historical-case-screenwriting/scripts/validate-config.mjs
node .agents/skills/historical-case-screenwriting/scripts/validate-stage.mjs --unit 001 --stage P7
node .agents/skills/historical-case-screenwriting/scripts/validate-evidence.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-narrative.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-episode.mjs --unit 001 --episode EP002
node .agents/skills/historical-case-screenwriting/scripts/validate-final.mjs --unit 001 --episode EP002
```
在本目录执行 `npm test` 运行基于 Node 内置测试框架的基线验收。退出码 0 表示无错误；WARNING 不自动阻断但需人工判断。脚本不代替史料核实、证据推理和戏剧质量审查。
《客店疑云》现有矩阵是旧版 EV 汇总表，采用兼容检查，不擅自重编号或把计划证据认定为已取得。
