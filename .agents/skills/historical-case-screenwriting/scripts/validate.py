#!/usr/bin/env python3
"""零第三方依赖的历史案件剧本项目验证器（Python 3.11+）。"""
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

STAGES = [f"P{i}" for i in range(8)]
STAGE_STATUS = {"NOT_STARTED", "IN_PROGRESS", "REVIEW", "COMPLETE", "BLOCKED"}
APPROVAL_STATUS = {"PENDING", "CONFIRMED", "REVIEW", "REJECTED"}
NARRATIVE_STATUS = {"PLANNED", "SEEDED", "ACTIVE", "PARTIAL", "PAID_OFF", "DEFERRED", "DROPPED", "OPEN"}
ROOT = Path.cwd()


@dataclass
class Result:
    name: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def emit(self) -> int:
        for item in self.errors:
            print(f"FAIL  {item}", file=sys.stderr)
        for item in self.warnings:
            print(f"WARN  {item}", file=sys.stderr)
        state = "FAIL" if self.errors else "PASS WITH WARNING" if self.warnings else "PASS"
        print(f"{self.name}: {state} ({len(self.errors)} errors, {len(self.warnings)} warnings)")
        return 1 if self.errors else 0


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_toml(path: Path) -> dict:
    with path.open("rb") as stream:
        return tomllib.load(stream)


def unit_dir(unit: str = "001", root: Path = ROOT) -> Path:
    units = root / "units"
    prefix = str(unit).zfill(3) + "-"
    matches = sorted(p for p in units.iterdir() if p.is_dir() and p.name.startswith(prefix)) if units.exists() else []
    if len(matches) != 1:
        raise ValueError(f"单元编号 {unit} 应匹配一个目录，实际匹配 {len(matches)}")
    return matches[0]


def validate_config(root: Path = ROOT) -> Result:
    result = Result("项目与单元配置验证")
    project_file = root / "project/project-config.toml"
    if not project_file.is_file():
        result.errors.append("缺少 project/project-config.toml")
        return result
    try:
        project = load_toml(project_file)
        if project.get("schema_version") != 1:
            result.errors.append("project schema_version 必须为 1")
        p = project.get("project", {})
        if not p.get("id") or not p.get("unit_root"):
            result.errors.append("project.id / project.unit_root 必填")
        if project.get("conventions", {}).get("stages") != STAGES:
            result.errors.append("项目阶段必须严格为 P0—P7")
        conventions = project.get("conventions", {})
        if conventions.get("artifact_statuses") != ["DRAFT", "REVIEW", "APPROVED", "FINAL", "SUPERSEDED"]:
            result.errors.append("artifact_statuses 必须与技能状态规范一致")
        if conventions.get("review_severities") != ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            result.errors.append("review_severities 必须为 CRITICAL/HIGH/MEDIUM/LOW")
        expected_ids = {"source": "SRC", "fact": "F", "character": "C", "event": "E",
                        "decision": "D", "clue": "CL", "evidence": "EV", "proof_task": "PF",
                        "scene": "S", "review": "R"}
        for key, expected in expected_ids.items():
            if conventions.get("id_prefixes", {}).get(key) != expected:
                result.errors.append(f"conventions.id_prefixes.{key} 必须为 {expected}")
        expected_narrative = {"question": "N", "hook": "H", "foreshadow": "FB",
                              "payoff": "P", "open_item": "O"}
        for key, expected in expected_narrative.items():
            if conventions.get("narrative_id_prefixes", {}).get(key) != expected:
                result.errors.append(f"conventions.narrative_id_prefixes.{key} 必须为 {expected}")
        unit_root = root / p.get("unit_root", "units")
        for directory in sorted(x for x in unit_root.iterdir() if x.is_dir()) if unit_root.exists() else []:
            config_file = directory / "unit-config.toml"
            if not config_file.is_file():
                result.warnings.append(f"单元缺少配置：{config_file.relative_to(root)}")
                continue
            u = load_toml(config_file)
            if u.get("schema_version") != 1:
                result.errors.append(f"{config_file.relative_to(root)} schema_version 必须为 1")
            current = u.get("workflow", {}).get("current_stage")
            if current not in STAGES:
                result.errors.append(f"{config_file.relative_to(root)} current_stage 必须为 P0—P7")
            for stage in STAGES:
                status = u.get("workflow", {}).get("stage_status", {}).get(stage)
                if status not in STAGE_STATUS:
                    result.errors.append(f"{config_file.relative_to(root)} 阶段状态非法：{stage}")
                # P5 has no unit-wide artifact or global approval; each chapter outline is approved individually.
                if stage == "P5":
                    continue
                approval = u.get("approval", {}).get(stage)
                if not approval or approval.get("status") not in APPROVAL_STATUS:
                    result.errors.append(f"{config_file.relative_to(root)} 缺少/非法审批记录：{stage}")
                artifact = approval.get("artifact") if approval else None
                if artifact and not (directory / artifact).exists():
                    result.warnings.append(f"{config_file.relative_to(root)} 审批引用文件不存在：{artifact}")
            for key, value in u.get("paths", {}).items():
                if not isinstance(value, str) or not value:
                    result.errors.append(f"{config_file.relative_to(root)} paths.{key} 必须为非空相对路径")
                elif not (directory / value).exists():
                    result.warnings.append(f"{config_file.relative_to(root)} 声明的路径尚不存在：{value}")
            fmt = u.get("unit", {}).get("format", {})
            for key in ("total_episodes", "episode_duration_minutes", "episode_max_scenes",
                        "episode_max_chars", "scene_max_chars"):
                value = fmt.get(key, 0)
                if value is not None and (not isinstance(value, (int, float)) or value < 0):
                    result.errors.append(f"{config_file.relative_to(root)} {key} 必须为非负数或 null")
                if key in {"episode_max_scenes", "episode_max_chars", "scene_max_chars"} and value is not None and not isinstance(value, int):
                    result.errors.append(f"{config_file.relative_to(root)} {key} 必须为整数")
    except (OSError, tomllib.TOMLDecodeError, ValueError) as exc:
        result.errors.append(f"配置解析/验证失败：{exc}")
    return result


def validate_stage(unit: str, stage: str, root: Path = ROOT) -> Result:
    result = Result(f"阶段 {stage} 验证")
    if stage not in STAGES:
        result.errors.append("必须指定 --stage P0—P7")
        return result
    try:
        base = unit_dir(unit, root)
        config = base / "unit-config.toml"
        if not config.is_file():
            result.errors.append("缺少 unit-config.toml")
            return result
        u = load_toml(config)
        required = {
            "P0": ["source/原案资料.md"], "P1": ["source/原案资料.md"],
            "P2": ["source/原案资料.md"], "P3": ["case/案件真实经过.md", "case/证据矩阵.md"],
            "P4": ["outline/故事纲要.md"],
            "P5": ["outline/分集纲要"],
            "P6": ["scripts"], "P7": ["reviews"],
        }[stage]
        for item in required:
            if not (base / item).exists():
                result.errors.append(f"{stage} 缺少产物：{item}")
        workflow = u.get("workflow", {})
        if stage != workflow.get("current_stage"):
            result.warnings.append(f"配置当前阶段为 {workflow.get('current_stage')}，本次验证 {stage}")
        if workflow.get("stage_status", {}).get(stage) in {"NOT_STARTED", "BLOCKED"}:
            result.errors.append("阶段状态不允许交付")
        if stage == "P6":
            result.warnings.append("P6 应逐集核对对应章节细纲已获作者确认；本阶段验证不替代单集审批")
        if stage == "P7" and u.get("approval", {}).get("P6", {}).get("status") not in {"REVIEW", "CONFIRMED"}:
            result.errors.append("P7 审查前，P6 剧本必须至少进入 REVIEW")
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        result.errors.append(str(exc))
    return result


def validate_evidence(unit: str, root: Path = ROOT) -> Result:
    result = Result("证据矩阵验证")
    try:
        source = read_text(unit_dir(unit, root) / "case/证据矩阵.md")
        lines = source.splitlines()
        declared: set[str] = set()
        rows_by_type: dict[str, list[list[str]]] = {"PF": [], "CL": [], "EV": []}
        for line in lines:
            match = re.match(r"^\|\s*((?:PF|CL|EV)\d{3,})\s*\|", line)
            if not match:
                continue
            identifier = match.group(1)
            if identifier in declared:
                result.errors.append(f"编号重复：{identifier}")
            declared.add(identifier)
            cells = split_markdown_row(line)
            prefix = re.match(r"^(PF|CL|EV)", identifier).group(1)
            rows_by_type[prefix].append(cells)

        if not rows_by_type["EV"]:
            result.errors.append("未找到 EV 条目")
        if not rows_by_type["PF"]:
            result.warnings.append("未建立独立 PF 待证明事实区；旧版案件证明任务表不能替代 PF 编号")
        if not rows_by_type["CL"]:
            result.warnings.append("未建立独立 CL 调查线索区；不得将调查方向直接当作已取得 EV")

        ev_header = next((line for line in lines if line.startswith("|") and "来源" in line and ("证明范围" in line or "不能单独证明" in line or "局限" in line)), "")
        if not ev_header:
            result.errors.append("EV 证据表缺少来源/取得过程或证明范围/局限字段")
        for cells in rows_by_type["PF"]:
            if len(cells) < 6:
                result.errors.append(f"{cells[0]} 待证明事实字段不足，需说明证明要求、关联材料和证据缺口")
        for cells in rows_by_type["CL"]:
            if len(cells) < 6:
                result.errors.append(f"{cells[0]} 调查线索字段不足，需说明来源、调查行动和关联命题")
        for cells in rows_by_type["EV"]:
            identifier = cells[0]
            if len(cells) < 6:
                result.errors.append(f"{identifier} 缺少来源、取得状态、证明范围或局限字段")
                continue
            if not cells[2] or not cells[4]:
                result.errors.append(f"{identifier} 必须填写来源/取得过程及证明边界/局限")
            if re.search(r"待设计|待查|待取得|PLANNED", cells[-1]):
                result.warnings.append(f"{identifier} 尚待取得/设计，不能视为已取得证据")

        # 检查矩阵中的 PF/CL/EV 交叉引用是否指向实际登记项。
        for line in lines:
            if not line.startswith("|"):
                continue
            match = re.match(r"^\|\s*((?:PF|CL|EV)\d{3,})\s*\|", line)
            if not match:
                continue
            identifier = match.group(1)
            for ref in re.findall(r"(?<![A-Z])(?:PF|CL|EV)\d{3,}", line):
                if ref != identifier and ref not in declared:
                    result.errors.append(f"{identifier} 引用了不存在的矩阵编号：{ref}")

        result.warnings.append("自动检查只验证 PF/CL/EV 编号、字段、引用和待取得状态；证据证明力、替代解释是否充分及结论是否越权仍须 P7 人工审查")
    except (OSError, ValueError) as exc:
        result.errors.append(str(exc))
    return result


def split_markdown_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def validate_narrative(unit: str, through_episode: str | None = None, root: Path = ROOT) -> Result:
    result = Result("叙事当前状态台账验证")
    current_match = re.fullmatch(r"EP0*(\d+)", (through_episode or "").upper())
    if through_episode and not current_match:
        result.errors.append("--through-episode 格式应为 EP001")
        return result
    try:
        base = unit_dir(unit, root)
        ledger = base / "tracking/叙事信息台账.md"
        if not ledger.is_file():
            result.warnings.append("未建立可选的跨集叙事当前状态台账；这不影响 P4/P5/P6 阶段交付")
            return result
        source = read_text(ledger)
        rows = [line for line in source.splitlines()
                if re.match(r"^\|\s*(?:N|H|FB|P|O)\d{3,}\s*\|", line)]
        seen: set[str] = set()
        declared: set[str] = set()
        parsed: list[list[str]] = []
        for line in rows:
            cells = split_markdown_row(line)
            if len(cells) < 9:
                result.errors.append(f"{cells[0] if cells else '叙事条目'} 字段不足，当前格式至少需要 9 列")
                continue
            identifier = cells[0]
            if identifier in seen:
                result.errors.append(f"叙事编号重复：{identifier}")
            seen.add(identifier)
            declared.add(identifier)
            status = cells[8]
            parsed.append(cells)
            if status not in NARRATIVE_STATUS:
                result.errors.append(f"{identifier} 状态非法：{status}")
            if status in {"DEFERRED", "DROPPED"} and not cells[5].strip():
                result.errors.append(f"{identifier} 状态为 {status}，下一步/原因字段不能为空")
            if status == "PAID_OFF" and not cells[6].strip():
                result.errors.append(f"{identifier} 标记 PAID_OFF，但未填写实际文本位置")
            if status in {"SEEDED", "ACTIVE", "PARTIAL"} and not cells[6].strip():
                result.errors.append(f"{identifier} 已标记 {status}，但未填写实际文本位置")
            for scene in re.findall(r"EP0*\d+-SC0*\d+", cells[6]):
                ep_match = re.match(r"EP0*(\d+)", scene)
                ep = f"EP{int(ep_match.group(1)):03d}"
                files = episode_files(base, "scripts", ep)
                if len(files) == 0:
                    result.errors.append(f"{identifier} 实际位置 {scene} 未找到对应剧本")
                    continue
                if len(files) > 1:
                    result.warnings.append(f"{identifier} 实际位置 {scene} 对应多个剧本版本，需人工确认引用版本")
                    continue
                content = read_text(files[0])
                if canonical_scene(scene) not in [canonical_scene(m.group(1)) for m in re.finditer(r"^#{2,3}\s+(EP\d+-SC\d+)", content, re.M)]:
                    result.errors.append(f"{identifier} 实际位置 {scene} 未在对应剧本中找到场次标题")
        if not rows:
            result.warnings.append("当前状态台账没有需要持续追踪的条目")
        for cells in parsed:
            for ref in re.findall(r"(?<![A-Z])(?:N|H|FB|P|O)\d{3,}", cells[7]):
                if ref not in declared:
                    result.errors.append(f"{cells[0]} 引用了不存在的叙事编号：{ref}")
        result.warnings.append("本验证只检查当前状态、编号和可定位场次；不要求保存版本日志，也不判断叙事效果")
    except (OSError, ValueError) as exc:
        result.errors.append(str(exc))
    return result

def canonical_scene(identifier: str) -> str:
    match = re.match(r"^EP0*(\d+)-SC0*(\d+)$", identifier)
    return f"EP{int(match.group(1)):03d}-SC{int(match.group(2)):03d}" if match else identifier


def episode_files(base: Path, folder: str, episode: str) -> list[Path]:
    directory = base / folder
    return sorted(p for p in directory.iterdir() if p.is_file() and p.name.startswith(episode + "-") and p.suffix == ".md") if directory.is_dir() else []


def preferred_version_file(paths: list[Path]) -> Path | None:
    """Choose the highest declared artifact version when old and draft versions coexist."""
    if not paths:
        return None

    def version_key(path: Path) -> tuple[int, ...]:
        content = read_text(path)
        match = re.search(r"^(?:version:\s*|-\s*版本：\s*)([0-9]+(?:\.[0-9]+)*)", content, re.M)
        if not match:
            return ()
        return tuple(int(part) for part in match.group(1).split("."))

    return max(paths, key=version_key)


def validate_episode(unit: str, episode: str, root: Path = ROOT) -> Result:
    result = Result(f"{episode} 单集结构验证")
    ep = episode.upper()
    if not re.fullmatch(r"EP\d{2,3}", ep):
        result.errors.append("--episode 格式应为 EP002")
        return result
    try:
        base = unit_dir(unit, root)
        scripts = episode_files(base, "scripts", ep)
        plans = episode_files(base, "outline/分集纲要", ep)
        if not scripts:
            result.errors.append(f"{ep} 缺少剧本")
        elif len(scripts) > 1:
            result.warnings.append(f"{ep} 存在多个剧本版本，按版本号最高者进行结构核对")
        if len(plans) != 1:
            result.errors.append(f"{ep} 分集纲要应有且仅有一份，实际 {len(plans)}")
        if len(plans) == 1:
            plan_status = document_status(read_text(plans[0]))
            if plan_status not in {"APPROVED", "FINAL"}:
                result.errors.append(ep + " 章节细纲状态为 " + str(plan_status or "未标记") + "，作者未确认不得进入正式剧本创作")
        if len(scripts) == 1 and len(plans) == 1:
            script, plan = read_text(scripts[0]), read_text(plans[0])
            scene_pattern = re.compile(r"^#{2,3}\s+(EP\d+-SC\d+)", re.M)
            # 正文仍按剧本场次标题统计；细纲只识别场次分段标记，不要求标题或编号。
            plan_scene_pattern = re.compile(
                r"^[ \\t]*(?:#{2,3}\\s+(EP\\d+-SC\\d+)|(?:\\*\\*)?(第[一二三四五六七八九十百零〇\\d]+场|场次[一二三四五六七八九十百零〇\\d]+)(?:\\*\\*)?\\s*[:：]?)\\s*$",
                re.M,
            )
            scenes = [canonical_scene(m.group(1)) for m in scene_pattern.finditer(script)]
            plan_matches = list(plan_scene_pattern.finditer(plan))
            planned = [canonical_scene(m.group(1)) for m in plan_matches if m.group(1)]
            if not scenes:
                result.errors.append("剧本无可识别场次标题")
            if len(set(scenes)) != len(scenes):
                result.errors.append("剧本场次编号重复")
            # P5 必须提供逐场规划；正文不要求逐场编号或场面边界与细纲机械一一对应。
            if not plan_matches:
                result.errors.append("分集纲要缺少清晰的逐场分段：每集必须明确规划 2—4 场")
            else:
                # 场次标题之后必须有实际规划内容；空标题或只有未填写的模板字段不能算作完成规划。
                for index, match in enumerate(plan_matches):
                    end = plan_matches[index + 1].start() if index + 1 < len(plan_matches) else len(plan)
                    scene_body = plan[match.end():end]
                    scene_body = re.sub(r"^\s*[-*]\s*\*\*[^*]+\*\*：\s*$", "", scene_body, flags=re.M)
                    scene_body = re.sub(r"^\s*[-*]\s*\*\*[^*]+\*\*:\s*$", "", scene_body, flags=re.M)
                    scene_body = re.sub(r"^\s*>.*$", "", scene_body, flags=re.M)
                    scene_body = re.sub(r"^\s*[-*]\s*$", "", scene_body, flags=re.M)
                    if not re.sub(r"[\s#>*_|：:—-]", "", scene_body):
                        scene_label = match.group(1) or match.group(2) or "该场"
                        result.errors.append(
                            f"{canonical_scene(scene_label)} 缺少具体剧情规划内容；"
                            "每场至少应说明实际事件或人物行动，不能只有分段标记/空白模板字段"
                        )
            config_path = base / "unit-config.toml"
            fmt = load_toml(config_path).get("unit", {}).get("format", {}) if config_path.is_file() else {}
            plan_min = fmt.get("episode_min_scenes", 2) or 2
            plan_max = fmt.get("episode_max_scenes", 4) or 4
            if len(plan_matches) and planned and len(set(planned)) != len(planned):
                result.errors.append("分集纲要场次编号重复")
            if plan_matches and len(plan_matches) < plan_min:
                result.errors.append(f"细纲规划场数低于项目下限：{len(plan_matches)} < {plan_min}")
            if plan_matches and len(plan_matches) > plan_max:
                result.errors.append(f"细纲规划场数超出项目上限：{len(plan_matches)} > {plan_max}")
            if plan_matches and scenes and len(plan_matches) != len(scenes):
                result.warnings.append(
                    f"正文实际场数（{len(scenes)}）与细纲规划场数（{len(plan_matches)}）不同；"
                    "需人工确认是否仍完整落实各场关键剧情与推进功能"
                )
            # 不比较细纲与正文的场次编号/边界；正文按自己的戏剧表达落实已确认的关键剧情。
            status_match = re.search(r"^status:\s*(\w+)", script, re.M) or re.search(r"^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)", script, re.M)
            status = status_match.group(1) if status_match else None
            if status not in {"DRAFT", "REVIEW", "APPROVED", "FINAL", "SUPERSEDED"}:
                result.errors.append(f"剧本状态缺失/非法：{status}")

            # 统计场景与正文负荷；只有项目明确配置的上限才构成硬失败。
            matches = list(scene_pattern.finditer(script))
            def count_chars(value: str) -> int:
                return len(re.sub(r"\s+", "", value))
            scene_counts = []
            for index, match in enumerate(matches):
                end = matches[index + 1].start() if index + 1 < len(matches) else len(script)
                block = script[match.start():end]
                lines = block.splitlines()
                # 场景头与人物表属于结构信息，不计入正文负荷。
                body = "\n".join(lines[2:]) if len(lines) > 2 and lines[1].startswith("人物：") else "\n".join(lines[1:])
                scene_counts.append((canonical_scene(match.group(1)), count_chars(body)))
            total_chars = sum(chars for _, chars in scene_counts)
            config_path = base / "unit-config.toml"
            fmt = load_toml(config_path).get("unit", {}).get("format", {}) if config_path.is_file() else {}
            min_scenes = fmt.get("episode_min_scenes", 0) or 0
            max_scenes = fmt.get("episode_max_scenes", 0) or 0
            max_chars = fmt.get("episode_max_chars", 0) or 0
            max_scene_chars = fmt.get("scene_max_chars", 0) or 0
            result.warnings.append(
                f"篇幅统计：{len(scene_counts)} 场，正文约 {total_chars} 字符；"
                + "；".join(f"{name} {chars} 字符" for name, chars in scene_counts)
            )
            if min_scenes and len(scene_counts) < min_scenes:
                result.errors.append(f"场数低于项目下限：{len(scene_counts)} < {min_scenes}")
            if max_scenes and len(scene_counts) > max_scenes:
                result.errors.append(f"场数超出项目上限：{len(scene_counts)} > {max_scenes}")
            if max_chars and total_chars > max_chars:
                result.errors.append(f"正文字符数超出项目上限：{total_chars} > {max_chars}")
            if max_scene_chars:
                for name, chars in scene_counts:
                    if chars > max_scene_chars:
                        result.errors.append(f"{name} 正文字符数超出单场上限：{chars} > {max_scene_chars}")
            else:
                for name, chars in scene_counts:
                    if chars > 1000:
                        result.warnings.append(f"{name} 超过 1000 字符，必须人工说明保留理由并复核压缩/拆分可能")
                    elif chars > 800:
                        result.warnings.append(f"{name} 超过 800 字符，建议人工复核是否存在重复功能或无变化往返")
    except (OSError, ValueError) as exc:
        result.errors.append(str(exc))
    return result


def validate_final(unit: str, episode: str, root: Path = ROOT) -> Result:
    result = Result(f"{episode.upper()} 定稿门禁")
    ep = episode.upper()
    try:
        base = unit_dir(unit, root)
        config = load_toml(base / "unit-config.toml")
        for path in ["project/project-config.toml", base / "unit-config.toml", base / "case/证据矩阵.md"]:
            check = Path(path) if isinstance(path, str) else path
            check = check if check.is_absolute() else root / check
            if not check.exists():
                result.errors.append(f"缺少定稿必需文件：{check}")
        
        scripts = episode_files(base, "scripts", ep)
        plans = episode_files(base, "outline/分集纲要", ep)
        if not scripts:
            result.errors.append("目标集缺少剧本")
        elif len(scripts) > 1:
            result.warnings.append("目标集存在多个剧本版本，按版本号最高者检查当前稿")
        if len(plans) != 1:
            result.errors.append(f"目标分集纲要应有且仅有一份，实际 {len(plans)}")
        if len(plans) == 1:
            plan_status = document_status(read_text(plans[0]))
            if plan_status not in {"APPROVED", "FINAL"}:
                result.errors.append(f"章节细纲状态为 {plan_status or '未标记'}，作者未批准不得定稿")
        if scripts:
            content = read_text(preferred_version_file(scripts))
            match = re.search(r"^status:\s*(\w+)", content, re.M) or re.search(r"^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)", content, re.M)
            status = match.group(1) if match else None
            if status not in {"APPROVED", "FINAL"}:
                result.errors.append(f"剧本状态为 {status or '未标记'}，作者未批准不得定稿")
        reviews = episode_files(base, "reviews", ep)
        if not reviews:
            result.warnings.append("未找到对应审查报告")
        for review in reviews:
            content = read_text(review)
            blocks = re.split(r"(?=^###\s+R\d+)", content, flags=re.M)
            for block in blocks:
                if re.search(r"(?:严重程度|等级)：\s*(?:CRITICAL|HIGH)", block):
                    issue = re.search(r"^###\s+(R\d+)", block, re.M)
                    label = issue.group(1) if issue else review.name
                    if re.search(r"状态：\s*(?:OPEN|UNRESOLVED|未关闭)", block):
                        result.errors.append(f"存在未关闭的 CRITICAL/HIGH 审查项：{label}")
                    elif not re.search(r"状态：", block):
                        result.warnings.append(f"历史审查项未结构化记录状态，需人工核对：{label}")
        result.warnings.append("自动验证不能判断证据证明力、历史准确性、人物动机与戏剧效果，仍需 P7 人工审查")
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        result.errors.append(str(exc))
    return result



def document_status(content: str) -> str | None:
    match = re.search(r"^status:\s*([A-Z_]+)\s*$", content, re.M)
    if not match:
        match = re.search(r"^-\s*状态：\s*(DRAFT|REVIEW|APPROVED|FINAL|SUPERSEDED)(?=$|[\s（(])", content, re.M)
    return match.group(1) if match else None


def validate_finalize(scope: str, unit: str = "001", episode: str | None = None,
                      artifact_path: str | None = None, root: Path = ROOT) -> Result:
    """范围化定稿预检；只读，不修改状态、不归档，也不代替作者批准。"""
    result = Result(f"{scope} 定稿预检")
    if scope not in {"artifact", "episode", "unit"}:
        result.errors.append("scope 必须为 artifact、episode 或 unit")
        return result
    try:
        base = unit_dir(unit, root)
        if scope == "artifact":
            if not artifact_path:
                result.errors.append("artifact 范围必须提供 --path")
                return result
            relative = Path(artifact_path)
            if relative.is_absolute() or ".." in relative.parts:
                result.errors.append("--path 必须是单元目录内的相对路径")
                return result
            target = (base / relative).resolve()
            if base.resolve() not in target.parents or not target.is_file():
                result.errors.append(f"目标产物不存在或越出单元目录：{artifact_path}")
                return result
            content = read_text(target)
            status = document_status(content)
            if status not in {"APPROVED", "FINAL"}:
                result.errors.append(f"目标产物状态为 {status or '未标记'}，需作者批准后方可定稿")
            if not re.search(r"^(?:upstream:\s*|上游依据：\s*)\S+", content, re.M):
                result.errors.append("目标产物缺少上游依据字段")
            result.warnings.append("需人工核对对应 P7 报告、叙事/证据台账及受影响下游文件；预检不会将状态改为 FINAL")
        elif scope == "episode":
            if not episode or not re.fullmatch(r"EP\d{2,3}", episode.upper()):
                result.errors.append("episode 范围必须提供格式为 EP002 的 --episode")
                return result
            ep = episode.upper()
            structural = validate_episode(unit, ep, root)
            result.errors.extend(structural.errors)
            result.warnings.extend(structural.warnings)
            scripts = episode_files(base, "scripts", ep)
            plans = episode_files(base, "outline/分集纲要", ep)
            for label, paths in (("剧本", scripts), ("分集纲要", plans)):
                selected = preferred_version_file(paths) if label == "剧本" else (paths[0] if len(paths) == 1 else None)
                if selected is not None:
                    status = document_status(read_text(selected))
                    if status not in {"APPROVED", "FINAL"}:
                        result.errors.append(f"{label}状态为 {status or '未标记'}，需作者批准")
            reviews = episode_files(base, "reviews", ep)
            if not reviews:
                result.errors.append("缺少本集 P7 审查报告")
            for review in reviews:
                content = read_text(review)
                blocks = re.split(r"(?=^###\s+R\d+)", content, flags=re.M)
                for block in blocks:
                    if re.search(r"(?:严重程度|等级)：\s*(?:CRITICAL|HIGH)", block):
                        issue = re.search(r"^###\s+(R\d+)", block, re.M)
                        label = issue.group(1) if issue else review.name
                        if re.search(r"状态：\s*(?:OPEN|UNRESOLVED|未关闭)", block):
                            result.errors.append(f"存在未关闭的 CRITICAL/HIGH 审查项：{label}")
                        elif not re.search(r"状态：", block):
                            result.warnings.append(f"审查项状态未结构化，需人工确认：{label}")
            result.warnings.append("核对本集 N/H/FB/P/O 与 PF/CL/EV；允许保留已登记的跨集未关闭事项，不要求本集强行回收")
            result.warnings.append("单集 FINAL 不代表 P6 全阶段或整个单元 FINAL；需作者明确批准")
        else:
            config = load_toml(base / "unit-config.toml")
            approvals = config.get("approval", {})
            for stage in (f"P{i}" for i in range(8) if i != 5):
                if approvals.get(stage, {}).get("status") != "CONFIRMED":
                    result.errors.append(f"{stage} 阶段尚未获作者确认，整个单元不能定稿")
            if config.get("unit", {}).get("status") != "FINAL":
                result.errors.append("unit-config.toml 中 unit.status 尚未标记 FINAL（须在作者批准后更新）")
            scripts = sorted((base / "scripts").glob("*.md")) if (base / "scripts").is_dir() else []
            if not scripts:
                result.errors.append("单元没有剧本文件")
            for script in scripts:
                status = document_status(read_text(script))
                if status != "FINAL":
                    result.errors.append(f"单元剧本未定稿：{script.relative_to(base)}（{status or '未标记'}）")
            result.warnings.append("需人工完成全单元故事因果、人物弧线、跨集连续性、N/H/FB/P/O 回收、PF/CL/EV 证明边界及同步清单核验")
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        result.errors.append(str(exc))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="历史案件剧本项目验证器（Python 标准库，无第三方依赖）")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("config", help="验证项目级与单元级 TOML 配置")
    stage = sub.add_parser("stage", help="验证阶段产物与阶段门禁")
    stage.add_argument("--unit", default="001")
    stage.add_argument("--stage", required=True)
    evidence = sub.add_parser("evidence", help="验证证据矩阵结构")
    evidence.add_argument("--unit", default="001")
    narrative = sub.add_parser("narrative", help="验证叙事信息台账")
    narrative.add_argument("--unit", default="001")
    narrative.add_argument("--through-episode")
    episode = sub.add_parser("episode", help="验证单集纲要与剧本结构")
    episode.add_argument("--unit", default="001")
    episode.add_argument("--episode", required=True)
    final = sub.add_parser("final", help="执行单集定稿门禁")
    final.add_argument("--unit", default="001")
    final.add_argument("--episode", required=True)
    finalize = sub.add_parser("finalize", help="执行范围化定稿预检（只读）")
    finalize.add_argument("--scope", choices=["artifact", "episode", "unit"], required=True)
    finalize.add_argument("--unit", default="001")
    finalize.add_argument("--episode")
    finalize.add_argument("--path")
    args = parser.parse_args()
    result = {
        "config": lambda: validate_config(),
        "stage": lambda: validate_stage(args.unit, args.stage),
        "evidence": lambda: validate_evidence(args.unit),
        "narrative": lambda: validate_narrative(args.unit, args.through_episode),
        "episode": lambda: validate_episode(args.unit, args.episode),
        "final": lambda: validate_final(args.unit, args.episode),
        "finalize": lambda: validate_finalize(args.scope, args.unit, args.episode, args.path),
    }[args.command]()
    return result.emit()


if __name__ == "__main__":
    raise SystemExit(main())
