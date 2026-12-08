1. Run the pipeline: every table shows SUCCESS.
2. Run again: SKIPPED (same SHA-256).
3. Change a value in a source CSV: that table shows SUCCESS.
4. Remove a required column: FAILED; the file stays in lake/ingested. Fix the source and rerun.
5. Inspect lake/warehouse.db (table file_control) with a SQLite viewer.
RAW keeps unmodified files, including any identifiers in them.
