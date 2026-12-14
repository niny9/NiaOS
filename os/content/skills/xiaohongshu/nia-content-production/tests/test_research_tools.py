import doctest
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "scripts")]

import control
import copy_review
import decision_cost
import replay_evidence
import research_desk
import skill_registry


class ProviderTests(unittest.TestCase):
    def test_namespace_isolation(self):
        registry = skill_registry.load_registry(ROOT / "skill-registry.json")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            generic = root / "export/SKILL.md"
            generic.parent.mkdir()
            generic.touch()
            def resolve():
                return skill_registry.resolve_skill(registry, "chatcut:export", ROOT, [root])["resolved_path"]
            self.assertIsNone(resolve())
            for version in ("1.9", "1.10"):
                doc = root / "chatcut-inc/chatcut" / version / "skills/export/SKILL.md"
                doc.parent.mkdir(parents=True)
                doc.touch()
            self.assertEqual(resolve(), str(doc.resolve()))
            with patch.object(Path, "home", return_value=root):
                rows = skill_registry.provider_audit(registry, ROOT)
                self.assertTrue(rows)
                self.assertFalse(any(x["runtime_verified"] for x in rows))
                self.assertFalse(any(x["entry_found"] for x in rows))
                self.assertEqual(control.DependencyInventory().discover_skill("chatcut")["discovered"], "no")


class EditorialTests(unittest.TestCase):
    def test_fence_and_quotes(self):
        text = '「保证100%」\n~~~python\n保证100%\n~~~\n保证100%\n> 保证100%'
        self.assertEqual([r["line"] for r in copy_review.inspect_copy(text)], [5])

    def test_comparison(self):
        example = replay_evidence.cost_case()
        self.assertEqual(example["a"]["accuracy"], example["b"]["accuracy"])
        self.assertEqual(example["expensive_miss"], (100, 10))
        self.assertEqual(example["expensive_false_alarm"], (10, 100))
        for cost in (True, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                decision_cost.compare(example["a"], example["b"], cost, 1)
        with self.assertRaises(ValueError):
            decision_cost.compare(example["a"], dict(example["b"], tn=0), 1, 2)

    def test_patch_replay(self):
        result = replay_evidence.handoff_case()
        self.assertTrue(result["first"]["missing"])
        self.assertEqual(result["second"]["output"], "7")

    def test_wrong_origin_and_changed_input(self):
        item = dict(column="build", post={}, case={}, anchor="snippet",
                    research=dict(sources=[dict(url="https://example.org/")]))
        item["version"] = research_desk.digest([{}, {}, item["research"]])[:16]
        selected = dict(source_url="https://example.org/", payload=dict(body="changed"))
        with self.assertRaisesRegex(ValueError, "source_changed"):
            research_desk.bind(item, selected, "notes")
        with self.assertRaisesRegex(ValueError, "source_passage_changed"):
            research_desk.bind(item, selected, "build")
        item["post"]["body"] = "edited"
        with self.assertRaisesRegex(ValueError, "digest_changed"):
            research_desk.bind(item, selected, "build")

    def test_doctests(self):
        for module in (copy_review, decision_cost):
            self.assertEqual(doctest.testmod(module).failed, 0)
