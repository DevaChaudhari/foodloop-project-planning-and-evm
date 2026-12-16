# FoodLoop: project planning and Earned Value practice

A full project management workup for FoodLoop, a concept platform that tracks fresh produce batches, predicts shelf life and routes surplus food to where it can still be used. It covers the planning baseline, a simulated delivery and closeout, and a plain English explainer on Earned Value Management.

![FoodLoop schedule with the critical path highlighted](images/schedule_gantt.png)

I worked on FoodLoop with four teammates (Akhil, Mandar, Moksh and Samradni) and took the Technical Lead role, which covered the data foundation and the platform build. The Earned Value explainer is my own.

> FoodLoop is a concept project. The plan is a real plan, but the delivery and pilot figures are a worked scenario we built to practise closeout and control. They are not results from a live pilot.

## Planned architecture

Partner data comes in by CSV or API, passes through a validation and cleansing pipeline, and feeds three modules: the batch tracker, the shelf life and routing engine, and the dashboard with alerts.

![Planned FoodLoop platform architecture](images/architecture.png)

## What I learnt and practised

- Turning a scope statement into a work breakdown structure where every requirement, owner, risk and dollar traces back to a work package
- Critical path analysis: forward and backward pass, float, and spotting the nearly critical activities that only have one week of slack
- Three point duration estimates and what they say about schedule confidence
- Building a budget bottom up from hours and rates, then sizing contingency from the risk register (probability times cost) instead of guessing a percentage
- Stakeholder analysis, a communication plan and a RACI that has exactly one accountable owner per deliverable
- Earned Value Management: PV, EV, AC, the variances, SPI and CPI, and the forecasts (EAC, ETC, VAC, TCPI), including where EVM falls short
- Change control, issue escalation, a quality audit and a fishbone root cause analysis during closeout
- NPV and ROI, and how sensitive a modest NPV is to the revenue assumptions

## Tools and libraries

- Excel for the critical path, budget, risk, NPV and Earned Value models (all live formulas)
- Jira for the backlog, change requests and an automation rule that blocks work on unapproved changes
- PowerPoint for the review decks
- Python with `openpyxl` and `matplotlib` for the charts in `images/`

## Data

Both workbooks sit in `data/`.

| File | What is inside |
|---|---|
| `foodloop_planning_baseline.xlsx` | Eight sheets: budget summary, labour rates, planned hours by role and work package, non labour items, risk register with EMV, the activity list with a formula driven critical path, and NPV and ROI |
| `foodloop_closeout_data.xlsx` | Eleven sheets for the simulated delivery: deliverables, requirements, change log, cost variance, Earned Value, issue log, quality metrics, milestones, risk outcomes and benefits |

Blue cells are inputs you can change. Black cells are formulas. Change a duration on the Schedule sheet and the early and late dates, float and critical path update.

## Slides

| File | What it covers |
|---|---|
| `slides/01_planning_baseline.pdf` | Requirements, scope, WBS, RACI, schedule, stakeholders, risk, quality metrics and budget |
| `slides/02_closeout_review.pdf` | Acceptance, change requests, issues, quality audit, root cause analysis, performance against the baseline and lessons learned |
| `slides/03_earned_value_explainer.pdf` | Earned Value Management explained through a small made up app project |

## How to run

The workbooks and slides open as they are. To rebuild the charts:

```bash
pip install -r requirements.txt
python scripts/make_charts.py
python scripts/make_architecture.py
```

The script reads the activity list from the planning workbook, runs its own forward and backward pass, and writes two charts to `images/`. It also prints the early start, early finish and float for each activity so you can check them against the Schedule sheet.

## Key results and outputs

From the plan:

- 19 activities over 45 working weeks, with 13 of them on the critical path
- Base estimate of $932,600, plus $144,500 of risk contingency and a $50,000 management reserve, for an authorised budget of $1,127,100
- 11 risks rated and costed, 13 quality metrics and 12 milestones
- NPV of about $145k at a 10% discount rate, which turns negative if revenue comes in roughly 12% lower

From the simulated delivery:

- Finished two weeks late but inside the schedule reserve, with a CPI of 0.97
- 28% of the contingency used, so the scenario closes $103,500 under the cost baseline
- The biggest lesson: partner data quality was assumed from interviews instead of tested on real records, and that one assumption drove both the schedule slip and the accuracy shortfall

![Cost by work package](images/cost_by_work_package.png)

## What I would explore next

- A Monte Carlo run over the three point estimates instead of a single expected duration
- Earned Schedule, so schedule delay is measured in weeks and not dollars
- Rebuilding the Earned Value tracking as a small Python or Power BI dashboard that updates each reporting period
