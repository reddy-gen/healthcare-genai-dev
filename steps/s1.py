from pipeline.run import ROOT, run
print("Load source files:", run(ROOT / "sample_data", ROOT / "lake"))
print("Expect SUCCESS the first time, SKIPPED later.")
