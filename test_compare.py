import csv
import tempfile
import unittest
from pathlib import Path

from compare import EXAMPLES, compare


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

    def test_all_nine_reviews_include_minimums_and_nonmatches(self):
        rows = compare(details=True)
        self.assertEqual(len(rows), 9)
        actual = {
            (r["candidate_id"], r["job_id"]): (r["question"], r["minimum_before"], r["minimum_after"],
                                                r["before_reply"], r["after_reply"])
            for r in rows
        }
        self.assertEqual(actual, {
            ("C03", "U41"): ("Q02", "unknown", "met", "question", "match"),
            ("C03", "U46"): ("Q02", "unknown", "unknown", "question", "gap"),
            ("C03", "J01"): (None, "met", "met", "match", "match"),
            ("C04", "U41"): ("Q03", "unknown", "unknown", "question", "gap"),
            ("C04", "U46"): ("Q03", "unknown", "unknown", "question", "gap"),
            ("C04", "J01"): (None, "unmet", "unmet", "minimum unmet", "minimum unmet"),
            ("C05", "U41"): (None, "met", "met", "match", "match"),
            ("C05", "U46"): ("Q04", "met", "met", "question", "gap"),
            ("C05", "J01"): ("Q04", "met", "met", "question", "match"),
        })

    def test_withholding_reverts_both_questions_even_when_the_count_is_zero(self):
        for name in ("Evan", "Luz", "Priya"):
            with self.subTest(name=name):
                expected = [dict(r) for r in compare(details=True)]
                for r in expected:
                    if r["candidate"] == name and r["question"]:
                        r.update(minimum_after=r["minimum_before"], after_reply="question", evidence=None)
                self.assertEqual([dict(r) for r in compare(name, details=True)], expected)

    def test_unknown_withhold_fails(self):
        with self.assertRaisesRegex(ValueError, "Unknown candidate"):
            compare("LuZ")


class InputTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "examples.csv"
        with EXAMPLES.open(encoding="utf-8", newline="") as source:
            self.header, *self.rows = csv.reader(source)

    def replay(self, header, rows):
        with self.path.open("w", encoding="utf-8", newline="") as dest:
            csv.writer(dest).writerows([header, *rows])
        return compare(path=self.path, details=True)

    def test_input_order_does_not_change_results(self):
        self.assertEqual(self.replay(self.header, self.rows[::-1]), compare(details=True))

    def test_duplicate_or_missing_nonmatch_fails_even_if_totals_would_agree(self):
        gap = next(row for row in self.rows if row[0] == "Evan" and row[3] == "gap")
        with self.assertRaisesRegex(ValueError, "Missing review"):
            self.replay(self.header, [row for row in self.rows if row != gap])
        with self.assertRaisesRegex(ValueError, "Invalid review"):
            self.replay(self.header, self.rows + [gap])

    def test_csv_structure_and_blank_evidence(self):
        first, *others = self.rows
        for header in (self.header + ["role"], self.header[:-1] + ["notes"], self.header[::-1]):
            with self.subTest(header=header), self.assertRaisesRegex(ValueError, "header"):
                self.replay(header, self.rows)
        for bad in (first[:-1], first + ["extra"], first[:-1] + [""], first[:-1] + [" \t "], []):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "line 2"):
                self.replay(self.header, [bad, *others])

    def test_reject_unknown_keys_and_inconsistent_judgments(self):
        for field, value in (("candidate", "Other"), ("candidate", ""), ("role", "Analyst"),
                             ("before_reply", "minimum unmet"), ("after_reply", "typo"),
                             ("minimum_after", "unknown")):
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, "line "):
                rows = [row.copy() for row in self.rows]
                added = next(row for row in rows if row[2:4] == ["question", "match"])
                added[self.header.index(field)] = value
                self.replay(self.header, rows)

    def test_existing_match_cannot_disappear_in_this_replay(self):
        matched = next(row for row in self.rows if row[2] == "match")
        matched[3] = "gap"
        with self.assertRaisesRegex(ValueError, "Invalid review"):
            self.replay(self.header, self.rows)


if __name__ == "__main__":
    unittest.main()
