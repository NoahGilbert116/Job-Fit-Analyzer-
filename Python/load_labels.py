import csv 
import sqlite3

db = sqlite3.connect("jobs.db")
db.execute("PRAGMA foreign_keys = ON") # reject skills/postings that don't exist

with open("labels.csv", newline = "", encoding = "utf-8-sig") as f:
    rows = list(csv.DictReader(f))

with db:
    db.execute("""DELETE FROM posting_skills WHERE source = 'me'""")
    db.executemany("""INSERT INTO posting_skills (posting_id, skill, source, need)
           VALUES (me)""",
           rows,
           )
print(db.execute("SELECT COUNT(*) from posting_skills").fetchone())