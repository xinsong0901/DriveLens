"""Synthetic planning evidence; nothing is written to the real registry."""
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from evaluation_plan import build_plan, PROFILE_ID
from readiness import assess
from research import ModelProfileDraft
from shared import load_data, load_models


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.profile = {
            "name": "Planning fixture", "description": "Synthetic driving model.",
            "inputs": ["camera frames"], "datasets": ["example dataset"],
            "sources": [{"id": "paper", "type": "paper", "title": "Synthetic source", "url": "https://example.org/paper"}],
            "field_sources": {"inputs": ["paper"], "datasets": ["paper"]},
        }
        self.model = dict(id="planning-fixture", name=self.profile["name"], status="needs_evaluation",
                          focus=[], description=self.profile["description"], research_profile=self.profile)
        self.manifest = dict(model_id="planning-fixture", profile_id=PROFILE_ID,
                             dataset="example dataset", evaluation_split="validation",
                             output_ref="bundle/frames", output_sha256="a"*64,
                             compatibility_reviewed=True, generation_run="fixture-run-01",
                             model_version="checkpoint-01")
        self.data = load_data()

    def plan(self, manifest):
        report = assess(self.profile, self.model, self.data)
        return report, build_plan(self.profile, self.model, report, manifest=manifest)

    def test_complete_plan_does_not_unlock_comparison(self):
        report, plan = self.plan(self.manifest)
        self.assertEqual((report.registry, report.readiness, plan.plan_status, report.eligibility),
                         ("Needs Evaluation", "Ready for Evaluation", "Ready to Submit", "Not Available"))
        self.assertEqual(plan.missing_requirements, ())
        self.assertEqual(len(plan.planned_metrics), 6)
        self.assertEqual(len(plan.satisfied_requirements), 9)
        self.assertIn("not configured", plan.execution_environment)

    def test_research_claims_do_not_replace_execution_evidence(self):
        self.profile.update(self.manifest, plan_status="Ready to Submit", worldlens_status="verified_in_platform")
        report, plan = self.plan({})
        self.assertEqual(report.readiness, "Ready for Evaluation")
        self.assertEqual(plan.plan_status, "Blocked")
        self.assertEqual(len(plan.missing_requirements), 4)
        for change in ({"model_id": "other"}, {"profile_id": "other"}, {"compatibility_reviewed": False},
                       {"output_sha256": "invalid"}, {"model_version": ""}, {"evaluation_split": ""}):
            with self.subTest(change=change):
                self.assertEqual(self.plan(dict(self.manifest, **change))[1].plan_status, "Blocked")

    def test_incomplete_profile(self):
        self.profile["field_sources"] = {}
        report, plan = self.plan(self.manifest)
        self.assertEqual((report.readiness, plan.plan_status, report.eligibility),
                         ("Blocked", "Blocked", "Not Available"))
        self.assertIn("Documented inputs or outputs", [r.label for r in plan.missing_requirements])

    def test_existing_models_need_no_plan(self):
        for model in load_models():
            report = assess({}, model, self.data)
            plan = build_plan({}, model, report)
            self.assertEqual((report.registry, report.readiness, plan.plan_status, report.eligibility),
                             ("Ready for Comparison", "Evaluation Complete", "Not Required", "Available"))

    def test_library_and_draft_preview(self):
        root = Path(__file__).resolve().parents[1]
        with patch("shared.load_models", return_value=load_models()+[self.model]), patch("evaluation_plan.read_manifest", return_value=self.manifest):
            app = AppTest.from_file(str(root/"app.py")).run()
            app.switch_page("pages/model_library.py").run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Plan Status: Ready to Submit" in x.value for x in app.markdown))
            self.assertEqual([x.value for x in app.caption].count("Evaluation complete — no new evaluation plan required."), len(load_models()))
            app.switch_page("pages/add_model.py").run()
            with patch("research.research_model", return_value=ModelProfileDraft(**self.profile)):
                app.text_input[-1].set_value(self.profile["name"])
                app.button[1].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Plan Status: Ready to Submit" in x.value for x in app.markdown))
