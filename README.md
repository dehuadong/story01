# 宋代历史案件故事与剧本创作

## 项目文档
- [项目总纲](project/项目总纲.md)
- [创作规范](project/创作规范.md)
- [改编方法论](project/改编方法论.md)
- [单元规划](project/单元规划.md)
- [项目配置](project/project-config.toml)

## 单元故事
| 编号 | 单元 | 取材来源/改编方式 | 状态 |
|---|---|---|---|
| 001 | [客店疑云](units/001-客店疑云/README.md) | 唐代“韦皋劾财”作为创作灵感，改编为南宋背景原创案件故事 | 创作中 |

## 技能
- [历史案件故事与剧本创作技能](.agents/skills/historical-case-screenwriting/SKILL.md)
- [自动验证脚本说明](.agents/skills/historical-case-screenwriting/scripts/README.md)

## 单元目录约定
    units/<编号-单元名称>/
      README.md
      unit-config.toml
      source/       史料与来源
      case/         案件底盘、人物关系、证据边界
      outline/
        故事纲要.md       唯一总纲
        分集纲要/         逐集章节细纲，一集一份
      scripts/      正式剧本
      reviews/      按需生成的审查报告
      tracking/     可选的当前状态资料，不记录版本历史

规划文档只有总纲和章节细纲。分场是 P6 的内部写作步骤，不另存独立规划文件。文件版本、修订过程和合并记录由 Git 管理。
