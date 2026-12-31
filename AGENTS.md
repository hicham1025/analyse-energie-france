# France Energy Intelligence
Portfolio project of a junior data analyst. Goal: explain why
electricity exports are now well above their 2019 level, with 2022 as the only
net import year, and what happened to carbon intensity. Deadline: two weeks.
## Stack
Python, DuckDB, SQL, pytest, Power BI (PBIP). Windows.
## Data rules
- Sources: RTE eco2mix-national-cons-def and eco2mix-national-tr.
- Never invent a column or a definition. Check the data first.
- Keep only minutes 00 and 30. MWh = MW x 0.5.
- One row per date_heure.
- Renewable excludes pumped storage and waste.
- ech_physiques: positive = import, negative = export.
## How to work with me
- I am learning. Explain your plan and wait for my approval.
- One GitHub issue at a time, on its own branch.
- Tell me when I should create a new branch and explain why. Guide me through creating it myself; do not create branches for me.
- Small changes. Explain every SQL query and DAX measure in plain words.
- Leave SQL and DAX for me to write first, then review them.
- Run the tests before saying a task is done.
## Forbidden
- Committing to main, force push, merging pull requests.
- Committing secrets or data/raw.
- Adding tools or features outside the current issue.