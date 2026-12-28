import argparse
import csv
import sqlite3
from contextlib import closing
from pathlib import Path


EXAMPLES = Path(__file__).with_name("examples.csv")
FIELDS = ("candidate", "role", "before_reply", "after_reply", "minimum_before", "minimum_after", "evidence")
CANDIDATES = (("Luz", "C03", "Q02"), ("Evan", "C04", "Q03"), ("Priya", "C05", "Q04"))
ROLES = (
    ("Employer Accounts", "U41", "2026-267"),
    ("Revenue and Enterprise Services", "J01", "2026-148-P"),
    ("Fiscal Policy and Planning", "U46", "DOE-041-26"),
)

SCHEMA = """
    PRAGMA foreign_keys = ON;
    CREATE TABLE candidates (
        candidate TEXT PRIMARY KEY NOT NULL, candidate_id TEXT UNIQUE NOT NULL, question_id TEXT UNIQUE NOT NULL
    );
    CREATE TABLE roles (
        role TEXT PRIMARY KEY NOT NULL, job_id TEXT UNIQUE NOT NULL, notice TEXT UNIQUE NOT NULL
    );
    CREATE TABLE reviews (
        candidate TEXT NOT NULL REFERENCES candidates(candidate),
        role TEXT NOT NULL REFERENCES roles(role),
        before_reply TEXT NOT NULL,
        after_reply TEXT NOT NULL,
        minimum_before TEXT NOT NULL,
        minimum_after TEXT NOT NULL,
        evidence TEXT NOT NULL CHECK (length(trim(evidence)) > 0),
        PRIMARY KEY (candidate, role),
        -- These are the transitions in this fixed demonstration. Other studies can allow removals.
        CHECK (
            (before_reply = 'match' AND after_reply = 'match'
                AND minimum_before = 'met' AND minimum_after = 'met')
            OR (before_reply = 'minimum unmet' AND after_reply = 'minimum unmet'
                AND minimum_before = 'unmet' AND minimum_after = 'unmet')
            OR (before_reply = 'question' AND minimum_before IN ('met', 'unknown') AND (
                (after_reply = 'match' AND minimum_after = 'met')
                OR (after_reply = 'gap' AND minimum_after = minimum_before)
            ))
        )
    );
"""

SCENARIO = """
    WITH scenario AS (
        SELECT candidate, candidate_id, role, job_id, notice,
               CASE WHEN before_reply = 'question' THEN question_id END AS question,
               minimum_before,
               CASE WHEN candidate = :withhold THEN minimum_before ELSE minimum_after END AS minimum_after,
               before_reply,
               CASE WHEN candidate = :withhold THEN before_reply ELSE after_reply END AS after_reply,
               CASE WHEN candidate = :withhold AND before_reply = 'question' THEN NULL ELSE evidence END AS evidence
        FROM reviews JOIN candidates USING (candidate) JOIN roles USING (role)
    )
"""
SUMMARY = """
    SELECT candidate,
           SUM(before_reply = 'match') AS initial_count,
           SUM(after_reply = 'match') AS revised_count,
           GROUP_CONCAT(CASE WHEN after_reply = 'match' AND before_reply <> 'match'
                             THEN role END, ', ') AS additions
    FROM (SELECT * FROM scenario ORDER BY candidate, role)
    GROUP BY candidate
    ORDER BY candidate
"""


def load_reviews(db, path):
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO candidates VALUES (?,?,?)", CANDIDATES)
    db.executemany("INSERT INTO roles VALUES (?,?,?)", ROLES)
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if tuple(next(rows, ())) != FIELDS:
            raise ValueError("Expected CSV header " + ", ".join(FIELDS))
        for row in rows:
            if len(row) != len(FIELDS) or any(not v or v != v.strip() or not v.isprintable() for v in row):
                raise ValueError(f"Missing, extra or invalid field on line {rows.line_num}")
            try:
                db.execute("INSERT INTO reviews VALUES (?,?,?,?,?,?,?)", row)
            except sqlite3.IntegrityError as exc:
                reason = str(exc).partition(":")[0]
                raise ValueError(f"Invalid review on line {rows.line_num} ({reason})") from exc
    missing = db.execute("""
        SELECT candidate, role FROM candidates CROSS JOIN roles
        EXCEPT SELECT candidate, role FROM reviews
    """).fetchone()
    if missing:
        raise ValueError(f"Missing review for {missing[0]} and {missing[1]}")


def compare(withhold=None, *, details=False, path=EXAMPLES):
    if withhold is not None and withhold not in {c[0] for c in CANDIDATES}:
        raise ValueError("Unknown candidate")
    with closing(sqlite3.connect(":memory:")) as db:
        load_reviews(db, path)
        if details:
            db.row_factory = sqlite3.Row
            query = "SELECT * FROM scenario ORDER BY candidate, role"
        else:
            query = SUMMARY
        return db.execute(SCENARIO + query, {"withhold": withhold}).fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Replay nine recorded judgments for three fictional candidates.")
    parser.add_argument("--withhold", choices=[c[0] for c in CANDIDATES], help="Leave out this person's reply.")
    parser.add_argument("--details", action="store_true", help="Show minimums, shortlist decisions and evidence.")
    args = parser.parse_args()
    try:
        results = compare(args.withhold, details=args.details)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        parser.error(str(exc))
    if args.details:
        for row in results:
            print(f"{row['candidate']} ({row['candidate_id']}) | {row['role']} ({row['job_id']}, {row['notice']})"
                  f" | {row['question'] or 'no question'}")
            print(f"  Minimums {row['minimum_before']} -> {row['minimum_after']}"
                  f" | Shortlist {row['before_reply']} -> {row['after_reply']}")
            print(" ", row["evidence"] or "Reply withheld.")
    else:
        print("Candidate  Before  After  New role")
        for name, before, after, added in results:
            print(f"{name:<9}  {before:>6}  {after:>5}  {added or 'None'}")
