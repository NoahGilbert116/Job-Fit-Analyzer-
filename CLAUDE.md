# Job-fit analyzer

Reads a job posting, uses an LLM to extract skills, pay and experience level, stores them in SQLite, scores how well they match my skills, and shows the results in Tableau. The centerpiece is an accuracy test against postings I labeled by hand.

## How it fits together
1. `text/<posting_id>.txt` holds each posting's text (gitignored)
2. `extract.py` sends it to Claude Haiku 5.5 with the rules in `prompt.txt` and gets a fixed format back
3. Results go into `jobs.db` (SQLite, gitignored; tables in `schema.sql`)
4. `evaluate.py` compares the `ai` and `keyword` results with my labels, source `me`
5. `fit.sql` scores fit: required skills weigh 2, preferred weigh 1, each times my level / 3
6. Results are exported to CSV for Tableau Desktop Public Edition, whose data sources don't include SQLite

## Fixed skill list (do not change; labels depend on it)
SQL, Python, R, Excel, Statistics, Machine learning, Forecasting, A/B testing, LLMs, AI agents, AI coding tools, Dashboards, Data visualization, Tableau, Power BI, Data cleaning, Data pipelines, Data modeling, Git, APIs

## Labeling rules (the same for me, the AI prompt and the keyword search)
1. Mark a skill only if the posting says it. Don't infer it from the title.
2. Different names for one skill count as that skill (MySQL and Postgres are SQL).
3. Requirements and job duties are `required`.
4. "Preferred", "nice to have" and "a plus" are `preferred`. If both apply, use `required`.
5. "Tableau, Power BI or similar" counts for each named tool.
6. Record how unclear cases were decided and stay consistent.

## Rules that protect the accuracy test
- Postings 1-10 are `tune`, for improving the prompt. Postings 11-30 are `test`.
- Do not run the AI or the keyword search on `test` postings until day 4, when the prompt is final and committed. Never change the prompt because of test results.
- I write the labels. Never suggest, fill in, check or correct them, and don't tell me which skills a posting contains before I finish labeling.
- Report results as they are, even if the keyword search wins.

## Safety
- Never put an API key in code or a commit. It comes from the ANTHROPIC_API_KEY environment variable.
- Keep `.env`, `jobs.db`, `text/` and `CLAUDE.local.md` in `.gitignore`. Check `git status` before each commit.
- Link to postings; don't publish their full text.
- Ask before anything that calls the paid API on more than one posting.

## Plan
| Day | Work | Done when |
| --- | --- | --- |
| 1 | Set up; save 30 postings; label all 30 in a CSV (`posting_id,skill,need`) and load as source `me` | SQL returns labels for all 30 |
| 2 | API key and spending limit; write `prompt.txt`; run the 10 `tune` postings | All 10 have AI skills saved |
| 3 | Sort disagreements by type; at most 3 prompt changes; write the keyword search | Prompt final and committed |
| 4 | Run both methods once on the 20 `test` postings; precision, recall, F1 overall and for the 8 commonest skills; required/preferred agreement; 3 mistakes explained | Results table filled in |
| 5 | Run and hand-check `fit.sql`; write 5 SQL queries; export CSVs | 5 saved `.sql` files and exports |
| 6 | One-page Tableau Public dashboard: skill demand by my level, postings by fit, pay by job type | Public link works in a private window |
| 7 | README; test setup in a fresh folder; resume line | README stands on its own |

If time runs short, cut SQL queries 4-5, then the pay chart, then per-skill accuracy. Keep the labels, the accuracy test and the README.

Five SQL questions: most requested skills by job type; skills in the highest-paid postings; my 10 best-fitting postings; the skill that would raise my average fit most at level 2; skills most often requested together.

## Commands
Run from the project folder. On this Mac the command is `python3`, not `python`.
- `python3 Python/load_skills.py` loads or updates my ratings from `skills.csv`
- `python3 Python/load_postings.py` loads the 30 postings from `postings.csv`
- `python3 Python/labeler.py` opens the local labeling form; saves to `labels.csv`
- `python3 Python/load_labels.py` loads `labels.csv` into `posting_skills` as source `me` (safe to rerun)
- `sqlite3 jobs.db < SQL/check_labels.sql` shows label counts for all 30 postings
- `python3 Python/extract.py` runs the AI on `tune` postings
- `python3 Python/evaluate.py` prints precision, recall and F1
- Needs `pip3 install anthropic pydantic`

## Known to-dos in the starter code
- `extract.py` saves skills only. It still needs to save `min_years`, `pay_low` and `pay_high` to `postings`.
- `extract.py` is untested against the live API; it was tested with a stand-in.
- `keyword_search.py`, the CSV export and the 5 queries don't exist yet.
- Scripts live in `Python/` and SQL files in `SQL/`, but scripts use paths relative to the project folder, so run them from there. `load_skills.py` still reads `schema.sql` from the project folder if tables are missing; it's now `SQL/schema.sql`.
