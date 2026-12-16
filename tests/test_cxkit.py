import csv
import tempfile
import unittest
from pathlib import Path

from cxkit import yamllite
from cxkit.cli import DEMO_BAD, DEMO_GOOD, DEMO_PROJECT
from cxkit.itp import write_evidence, write_itp
from cxkit.lint import lint


class YamlTest(unittest.TestCase):
    def test_demo_project_parses(self):
        data = yamllite.loads(DEMO_PROJECT)
        self.assertEqual(data["project"], "ADO Genişleme — AKM/FKM")
        self.assertEqual(len(data["disciplines"]), 2)
        self.assertEqual(len(data["disciplines"][0]["items"]), 2)
        self.assertEqual(data["disciplines"][0]["items"][0]["point"], "hold")


class ItpTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_itp_outputs(self):
        md, html_path = write_itp(yamllite.loads(DEMO_PROJECT), self.dir)
        text = md.read_text(encoding="utf-8")
        self.assertIn("E-01", text)
        self.assertIn("HOLD", text)
        self.assertIn("Kabul kriteri", text)
        self.assertIn("E-02", html_path.read_text(encoding="utf-8"))

    def test_missing_acceptance_rejected(self):
        bad = {"disciplines": [{"name": "X", "items": [{"id": "X-1", "activity": "a"}]}]}
        with self.assertRaises(ValueError):
            write_itp(bad, self.dir)

    def test_evidence_csv(self):
        path = write_evidence(yamllite.loads(DEMO_PROJECT), self.dir)
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["durum"], "bekliyor")


class LintTest(unittest.TestCase):
    def test_good_mop_clean(self):
        self.assertEqual(lint(DEMO_GOOD), [])

    def test_bad_mop_flags_rollback_and_owner(self):
        rules = {f.rule for f in lint(DEMO_BAD)}
        self.assertIn("rollback", rules)
        self.assertIn("adim-sahibi", rules)
        self.assertTrue(any(f.severity == "high" for f in lint(DEMO_BAD)))

    def test_todo_is_high(self):
        rules = {f.rule: f for f in lint("# MOP\n\n## Adımlar\n1. x (@a)\n\n## Doğrulama\nTBD\n\n## Geri dönüş\n- a\n- b\n- c\n")}
        self.assertIn("bosluk", rules)
        self.assertEqual(rules["bosluk"].severity, "high")


if __name__ == "__main__":
    unittest.main()
