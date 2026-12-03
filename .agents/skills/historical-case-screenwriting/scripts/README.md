# 验证脚本

运行环境：Python 3.11+。无需安装第三方依赖。配置文件使用 TOML，由 Python 标准库 tomllib 读取。

所有命令从仓库根目录执行：

    python .agents/skills/historical-case-screenwriting/scripts/validate.py config
    python .agents/skills/historical-case-screenwriting/scripts/validate.py stage --unit 001 --stage P7
    python .agents/skills/historical-case-screenwriting/scripts/validate.py evidence --unit 001
    python .agents/skills/historical-case-screenwriting/scripts/validate.py narrative --unit 001
    python .agents/skills/historical-case-screenwriting/scripts/validate.py episode --unit 001 --episode EP002
    python .agents/skills/historical-case-screenwriting/scripts/validate.py final --unit 001 --episode EP002

叙事当前状态台账是可选资料。验证器只检查当前有效条目的编号、状态、关联引用和实际场次位置；不保存或验证版本修订日志。未建立台账不影响 P4/P5/P6 阶段交付。

### 短剧 P6 单集体量校验

单元配置 `[unit.format]` 设置 `format_type = "short_drama"` 后，`episode` 命令读取该单元的时长范围、场数范围、正文字符上限及计数口径。硬性规格超限、缺少剧本时长估算或缺少估算依据会 FAIL；申报时长超项目范围时报告 WARNING 并要求朗读/排演复核。字符数仅统计首个场景标题之后的可见剧本正文，移除 Markdown 标题和空白；不从字符数换算成片时长。每集结果会列出场数与正文字符数。

## 技能开发测试

修改验证规则或技能脚本时，在本目录执行：

    python -m unittest discover -s tests -v

测试使用 Python 内置 unittest，不安装依赖。测试属于技能开发与维护流程，不是日常剧本写作的强制步骤。

## 验证边界

退出码 0 表示无错误；WARNING 需人工判断。配置验证核对 P0—P7 阶段、产物状态、审查等级及 F/CL/EV/PF、N/H/FB/P/O 编号前缀。自动检查不判断证据是否足以证明结论、史实是否准确、叙事是否自然或戏剧效果是否成立，这些仍需 P7 人工审查。

## GitHub Actions

技能开发工作流只用于验证脚本、测试和资源链接。普通创作文件的日常修改不会触发技能开发测试。

## Finalize 定稿预检

Finalize 是横向生命周期动作，不是 P8。P7 审查完成后，按范围执行只读预检：

- 单份产物：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope artifact --unit 001 --path outline/故事纲要.md
- 单集：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope episode --unit 001 --episode EP002
- 整个单元：python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope unit --unit 001

该命令只检查结构和状态，不会自动将产物改为 FINAL。单集定稿允许保留仍有效的跨集事项；整单元定稿要求全局条件满足且纳入范围的剧本全部 FINAL。完整人工核对步骤见 references/finalization.md。
