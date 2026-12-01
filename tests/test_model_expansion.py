"""The six published rows are the reference population for the platform radar."""
from base64 import b64decode
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

from shared import MODEL_COLORS, RADAR_METRICS, get_comparable_models, load_data, load_models

ORIGINAL = {"OpenDWM", "DiST-4D", "DriveDreamer-2"}
ADDITIONS = {
    "MagicDrive": (28.49, 75.95, 74.44, 80.63, 0.115, 39.82),
    "DreamForge": (31.99, 75.12, 79.82, 84.99, 0.105, 41.23),
    "X-Scene": (27.17, 77.22, 79.41, 83.80, 0.096, 38.04),
}


class ExpansionTests(unittest.TestCase):
    def test_production_data(self):
        df = load_data().set_index("model")
        self.assertEqual(set(df.index), ORIGINAL | ADDITIONS.keys())
        self.assertEqual(len(df), 6)
        fields = ["subject_fidelity", "subject_coherence", "temporal_consistency", "semantic_consistency",
                  "geometric_discrepancy", "novel_view_quality"]
        for name, values in ADDITIONS.items():
            self.assertEqual(tuple(df.loc[name, fields]), values)
        self.assertEqual(len(load_models()), 6)
        self.assertEqual({m["name"] for m in get_comparable_models(load_data())}, set(df.index))

    def test_all_ordered_comparisons(self):
        df = load_data().set_index("model")
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"), default_timeout=30).run()
        self.assertEqual(app.metric[0].value, "6")
        app.switch_page("pages/model_library.py").run()
        self.assertEqual(sum(m.value == "**Ready for Comparison**" for m in app.markdown), 6)
        self.assertFalse(any(b.label == "Submit Evaluation Job" for b in app.button))
        app.switch_page("pages/compare_models.py").run()
        self.assertEqual(set(app.multiselect[0].options), set(df.index))
        from reconstruction_view import ASSET_DIR, MODEL_ASSETS, ROWS
        meta = json.loads((ASSET_DIR / "metadata.json").read_text())
        expected = {v["model"]: [v["files"][row]["sha256"] for row, _ in ROWS] for v in meta["assets"].values()}
        for a, b in permutations(df.index, 2):
            with self.subTest(pair=(a,b)):
                app.multiselect[0].set_value([a,b]).run()
                self.assertFalse(app.exception)
                charts = app.get("plotly_chart")
                self.assertEqual(len(charts), 2)
                traces = json.loads(charts[0].proto.spec)["data"]
                self.assertEqual([t["name"] for t in traces], [a,b])
                for trace in traces:
                    name = trace["name"]
                    self.assertEqual(trace["theta"][:-1], list(RADAR_METRICS.values()))
                    self.assertEqual(trace["line"]["color"], MODEL_COLORS[name])
                    for key, score in zip(RADAR_METRICS, trace["r"]):
                        lo, hi = df[key].min(), df[key].max()
                        self.assertAlmostEqual(score, 100 if lo == hi else 100*(df.loc[name,key]-lo)/(hi-lo))
                cards = [m.value for m in app.markdown if 'class="recommendation-card"' in m.value]
                self.assertEqual(len(cards), 4)
                for card, key in zip(cards, ["subject_fidelity","temporal_consistency","novel_view_quality","geometric_discrepancy"]):
                    av, bv = df.loc[a,key], df.loc[b,key]
                    winner = "Tie" if av == bv else (a if (av > bv) == (key != "geometric_discrepancy") else b)
                    self.assertIn(f'<div class="winner">{winner}</div>', card)
                wins = [sum(df.loc[x,k] > df.loc[y,k] for k in RADAR_METRICS) for x,y in [(a,b),(b,a)]]
                self.assertTrue(any(f"{a} leads on {wins[0]} of 5" in m.value and f"{b} leads on {wins[1]} of 5" in m.value for m in app.markdown))
                images = [m.value for m in app.markdown if '<img src=' in m.value]
                self.assertEqual(len(images), 6)
                self.assertFalse(app.warning)
                self.assertFalse(any("data:image/gif" in m.value or "### Motion Focus" in m.value for m in app.markdown))
                for index, name in enumerate((a, b)):
                    for row in range(3):
                        image = images[index*3+row]
                        self.assertIn(f"reconstruction example for {name}:", image)
                        encoded = image.split("base64,", 1)[1].split('"', 1)[0]
                        self.assertEqual(sha256(b64decode(encoded)).hexdigest(), expected[name][row])
