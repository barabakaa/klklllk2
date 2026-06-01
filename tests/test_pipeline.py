import tempfile
import unittest
from pathlib import Path

from klklllk2.accounts import load_account_database
from klklllk2.analysis import analyze_posts, select_relevant_accounts
from klklllk2.ingest import read_posts
from klklllk2.quality import validate_project_inputs
from klklllk2.report import write_reports
from klklllk2.topics import load_topics


class PipelineTests(unittest.TestCase):
    def test_sample_pipeline_writes_reports(self):
        posts = read_posts(Path("examples") / "sample_posts.csv")
        topics = load_topics(Path("examples") / "topics.toml")
        account_db = load_account_database(Path("examples") / "accounts.csv")
        report = analyze_posts(posts, topics, account_db=account_db, focus_topic="open_source_ai")

        self.assertEqual(report["source_posts"], 8)
        self.assertGreaterEqual(report["matched_posts"], 7)
        self.assertTrue(report["topics"])
        self.assertTrue(report["accounts"])
        self.assertTrue(report["account_profiles"])
        self.assertTrue(report["daily_trend"])
        self.assertEqual(report["account_database"]["loaded_accounts"], 7)
        self.assertIn("@maintainerlab", select_relevant_accounts(report, "open_source_ai", min_topic_share=0.6))

        with tempfile.TemporaryDirectory() as tmp:
            json_path, markdown_path, csv_path, accounts_csv_path = write_reports(report, tmp)
            self.assertTrue(json_path.exists())
            self.assertTrue(markdown_path.exists())
            self.assertTrue(csv_path.exists())
            self.assertTrue(accounts_csv_path.exists())
            self.assertIn("Sentiment Report", markdown_path.read_text(encoding="utf-8"))
            self.assertIn("topic,account", csv_path.read_text(encoding="utf-8"))
            self.assertIn("account,display_name", accounts_csv_path.read_text(encoding="utf-8"))

    def test_sample_inputs_pass_validation(self):
        posts = read_posts(Path("examples") / "sample_posts.csv")
        topics = load_topics(Path("examples") / "topics.toml")
        result = validate_project_inputs(posts, topics)

        self.assertTrue(result["ok"])
        self.assertEqual(result["post_count"], 8)
        self.assertEqual(result["topic_count"], 3)


if __name__ == "__main__":
    unittest.main()
