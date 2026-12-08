# Build plan (each phase ends with a check)
1. Setup: app runs locally.
2. Data: load Synthea files; row counts match expectations.
3. Quality: reject bad dates and costs, orphan patient ids; add tests.
4. Model: dim_date, dim_patient, dim_provider, dim_payer, fact_encounters.
5. Agents: LangGraph router, data analyst and summary agents; evaluation questions.
6. RAG: search over project and policy documents.
7. Product: login and roles, dashboard, rate limits.
8. Operations: scheduling, logging, tracing, alerts, backups.
9. Release: staging and production environments.
10. Optional cloud: ADF, ADLS, Databricks (may cost money).
