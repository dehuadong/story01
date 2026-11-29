# 宋代历史案件故事与剧本创作

## 项目文档

- [项目总纲](project/项目总纲.md)
- [创作规范](project/创作规范.md)
- [改编方法论](project/改编方法论.md)
- [单元规划](project/单元规划.md)
- [项目配置](project/project-config.yaml)：项目级工作流、ID 规则与自动验证约定。

## 单元故事

| 编号 | 单元名称 | 取材来源/改编方式 | 状态 |
|---|---|---|---|
| 001 | [客店疑云](units/001-客店疑云/README.md) | 唐代“韦皋劾财”作为创作灵感，改编为南宋背景原创案件故事 | 创作中 |

## 技能

- [历史案件故事与剧本创作技能](.agents/skills/historical-case-screenwriting/SKILL.md)：按 P0—P7 阶段推进。
- [阶段产物契约](.agents/skills/historical-case-screenwriting/references/stage-contracts.md)：定义各阶段输入、产出、审批和交接。
- [自动验证脚本](.agents/skills/historical-case-screenwriting/scripts/README.md)：配置、阶段、证据、叙事、单集与定稿检查。

## 单元目录约定

```text
units/<编号-单元名称>/
  README.md
  unit-config.yaml
  source/
  case/
  outline/
    故事纲要.md
    全剧结构.md
    叙事信息台账.md
    分集纲要/
  scripts/
  reviews/
```

案件底盘记录实际经过、人物知情边界和证据能力；故事纲要记录观众的信息揭示顺序；分集纲要规划单集；剧本呈现场景、动作和对白。审查报告默认只读，修订须有明确授权。
