---
name: historical-case-screenwriting
description: 基于司法史料、判案笔记和历史案例进行案件故事改编与剧本创作，涵盖 P0 文献取材、P1 原案拆解、P2 改编设计、P3 案件构建、P4 总纲设计、P5 章节细纲规划、P6 剧本创作、P7 审查修订及 Finalize 定稿归档。
version: 2.7.1
---

# Historical Case to Screenplay

将历史文献中的案件素材改编为完整、可信、有戏剧张力的故事和剧本。不是把史料改写成白话，也不是把原案逐项照搬；应从案件中提取故事内核，再围绕人物、利益、犯罪过程、调查过程和时代环境进行创作。

## 工作原则

1. 先找具体案件，再谈制度；司法制度、检验知识和时代风俗用于支撑案件，不代替案件故事本身。
2. 忠于案件内核，不照搬案情表面；允许扩展人物、动机、过程、线索和结局。
3. 区分史料明载、旁证可证、合理推断、文学虚构和待考事项。
4. 犯罪线与调查线双向校验；调查发现必须能回溯到犯罪行为留下的痕迹。
5. 证据不能越权；单一账目异常、证词矛盾或财物流向不能自动证明杀人或主谋。
6. 时代考据服务于具体场景；不以现代刑侦技术替代历史条件。
7. 悬念来自案件本身；新增情节必须推动案件、人物或证据链。
8. 剧本必须可表演、可拍摄；将史料叙述转化为行动、冲突、选择、场景和对白。
9. 审查默认只读；未经授权不自动改写或覆盖作者稿件。
10. 每次只推进当前阶段或用户指定的部分。
11. 阶段编号固定为 P0—P7；它们不是审查问题等级，也不是文档状态。
12. 下游产物不得静默改变已确认的上游事实、人物动机、证据能力和改编决策。

## P0—P7 工作流

| 阶段 | 名称 | 核心任务 | 核心产物 |
|---|---|---|---|
| P0 | 文献取材 | 找到具体、可追溯的案件故事 | 原案资料卡、来源记录 |
| P1 | 原案拆解 | 还原原案记载，划清事实边界 | 原案拆解报告、史料事实清单、待考事项 |
| P2 | 改编设计 | 决定保留、删改、扩展和移植内容 | 改编方案、改编决策记录 |
| P3 | 案件构建 | 建立真实经过、人物知情边界、调查路径和证据链 | 案件真实经过、人物关系、证据矩阵、调查路径 |
| P4 | 总纲设计 | 将案件因果组织成完整故事与宏观阶段 | 唯一总纲、必要人物资料 |
| P5 | 章节细纲 | 将总纲按需拆成逐集完整剧情 | 逐集章节细纲 |
| P6 | 剧本创作 | 将批准的章节细纲转化为可拍摄文本 | 剧本正文（分场设计为内部写作步骤） |
| P7 | 审查修订 | 诊断问题；作者授权后直接修改剧本并复审 | 当前审查报告（只保留当前问题与结论） |

阶段入口只负责路由到对应方法规范；每份方法规范内部定义本阶段的输入、产物契约、作者确认、交接条件，并明确链接本阶段必读模板和辅助规范。进入阶段时只读取当前阶段方法规范及其列出的关联资源，不需要加载其他阶段的契约。

| 阶段 | 方法规范 |
|---|---|
| P0 | [references/P0-source-research.md](references/P0-source-research.md) |
| P1 | [references/P1-case-extraction.md](references/P1-case-extraction.md) |
| P2 | [references/P2-adaptation-design.md](references/P2-adaptation-design.md) |
| P3 | [references/P3-case-construction.md](references/P3-case-construction.md) |
| P4 | [references/P4-story-outline.md](references/P4-story-outline.md) |
| P5 | [references/P5-episode-planning.md](references/P5-episode-planning.md) |
| P6 | [references/P6-screenplay-drafting.md](references/P6-screenplay-drafting.md) |
| P7 | [references/P7-script-review.md](references/P7-script-review.md) |

模板是结构起点，可按项目删并扩展，不得为填表编造事实。已有文件先读取并增量更新，不无故覆盖用户内容。项目初始化时复制 templates/project-config.toml 到项目的 project/project-config.toml；项目正文写入项目目录，不得修改技能包内模板原件。

## 项目与单元目录

项目层只维护全项目通用定位、规范和单元索引。每个单元独立维护自身的史料、案件、人物和故事设定。

单元目录约定：
- source/：原始史料、原案出处、版本与引用。
- case/：案件真实经过、人物关系、证据矩阵、调查路径等案件底盘。
- outline/：唯一故事总纲及逐集章节细纲；章节细纲放在 outline/分集纲要/。
- scripts/：每集剧本正文及修订稿。
- reviews/：按需生成的审查报告。
- tracking/：可选的当前状态资料；只保留当前有效信息，不保存版本修订历史。

规划文档只有总纲和逐集章节细纲。章节细纲与剧本按集数编号对应。分场设计是 P6 的内部写作步骤，默认不生成独立文件。

## 阶段通用规则

- 进入阶段前先读取上游产物、当前阶段方法规范及其明确列出的关联资源；不要求读取其他阶段的方法文件或产物契约。
- 已有产物先读取再增量更新；不为满足模板而丢弃已确认内容，也不为填满模板编造事实。
- 默认一次只推进用户指定的阶段。阶段交付时说明产物路径、状态、重要决定、未解决事项和下一阶段准入情况。
- 上游获批不代表下游自动获批；下游获批也不代表上游设定被修改。
- 需要改变已确认内容时，先提交变更原因和影响范围，待作者决定后再同步所有受影响产物。
- 文件路径、稳定 ID 和跨文件引用发生变化时，更新直接受影响的链接和引用；不把局部修订描述为全链路同步完成。

## 阶段门禁

每个阶段的产物契约、作者确认点、交接条件和阶段验证命令均写在对应 P0—P7 方法规范内。进入阶段时只需读取当前方法规范及其“关联资源”列出的文件；验证 FAIL/WARNING 的处理和作者审批规则以该阶段方法规范为准。

- P0 原案资料卡完成后，先让用户确认取材案件。
- P1 拆解完成后，提交史料事实、推断和缺失信息供用户确认。
- P2 改编方向、目标时代和重大改编决策未确认前，不得将推测写成既定设定。
- P3 案件底盘至少说明真实经过、人物知情边界、调查路径和证据链；逻辑未成立前不进入正式分集。
- P4 总纲须在首次进入正式 P5 前完成一次整体作者确认；批准后作为本单元唯一稳定的全局故事依据，后续各集默认继承，不得每开一集重复请求确认。
- P5 不另建全剧结构文件。每份章节细纲单独确认后进入对应集 P6；单集确认不要求重复批准总纲，也不产生全剧结构总表。
- 总纲尚未批准但工作已进入后续阶段时，不得每次开集都重复提出同一门禁。应在首次发现时汇总为一次“全局待确认事项”，明确缺项、影响和建议决策；用户选择暂缓时，记录暂缓范围与临时假设，后续按该决定继续，不重复追问，除非出现新的实质性冲突。
- 只有发现下游内容与已批准总纲存在实质冲突，或用户要求改变全局故事时，才重新打开总纲并提出变更审批。单集细纲和剧本按各自产物审批。
- P6 剧本按集创作；不得静默改变上游批准内容。发现上游问题先提出变更建议。
- P7 审查默认只读；用户授权后直接修改剧本。授权范围、修改过程、修改前后、文件/场次清单和逐项处理状态不形成文档；Git 保存差异与历史。审查报告只保留当前仍存在的问题和当前审查结论，复审时覆盖更新，不保留已解决问题流水。复审通过不自动等于作者批准定稿。
- 用户明确要求边写边调整时，可带临时假设继续，但必须标记状态和影响范围。

## 史料与创作标记

- [史料明载]：原文明确记载，附出处和原文/准确转述。
- [旁证可证]：由其他可靠史料支持，附来源。
- [合理推断]：根据史料作出的推演，说明推理依据。
- [文学虚构]：为故事完整性新增或改写的内容。
- [待考]：尚未核实，不得作为确定事实写入定稿。

文献成书年代不等于案件发生年代。文献汇编可能收录不同朝代案例。将唐代、元代等案件移植到宋代时，须明确这是移植改编，并重新核实目标时代的官职、法律、司法流程、生活和物质条件。

## 产物状态、版本与同步

状态统一使用 DRAFT、REVIEW、APPROVED、FINAL、SUPERSEDED。未经用户明确确认不得标记 APPROVED 或 FINAL。状态表达作者确认程度，不表达质量分数。

**全局状态与逐集状态必须分开管理**：P4 总纲是单元级全局产物，只在首次完整可审阅时整体审批一次。P5 以逐集章节细纲为唯一规划产物，每份细纲独立确认；不设置需要持续维护的全剧结构文件或逐集汇总表。剧本与审查报告按各自产物记录状态。

**状态含义**：DRAFT=正在编制；REVIEW=该产物已提交审阅、等待作者决定；APPROVED=作者已批准作为当前工作依据；FINAL=按 Finalize 完成定稿归档；SUPERSEDED=已被新版本取代。REVIEW 不是“尚未做完”的通用状态；尚未提交审阅的文件应为 DRAFT 或 IN_PROGRESS（项目阶段状态），不得长期挂 REVIEW。全局产物已 APPROVED 后，只有实质变更才重新进入 REVIEW，并记录变更原因、影响范围和受影响下游文件。

重要产物只保留必要元数据：文档类型、阶段、状态、所属单元/集数及必要的上游依据。Git 是版本号、修改日期、差异和历史的唯一记录来源；不在规划文档中重复维护版本变更记录。修改已批准产物时，先说明变更原因和影响范围；同步更新受影响下游文件，或明确列出尚未同步项。被替代版本标记 SUPERSEDED，并保留追溯关系。具体变更影响由当前阶段方法规范中的产物契约和 Finalize 规范共同约束；阶段方法规范应列明本阶段产物的直接上下游。

## 稳定 ID 与审查等级

来源 SRC001；案件事实 F001；人物 C001；事件 E001；改编决策 D001；线索 CL001；证据 EV001；场景 S01-001；审查问题 R001。ID 一经使用不因排序变化而重编号，不复用已删除 ID。阶段编号 P0—P7 不替代实体 ID。

审查问题使用 R001 等编号；新审查的严重程度使用 CRITICAL、HIGH、MEDIUM、LOW，避免与阶段编号混淆。历史审查报告若保留旧版 P0/P1/P2/P3 严重程度，必须明确其为旧版问题等级，不得解释为本技能的阶段编号。

## 使用入口

“从这篇文献里找案件”“先给我一个可改编的案件”“拆解这个原案”“基于原案设计故事”“建立案件底盘”“规划故事纲要”“规划分集”“继续创作第X集”“审查这集剧本”。

## Finalize 定稿与归档

P7 审查修订完成后，如用户要求定稿，读取 references/finalization.md 和 templates/finalization-checklist.md。Finalize 是横向产物生命周期动作，不新增 P8；支持单份产物、单集和整个单元三种范围。先验证、核对上下游及必要的当前状态资料，再向作者汇报未关闭事项；只有作者明确批准才标记 FINAL。修改 FINAL 必须创建新版本并重新审查，不得原位覆盖。

## 最终链路

P0 文献取材 → P1 原案拆解 → P2 改编设计 → P3 案件构建 → P4 总纲 → P5 章节细纲 → P6 剧本创作 → P7 审查修订 →（作者提出定稿时）Finalize 定稿与归档。


## 配置、叙事台账与自动验证（v2.2）

项目根目录的 project/project-config.toml 只管理全项目通用规范；每个单元的 unit-config.toml 管理本单元史料来源、目标时代、规格、当前阶段、审批记录和产物路径。配置采用 TOML，要求 Python 3.11+；验证器通过标准库 tomllib 读取，不安装第三方依赖。执行前必须读取两级配置，不得将项目级与单元级信息混放。

如确有跨集追踪价值，可在单元 tracking/叙事信息台账.md 维护当前状态；它不是 P4/P5/P6 的必备规划产物。P4 设计必要信息，P5 章节细纲引用相关 ID，P6/P7 仅在实际状态变化时更新对应条目。台账不保存版本修订记录、逐集日志或历史状态；Git 负责版本历史。类型与状态见 references/narrative-information.md；模板见 templates/narrative-ledger.md。

证据矩阵区分待证明事实 PF、调查线索 CL 和证据 EV。计划取得的材料不得写成已取得证据；证据必须说明来源、取得过程、证明范围与局限。旧版 EV 汇总表采用兼容验证，不得自动推断或重编号。

验证脚本位于 scripts/validate.py，只依赖 Python 3.11+ 标准库。命令从仓库根目录执行：
- python .agents/skills/historical-case-screenwriting/scripts/validate.py config
- python .agents/skills/historical-case-screenwriting/scripts/validate.py stage --unit 001 --stage P7
- python .agents/skills/historical-case-screenwriting/scripts/validate.py evidence --unit 001
- python .agents/skills/historical-case-screenwriting/scripts/validate.py narrative --unit 001
- python .agents/skills/historical-case-screenwriting/scripts/validate.py episode --unit 001 --episode EP002
- python .agents/skills/historical-case-screenwriting/scripts/validate.py final --unit 001 --episode EP002
- python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope artifact --unit 001 --path outline/故事纲要.md
- python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope episode --unit 001 --episode EP002
- python .agents/skills/historical-case-screenwriting/scripts/validate.py finalize --scope unit --unit 001

技能开发时，在 scripts/ 目录执行 python -m unittest discover -s tests -v。这是开发与维护测试，不是日常写剧本的强制步骤；写作时按阶段需要运行相应验证命令即可。无需 GitHub CI。

Finalize 规范与清单见 references/finalization.md、templates/finalization-checklist.md。旧有 final 命令保留为兼容的单集基础门禁；新增 finalize --scope artifact|episode|unit 执行范围化预检，不会自动改写状态或归档。

自动检查只负责结构、字段、编号、路径、状态、关联引用和可定位场次。证据是否足以证明结论、史实是否准确、人物动机是否成立、伏笔是否自然、信息是否有效及回收是否有说服力，仍由 P7 人工审查。脚本不得修改创作正文；PASS 不等于作者批准定稿。
