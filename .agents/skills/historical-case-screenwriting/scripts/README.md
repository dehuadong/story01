# 验证脚本

Node.js 20+；在本目录执行 `npm install` 安装 YAML 解析依赖。验证命令从仓库根目录执行：

```bash
node .agents/skills/historical-case-screenwriting/scripts/validate-config.mjs
node .agents/skills/historical-case-screenwriting/scripts/validate-stage.mjs --unit 001 --stage P7
node .agents/skills/historical-case-screenwriting/scripts/validate-evidence.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-narrative.mjs --unit 001
node .agents/skills/historical-case-screenwriting/scripts/validate-narrative.mjs --unit 001 --through-episode EP004
node .agents/skills/historical-case-screenwriting/scripts/validate-episode.mjs --unit 001 --episode EP002
node .agents/skills/historical-case-screenwriting/scripts/validate-final.mjs --unit 001 --episode EP002
```

在本目录执行 `npm test` 运行 Node 内置测试。退出码 0 表示无错误；WARNING 不自动阻断但需人工判断。叙事台账只有在明确计划集数且已超过计划回收集时才判定逾期；“EP003 或后续”“具体集数待规划”等开放计划不会被当成逾期。

当前《客店疑云》矩阵是旧版 EV 汇总表，采用兼容检查，不擅自重编号或把计划证据认定为已取得。脚本不能判断证据是否足以证明结论、史实是否准确或戏剧效果是否成立，这些仍需 P7 人工审查。
