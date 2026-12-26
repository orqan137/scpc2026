"""Exercise manifest verification outside the default generation directory."""

import tempfile
import unittest
from pathlib import Path

import generate
import validate


class ManifestPathsTest(unittest.TestCase):
    def test_custom_output_keeps_source_checks_and_pack_separation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "custom pack"
            manifest = generate.generate(root)
            manifest_path = root / "manifest.json"
            inputs, oracles = generate.build_documents()

            def check():
                errors = []
                validate.check_separation(root, errors)
                validate.validate_manifest(
                    manifest_path,
                    {item["scenario_id"]: item for item in inputs},
                    {item["scenario_id"]: item for item in oracles},
                    errors,
                )
                return errors

            self.assertEqual(check(), [])
            manifest["validator_sha256"] = "0" * 64
            manifest["schemas"]["app_input"]["sha256"] = "0" * 64
            generate.write_json(manifest_path, manifest)
            generate.write_json(root / "app-input" / "misplaced.json", oracles[0])
            errors = check()
            self.assertTrue(any("/validator_sha256" in error for error in errors))
            self.assertTrue(any("/schemas/app_input/sha256" in error for error in errors))
            self.assertTrue(any("expected safeshare_app_input" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
