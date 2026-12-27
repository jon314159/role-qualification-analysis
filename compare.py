import argparse
import csv
import sqlite3
from contextlib import closing
from pathlib import Path


def compare(withhold=None):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("""
            CREATE TABLE reviews (
                candidate TEXT NOT NULL,
                role TEXT NOT NULL,
                before_reply TEXT NOT NULL CHECK (before_reply IN ('question', 'match', 'minimum unmet')),
                after_reply TEXT NOT NULL CHECK (after_reply IN ('match', 'gap', 'minimum unmet')),
                evidence TEXT NOT NULL,
                PRIMARY KEY (candidate, role)
            )
        """)
        with Path(__file__).with_name("examples.csv").open(encoding="utf-8", newline="") as source:
            db.executemany(
                "INSERT INTO reviews VALUES (:candidate, :role, :before_reply, :after_reply, :evidence)",
                csv.DictReader(source),
            )
        return db.execute("""
            WITH scenario AS (
                SELECT candidate, role, before_reply,
                       CASE WHEN candidate = :withhold THEN before_reply ELSE after_reply END AS outcome
                FROM reviews
            )
            SELECT candidate,
                   SUM(before_reply = 'match') AS initial_count,
                   SUM(outcome = 'match') AS revised_count,
                   GROUP_CONCAT(CASE WHEN outcome = 'match' AND before_reply <> 'match'
                                     THEN role END, ', ') AS additions
            FROM scenario
            GROUP BY candidate
            ORDER BY candidate
        """, {"withhold": withhold}).fetchall()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare three fictional shortlists before and after follow-up.")
    parser.add_argument("--withhold", choices=["Evan", "Luz", "Priya"], help="Leave out this person's reply.")
    args = parser.parse_args()
    print("Candidate  Before  After  New role")
    for name, before, after, added in compare(args.withhold):
        print(f"{name:<9}  {before:>6}  {after:>5}  {added or 'None'}")
