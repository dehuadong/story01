# 剧集与单集规划

## 目标

把完整案件故事拆成适合目标媒介的集数和单集任务。先确认作品是电影、单集剧、短剧还是连续剧，再决定结构；不预设固定集数和时长。

## 全剧规划

记录总集数、单集目标时长、总时长、平台/制作约束及规格来源。把故事按关键事件、调查阶段、人物变化和信息揭示划分，而非平均切割。

## 单集规划

每集至少说明：
- 本集在全案中的功能；
- 开场承接与本集目标；
- 核心事件和人物行动；
- 主要阻力、冲突和选择；
- 调查进展及新获得的信息；
- 对已有假设的确认、修正或推翻；
- 人物关系和情绪变化；
- 本集结果及结尾期待；
- 下一集需要兑现的线索或行动。

## 集尾钩子

钩子可以是新线索、证词冲突、危险逼近、关系变化、错误判断被推翻、关键人物选择或结果悬而未决。必须从本集行动自然产生，并在后续兑现。不要为了每集结尾而硬加神秘人、突发命案或无关阴谋。

## 连续性

跟踪时间地点、人物行动和信息掌握、证物/道具保管、伤病状态、证人安全、调查权限、线索提出与验证、前集钩子兑现。若改变案件真相，必须同步检查所有受影响集数。

## 阶段验证命令

完成全剧结构和分集纲要后执行：

```bash
python .agents/skills/historical-case-screenwriting/scripts/validate.py stage --unit 001 --stage P5
python .agents/skills/historical-case-screenwriting/scripts/validate.py narrative --unit 001
python .agents/skills/historical-case-screenwriting/scripts/validate.py episode --unit 001 --episode EP001
python .agents/skills/historical-case-screenwriting/scripts/validate.py episode --unit 001 --episode EP002
```

每一集都应有独立分集纲要；分集纲要与剧本场次编号须对应。总集数或时长未确认时应标记待确认，不得为通过验证而编造集数。
