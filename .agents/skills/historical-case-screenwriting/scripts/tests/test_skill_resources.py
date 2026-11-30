"""Ensure each phase guide owns its contract and links all required resources."""
from pathlib import Path
import re
import unittest

SKILL_DIR = Path(__file__).resolve().parents[2]
REFERENCES = SKILL_DIR / "references"
PHASE_FILES = {
    "P0": "P0-source-research.md",
    "P1": "P1-case-extraction.md",
    "P2": "P2-adaptation-design.md",
    "P3": "P3-case-construction.md",
    "P4": "P4-story-outline.md",
    "P5": "P5-episode-planning.md",
    "P6": "P6-screenplay-drafting.md",
    "P7": "P7-script-review.md",
}
REQUIRED_LINKS = {
    "P0": ["../templates/source-case-record.md"],
    "P1": ["../templates/source-case-record.md", "../templates/case-analysis.md"],
    "P2": ["P1-case-extraction.md", "../templates/adaptation-proposal.md"],
    "P3": ["P2-adaptation-design.md", "../templates/case-outline.md", "../templates/evidence-matrix.md"],
    "P4": ["../templates/story-outline.md", "../templates/character-bible.md", "narrative-information.md"],
    "P5": ["../templates/episode-outline.md", "P4-story-outline.md", "narrative-information.md"],
    "P6": ["screenplay-format.md", "narrative-information.md"],
    "P7": ["../templates/review-report.md", "narrative-information.md", "../templates/narrative-ledger.md", "finalization.md"],
}


class TestSkillResourceContracts(unittest.TestCase):
    def test_each_phase_owns_its_contract_and_resource_links(self):
        for stage, filename in PHASE_FILES.items():
            with self.subTest(stage=stage):
                path = REFERENCES / filename
                self.assertTrue(path.is_file(), f"missing method guide: {path}")
                content = path.read_text(encoding="utf-8")
                self.assertIn("## 关联资源", content)
                self.assertIn("## 阶段产物契约", content)
                links = re.findall(r"\]\(([^)]+)\)", content)
                for target in REQUIRED_LINKS[stage]:
                    self.assertIn(target, links, f"{stage} does not link {target}")
                for target in links:
                    if target.startswith(("https://", "http://", "#")):
                        continue
                    target = target.split("#", 1)[0]
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(resolved.is_file(), f"{stage} has broken resource link: {target}")

    def test_p6_explicitly_requires_screenplay_format(self):
        content = (REFERENCES / PHASE_FILES["P6"]).read_text(encoding="utf-8")
        self.assertRegex(content, r"\[剧本格式规范（必读）\]\(screenplay-format\.md\)")

    def test_p4_to_p7_define_operational_narrative_responsibilities(self):
        expectations = {
            "P4-story-outline.md": "叙事信息",
            "P5-episode-planning.md": "叙事信息与连续性",
            "P6-screenplay-drafting.md": "叙事信息与连续性",
            "P7-script-review.md": "叙事信息专项核对（必须逐项执行）",
        }
        for filename, heading in expectations.items():
            with self.subTest(filename=filename):
                content = (REFERENCES / filename).read_text(encoding="utf-8")
                self.assertIn(heading, content)

    def test_episode_and_review_templates_carry_narrative_ids(self):
        episode = (SKILL_DIR / "templates/episode-outline.md").read_text(encoding="utf-8")
        review = (SKILL_DIR / "templates/review-report.md").read_text(encoding="utf-8")
        self.assertIn("跨集信息承接", episode)
        self.assertIn("叙事信息核对（N / H / FB / P / O）", review)
        self.assertFalse((SKILL_DIR / "templates/scene-outline.md").exists())
        self.assertFalse((SKILL_DIR / "templates/series-outline.md").exists())

    def test_p7_is_current_state_review_not_revision_log(self):
        p7 = (REFERENCES / "P7-script-review.md").read_text(encoding="utf-8")
        template = (SKILL_DIR / "templates/review-report.md").read_text(encoding="utf-8")
        self.assertIn("不设置 OPEN、FIXED、DEFERRED、ACCEPTED 等处理状态", p7)
        self.assertIn("不产出修订记录、授权记录", p7)
        self.assertIn("不记录作者授权、修改过程", template)
        self.assertNotIn("修改前后对照表", template.split("## 当前待处理问题")[0])

    def test_no_separate_stage_contract_file_or_skill_dependency(self):
        self.assertFalse((REFERENCES / "stage-contracts.md").exists())
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("stage-contracts.md", skill)
        self.assertIn("## 产物状态、版本与同步", skill)


if __name__ == "__main__":
    unittest.main()
