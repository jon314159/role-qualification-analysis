import unittest

from compare import compare


class ShortlistTests(unittest.TestCase):
    def test_published_examples(self):
        self.assertEqual(compare(), [
            ("Evan", 0, 0, None),
            ("Luz", 1, 2, "Employer Accounts"),
            ("Priya", 1, 2, "Revenue and Enterprise Services"),
        ])

    def test_withholding_one_reply_preserves_every_other_review(self):
        original = compare()
        for withheld in ("Luz", "Priya", "Evan"):
            with self.subTest(withheld=withheld):
                expected = [
                    (name, before, before, None) if name == withheld else (name, before, after, added)
                    for name, before, after, added in original
                ]
                self.assertEqual(compare(withheld), expected)


if __name__ == "__main__":
    unittest.main()
