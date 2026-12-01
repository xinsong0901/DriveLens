import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
import subscription_store as store

ROOT = Path(__file__).resolve().parents[1]


class SubscriptionTests(TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/"data/subscribers.json"

    def test_valid_missing_file_and_persistence(self):
        self.assertFalse(store.subscribe(" Demo@Example.com ", ["new_models"], path=self.path))
        data=json.loads(self.path.read_text())
        self.assertEqual(data[0]["email"],"demo@example.com")
        self.assertEqual(data[0]["topics"],["new_models"])
        self.assertEqual(data[0]["status"],"active")
        self.assertTrue(data[0]["created_at"].endswith("+00:00"))

    def test_invalid_does_not_create_file(self):
        for email in ["", "invalid", "demo@", "a b@example.com", "a@example..com"]:
            with self.subTest(email=email), self.assertRaisesRegex(ValueError,"valid email"):
                store.subscribe(email,["new_models"],path=self.path)
        self.assertFalse(self.path.exists())
        with self.assertRaises(ValueError):
            store.subscribe("demo@example.com",[],path=self.path)

    def test_duplicate_updates_topics_preserves_created_at(self):
        store.subscribe("demo@example.com",["new_models"],path=self.path)
        original=json.loads(self.path.read_text())[0]["created_at"]
        self.assertTrue(store.subscribe("DEMO@example.com",["gpu_evaluation"],path=self.path))
        records=json.loads(self.path.read_text())
        self.assertEqual(len(records),1)
        self.assertEqual(records[0]["topics"],["gpu_evaluation"])
        self.assertEqual(records[0]["created_at"],original)

    def test_empty_file_is_supported(self):
        self.path.parent.mkdir()
        self.path.write_text("")
        store.subscribe("demo@example.com",list(store.TOPICS),path=self.path)
        self.assertEqual(len(json.loads(self.path.read_text())),1)

    def test_corrupt_and_failed_write_preserve_bytes(self):
        self.path.parent.mkdir()
        self.path.write_text("not json")
        with self.assertRaisesRegex(ValueError,"couldn't save"):
            store.subscribe("demo@example.com",["new_models"],path=self.path)
        self.assertEqual(self.path.read_text(),"not json")
        self.path.write_text("[]")
        with patch("local_store.os.replace",side_effect=OSError("private path")):
            with self.assertRaisesRegex(ValueError,"couldn't save"):
                store.subscribe("demo@example.com",["new_models"],path=self.path)
        self.assertEqual(self.path.read_text(),"[]")
        self.assertFalse(list(self.path.parent.glob("*.tmp")))
        self.assertFalse(self.path.with_suffix(".json.lock").exists())

    def test_form_privacy_success_duplicate_and_validation(self):
        with patch.object(store,"SUBSCRIBERS_PATH",self.path):
            app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=30).run()
            app.switch_page("pages/subscribe.py").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.checkbox),4)
            self.assertTrue(all(c.value for c in app.checkbox))
            app.button[0].click().run()
            self.assertIn("valid email",app.error[0].value)
            app.text_input[0].set_value("demo@example.com")
            app.button[0].click().run()
            self.assertEqual(app.success[0].value,"You're subscribed.")
            app.checkbox[0].uncheck()
            app.button[0].click().run()
            self.assertEqual(app.success[0].value,"Subscription preferences updated.")
            self.assertNotIn("new_models",json.loads(self.path.read_text())[0]["topics"])
            fresh=AppTest.from_file(str(ROOT/"app.py"),default_timeout=30).run()
            fresh.switch_page("pages/subscribe.py").run()
            self.assertEqual(fresh.text_input[0].value,"")
            self.assertFalse(any("demo@example.com" in m.value for m in fresh.markdown))
            self.assertFalse(fresh.dataframe)

    def test_all_routes_render(self):
        app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=30).run()
        for page in ['overview','compare_models','model_library','add_model','methodology','about','subscribe']:
            app.switch_page(f"pages/{page}.py").run()
            self.assertFalse(app.exception,page)
        self.assertIn('title="Subscribe"',(ROOT/"app.py").read_text())
