"""Load postings.csv into jobs.db. Safe to rerun; it keeps pay and years already saved."""
import csv
import sqlite3

db = sqlite3.connect("jobs.db")
with open("postings.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

with db:
    db.executemany(
        """INSERT INTO postings (posting_id, company, title, url, job_family, split)
           VALUES (:posting_id, :company, :title, :url, :job_family, :split)
           ON CONFLICT (posting_id) DO UPDATE SET company = excluded.company,
             title = excluded.title, url = excluded.url,
             job_family = excluded.job_family, split = excluded.split""",
        rows,
    )

for split, n in db.execute("SELECT split, COUNT(*) FROM postings GROUP BY split"):
    print(split, n)
db.close()
