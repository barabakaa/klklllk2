import tempfile
import unittest
from pathlib import Path

from klklllk2.accounts import load_account_database, normalize_account


class AccountDatabaseTests(unittest.TestCase):
    def test_csv_account_database_is_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "accounts.csv"
            path.write_text(
                "handle,name,segment,topics,tier,description\n"
                "alice,Alice,maintainers,open_source_ai;release_quality,high,Maintainer notes\n",
                encoding="utf-8",
            )

            accounts = load_account_database(path)

        self.assertEqual(normalize_account("alice"), "@alice")
        self.assertIn("@alice", accounts)
        self.assertEqual(accounts["@alice"].display_name, "Alice")
        self.assertEqual(accounts["@alice"].expected_topics, ("open_source_ai", "release_quality"))
        self.assertEqual(accounts["@alice"].priority, "high")

    def test_json_account_database_accepts_topic_lists(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "accounts.json"
            path.write_text(
                '{"accounts":[{"account":"@datacare","topics":["platform_risk","privacy"]}]}',
                encoding="utf-8",
            )

            accounts = load_account_database(path)

        self.assertEqual(accounts["@datacare"].expected_topics, ("platform_risk", "privacy"))


if __name__ == "__main__":
    unittest.main()
