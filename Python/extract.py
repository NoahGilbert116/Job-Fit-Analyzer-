import sqlite3
import sys
from pathlib import Path
from typing import Literal
from anthropic import Anthropic
from pydantic import BaseModel


SKILLS = ("SQL", "Python", "R", "Excel", "Statistics", "Machine learning",
          "Forecasting", "A/B testing", "LLMs", "AI agents", "AI coding tools",
          "Dashboards", "Data visualization", "Tableau", "Power BI",
          "Data cleaning", "Data pipelines", "Data modeling", "Git", "APIs")

class SkillNeed(BaseModel):
    skill: Literal[SKILLS]
    need: Literal["required", "preferred"]
    evidence: str

class Posting(BaseModel):
    min_years: int | None
    entry_level: bool
    pay_low: int | None
    pay_high: int | None
    skills: list[SkillNeed]

RULES = Path("prompt.txt").read_text()

def extract(client, text):
    reply = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=10000,
        system=RULES,
        messages=[{"role": "user", "content": f"<posting>{text}</posting>"}],
        output_format=Posting,
    )
    if reply.stop_reason != "end_turn":
        raise RuntimeError(f"Reply didn't finish properly: {reply.stop_reason}")
    return reply.parsed_output

def save(db, posting_id, result):
    # Claude may list a skill twice (e.g. once preferred, once required).
    # Keep one entry per skill; "required" wins, matching labeling rule 4.
    needs = {}
    for s in result.skills:
        if needs.get(s.skill) != "required":
            needs[s.skill] = s.need

    with db:
        db.execute("DELETE FROM posting_skills WHERE posting_id = ? AND source = 'ai'",
                   (posting_id,))
        # Plain INSERT (not OR IGNORE): after the dedupe above, a duplicate here is a real bug and should error.
        db.executemany("INSERT INTO posting_skills VALUES (?, ?, 'ai', ?)",
                       [(posting_id, skill, need) for skill, need in needs.items()])
        db.execute("UPDATE postings SET min_years = ?, entry_level = ?, pay_low = ?, pay_high = ? WHERE posting_id = ?",
                   (result.min_years, int(result.entry_level), result.pay_low, result.pay_high, posting_id))

    # Keep Claude's full answer, including each skill's evidence quote, so mistakes
    # can be explained on days 3-4 without paying to rerun the API.
    Path("ai_results").mkdir(exist_ok=True)
    Path(f"ai_results/{posting_id}.json").write_text(result.model_dump_json(indent=2))

if __name__ == "__main__":
    db = sqlite3.connect("jobs.db")
    if len(sys.argv) > 1:
        ids = [int(sys.argv[1])]
    else:
        ids = [pid for (pid,) in db.execute("SELECT posting_id FROM postings WHERE split = 'tune'").fetchall()]
    
    for pid in ids:
        row = db.execute("SELECT split FROM postings WHERE posting_id = ?", (pid,)).fetchone()
        if row is None or row[0] != "tune":
            sys.exit(f"Posting {pid} is not a tune posting. Stopping.")
    client = Anthropic()  # uses your ant login or ANTHROPIC_API_KEY.
    for pid in ids:
        save(db, pid, extract(client, Path(f"text/{pid}.txt").read_text()))
        print("saved", pid)
