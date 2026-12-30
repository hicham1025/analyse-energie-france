## France energy portfolio: starter guide

Dec 30, 2026 · Yousef

## The project

In two weeks full time, you build a 3-page Power BI report that answers one question: 2022 was the only year France was a net electricity importer, so why are exports now well above their 2019 level?

| Yearly average 2019 Nuclear production (MW) 43,291 Wind + solar production (MW) 5,242 Consumption (MW) 53,707 Net physical exchange (MW, negative = export) -6,676 | 2022 31,827 6,492 51,387 1,694 | 2025 42,584 9,376 50,671 -10,634 |
| --- | --- | --- |
| Carbon intensity (g CO₂/kWh) 34 | 52 17 |   |

Compared with 2019, nuclear output in 2025 was slightly lower, yet exports were about 4,000 MW higher. More wind and solar and lower consumption are the first leads to test. These are quick averages from RTE’s half-hourly data; recompute them before quoting them.

## What you deliver

- A public GitHub repository with Python, SQL, tests and a README in French, plus a short English summary.

- A Power BI report: national overview, the export story from 2019 to today, consumption versus forecast.

- Three findings with numbers and one recommendation.

- Screenshots and a 2-minute video.

Out of scope: collecting data every 15 minutes, revision tracking, a database server, Docker, Airflow, cloud hosting, and more than 3 report pages.

## How the data flows

- 1. scripts/download.py saves RTE files in data/raw/ .


- 2. SQL run by DuckDB cleans them and builds the model tables.

- 3. The tables are written to data/published/ as Parquet.

- 4. Power BI reads those files.

## Data sources and traps

RTE publishes the data in two datasets, under the Licence Ouverte 2.0. Credit RTE in the README and on the report.

| Dataset Covered on 30 December 2026 Content |   |
| --- | --- |
| eco2mix-national-cons-def 2012 to 31 October 2026 eco2mix-national-tr 1 November 2026 to today | Consolidated and final values Real-time values, not final |

Use data from 2019 onwards. These traps give wrong numbers without any error message:

| Trap | What to do |   |   |
| --- | --- | --- | --- |
| The records API stops at 10,000 rows History has consumption and production every 30 minutes only The real-time file contains future rows with no consumption | address empty | Download with the Keep minutes 00 and 30 in both datasets; MWh = MW × 0.5 Remove rows where consommation | /exports/parquet is |
| date_heure is UTC; date | and heure are | Use date_heure | as the unique key, and |
| Paris time Each March clock change repeats two half |   | Paris time for the date and time tables Drop the duplicate labelled 02:00 or 02:30 |   |
| hours in history, sometimes with different values Each October clock change leaves one hour missing in history (2019 to 2026) Some numbers arrive as text ( gaz_cogen , ech_comm_allemagne_belgique , hydraulique_fil_eau_eclusee ) | in document it Convert with | heure , an hour that did not exist Expect it in completeness tests and TRY_CAST |   |


| Trap What to do |
| --- |
| hydraulique includes pumped storage Subtract it from renewable production ( hydraulique_step_turbinage ) bioenergies includes waste Subtract waste from renewable production ( bioenergies_dechets ) and say so ech_physiques is one signed number Positive = import, negative = export ech_comm_* columns are commercial Do not add them to physical exchange exchanges The two datasets have different columns Combine with UNION ALL BY NAME |

## KPI definitions

- Total production = nuclear + wind + solar + hydro + gas + coal + oil + bioenergy.

- Renewable = wind + solar + (hydro − pumped storage) + (bioenergy − waste).

- Low-carbon = renewable + nuclear.

- Forecast error = average of |actual − day-ahead forecast| ÷ actual.

- Carbon intensity = RTE’s taux_co2 , an estimate for production in France. Do not recalculate it.

## Setup

All commands are for Windows PowerShell.

## Accounts

- GitHub: free.

- AI assistant: Codex, signed in with a ChatGPT account. Plan on ChatGPT Plus (\$20 a month on 30 December 2026); use of the command-line version on the free plan is not confirmed (Codex pricing). [URL 🔗](https://learn.chatgpt.com/codex/pricing)

- Power BI Desktop needs no account. A public report link needs Power BI Pro or Premium Per User and an admin setting (Microsoft), and Gmail-type addresses are generally not accepted. Test this on day 1; screenshots and video are the fallback. [URL 🔗](https://learn.microsoft.com/en-ie/power-bi/collaborate-share/service-publish-to-web)

## Install


```
winget install Git.Git
winget install GitHub.cli
winget install Python.Python.3.13
winget install Microsoft.VisualStudioCode
winget install Microsoft.PowerBI
```

Install Codex with OpenAI’s installer (Codex CLI): [URL 🔗](https://learn.chatgpt.com/docs/codex/cli)

```
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

Close and reopen PowerShell, then set your identity and sign in to GitHub:

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
gh auth login
```

## Create the repository and the Python environment:

```
gh repo create france-energy-intelligence --public --clone --add-readme
cd france-energy-intelligence
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install duckdb pytest
.\.venv\Scripts\python.exe -m pip freeze | Set-Content -Encoding ascii requirements.txt
```

## Folders

```
france-energy-intelligence/
.agents/skills/ reusable Codex workflows
.github/workflows/ automated tests
docs/ this guide, KPI definitions, findings
scripts/ download.py, build.py
sql/ staging.sql, model.sql
tests/ data quality tests
powerbi/ the .pbip project
data/raw/ downloads, never committed
data/published/ small Parquet files, committed
AGENTS.md
README.md
.gitignore
```

Put these lines in .gitignore :


```
.venv/
data/raw/
__pycache__/
**/.pbi/localSettings.json
**/.pbi/cache.abf
```

First script, scripts/download.py . It was run on 30 December 2026 and downloaded about 11 MB:

```
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
BASE = "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets"
DATASETS = ["eco2mix-national-cons-def", "eco2mix-national-tr"]
Path("data/raw").mkdir(parents=True, exist_ok=True)
for name in DATASETS:
query = urlencode({"where": "date_heure >= date'2019-01-01'"})
with urlopen(f"{BASE}/{name}/exports/parquet?{query}", timeout=300) as response:
content = response.read()
Path(f"data/raw/{name}.parquet").write_bytes(content)
print(name, len(content), "bytes")
```

Run the script, and later the tests, from the repository folder:

```
.\.venv\Scripts\python.exe scripts/download.py
.\.venv\Scripts\python.exe -m pytest
```

## Git and GitHub workflow

Every task follows the same loop: issue, branch, commits, pull request, merge. Nothing goes directly to main .

| Word Meaning |
| --- |
| Repository The project folder with its full history |
| Commit A saved snapshot with a message Branch A separate line of work, so main stays working |


| Word | Meaning |
| --- | --- |
| Push | Send your commits to GitHub |
| Pull request | A request to merge a branch, where you review the changes |

## Start a task, here issue 3:

```
git switch main
git pull
git switch -c feature/3-download-data
```

## Save and publish the work:

```
git status
git diff
git add scripts/download.py
git commit -m "feat: download RTE data"
git push -u origin feature/3-download-data
gh pr create --title "Download RTE data" --body "Closes #3"
```

Read the changed files on GitHub, then merge:

```
gh pr merge --squash --delete-branch
```

- Run git status before every commit.

- Start commit messages with feat: , fix: , docs: or test: .

- Never commit passwords, tokens or files from data/raw/ .

- Never use git push --force .

## Codex setup

One instruction file and three skills are enough. Create these files yourself on day 1, in VS Code.

Start Codex from the repository folder:

codex

- The first time, choose Sign in with ChatGPT.


- Trust the folder when Codex asks. In a folder that is not trusted, Codex ignores the project’s skills.

- Approve requests yourself. Recent versions can approve some requests automatically. Enter /permissions and choose the option to ask for your approval, or add the line (permissions). Read each request before approving it. approvals_reviewer = "user" at the top of %USERPROFILE%\.codex\config.toml

- After creating the files below, restart Codex and enter /skills . All three skills should be listed. If not, check that the folder is trusted.

- Type \$ commands inside Codex, not in PowerShell.

AGENTS.md , at the root of the repository. Codex reads it before each task (AGENTS.md): [URL 🔗](https://learn.chatgpt.com/codex/agent-configuration/agents-md)

```
\# France Energy Intelligence
Portfolio project of a junior data analyst. Goal: explain why electricity exports are now well above their 2019 level, with 2022 as the only net import year, and what happened to carbon intensity. Deadline: two weeks.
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
- Small changes. Explain every SQL query and DAX measure in plain words.
- Leave SQL and DAX for me to write first, then review them.
- Run the tests before saying a task is done.
## Forbidden
- Committing to main, force push, merging pull requests.
- Committing secrets or data/raw.
- Adding tools or features outside the current issue.
```

.agents/skills/data-reviewer/SKILL.md , called with \$data-reviewer (skills): [URL 🔗](https://learn.chatgpt.com/codex/build-skills)


```
\---
name: data-reviewer
description: Check data transformations and KPI results. Use before merging SQL or DAX.
---
Review my work without editing any file.
Check grain, duplicates, empty values, units (MW vs MWh), the sign of
ech_physiques and the renewable definition. Recompute at least one KPI
independently. Report each problem with the evidence.
```

.agents/skills/interview-coach/SKILL.md , called with \$interview-coach at the end

of each week:

```
\---
name: interview-coach
description: Quiz me on my own project as a recruiter would.
---
Act as a recruiter in France hiring a junior data analyst. Read the repository. Ask one question at a time, in French, about choices visible in the code and report. Wait for my answer, then say what was weak and how to improve it.
```

.agents/skills/work-on-issue/SKILL.md , called with \$work-on-issue 3 :

\---

name: work-on-issue

description: Work on one GitHub issue from branch to pull request.

\---

- 1. Read the issue with `gh issue view`.

- 2. Explain the plan and wait for approval.

- 3. Create a branch named feature/<number>-<short-name>.

- 4. Implement only what the issue asks.

- 5. Run the tests and show the result.

- 6. Explain the changes, then ask before committing and opening a pull request.

Daily routine: pick an issue, call \$work-on-issue , and read the diff. For SQL or DAX, start a new conversation with /new and call \$data-reviewer , so the review starts fresh. Merge yourself. If you cannot explain a line, ask until you can.

## GitHub issues

Create these 15 issues before opening any pull request, because GitHub numbers issues and pull requests together. Then work through them in order. Each is done when its last column is true.


|   | No. Issue title Done when 1 Set up repository, folders and AI files | Files from this guide are merged |
| --- | --- | --- |
|   | 2 Check Power BI sharing options | The sharing method is written in the |
|   | README 3 Download RTE data 4 Explore data and write data dictionary its unit | One command fills data/raw/ docs/data.md lists each used column and |
|   | 5 Write staging SQL | One row per half hour, no empty consumption, text converted |
|   | 6 Build model tables 7 Add data quality tests | Date, time and source tables plus two fact tables are exported Tests fail on duplicates, wrong grain or |
|   |   | impossible values |
|   | 8 Define KPIs | docs/kpis.md has formula, unit and limits |
|   | for each |   |
|   | 9 Build Power BI model SQL results | PBIP saved, star schema, measures match |
|   | 10 Page 1: national overview shown 11 Page 2: why exports rose | Latest values and trends, with the data date Exchange, nuclear, wind, solar, consumption |
|   | 12 Page 3: consumption and forecast | and CO₂ compared from 2019; 2026 labelled year to date Daily profile and forecast error |
|   | 13 Write findings and recommendation | Three findings with numbers, causes backed |
|   | by a source |   |
|   | 14 Write README, screenshots and video A stranger can run the project from the README |   |
|   | 15 Optional: run tests and daily refresh on GitHub | The workflow passes |

## Model for issue 6


- fact_system : one row per half hour, with consumption, forecasts, exchange and CO₂.

- fact_production : one row per half hour and source, with MW.

- dim_date , dim_time , dim_source (renewable and low-carbon flags).

To create the issues, save this guide as docs/starter-guide.md , then give Codex this prompt:

Read docs/starter-guide.md. Create the 15 GitHub issues from the "GitHub issues" table with gh, in order. Give each an objective, a task list and acceptance criteria. Show me the list before creating anything.

## Two-week plan

If you fall behind, drop issue 15, then page 3. Keep the story page and the findings.

| Day | Issues | Goal by evening |
| --- | --- | --- |
| 1 | 1, 2 | 15 issues created, first pull request merged |
| 2 | 3, 4 | Data downloaded and understood |
| 3 4 | 4, 5 5, 6 | Clean half-hourly table Model tables exported |
| 5 6 7 8 9 10 | 7, 8 9 10 11 12, 13 13, 14 | Tests pass, KPIs written; interview quiz Model and measures match SQL Page 1 done Story page done Page 3 and first findings README, screenshots, video; interview quiz |

Days are working days. Days 11 to 14, if you work weekends, are your buffer.

Connecting Power BI (day 6): use Get data > Parquet. A file path on your machine works while building. To let someone else refresh, use the file’s raw GitHub address instead. Save with File > Save as > Power BI project (.pbip); if it is missing, enable it in the preview features.


## Optional automation (issue 15), .github/workflows/tests.yml :

```
name: tests
on: [pull_request]
jobs:
test:
runs-on: ubuntu-latest
steps:
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
with:
python-version: "3.13"
- run: pip install -r requirements.txt
- run: pytest
```

Tests run here without data/raw/ , so they need a small sample file in tests/ . A daily scheduled refresh can be added later; GitHub’s scheduled runs can be late or skipped. [URL 🔗](https://github.com/orgs/community/discussions/185355)

## Resources and interview checklist

## Learning

- Git: Pro Git book (chapters 1 to 3) and GitHub Skills. [URL 🔗](https://skills.github.com/)

- SQL: DuckDB documentation. [URL 🔗](https://duckdb.org/docs/)

- Power BI: star schema guidance and DAX reference. [URL 🔗](https://learn.microsoft.com/power-bi/guidance/star-schema)

- Power BI projects: PBIP overview. [URL 🔗](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)

- Data: RTE éCO2mix. [URL 🔗](https://www.rte-france.com/en/data-publications/eco2mix)

Before you show it to a recruiter, check that you can answer these without the assistant:

- What question does the project answer, and what did you find?

- Why did nuclear production fall in 2022? Name your source.

- What is the difference between MW and MWh?

- Why is pumped storage left out of renewables?

- Explain one SQL query and one DAX measure line by line.

- How do you know your numbers are right?

- What are the limits of your analysis?

- What did the AI assistant do, and what did you decide?

State in the README that this is an independent project, not an RTE product.
