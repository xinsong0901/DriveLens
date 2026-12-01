"""All executors run only against disposable copies of model, job and artifact storage."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from artifact_validator import package_for, validate_package
from evaluation_job import DATA, submit, validate_job
from executors import LocalPrototypeExecutor, PrecomputedExecutor, executions
from shared import load_models, load_data, get_comparable_models


class ExecutionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        self.art = self.d/"evaluation_artifacts"
        shutil.copytree(Path(__file__).parent/"fixtures/evaluation_package", self.art)
        shutil.copyfile(DATA/"worldlens_metrics.csv",self.d/"worldlens_metrics.csv")
        self.write("evaluation_jobs.json", [])
        result = json.loads(Path(__file__).with_name("simulated_result.json").read_text(encoding="utf-8-sig"))
        model_id = result["model_id"]
        source = dict(id="paper", type="paper", url="https://example.org/test-paper")
        model = dict(id=model_id,name="Controlled executor fixture",description="Test only.",status="needs_evaluation",
                     focus=[], research_profile=dict(inputs=["frames"],sources=[source],field_sources={"inputs":["paper"]}))
        self.write("models.json",load_models()+[model])
        digest = sha256((self.art/"dummy-output.txt").read_bytes()).hexdigest()
        result["provenance"]["output_sha256"] = digest
        self.raw = json.dumps(result).encode()
        inputs = dict(model_id=model_id, profile_id=result["evaluation_profile"], **result["provenance"],
                      compatibility_reviewed=True, output_ref="dummy-output.txt", output_manifest="output-manifest.json",
                      manifest_sha256=sha256((self.art/"output-manifest.json").read_bytes()).hexdigest())
        (self.d/"evaluation_inputs").mkdir()
        self.write("evaluation_inputs/"+model_id+".json",inputs)
        self.job = validate_job(submit(model_id,self.d)["job_id"], self.d)
        self.jid = self.job["job_id"]
        self.pkg = package_for(self.job)

    def write(self,file,data):
        (self.d/file).write_text(json.dumps(data),encoding="utf-8")

    def report(self,package=None):
        return validate_package(self.pkg if package is None else package, self.jid, self.d)

    def test_valid_package_and_repeatable_digest(self):
        report=self.report()
        self.assertTrue(report.valid,report.errors)
        self.assertEqual(report.checks["generated_outputs SHA-256"],"Verified")
        self.assertEqual(self.report(dict(reversed(list(self.pkg.items())))).package_digest,report.package_digest)

    def test_required_fields_and_identity(self):
        for field in ("job_id","model_id","model_name","evaluation_profile","dataset_split","model_version","provenance","dataset","output_manifest"):
            with self.subTest(field=field):
                self.assertFalse(self.report(dict(self.pkg,**{field:""})).valid)
        self.assertFalse(validate_package(self.pkg,"unknown",self.d).valid)
        self.assertFalse(self.report(dict(self.pkg,artifact_digests={})).valid)

    def test_absent_and_tampered_bytes_are_not_verified(self):
        (self.art/"dummy-output.txt").write_text("altered")
        r=self.report()
        self.assertFalse(r.valid)
        self.assertIn("not verified",r.checks["generated_outputs SHA-256"])
        self.assertTrue(any("mismatch" in e for e in r.errors))
        (self.art/"dummy-output.txt").unlink()
        r=self.report()
        self.assertFalse(r.valid)
        self.assertTrue(any("unavailable" in e for e in r.errors))

    def test_unsafe_paths_even_if_present_in_job(self):
        for ref in ("../../models.json","C:/Windows/win.ini","//server/share/file","file:stream","NUL.txt"):
            with self.subTest(ref=ref):
                job=deepcopy(self.job)
                job["inputs"]["output_ref"]=ref
                self.write("evaluation_jobs.json",[job])
                r=self.report(package_for(job))
                self.assertFalse(r.valid)
                self.assertTrue(any("Unsafe" in e for e in r.errors))

    def test_manifest_contents_checked_even_with_matching_digest(self):
        path=self.art/"output-manifest.json"
        path.write_text("{}")
        self.job["inputs"]["manifest_sha256"]=sha256(path.read_bytes()).hexdigest()
        self.write("evaluation_jobs.json",[self.job])
        r=self.report(package_for(self.job))
        self.assertFalse(r.valid)
        self.assertIn("Verified",r.checks["output_manifest SHA-256"])
        self.assertTrue(any("Invalid manifest" in e for e in r.errors))

    def test_local_runs_have_separate_histories_and_no_results(self):
        runner=LocalPrototypeExecutor()
        for _ in range(2):
            r=runner.run(self.jid,self.pkg,self.d)
            self.assertEqual([entry["status"] for entry in r["logs"]],["queued","preparing","running","completed"])
            self.assertIsNone(r["result_reference"])
            self.assertTrue(r["completed_at"])
        self.assertEqual(len({r["execution_id"] for r in executions(self.d)}),2)
        self.assertEqual(len(load_data(self.d)),len(load_data()))
        self.assertEqual(json.loads((self.d/"evaluation_jobs.json").read_text())[0]["status"],"ready_for_results")

    def test_executor_failure_persisted(self):
        runner=LocalPrototypeExecutor()
        with patch.object(runner,"collect",side_effect=RuntimeError("test exception")):
            runner.run(self.jid,self.pkg,self.d)
        record=executions(self.d)[0]
        self.assertEqual((record["execution_status"],record["failure_reason"]),("failed","test exception"))
        self.assertEqual(len(load_data(self.d)),len(load_data()))

    def test_precomputed_delegates_validation_and_cannot_verify(self):
        runner=PrecomputedExecutor()
        r=runner.run(self.jid,self.pkg,self.d,bundle=self.raw)
        self.assertEqual(r["execution_status"],"completed")
        self.assertEqual(r["result_reference"]["result_status"],"schema_valid")
        self.assertEqual(len(get_comparable_models(load_data(self.d),load_models(self.d/"models.json"))),len(load_data()))
        bad=runner.run(self.jid,self.pkg,self.d,bundle=b"{}")
        self.assertEqual(bad["execution_status"],"failed")
        self.assertEqual(len(load_data(self.d)),len(load_data()))

    def test_invalid_package_never_reaches_ingestion(self):
        (self.art/"dummy-output.txt").write_bytes(b"altered after preview")
        with patch("executors.ingest") as writer:
            record=PrecomputedExecutor().run(self.jid,self.pkg,self.d,bundle=self.raw)
            writer.assert_not_called()
        self.assertEqual(record["execution_status"], "failed")
        self.assertEqual(json.loads((self.d/"evaluation_jobs.json").read_text())[0]["status"],"ready_for_results")
        self.assertEqual(len(load_data(self.d)),len(load_data()))

    def test_library_execution_controls(self):
        from streamlit.testing.v1 import AppTest
        runner=LocalPrototypeExecutor()
        with patch("evaluation_job.DATA", self.d), patch("shared.load_models",return_value=load_models(self.d/"models.json")), patch("shared.load_data",return_value=load_data(self.d)), patch("execution_view.validate_package",side_effect=lambda pkg,jid: validate_package(pkg,jid,self.d)), patch("execution_view.executions",side_effect=lambda: executions(self.d)), patch("execution_view.LocalPrototypeExecutor") as factory:
            factory.return_value.run.side_effect=lambda jid,pkg: runner.run(jid,pkg,self.d)
            app=AppTest.from_file(str(DATA.parent/"app.py"),default_timeout=30).run()
            app.switch_page("pages/model_library.py").run()
            self.assertFalse(app.exception)
            next(b for b in app.button if b.label=="Run Local Prototype Validation").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(executions(self.d)[0]["execution_status"],"completed")
            (self.art/"dummy-output.txt").unlink()
            app.run()
            self.assertFalse(app.exception)
            self.assertFalse(any(b.label=="Run Local Prototype Validation" for b in app.button))
