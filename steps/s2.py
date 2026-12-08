from pipeline.run import ROOT, run
result = run(ROOT / "sample_data", ROOT / "lake")
print(result)
print("PASS: duplicates skipped" if set(result.values()) == {"SKIPPED"} else "CHECK: run step 1 first")
