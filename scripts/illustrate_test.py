"""Tests for scripts/illustrate.py (stdlib unittest, no network).
Run: python3 -I -m unittest discover -s scripts -p '*_test.py' -v
"""
import base64
import io
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import illustrate  # noqa: E402

NO_TEXT = "No text, no letters, no logos, no UI writing."


class BuildPrompt(unittest.TestCase):
    def test_build_prompt_joins_style_then_scene_and_forbids_text(self):
        p = illustrate.build_prompt("STYLE LINE", "a laptop on a desk")
        self.assertTrue(p.startswith("STYLE LINE"))
        self.assertIn("a laptop on a desk", p)
        self.assertTrue(p.rstrip().endswith(NO_TEXT))


class RequestBody(unittest.TestCase):
    def test_request_body_sets_image_modality_and_ratio(self):
        b = illustrate.request_body("prompt", "16:9", illustrate.DEFAULT_MODEL)
        self.assertEqual(b["modalities"], ["image", "text"])
        self.assertEqual(b["image_config"], {"aspect_ratio": "16:9"})
        self.assertEqual(b["model"], "google/gemini-nano-banana-3")
        self.assertEqual(b["messages"], [{"role": "user", "content": "prompt"}])


class ExtractImage(unittest.TestCase):
    def test_extract_image_decodes_data_url(self):
        raw = b"\x89PNG fake bytes"
        url = "data:image/png;base64," + base64.b64encode(raw).decode()
        resp = {"choices": [{"message": {"images": [{"image_url": {"url": url}}]}}]}
        self.assertEqual(illustrate.extract_image(resp), raw)

    def test_extract_image_without_image_exits_with_model_text(self):
        resp = {"choices": [{"message": {"content": "I cannot draw that", "images": []}}]}
        with self.assertRaises(SystemExit) as ctx:
            illustrate.extract_image(resp)
        self.assertIn("I cannot draw that", str(ctx.exception.code))

    def test_extract_image_with_api_error_exits_with_error_message(self):
        resp = {"error": {"message": "Insufficient credits"}}
        with self.assertRaises(SystemExit) as ctx:
            illustrate.extract_image(resp)
        self.assertIn("Insufficient credits", str(ctx.exception.code))


class DerivedFiles(unittest.TestCase):
    def test_derived_files_names_raw_png_site_webp_and_og_jpeg(self):
        files = illustrate.derived_files("reask", "/r/site/public/img", "/r/site/assets/og")
        self.assertEqual(files["png"], os.path.join(illustrate.SCENES, "raw", "reask.png"))
        self.assertEqual(files["webp"], "/r/site/public/img/reask.webp")
        self.assertEqual(files["jpg"], "/r/site/assets/og/reask.jpg")


class ApiKey(unittest.TestCase):
    def test_missing_key_exits_without_printing_env(self):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "SECRET_MARKER": "zz-secret"}):
            with redirect_stdout(out), redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
                illustrate.api_key()
        self.assertIn("OPENROUTER_API_KEY", str(ctx.exception.code))
        self.assertNotIn("zz-secret", str(ctx.exception.code) + out.getvalue() + err.getvalue())


if __name__ == "__main__":
    unittest.main()
