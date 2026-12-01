import json
import shutil
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from evaluation_job import DATA, submit, validate_job, ingest, read_jobs
from evaluation_plan import build_plan
from readiness import assess
from result_ingestion import validate_bundle
from shared import load_data, load_models, get_comparable_models


class JobTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.d = Path(self.temp.name)
        for f in ("worldlens_metrics.csv", "models.json"):
            shutil.copyfile(DATA/f, self.d/f)
        self.write("evaluation_jobs.json", [])
        self.raw = Path(__file__).with_name("simulated_result.json").read_bytes()
        b = json.loads(self.raw)
        self.id = b["model_id"]
        profile = dict(name="Workflow fixture", description="Temporary workflow test.", inputs=["frames"],
                       sources=[dict(id="s", type="paper", url="https://example.org/paper")],
                       field_sources={"inputs": ["s"]})
        self.model = dict(name=profile["name"], description=profile["description"], focus=[], id=self.id,
                          research_profile=profile, status="needs_evaluation", benchmark=None)
        self.write("models.json", load_models(self.d/"models.json")+[self.model])
        (self.d/"evaluation_inputs").mkdir()
        self.manifest = dict(model_id=self.id, profile_id=b["evaluation_profile"], **b["provenance"],
                             compatible=True, compatibility_reviewed=True, output_ref="fixture-bundle")
        self.write("evaluation_inputs/"+self.id+".json", self.manifest)

    def write(self, file, value):
        (self.d/file).write_text(json.dumps(value), encoding="utf-8")

    def ready(self):
        job = submit(self.id, self.d)
        self.assertEqual(job["status"], "submitted")
        return validate_job(job["job_id"], self.d)

    def lifecycle(self):
        m = load_models(self.d/"models.json")[-1]
        data = load_data(self.d)
        r = assess(m["research_profile"], m, data)
        p = build_plan(m["research_profile"], m, r, manifest=self.manifest)
        return r.registry, r.readiness, p.plan_status, r.eligibility

    def test_submission_and_duplicate(self):
        job = self.ready()
        self.assertRegex(job["job_id"], r"^eval-\d{8}-\d{6}-[a-f0-9]+$")
        self.assertEqual(job["execution_mode"], "precomputed_results")
        self.assertEqual([e["status"] for e in job["history"]], ["submitted","validating","ready_for_results"])
        with self.assertRaises(ValueError):
            submit(self.id, self.d)

    def test_blocked_and_existing_models(self):
        self.write("evaluation_inputs/"+self.id+".json", {})
        for m in load_models(self.d/"models.json"):
            with self.assertRaises(ValueError):
                submit(m["id"], self.d)
        self.assertEqual(read_jobs(self.d), [])
        self.assertEqual(len(get_comparable_models(load_data(self.d), load_models(self.d/"models.json"))), len(load_data()))

    def test_untrusted_then_operator_verified(self):
        job = self.ready()
        result = ingest(job["job_id"], self.raw, self.d)
        self.assertEqual((result["status"], result["result_status"]), ("completed","schema_valid"))
        self.assertNotIn("result", result)
        self.assertEqual(self.lifecycle(), ("Needs Evaluation","Ready for Evaluation","Ready to Submit","Not Available"))
        (self.d/"operator_approvals").mkdir()
        self.write("operator_approvals/"+job["job_id"]+".json", dict(job_id=job["job_id"],model_id=self.id,
                   evaluation_profile=job["evaluation_profile"],bundle_sha256=sha256(self.raw).hexdigest(),
                   verified_compatible=True, reviewer="TEST OPERATOR"))
        result = ingest(job["job_id"], self.raw, self.d)
        self.assertEqual(result["result_status"], "verified_compatible")
        self.assertEqual(self.lifecycle(), ("Ready for Comparison","Evaluation Complete","Not Required","Available"))
        from streamlit.testing.v1 import AppTest
        with patch("shared.load_data", return_value=load_data(self.d)), patch("shared.load_models", return_value=load_models(self.d/"models.json")):
            app = AppTest.from_file(str(DATA.parent/"app.py"), default_timeout=30).run()
            app.switch_page("pages/compare_models.py").run()
            app.multiselect[0].set_value(["OpenDWM", self.model["name"]]).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.get("plotly_chart")), 2)
        self.assertEqual((self.d/"worldlens_metrics.csv").read_bytes(), (DATA/"worldlens_metrics.csv").read_bytes())
        with self.assertRaises(ValueError):
            ingest(job["job_id"], self.raw, self.d)

    def test_invalid_result_fails_safely(self):
        for bad in ("metrics", "identity", "profile", "provenance", "duplicate", "nonfinite", "bool", "json"):
            with self.subTest(bad=bad):
                j = self.ready()
                b = json.loads(self.raw)
                if bad=="metrics": del b["metrics"]["subject_fidelity"]
                if bad=="identity": b["model_id"]="wrong"
                if bad=="profile": b["evaluation_profile"]="wrong"
                if bad=="provenance": b["provenance"]["model_version"]="foreign"
                if bad=="nonfinite": b["metrics"]["subject_fidelity"]=float("inf")
                if bad=="bool": b["metrics"]["subject_fidelity"]=True
                raw=json.dumps(b).encode()
                if bad=="duplicate": raw=raw.replace(b'"subject_fidelity":',b'"subject_fidelity": 0, "subject_fidelity":')
                if bad=="json": raw=b"!!!"
                result=ingest(j["job_id"],raw,self.d)
                self.assertEqual(result["status"],"failed")
                self.assertTrue(result["failure_reason"])
                self.assertEqual(self.lifecycle()[-1],"Not Available")

    def test_synthetic_marker_rejected_in_production(self):
        j=self.ready()
        with self.assertRaisesRegex(ValueError,"not production"):
            validate_bundle(self.raw,j,production=True)

    def test_interrupted_publication_is_retryable(self):
        from local_store import atomic_json
        j=self.ready()
        def fail_final(path, jobs):
            if jobs[-1]["status"]=="completed":
                raise OSError("simulated replacement failure")
            atomic_json(path,jobs)
        with patch("evaluation_job.atomic_json",side_effect=fail_final), self.assertRaises(OSError):
            ingest(j["job_id"],self.raw,self.d)
        self.assertEqual(read_jobs(self.d)[-1]["status"],"processing_results")
        self.assertEqual(self.lifecycle()[-1],"Not Available")
        self.assertEqual(ingest(j["job_id"],self.raw,self.d)["status"],"completed")

    def test_library_job_controls_target_only_the_test_store(self):
        from streamlit.testing.v1 import AppTest
        with patch("evaluation_job.DATA", self.d), patch("shared.load_data", return_value=load_data(self.d)), \
             patch("shared.load_models", return_value=load_models(self.d/"models.json")), \
             patch("evaluation_plan.read_manifest", return_value=self.manifest), \
             patch("evaluation_job_view.submit", side_effect=lambda key: submit(key, self.d)), \
             patch("evaluation_job_view.validate_job", side_effect=lambda key: validate_job(key, self.d)):
            app = AppTest.from_file(str(DATA.parent/"app.py"), default_timeout=30).run()
            app.switch_page("pages/model_library.py").run()
            buttons = [b for b in app.button if b.label == "Submit Evaluation Job"]
            self.assertEqual(len(buttons), 1)
            buttons[0].click().run()
            self.assertFalse(app.exception)
            next(b for b in app.button if b.label == "Validate Job Inputs").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(read_jobs(self.d)[0]["status"], "ready_for_results")
            self.assertEqual(len(app.get("file_uploader")), 1)
