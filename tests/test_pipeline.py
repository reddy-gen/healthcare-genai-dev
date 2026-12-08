import sqlite3, tempfile, unittest
from pathlib import Path
from pipeline.run import ROOT, run

class PipelineTest(unittest.TestCase):
    def test_load_skip_and_gold(self):
        with tempfile.TemporaryDirectory() as tmp:
            lake = Path(tmp)
            self.assertEqual(set(run(ROOT / "sample_data", lake).values()), {"SUCCESS"})
            self.assertEqual(set(run(ROOT / "sample_data", lake).values()), {"SKIPPED"})
            db = sqlite3.connect(lake / "warehouse.db")
            self.assertEqual(db.execute("SELECT * FROM gold_readmission_30d").fetchone(), (2, 1))
            db.close()

if __name__ == "__main__":
    unittest.main()
