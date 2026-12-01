import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from readiness import assess
from shared import load_data, load_models


def complete():
    return {"name": "Readiness fixture", "description": "A synthetic test profile.",
            "inputs": ["driving history"], "sources": [
                {"title": "Fixture paper", "type": "paper", "id": "paper", "url": "https://example.org/paper"}],
            "field_sources": {"inputs": ["paper"]}}


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.profile = complete()
        self.record = dict(id="fixture", name=self.profile["name"], description=self.profile["description"],
                           focus=[], status="needs_evaluation", benchmark=None, research_profile=self.profile)
        self.data = load_data()

    def test_complete_without_results(self):
        result = assess(self.profile, self.record, self.data)
        self.assertEqual((result.registry, result.readiness, result.eligibility),
                         ("Needs Evaluation", "Ready for Evaluation", "Not Available"))
        self.assertEqual(result.checklist["Repository"], "Unknown")
        self.assertEqual(result.checklist["WorldLens-compatible results"], "Missing")
        self.assertEqual(assess(self.profile, None, self.data).registry, "Draft")

    def test_incomplete_and_untrusted_claims(self):
        for mutation in ({"sources": []}, {"inputs": ["Unknown"]}, {"field_sources": {}},
                         {"description": "Unknown"}):
            with self.subTest(mutation=mutation):
                profile = dict(self.profile, **mutation, worldlens_status="verified_in_platform",
                               evaluation_status="pending", benchmark_information="claimed scores")
                result = assess(profile, None, self.data)
                self.assertEqual((result.readiness, result.eligibility), ("Blocked", "Not Available"))
        self.assertEqual(assess({}, self.record, self.data).readiness, "Blocked")
        self.assertEqual(assess(self.profile, self.record, self.data, pending=True).readiness, "Evaluation Pending")

    def test_results_are_independent_of_registry_approval(self):
        real = load_models()[0]
        result = assess({}, dict(real, status="needs_evaluation"), self.data)
        self.assertEqual((result.readiness, result.eligibility), ("Evaluation Complete", "Not Available"))
        self.assertEqual(len(result.missing), 1)
        self.assertNotIn("WorldLens", result.missing[0])
        invalid = self.data.copy()
        invalid.loc[invalid.model == real["name"], "novel_view_quality"] = float("nan")
        self.assertEqual(assess({}, real, invalid).eligibility, "Not Available")

    def test_existing_models(self):
        for model in load_models():
            with self.subTest(name=model["name"]):
                result = assess({}, model, self.data)
                self.assertEqual((result.registry, result.readiness, result.eligibility),
                                 ("Ready for Comparison", "Evaluation Complete", "Available"))
                self.assertEqual(result.missing, ())
                # Public release omits the legacy GIF manifests. Published
                # reconstruction figures do not claim local video availability.
                self.assertEqual(result.checklist["Visual outputs (local examples)"],
                                 "Unknown")

    def test_library_in_memory_only(self):
        root = Path(__file__).resolve().parents[1]
        with patch("shared.load_models", return_value=load_models()+[self.record]):
            app = AppTest.from_file(str(root/"app.py")).run()
            app.switch_page("pages/model_library.py").run()
            self.assertFalse(app.exception)
            content = [x.value for x in app.markdown]
            self.assertTrue(any("Ready for Evaluation" in text for text in content))
            self.assertTrue(any("Comparison: Not Available" in text for text in content))
            self.assertEqual(content.count("**Ready for Comparison**"), len(load_models()))

    def test_draft_shows_readiness_before_registration(self):
        from research import ModelProfileDraft
        root = Path(__file__).resolve().parents[1]
        app = AppTest.from_file(str(root/"app.py")).run()
        app.switch_page("pages/add_model.py").run()
        with patch("research.research_model", return_value=ModelProfileDraft(**self.profile)):
            app.text_input[-1].set_value(self.profile["name"])
            app.button[1].click().run()
        self.assertFalse(app.exception)
        self.assertIn("Registry Status: Draft", [item.value for item in app.caption])
        self.assertTrue(any("Ready for Evaluation" in item.value for item in app.markdown))
        self.assertTrue(any("Comparison: Not Available" in item.value for item in app.markdown))
