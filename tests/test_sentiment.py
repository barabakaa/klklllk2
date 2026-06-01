import unittest

from klklllk2.sentiment import score_text


class SentimentTests(unittest.TestCase):
    def test_positive_text(self):
        result = score_text("Great docs and reliable tests are very helpful!")
        self.assertEqual(result.label, "positive")
        self.assertGreater(result.score, 0.2)
        self.assertIn("great", result.positive_hits)

    def test_negative_text(self):
        result = score_text("The release failed because of a nasty regression.")
        self.assertEqual(result.label, "negative")
        self.assertLess(result.score, -0.2)
        self.assertIn("failed", result.negative_hits)

    def test_negation_flips_sentiment(self):
        result = score_text("This is not bad and not broken.")
        self.assertEqual(result.label, "positive")


if __name__ == "__main__":
    unittest.main()

