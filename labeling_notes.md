# Labeling notes

How I decided unclear cases while labeling. Same rules apply to my labels, the AI prompt and the keyword search.
Format: - [posting N] "exact phrase" → skill or "not counted", required/preferred. Why: short reason

## Decisions
Posting 1 "Ability to communicate findings and actionable recommendations to technical and non-technical stakeholders." -> Data Visualization, required. Why: is explaining data visualization without saying it
Posting 3 "with the ability to develop prototypes" -> A/B testing, required. Why: developing prototypes means you must test them [REVERTED Jan 1: label removed. Prototypes don't imply A/B testing.]
Posting 4 "Experience building dashboards, reporting, or people analytics, as well as bots, agents, apps, workflows, internal knowledge bases, or ticketing and service-desk automations." -> data visualization along with dashboards
Posting 6 "You bring a strong technical toolkit, including SQL, Excel, Google Data Studio/Data Visualization, and enjoy working with SQL on a day-to-day basis" ->  dashboards along with data visualization, required. Why: implied
Posting 7 "Hands-on experience with Python for data analysis." -> Statistics, required. Why:  Implied [REVERTED Jan 1: label removed. Python/data analysis doesn't imply Statistics.]
Posting 28 Doesn't have anything that fits our skills
Posting 29 "Conduct independent research, create investment ideas, collaborate with engineers, analyze real-world data, and communicate complex findings." -> data pipelines, required. Why: Implied [REVERTED Jan 1: label removed. Analyzing data doesn't imply Data pipelines.]

## General rules (decided Jan 1, before any AI run; same in prompt.txt)
- Don't infer skills, except: asking to present or communicate data findings, insights or results to people counts as Data visualization.
- A named dashboard/BI tool (Tableau, Power BI, Looker, Google Data Studio / Looker Studio) always counts as Dashboards too.
- Dropped as too loose: prototypes -> A/B testing, Python/data analysis -> Statistics, analyzing data -> Data pipelines.

## Label fixes after the first AI run (day 3, Jan 1)
Found while reviewing tune disagreements. Each fix applies a rule I had already written, not the AI's answer.
- Removed Statistics from postings 3, 6, 8, 9, 10. Why: it came only from "analytical mind" / "analytically driven" wording, which Rule 1 (no inferring) already excludes. Went through all 30 postings for the same wording; no test postings (11-30) needed this change.
- Added Forecasting (required) to posting 9. Why: the posting says "develop accurate forecasting models"; I missed it the first time. 
- Score before these fixes (tune, AI): precision 0.84, recall 0.78, F1 0.81.

## Open questions

