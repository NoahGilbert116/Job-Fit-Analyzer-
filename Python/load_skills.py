"""Load skills.csv into jobs.db. Safe to rerun whenever you change a rating."""
import csv
import sqlite3
from pathlib import Path

db = sqlite3.connect("jobs.db")

# Create the tables the first time only
if not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'skills'").fetchone():
    db.executescript(Path("schema.sql").read_text())

# utf-8-sig also handles files saved from Excel
with open("skills.csv", newline="", encoding="utf-8-sig") as f:
    rows = [(r["skill"].strip(), float(r["my_level"])) for r in csv.DictReader(f)]

with db:  # saves everything, or nothing if a row is invalid
    db.executemany(
        """INSERT INTO skills (skill, my_level) VALUES (?, ?)
           ON CONFLICT (skill) DO UPDATE SET my_level = excluded.my_level""",
        rows,
    )

for skill, level in db.execute("SELECT skill, my_level FROM skills ORDER BY my_level DESC, skill"):
    print(f"{level:>4}  {skill}")
print(db.execute("SELECT COUNT(*) FROM skills").fetchone()[0], "skills loaded")
db.close()
