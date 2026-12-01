"""Offline contract tests; these do not claim to test live OpenAI retrieval.

Known-model fixture based on https://drivedreamer2.github.io/ (2026-10-05).
"""
import copy
import io
import json
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from pathlib import Path
import research
from streamlit.testing.v1 import AppTest


def fixture():
    def fact(value):
        return {"value": value, "sources": ["project"]}
    return {"outcome": "found", "sources": [{"id": "project", "title": "DriveDreamer-2 official project", "type": "project", "url": "https://drivedreamer2.github.io/"}],
            "facts": {"name": fact("DriveDreamer-2"), "description": fact("Generates multi-view driving videos from user descriptions."),
                      "inputs": fact(["User descriptions"]), "outputs": fact(["Multi-view driving videos"]),
                      "project_url": fact("https://drivedreamer2.github.io/")}}


class ResearchTests(unittest.TestCase):
    def test_known_model_cited_draft(self):
        draft = research.research_model("DriveDreamer-2", Mock(research=Mock(return_value=fixture())))
        self.assertEqual(draft.name, "DriveDreamer-2")
        self.assertEqual(draft.worldlens_status, "verified_in_platform")
        self.assertEqual(draft.year, "Unknown")
        self.assertEqual(draft.field_sources["inputs"], ["project"])

    def test_benchmark_and_uncited_facts_are_discarded(self):
        payload = fixture()
        payload["benchmark_information"] = "Subject Fidelity 999"
        payload["worldlens_status"] = "ready"
        payload["facts"]["description"] = {"value": "Subject Fidelity 999", "sources": ["project"]}
        payload["facts"]["year"] = {"value": "2025", "sources": []}
        draft = research.build_draft(payload)
        self.assertEqual(draft.description, "Unknown")
        self.assertEqual(draft.year, "Unknown")
        self.assertNotIn("999", draft.benchmark_information)

    def test_input_and_provider_failures(self):
        for query in ["", "???", "https://", "ftp://example.com"]:
            with self.subTest(query=query), self.assertRaises(research.ResearchError):
                research.research_model(query)
        with patch("research.configured_provider", return_value=None), self.assertRaisesRegex(research.ResearchError, "configuration"):
            research.research_model("DriveDreamer-2")
        with self.assertRaisesRegex(research.ResearchError, "unavailable"):
            research.research_model("DriveDreamer-2", Mock(research=Mock(side_effect=RuntimeError("SECRET"))))
        for outcome in ["not_found", "ambiguous", "inaccessible"]:
            with self.subTest(outcome=outcome), self.assertRaises(research.ResearchError):
                research.research_model("Nonexistent-X", Mock(research=Mock(return_value={"outcome": outcome})))

    def test_openai_request_and_retrieved_sources(self):
        payload=fixture()
        result={"status": "completed", "output": [
            {"type": "web_search_call", "action": {"sources": [{"url": "https://drivedreamer2.github.io/"}]}},
            {"type": "message", "content": [{"type": "output_text", "text": json.dumps(payload)}]}]}
        with patch("research.urlopen", return_value=io.BytesIO(json.dumps(result).encode())) as send:
            draft=research.research_model("DriveDreamer-2",research.OpenAIResearchProvider("test-only"))
        self.assertEqual(draft.name,"DriveDreamer-2")
        body=json.loads(send.call_args.args[0].data)
        self.assertFalse(body["store"])
        self.assertEqual(body["tools"],[{"type":"web_search"}])
        self.assertEqual(body["tool_choice"],"required")
        result["output"]=result["output"][1:]
        with patch("research.urlopen", return_value=io.BytesIO(json.dumps(result).encode())), self.assertRaises(research.ResearchError):
            research.research_model("DriveDreamer-2",research.OpenAIResearchProvider("test-only"))

    def test_http_error_does_not_expose_details(self):
        with patch("research.urlopen",side_effect=HTTPError("https://api.openai.com",401,"SECRET",{},None)):
            with self.assertRaisesRegex(research.ResearchError,"authentication") as error:
                research.research_model("DriveDreamer-2",research.OpenAIResearchProvider("test-only"))
        self.assertNotIn("SECRET",str(error.exception))

    def test_review_calls_existing_writer_and_marks_edits(self):
        draft=research.build_draft(fixture())
        with patch("research.register_model") as save:
            research.register_reviewed_draft(draft,"Reviewed Model","Human-reviewed summary","2026","Geometry","","","")
        profile=save.call_args.kwargs["research_profile"]
        self.assertEqual(profile["worldlens_status"],"not_evaluated")
        self.assertEqual(profile["benchmark_information"],"Unknown")
        self.assertNotIn("name",profile["field_sources"])
        self.assertIn("name",profile["human_edited_fields"])

    def test_ui_review_gate_and_missing_provider(self):
        root=Path(research.__file__).parent
        before=(root/'data/models.json').read_bytes()
        with patch("research.configured_provider",return_value=None):
            app=AppTest.from_file(str(root/'app.py'),default_timeout=30).run()
            app.switch_page('pages/add_model.py').run()
            self.assertFalse(app.exception)
            self.assertTrue(any('requires an OpenAI API key' in item.value for item in app.info))
            app.text_input[-1].set_value('DriveDreamer-2')
            app.button[1].click().run()
            self.assertTrue(app.error)
        with patch("research.research_model",return_value=research.build_draft(fixture())), patch("research.register_reviewed_draft") as save:
            app.button[1].click().run()
            self.assertFalse(app.exception)
            app.button[-1].click().run()
            save.assert_not_called()
            app.checkbox[0].check().run()
            app.button[-1].click().run()
            save.assert_called_once()
        self.assertEqual((root/'data/models.json').read_bytes(),before)


if __name__ == '__main__':
    unittest.main()
