import sqlite3
import sys

def score(db, source, split):
    def pairs(src):
        return set(db.execute(
            """SELECT posting_id, skill FROM posting_skills
               JOIN postings USING (posting_id)
               WHERE source = ? AND split = ?""", (src, split)))
    truth, guess = pairs("me"), pairs(source)
    hits = len(truth & guess)
    precision = hits / len(guess) if guess else 0
    recall = hits / len(truth) if truth else 0
    total = precision + recall
    f1 = 2 * precision * recall / total if total else 0
    return precision, recall, f1

if __name__ == "__main__":
    db = sqlite3.connect("jobs.db")
    if len(sys.argv) > 1:
        split = sys.argv[1]
    else:
        split = "test"

    for source in ("keyword", "ai"):
        print(source, [round(x, 2) for x in score(db, source, split)])
