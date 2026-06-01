import tempfile
import unittest
from pathlib import Path

from klklllk2.cli import main


class CliTests(unittest.TestCase):
    def test_validate_command_passes_sample_inputs(self):
        code = main([
            "validate",
            "--input",
            str(Path("examples") / "sample_posts.csv"),
            "--topics",
            str(Path("examples") / "topics.toml"),
        ])
        self.assertEqual(code, 0)

    def test_analyze_command_writes_all_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main([
                "analyze",
                "--input",
                str(Path("examples") / "sample_posts.csv"),
                "--topics",
                str(Path("examples") / "topics.toml"),
                "--out",
                tmp,
            ])
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "report.json").exists())
            self.assertTrue((Path(tmp) / "report.md").exists())
            self.assertTrue((Path(tmp) / "review_queue.csv").exists())
            self.assertTrue((Path(tmp) / "account_profiles.csv").exists())

    def test_analyze_command_can_filter_to_relevant_accounts(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main([
                "analyze",
                "--input",
                str(Path("examples") / "sample_posts.csv"),
                "--topics",
                str(Path("examples") / "topics.toml"),
                "--account-db",
                str(Path("examples") / "accounts.csv"),
                "--focus-topic",
                "open_source_ai",
                "--relevant-only",
                "--min-topic-share",
                "0.6",
                "--out",
                tmp,
            ])
            self.assertEqual(code, 0)
            report_text = (Path(tmp) / "report.md").read_text(encoding="utf-8")
            self.assertIn("## Active Filter", report_text)
            self.assertIn("@maintainerlab", report_text)


if __name__ == "__main__":
    unittest.main()
