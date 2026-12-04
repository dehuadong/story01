import tempfile
import unittest
from pathlib import Path

from validate import (
    validate_config, validate_stage, validate_evidence, validate_narrative,
    validate_episode, validate_final, validate_finalize,
)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.unit = self.root / "units/001-fixture"
        self.unit.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def ledger(self, rows):
        header = "| 编号 | 类型 | 事项 | 首次出现 | 当前进展/知情边界 | 下一步/回收条件 | 实际文本位置 | 关联项 | 状态 |\n|---|---|---|---|---|---|---|---|---|\n"
        return self.write("units/001-fixture/tracking/叙事信息台账.md", header + rows)

    def test_config_rejects_missing_project_toml(self):
        result = validate_config(self.root)
        self.assertFalse(result.ok)
        self.assertIn("project/project-config.toml", result.errors[0])

    def test_config_requires_proof_task_id_prefix(self):
        self.write("project/project-config.toml", """schema_version = 1
[project]
id = "fixture"
unit_root = "units"
[conventions]
stages = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]
artifact_statuses = ["DRAFT", "REVIEW", "APPROVED", "FINAL", "SUPERSEDED"]
review_severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
[conventions.id_prefixes]
source = "SRC"
fact = "F"
character = "C"
event = "E"
decision = "D"
clue = "CL"
evidence = "EV"
scene = "S"
review = "R"
[conventions.narrative_id_prefixes]
question = "N"
hook = "H"
foreshadow = "FB"
payoff = "P"
open_item = "O"
""")
        result = validate_config(self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("proof_task" in x for x in result.errors))

    def test_evidence_duplicate_id_fails(self):
        self.write("units/001-fixture/case/证据矩阵.md",
                   "| 编号 | 证据 | 来源 | 可支持 | 局限 | 状态 |\n|---|---|---|---|---|---|\n| EV001 | a | b | c | d | 已取得 |\n| EV001 | e | f | g | h | 已取得 |\n")
        result = validate_evidence("001", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("编号重复" in x for x in result.errors))

    def test_narrative_duplicate_id_fails(self):
        row = "| H001 | 钩子 | x | EP001 | 尚未出现 | 后续核实 |  |  | PLANNED |\n"
        self.ledger(row + row)
        result = validate_narrative("001", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("编号重复" in x for x in result.errors))

    def test_long_arc_has_no_artificial_due_episode(self):
        row = "| FB001 | 伏笔 | x | EP001 | 尚未出现 | 后续按剧情推进 |  |  | PLANNED |\n"
        self.ledger(row)
        result = validate_narrative("001", "EP100", self.root)
        self.assertTrue(result.ok, result.errors)

    def test_narrative_ledger_is_optional(self):
        result = validate_narrative("001", root=self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertTrue(result.warnings)

    def test_narrative_rejects_paid_off_without_actual_location(self):
        row = "| P001 | 回收 | 已回收某悬念 | EP002 | 已完成 | 已回收 |  | N001 | PAID_OFF |\n"
        self.ledger(row)
        result = validate_narrative("001", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("实际文本位置" in x for x in result.errors))

    def test_narrative_rejects_missing_related_id(self):
        row = "| H001 | 钩子 | 新钩子 | EP002 | 尚未出现 | 后续核实 |  | N999 | PLANNED |\n"
        self.ledger(row)
        result = validate_narrative("001", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("不存在的叙事编号" in x for x in result.errors))

    def test_narrative_checks_actual_scene_exists(self):
        row = "| H001 | 钩子 | 新钩子 | EP002 | 已出现 | 后续核实 | EP002-SC009 |  | SEEDED |\n"
        self.ledger(row)
        self.write("units/001-fixture/scripts/EP002-draft.md", "- 状态：DRAFT\n### EP002-SC001 场景\n")
        result = validate_narrative("001", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("未在对应剧本中找到场次标题" in x for x in result.errors))

    def test_evidence_matrix_accepts_separate_pf_cl_ev_records(self):
        content = """# Evidence
| 编号 | 命题 | 状态 | 要求 | 关联线索/证据 | 缺口 |
|---|---|---|---|---|---|
| PF001 | 两箱入店 | OPEN | 两类来源 | CL001、EV001 | 缺少独立证人 |
| 编号 | 线索 | 来源 | 调查行动 | 关联命题 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| CL001 | 数量不一致 | 阿顺 | 核对簿据 | PF001 | EV001 | 待核 |
| 编号 | 证据 | 来源与取得过程 | 取得状态 | 证明范围 | 不能单独证明/局限 | 交叉印证 | 保管交接 |
|---|---|---|---|---|---|---|---|
| EV001 | 寄存凭据 | 阿顺提供 | 已取得 | 只证明凭据内容 | 不能单独证明实际入店数量 | CL001 | 已登记 |
"""
        self.write("units/001-fixture/case/证据矩阵.md", content)
        result = validate_evidence("001", self.root)
        self.assertTrue(result.ok, result.errors)

    def test_evidence_matrix_rejects_dangling_reference(self):
        content = """# Evidence
| 编号 | 命题 | 状态 | 要求 | 关联线索/证据 | 缺口 |
|---|---|---|---|---|---|
| PF001 | 两箱入店 | OPEN | 两类来源 | CL999、EV001 | 缺少独立证人 |
| 编号 | 线索 | 来源 | 调查行动 | 关联命题 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| CL001 | 数量不一致 | 阿顺 | 核对簿据 | PF001 | EV001 | 待核 |
| 编号 | 证据 | 来源与取得过程 | 取得状态 | 证明范围 | 不能单独证明/局限 | 交叉印证 | 保管交接 |
|---|---|---|---|---|---|---|---|
| EV001 | 寄存凭据 | 阿顺提供 | 已取得 | 只证明凭据内容 | 不能单独证明实际入店数量 | CL001 | 已登记 |
"""
        self.write("units/001-fixture/case/证据矩阵.md", content)
        result = validate_evidence("001", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("不存在的矩阵编号" in x for x in result.errors))

    def test_stage_p6_does_not_require_global_p5_confirmation(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[workflow]
current_stage = "P6"
[workflow.stage_status]
P6 = "IN_PROGRESS"
[approval.P5]
status = "PENDING"
""")
        (self.unit / "scripts").mkdir()
        result = validate_stage("001", "P6", self.root)
        self.assertFalse(any("作者确认" in x for x in result.errors))
        self.assertTrue(any("逐集" in x for x in result.warnings))

    def test_stage_p5_requires_episode_outline_directory(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[workflow]
current_stage = "P5"
[workflow.stage_status]
P5 = "IN_PROGRESS"
""")
        result = validate_stage("001", "P5", self.root)
        self.assertTrue(any("outline/分集纲要" in x for x in result.errors))

    def test_episode_does_not_require_script_scene_ids_to_match_outline(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit.format]
episode_min_scenes = 2
episode_max_scenes = 4
episode_max_chars = 0
""")
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC005 场景甲\n人物：甲\n动作。\n### EP003-SC006 场景乙\n人物：乙\n对白。\n### EP003-SC007 场景丙\n人物：丙\n行动。\n### EP003-SC008 场景丁\n人物：丁\n结果。\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: APPROVED\n---\n# 本集剧情\n人物行动与因果变化。\n### EP003-SC001 开场\n事件与行动。\n### EP003-SC002 冲突\n阻力与变化。\n### EP003-SC003 转折\n新信息改变局面。\n### EP003-SC004 收束\n形成结果。\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertFalse(any("与细纲规划场数" in item for item in result.warnings))

    def test_episode_warns_when_scene_count_differs_from_outline_plan(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。\n### EP003-SC002 场景\n人物：乙\n对白。\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: APPROVED\n---\n### EP003-SC001 开场\n人物进入客店，发现寄存记录与实物数量不符。\n### EP003-SC002 冲突\n伙计解释记录经过，调查者发现说法存在矛盾。\n### EP003-SC003 转折\n新的证言改变了调查方向。\n### EP003-SC004 收束\n调查者决定核对钥匙去向。\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertTrue(any("与细纲规划场数不同" in item for item in result.warnings))

    def test_episode_outline_requires_scene_plan(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。\n### EP003-SC002 场景\n人物：乙\n对白。\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: APPROVED\n---\n# 本集剧情\n人物行动与因果变化。\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("缺少逐场规划" in item for item in result.errors))

    def test_episode_outline_counts_scene_blocks_without_scene_headings(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物行动。\n")
        plan = "---\nstatus: APPROVED\n---\n# 本集剧情\n整体剧情概述。\n第一场\n人物进入客店，发现账簿记载与实物不符。\n第二场\n伙计解释经过，调查者发现说法矛盾。\n第三场\n新证言改变调查方向。\n"
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertFalse(any("缺少逐场规划" in item for item in result.errors))

    def test_episode_outline_rejects_more_than_four_unheaded_scene_blocks(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物行动。\n")
        plan = "---\nstatus: APPROVED\n---\n" + "".join(
            f"第{label}场\n该场发生具体事件并推动剧情。\n"
            for label in ["一", "二", "三", "四", "五"]
        )
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("细纲规划场数超出项目上限" in item for item in result.errors))

    def test_episode_outline_reports_correct_count_below_minimum_for_plain_scene_labels(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\\nstatus: DRAFT\\n---\\n### EP003-SC001 场景\\n人物行动。\\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\\nstatus: APPROVED\\n---\\n第一场\\n人物发现异常并采取行动。\\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("细纲规划场数低于项目下限：1 < 2" in item for item in result.errors))

    def test_episode_outline_rejects_empty_scene_plans(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。\n### EP003-SC002 场景\n人物：乙\n对白。\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: APPROVED\n---\n第一场\n第二场\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("缺少具体剧情规划内容" in item for item in result.errors))

    def test_episode_outline_rejects_unfilled_template_fields(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。\n### EP003-SC002 场景\n人物：乙\n对白。\n")
        plan = "---\nstatus: APPROVED\n---\n### EP003-SC001 开场\n- **场景与人物**：\n- **关键事件**：\n- **人物行动与冲突**：\n- **局面变化与场尾结果**：\n### EP003-SC002 冲突\n- **场景与人物**：\n- **关键事件**：\n- **人物行动与冲突**：\n- **局面变化与场尾结果**：\n"
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("缺少具体剧情规划内容" in item for item in result.errors))

    def test_episode_outline_scene_plan_must_obey_configured_range(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit.format]
episode_min_scenes = 2
episode_max_scenes = 4
episode_max_chars = 0
""")
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。\n### EP003-SC002 场景\n人物：乙\n对白。\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: APPROVED\n---\n### EP003-SC001 开场\n### EP003-SC002 冲突\n### EP003-SC003 转折\n### EP003-SC004 收束\n### EP003-SC005 多余场\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("细纲规划场数超出项目上限" in item for item in result.errors))

    def test_episode_requires_approved_chapter_outline(self):
        self.write("units/001-fixture/scripts/EP003-draft.md", "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n")
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", "---\nstatus: DRAFT\n---\n### EP003-SC001\n")
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("作者未确认" in x for x in result.errors))

    def test_episode_accepts_ep01_scene_number_normalization(self):
        self.write("units/001-fixture/scripts/EP001-draft.md", "---\nstatus: REVIEW\n---\n### EP01-SC001 场景\n")
        self.write("units/001-fixture/outline/分集纲要/EP001-plan.md", "---\nstatus: FINAL\n---\n### EP001-SC001 场景\n人物发现异常并采取行动。\n### EP001-SC002 场景\n调查者核对情况，形成下一步判断。\n")
        result = validate_episode("001", "EP001", self.root)
        self.assertTrue(result.ok, result.errors)

    def test_episode_reports_scene_and_character_counts(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit.format]
episode_max_scenes = 1
episode_max_chars = 0
scene_max_chars = 0
""")
        script = "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n" + "动作。" * 20 + "\n### EP003-SC002 场景\n人物：乙\n" + "对白。" * 20
        plan = "---\nstatus: FINAL\n---\n### EP003-SC001 场景\n### EP003-SC002 场景\n"
        self.write("units/001-fixture/scripts/EP003-draft.md", script)
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("篇幅统计" in item for item in result.warnings))
        self.assertTrue(any("场数超出项目上限" in item for item in result.errors))

    def test_episode_rejects_too_few_scenes(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit.format]
episode_min_scenes = 2
episode_max_scenes = 4
episode_max_chars = 1200
""")
        script = "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n动作。"
        plan = "---\nstatus: FINAL\n---\n### EP003-SC001 场景\n"
        self.write("units/001-fixture/scripts/EP003-draft.md", script)
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("场数低于项目下限" in item for item in result.errors))

    def test_episode_rejects_configured_character_limit(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit.format]
episode_max_scenes = 0
episode_max_chars = 10
scene_max_chars = 0
""")
        script = "---\nstatus: DRAFT\n---\n### EP003-SC001 场景\n人物：甲\n" + "动作。" * 20
        plan = "---\nstatus: FINAL\n---\n### EP003-SC001 场景\n"
        self.write("units/001-fixture/scripts/EP003-draft.md", script)
        self.write("units/001-fixture/outline/分集纲要/EP003-plan.md", plan)
        result = validate_episode("001", "EP003", self.root)
        self.assertTrue(any("正文字符数超出项目上限" in item for item in result.errors))

    def test_final_gate_rejects_draft(self):
        self.write("project/project-config.toml", "schema_version = 1\n")
        self.write("units/001-fixture/unit-config.toml", "schema_version = 1\n")
        self.write("units/001-fixture/scripts/EP002-draft.md", "---\nstatus: DRAFT\n---\n")
        self.write("units/001-fixture/outline/分集纲要/EP002-plan.md", "---\nstatus: FINAL\n---\noutline\n")
        self.write("units/001-fixture/case/证据矩阵.md", "matrix")
        result = validate_final("001", "EP002", self.root)
        self.assertTrue(any("作者未批准不得定稿" in x for x in result.errors))

    def test_finalize_artifact_requires_approved_status_and_upstream(self):
        self.write("units/001-fixture/outline/story.md", """---
status: APPROVED
upstream: P4/story-outline v1.0
---
# Story
""")
        result = validate_finalize("artifact", "001", artifact_path="outline/story.md", root=self.root)
        self.assertTrue(result.ok, result.errors)

    def test_finalize_artifact_rejects_path_traversal(self):
        result = validate_finalize("artifact", "001", artifact_path="../outside.md", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("相对路径" in item for item in result.errors))

    def test_finalize_episode_allows_explicit_carryover(self):
        self.write("units/001-fixture/scripts/EP002-draft.md", "---\nstatus: APPROVED\nversion: 1.0\n---\n### EP002-SC001 Scene\n### EP002-SC002 Scene\n")
        self.write("units/001-fixture/outline/分集纲要/EP002-plan.md", "---\nstatus: APPROVED\nversion: 1.0\n---\n### EP002-SC001 Scene\n事件与行动。\n### EP002-SC002 Scene\n阻力与结果。\n")
        self.write("units/001-fixture/reviews/EP002-review.md", "# Review\n### R001 Minor\n严重程度：LOW\n状态：CLOSED\n")
        result = validate_finalize("episode", "001", episode="EP002", root=self.root)
        self.assertTrue(result.ok, result.errors)
        self.assertTrue(any("跨集未关闭事项" in item for item in result.warnings))

    def test_finalize_unit_requires_all_author_approvals(self):
        self.write("units/001-fixture/unit-config.toml", """schema_version = 1
[unit]
status = "IN_PROGRESS"
[approval.P0]
status = "CONFIRMED"
""")
        result = validate_finalize("unit", "001", root=self.root)
        self.assertFalse(result.ok)
        self.assertTrue(any("P1 阶段尚未获作者确认" in item for item in result.errors))


if __name__ == "__main__":
    unittest.main()
