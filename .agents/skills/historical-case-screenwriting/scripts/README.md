# 验证脚本

运行环境：Python 3.11+。无需安装第三方依赖，不需要 npm、pip 或虚拟环境。配置文件使用 TOML，由 Python 标准库 tomllib 读取。

所有命令从仓库根目录执行：

```bash
python .agents/skills/historical-case-screenwriting/scripts/validate.py config
python .agents/skills/historical-case-screenwriting/scripts/validate.py stage --unit 001 --stage P7
python .agents/skills/historical-case-screenwriting/scripts/validate.py evidence --unit 001
python .agents/skills/historical-case-screenwriting/scripts/validate.py narrative --unit 001
python .agents/skills/historical-case-screenwriting/scripts/validate.py narrative --unit 001 --through-episode EP004
python .agents/skills/historical-case-screenwriting/scripts/validate.py episode --unit 001 --episode EP002
python .agents/skills/historical-case-screenwriting/scripts/validate.py final --unit 001 --episode EP002
```

## 技能开发测试

修改验证规则或技能脚本时，在本目录执行：

```bash
python -m unittest discover -s tests -v
```

测试使用 Python 内置 unittest，不安装依赖。测试属于技能开发与维护流程，不是日常剧本写作的强制步骤；写作时只需按阶段需要运行对应验证命令。

退出码 0 表示无错误；WARNING 不自动阻断，但需人工判断。叙事台账检查 N/H/FB/P/O 编号、状态、关联引用、计划回收集数和精确到场次的实际出现/回收位置；明确计划集数且已逾期才判定逾期，“EP003 或后续”“具体集数待规划”等开放计划不会被当成逾期。脚本只核对实际场次标题是否存在，不判断场景是否真正完成了埋设或回收。

项目配置采用 project/project-config.toml 与各单元 unit-config.toml 两级 TOML 配置；配置验证会核对 P0—P7 阶段、产物状态、审查等级及 F/CL/EV/PF、N/H/FB/P/O 编号前缀。\n\n《客店疑云》证据矩阵保留原 EV001—EV024 编号，同时新增 PF 待证明事实和 CL 调查线索分区。历史 EV 记录不自动重编号；其中属于调查线索或证明任务汇总的条目已标注兼容边界，不得误认成已取得的独立证据。脚本不能判断证据是否足以证明结论、史实是否准确或戏剧效果是否成立，这些仍需 P7 人工审查。


## GitHub Actions（仅技能开发）

`.github/workflows/skill-tests.yml` 只在验证脚本/测试文件或该工作流本身发生变更时，针对技能开发分支 push 和面向 main 的 PR 运行。它会运行单元测试，并对当前仓库的项目配置、P5 产物、证据矩阵、叙事台账以及已存在的 EP001/EP002 做冒烟验证。

普通创作文件（分集纲要、剧本、案件文档等）的日常修改不会触发这套工作流。日常创作仍按 P0—P7 阶段规范，按需在本地执行对应验证命令；无需手动安装依赖。


## Finalize 定稿预检

Finalize 是横向生命周期动作，不是 P8。P7 审查完成后，按范围执行只读预检：

- 单份产物：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope artifact --unit 001 --path outline/故事纲要.md
- 单集：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope episode --unit 001 --episode EP002
- 整个单元：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope unit --unit 001

该命令只检查结构和状态，不会自动将产物改为 FINAL。单集定稿允许保留已登记的跨集待兑现项；整单元定稿要求 P0—P7 作者确认及纳入范围的剧本全部 FINAL。完整人工核对步骤见 references/finalization.md。


## 阶段方法规范与资源引用检查

P0—P7 的输入、产物、作者确认和交接契约分别维护在对应的 `references/P*-*.md` 方法规范中，不再维护集中式 `references/stage-contracts.md`。每份方法规范的“关联资源”列出该阶段必读模板和辅助规范。测试 `tests/test_skill_resources.py` 会检查阶段契约存在、资源链接有效，并确保 P6 显式引用 `screenplay-format.md` 及 P4—P7 各自的叙事信息工作职责。

当 SKILL.md、阶段方法规范、模板或验证脚本发生变更时，GitHub Actions 会运行对应测试，避免文档资源链接失效后仍通过检查。
