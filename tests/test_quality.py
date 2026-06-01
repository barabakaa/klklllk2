import unittest

from klklllk2.models import Post, Topic
from klklllk2.quality import validate_project_inputs


class QualityTests(unittest.TestCase):
    def test_validation_reports_data_quality_warnings(self):
        posts = [
            Post(id="1", account="unknown", text="hello", created_at="not-a-date"),
            Post(id="1", account="@alice", text="hello again"),
        ]
        topics = [
            Topic(name="first", keywords=("a", "release")),
            Topic(name="second", keywords=("release",)),
        ]

        result = validate_project_inputs(posts, topics)

        self.assertFalse(result["ok"])
        warning_text = "\n".join(result["warnings"])
        self.assertIn("Duplicate post ids", warning_text)
        self.assertIn("no account", warning_text)
        self.assertIn("non-ISO", warning_text)
        self.assertIn("Very short", warning_text)
        self.assertIn("Duplicate keywords", warning_text)


if __name__ == "__main__":
    unittest.main()
