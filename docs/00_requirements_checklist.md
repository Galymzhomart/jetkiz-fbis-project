# Requirements Checklist (Endterm.docx → where it is in the project)

Status: ✅ done · ⚠️ done, but the team must check or fill something · ❌ not done by the files (team action)

## Part 1. Strategy and Requirements

| # | Requirement | Where | Status |
|---|---|---|---|
| 1.1 | Business and problem with evidence (numbers, pain points, or interview) | Report §1; `docs/02_part1_strategy.md`; evidence = courier experience of a team member, other numbers marked "estimate" (`docs/01_research/assumptions.md`) | ⚠️ no real interview (we did not invent one); stat.gov.kz slot |
| 1.2 | Porter's Five Forces or Value Chain | Value Chain: `diagrams/value_chain.mmd/.png`, report Fig. 1; short Five Forces table in `docs/02_part1_strategy.md` | ✅ Done|
| 1.3 | Competitive strategy | Focused differentiation – report §2, slide 3 | ✅ |
| 1.4 | 8–10 requirements (functional + non-functional) | 10 = FR1–FR7 + NFR1–NFR3, report Table 2, `docs/02_part1_strategy.md` | ✅ |
| 1.5 | Output: ~2 pages, one analysis diagram, requirements table | Report §1–2 (~2 pages), Fig. 1, Table 2 | ✅ |

## Part 2. Process Redesign and System Design

| # | Requirement | Where | Status |
|---|---|---|---|
| 2.1 | One core process AS-IS and TO-BE in BPMN | Order-to-Delivery: `diagrams/bpmn_as_is.bpmn/.png`, `diagrams/bpmn_to_be.bpmn/.png` (BPMN 2.0 XML, opens in demo.bpmn.io / Camunda) | ✅ |
| 2.2 | Map process to IS types, state which are used | Report Table 3, `docs/03_part2_design.md` | ✅ |
| 2.3 | ERD with ≥ 5 tables | 10 tables: `diagrams/erd.mmd/.png` = `db/schema.sql`; report Appendix B | ✅ |
| 2.4 | Architecture diagram (users, apps, DB, cloud/on-prem, integrations, APIs) | `diagrams/architecture.mmd/.png`, report Fig. 4 | ✅ Done|
| 2.5 | Development approach + justification | Agile Scrum, 1-week sprints + prototyping – report §4 | ✅ |
| 2.6 | Implementation plan: phases, timeline, roles, budget, top-3 risks | Report §7, `docs/03_part2_design.md`, `report/business_case.py` | ✅ Done|

## Part 3. Working Prototype and BI Dashboard

| # | Requirement | Where | Status |
|---|---|---|---|
| 3.1 | Functional prototype of the core process | Streamlit app `app/` (4 roles, 8 pages) | ✅ |
| 3.2 | ≥ 3 working features | 5: order with address check, courier recommendation + 1-click assign, courier statuses + report problem, tracking + rating, dashboard + AI shift plan; 19 pytest tests | ✅ |
| 3.3 | Dataset ≥ 100 records | 12,127 orders, 11,581 deliveries, 2,448 customers… (synthetic, seed=42) – `db/jetkiz.db` | ✅ |
| 3.4 | ≥ 5 SQL queries for business questions | 10 queries `db/queries.sql`, results `docs/sql_results.md`, report Appendix A | ✅ |
| 3.5 | BI dashboard with 4–6 KPIs | 8 KPIs (task says 4–6; 6 main + rating and cancellation as extra) – `app/pages/6_Dashboard.py`, report Table 4 | ✅ |
| 3.6 | 2 key decisions, classified | Report §5, dashboard expander, slide 5 | ✅ |
| 3.7 | Output: prototype, dataset, queries, screenshots; live demo | `screenshots/01–12`, demo script in `docs/defense_guide_RU.md` | ✅ |

## Part 4. AI Component and Change Management

| # | Requirement | Where | Status |
|---|---|---|---|
| 4.1 | One small AI proof of concept | Demand forecast per zone-hour → courier shift plan: `ai/forecast.py`, `ai/demand_forecasting.ipynb`, app page "Forecast & shift plan" | ✅ |
| 4.2 | Data, method, simple measure of results | Report §6: GBR vs seasonal-naive baseline, time split, MAE / MAPE / under-staffed hours | ✅ |
| 4.3 | Benefits, costs, limitations, risks, human in the loop | Report §6, `docs/05_part4_ai_change.md` | ✅ |
| 4.4 | Change-management plan: stakeholders, resistance, training, communication, pilot | Report §7 Table 7, `docs/05_part4_ai_change.md` | ✅ Done|
| 4.5 | Business case: benefits, costs, recommendation | Report §8 Table 8, slide 7, `report/business_case.py` (all values estimates) | ✅ |

## Deliverables

| Item | Requirement | Where | Status |
|---|---|---|---|
| Short report | 6–8 pages | `report/Jetkiz_Endterm_Report.docx`: main body 7 pages (p. 2–8, Calibri 11) + title page + appendices | ✅ |
| Prototype | system + dataset + queries + dashboard (link or zip) | This repository / zip of the folder | ✅ Done|
| Presentation | 5–7 slides | `slides/Jetkiz_Endterm_Presentation.pptx`, 7 slides with speaker notes | ✅ |
| Oral defense | 7 min incl. 4–5 min live demo | Timing plan + demo script in `docs/defense_guide_RU.md` | ✅ (team must practise) |
| References | ≥ 4 sources | 10 sources, APA 7: `docs/references.md`, report References | ✅ Done|
| Contribution statement | tasks + link to repository / history | `docs/contribution_statement.md`, report Appendix D | ✅ Done|
| Participation | every member explains and demos any part | `docs/defense_guide_RU.md` (section per member + Q&A) | ⚠️ team must practise |

## Notes / mismatches

- **Team size:** the task says 3–4 students; our team has **5**. Confirmed with the instructor.
- **"Real business":** Jetkiz Delivery is a fictional **composite** service based on a team member's real courier experience
  in Almaty. This is said openly in the report and slides. If the instructor wants one real company, the team must
  replace §1 evidence with a real interview.
- **Topic approval (Week 13)** and **submission in MS Teams before Week 15** are team actions ❌.
