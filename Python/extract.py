import sqlite3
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
    pay_low: int | None
    pay_high: int | None
    skills: list[SkillNeed]

RULES = Path("prompt.txt").read_text()

def extract(client, text):
    reply = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=4000,
        system=RULES,
        messages=[{"role": "user", "content": f"<posting>{text}</posting>"}],
        output_format=Posting,
    )
    return reply.parsed_output

def save(db, posting_id, result):
    with db:
        db.execute("DELETE FROM posting_skills WHERE posting_id = ? AND source = 'ai'",
                   (posting_id,))
        db.executemany("INSERT OR IGNORE INTO posting_skills VALUES (?, ?, 'ai', ?)",
                       [(posting_id, s.skill, s.need) for s in result.skills])

if __name__ == "__main__":
    db = sqlite3.connect("jobs.db")
    client = Anthropic()  # reads ANTHROPIC_API_KEY from your environment
    for (pid,) in db.execute("SELECT posting_id FROM postings WHERE split = 'tune'").fetchall():
        save(db, pid, extract(client, Path(f"text/{pid}.txt").read_text()))
