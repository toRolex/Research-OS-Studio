#!/usr/bin/env python3
"""#43：paper-writing 单路由与专业资源级联。期望值是本文件字面量，不从 checker 常量回读。"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PLAYBOOK = "skills/general/research-os/playbooks/paper-writing.md"
ROW = {"路线": "paper-writing", "变体": "—", "只读约束": "no", "playbook": "[paper-writing](playbooks/paper-writing.md)"}
REQUIRED = (
    "skills/writing-cycle/paper-writing/SKILL.md",
    "skills/writing-cycle/paper-writing/references/composition-map.md",
    "skills/writing-cycle/paper-writing/references/standards.md",
)
DOMAIN_RESOURCES = {
    "ml": (
        "skills/writing-cycle/paper-writing/references/ml-ai-standards.md",
        "skills/writing-cycle/paper-writing/references/ml-experiment-reporting.md",
        "skills/writing-cycle/paper-writing/references/ml-reviewer-expectations.md",
        "skills/writing-cycle/paper-writing/references/ml-venue-checklists.md",
        "skills/writing-cycle/paper-writing/templates/ml-writing-report.md",
        "skills/writing-cycle/paper-writing/references/sources.md",
        "skills/writing-cycle/paper-writing/LICENSE-ML.txt",
    ),
    "systems": (
        "skills/writing-cycle/paper-writing/references/systems-standards.md",
        "skills/writing-cycle/paper-writing/references/systems-writing-methods.md",
        "skills/writing-cycle/paper-writing/references/systems-evaluation-methods.md",
        "skills/writing-cycle/paper-writing/references/systems-checklist.md",
        "skills/writing-cycle/paper-writing/references/systems-venue-and-reviewer.md",
        "skills/writing-cycle/paper-writing/templates/systems-paper-writing-report.md",
        "skills/writing-cycle/paper-writing/references/sources.md",
        "skills/writing-cycle/paper-writing/LICENSE-ARIS.txt",
        "skills/writing-cycle/paper-writing/LICENSE-Orchestra.txt",
    ),
}
DOMAIN_TARGETS = tuple(
    dict.fromkeys(path for variant in ("ml", "systems") for path in DOMAIN_RESOURCES[variant])
)
STANDARDS_TEXT = (
    "# Standards\n\n"
    "| Domain | Reference |\n|---|---|\n"
    "| ML / AI | [ML/AI standards](ml-ai-standards.md); [experiment reporting](ml-experiment-reporting.md); "
    "[reviewer expectations](ml-reviewer-expectations.md); [venue checklist](ml-venue-checklists.md); "
    "[report template](../templates/ml-writing-report.md) |\n"
    "| Systems | [Systems standards](systems-standards.md); [writing methods](systems-writing-methods.md); "
    "[evaluation](systems-evaluation-methods.md); [checklist](systems-checklist.md); "
    "[venue/reviewer](systems-venue-and-reviewer.md); [report template](../templates/systems-paper-writing-report.md) |\n"
    "\n[Sources and licenses](sources.md)\n"
)


def load():
    path = ROOT / "scripts" / "check-skills.py"
    spec = importlib.util.spec_from_file_location("check_skills_ticket43", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load check-skills.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def touch_tree(root: Path) -> None:
    for path in (*REQUIRED, *DOMAIN_TARGETS, PLAYBOOK):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        if path == PLAYBOOK:
            content = "\n".join(f"读 `{relative}` 全文。" for relative in REQUIRED)
        elif path.endswith("references/standards.md"):
            content = STANDARDS_TEXT
        elif path.endswith("references/sources.md"):
            content = "../LICENSE-ML.txt ../LICENSE-ARIS.txt ../LICENSE-Orchestra.txt\n"
        else:
            content = "leaf\n"
        target.write_text(content, encoding="utf-8")


class PaperWritingRoutes(unittest.TestCase):
    def test_repo_routes_once_and_reaches_both_domain_branches(self):
        mod = load()
        text = (ROOT / "skills/general/research-os/SKILL.md").read_text(encoding="utf-8")
        rows, errors = mod.parse_route_table(text)
        self.assertEqual(errors, [])
        self.assertEqual(mod.paper_writing_route_problems(rows, ROOT), [])
        writing = [row for row in rows if row["路线"] == "paper-writing"]
        self.assertEqual([{key: row[key] for key in ROW} for row in writing], [ROW])
        self.assertEqual(list((ROOT / PLAYBOOK).parent.glob("paper-writing-*.md")), [])

    def test_duplicate_route_fails(self):
        self.assertTrue(load().paper_writing_route_problems([ROW, {**ROW, "变体": "ml"}], ROOT))

    def test_required_resources_remain_reachable(self):
        mod = load()
        for missing in (REQUIRED[0], REQUIRED[1], DOMAIN_TARGETS[0]):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                touch_tree(root)
                self.assertEqual(mod.paper_writing_route_problems([ROW], root), [])
                (root / missing).unlink()
                self.assertIn(Path(missing).name, "\n".join(mod.paper_writing_route_problems([ROW], root)))

    def test_professional_standard_pointer_must_be_reachable(self):
        mod = load()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            touch_tree(root)
            standards = root / REQUIRED[2]
            standards.write_text(
                STANDARDS_TEXT.replace("[ML/AI standards](ml-ai-standards.md)", "ML/AI standards"),
                encoding="utf-8",
            )
            problems = mod.paper_writing_route_problems([ROW], root)
            self.assertTrue(any("ml-ai-standards.md" in item for item in problems))

    def test_domain_standards_ship_inside_the_unified_skill(self):
        for variant, resources in DOMAIN_RESOURCES.items():
            with self.subTest(variant=variant):
                for path in resources:
                    self.assertTrue((ROOT / path).is_file(), path)

    def test_professional_resources_and_licenses_have_one_owner(self):
        for path in DOMAIN_TARGETS:
            self.assertTrue((ROOT / path).is_file(), path)
        for name in ("ml-paper-writing", "systems-paper-writing"):
            self.assertFalse((ROOT / "skills/writing-cycle" / name / "SKILL.md").exists(), name)


if __name__ == "__main__":
    unittest.main()
