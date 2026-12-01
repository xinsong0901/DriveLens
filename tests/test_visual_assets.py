"""Local integrity, fixed-crop fidelity, and graceful missing-file behavior."""
from hashlib import sha256
import json
from pathlib import Path
from unittest import TestCase, skip
from unittest.mock import patch

from PIL import Image, ImageChops, ImageStat
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
SCENE = "028a3f3a237e469cb099f6d9c8e7f2f4_gen0"
MEDIA = ROOT / "assets" / "comparisons" / SCENE


class VisualAssetTests(TestCase):
    @skip("Legacy GIF assets intentionally excluded from the public release; redistribution scope unresolved.")
    def test_sources_frames_and_fixed_crop(self):
        meta = json.loads((MEDIA / "metadata.json").read_text())
        focus = json.loads((MEDIA / "focus/metadata.json").read_text())
        self.assertEqual(meta["dataset"], "worldbench/videogen")
        self.assertEqual(len(meta["assets"]), 6)
        self.assertEqual(focus["crop_box"], [320, 210, 720, 435])
        crops = {row["file"]: row for row in focus["assets"]}
        for row in meta["assets"]:
            name = row["file"]
            with self.subTest(file=name):
                self.assertEqual((row["scene_id"], row["camera"]), (SCENE, "CAM_FRONT"))
                self.assertTrue(row["source_url"].startswith(
                    "https://huggingface.co/datasets/worldbench/videogen/resolve/" + row["dataset_revision"] + "/"))
                if name in {"magicdrive.gif", "dreamforge.gif", "xscene.gif"}:
                    slug = Path(name).stem
                    self.assertEqual(row["source_archive"], f"nuscenes/{slug}/gif_w_box.zip")
                    self.assertEqual(row["archive_member"], f"{slug}/gif_with_img_box/{SCENE}/{meta['scene_token']}_CAM_FRONT.gif")
                full, crop = MEDIA/name, MEDIA/"focus"/name
                self.assertEqual(sha256(full.read_bytes()).hexdigest(), row["sha256"])
                self.assertEqual(sha256(crop.read_bytes()).hexdigest(), crops[name]["sha256"])
                with Image.open(full) as src, Image.open(crop) as dst:
                    self.assertEqual(src.size, (row["width"], row["height"]))
                    self.assertEqual(dst.size, (800,450))
                    self.assertEqual(src.n_frames, dst.n_frames)
                    self.assertEqual(src.n_frames, row["frames"])
                    for i in range(src.n_frames):
                        src.seek(i); dst.seek(i)
                        self.assertEqual(src.info["duration"], row["frame_durations_ms"][i])
                        self.assertEqual(dst.info["duration"], src.info["duration"])
                        expected = src.convert("RGB").crop((320,210,720,435)).resize(dst.size, Image.Resampling.LANCZOS)
                        # GIF palette quantization is lossy; compare the actual corresponding frame.
                        self.assertLess(max(ImageStat.Stat(ImageChops.difference(expected,dst.convert("RGB"))).mean), 5)

    def test_missing_reconstruction_preserves_other_evidence(self):
        from reconstruction_view import ASSET_DIR
        app = AppTest.from_file(str(ROOT/"app.py"), default_timeout=30).run()
        app.switch_page("pages/compare_models.py").run()
        original = Path.read_bytes
        def read(path):
            if path == ASSET_DIR/"magicdrive_depth.png":
                raise FileNotFoundError(path)
            return original(path)
        with patch.object(Path, "read_bytes", read):
            app.multiselect[0].set_value(["MagicDrive", "DreamForge"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 2)
        self.assertEqual(sum('<img src=' in m.value for m in app.markdown), 5)
        self.assertTrue(any("Depth Map for MagicDrive" in w.value for w in app.warning))

    def test_reconstruction_provenance_and_crops(self):
        from reconstruction_view import ASSET_DIR, MODEL_ASSETS
        from shared import load_models
        meta=json.loads((ASSET_DIR/"metadata.json").read_text())
        self.assertEqual(set(MODEL_ASSETS), {m["id"] for m in load_models()})
        self.assertEqual(sha256((ASSET_DIR/"figure5.png").read_bytes()).hexdigest(),meta["source_sha256"])
        with Image.open(ASSET_DIR/"figure5.png") as original:
            for ident, asset in meta["assets"].items():
                for row in asset["files"].values():
                    path=ASSET_DIR/row["file"]
                    self.assertEqual(sha256(path.read_bytes()).hexdigest(),row["sha256"])
                    with Image.open(path) as crop:
                        self.assertEqual(crop.size,(row["width"],row["height"]))
                        self.assertEqual(crop.tobytes(),original.crop(row["crop_box"]).tobytes())
                    self.assertTrue(row["derived_asset"])

    def test_reference_and_removed_explorer_navigation(self):
        app=AppTest.from_file(str(ROOT/"app.py"), default_timeout=30).run()
        app.switch_page("pages/compare_models.py").run()
        app.toggle[0].set_value(True).run()
        self.assertFalse(app.exception)
        self.assertEqual(sum('<img src=' in m.value for m in app.markdown),9)
        self.assertFalse(any("Visual Explorer" in b.label for b in app.button))
        self.assertFalse((ROOT/"pages/visual_explorer.py").exists())
        routing=(ROOT/"app.py").read_text()
        self.assertNotIn("visual_explorer",routing)
        self.assertNotIn("visual-explorer",routing)
        self.assertFalse(any("data:image/gif" in m.value for m in app.markdown))
