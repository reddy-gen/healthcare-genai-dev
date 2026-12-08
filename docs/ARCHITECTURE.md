SOURCE -> RAW -> CONTROL CHECK -> INGESTED -> BRONZE -> SILVER -> GOLD -> ARCHIVE -> AGENT

| Azure design | Local development |
|---|---|
| ADF | python -m pipeline.run |
| ADLS Gen2 | lake/ folder |
| Databricks, Delta | Python, SQLite |
| file_control Delta table | file_control SQLite table |

Each source file is a full snapshot: Silver holds the latest successful new version.
Not included yet: dim/fact model, Power BI, web app, scheduling, CI/CD, Azure assets.
