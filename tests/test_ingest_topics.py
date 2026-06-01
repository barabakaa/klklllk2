import tempfile
import textwrap
import unittest
from pathlib import Path

from klklllk2.ingest import read_posts
from klklllk2.topics import load_topics, match_topic


class IngestTopicTests(unittest.TestCase):
    def test_csv_aliases_are_normalized(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "posts.csv"
            path.write_text(
                "tweet_id,handle,timestamp,full_text,link\n"
                "42,alice,2026-05-01T00:00:00Z,Open source release notes,https://example.invalid\n",
                encoding="utf-8",
            )
            posts = read_posts(path)

        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].id, "42")
        self.assertEqual(posts[0].account, "@alice")
        self.assertIn("release", posts[0].text)

    def test_topic_loading_and_matching(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "topics.toml"
            path.write_text(
                textwrap.dedent(
                    """
                    [topic.release_quality]
                    keywords = ["release", "CI"]
                    """
                ),
                encoding="utf-8",
            )
            topics = load_topics(path)

        self.assertEqual(topics[0].name, "release_quality")
        matches = match_topic(
            read_posts(Path("examples") / "sample_posts.csv")[3],
            topics[0],
        )
        self.assertIn("release", matches)


if __name__ == "__main__":
    unittest.main()

