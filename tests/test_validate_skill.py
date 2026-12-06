import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_skill.py"
SPEC = importlib.util.spec_from_file_location("validate_skill", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "demo-skill"
        self.root.mkdir()
        (self.root / "references").mkdir()
        (self.root / "references" / "guide.md").write_text("# Guide\n", encoding="utf-8")
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n\n'
            '[Guide](references/guide.md)\n', encoding="utf-8"
        )

    def tearDown(self):
        self.temp.cleanup()

    def validate(self):
        return validator.validate(self.root)

    def test_accepts_valid_minimal_package(self):
        result = self.validate()
        self.assertEqual(result["errors"], [])

    def test_missing_skill_file_is_error(self):
        (self.root / "SKILL.md").unlink()
        self.assertTrue(self.validate()["errors"])

    def test_unavailable_package_root_is_a_finding_not_a_traceback(self):
        result = validator.validate(self.root / "missing")
        self.assertTrue(any("root is unavailable" in item["message"] for item in result["errors"]))

    def test_oversized_skill_file_is_rejected_within_read_limit(self):
        (self.root / "SKILL.md").write_bytes(b"x" * (1024 * 1024 + 1))
        result = self.validate()
        self.assertTrue(result["errors"])
        self.assertLessEqual(len(str(result)), 500)

    def test_invalid_utf8_skill_file_is_rejected(self):
        (self.root / "SKILL.md").write_bytes(b"---\nname: demo-skill\ndescription: \xff\n---\n")
        self.assertTrue(self.validate()["errors"])

    def test_fifo_skill_file_is_rejected_without_blocking(self):
        import os
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO creation is unavailable")
        (self.root / "SKILL.md").unlink()
        os.mkfifo(self.root / "SKILL.md")
        self.assertTrue(self.validate()["errors"])

    def test_markdown_traversal_has_a_visible_entry_limit(self):
        for index in range(2001):
            (self.root / "references" / f"entry-{index}.txt").touch()
        result = self.validate()
        self.assertTrue(any("entry limit" in item["message"] for item in result["warnings"]))

    def test_unreadable_reference_directory_produces_incomplete_warning(self):
        original_scandir = validator.os.scandir

        def guarded(path):
            if Path(path) == self.root / "references":
                raise PermissionError("synthetic restriction")
            return original_scandir(path)

        with patch.object(validator.os, "scandir", guarded):
            result = self.validate()
        self.assertTrue(any("incomplete" in item["message"] for item in result["warnings"]))

    def test_malformed_frontmatter_is_error(self):
        (self.root / "SKILL.md").write_text("---\nname: demo-skill\ndescription: [\n---\n", encoding="utf-8")
        self.assertGreaterEqual(len(self.validate()["errors"]), 1)

    def test_invalid_skill_name_is_error(self):
        (self.root / "SKILL.md").write_text(
            '---\nname: Bad Name\ndescription: A sample skill used for validation tests.\n---\n', encoding="utf-8"
        )
        self.assertTrue(self.validate()["errors"])

    def test_missing_reference_and_path_escape_are_errors(self):
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '[Missing](references/missing.md) [Escape](../secret.md)\n', encoding="utf-8"
        )
        self.assertGreaterEqual(len(self.validate()["errors"]), 2)

    def test_empty_and_whitespace_markdown_link_targets_are_structured_errors(self):
        for target in ("", " ", "\t"):
            with self.subTest(target=target):
                (self.root / "SKILL.md").write_text(
                    '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
                    f'[Malformed]({target})\n', encoding="utf-8"
                )
                result = self.validate()
                self.assertTrue(result["errors"])
                self.assertTrue(any("link target" in item["message"].casefold() for item in result["errors"]))

    def test_malformed_url_link_is_a_structured_error(self):
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '[Malformed](http://[)\n', encoding="utf-8"
        )
        result = self.validate()
        self.assertTrue(any("link target" in item["message"].casefold() for item in result["errors"]))

    def test_non_regular_link_target_is_rejected(self):
        import os
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO creation is unavailable")
        os.mkfifo(self.root / "references" / "target.fifo")
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '[FIFO](references/target.fifo)\n', encoding="utf-8"
        )
        result = self.validate()
        self.assertTrue(any("regular file or directory" in item["message"] for item in result["errors"]))

    def test_markdown_link_through_symlink_ancestor_is_rejected(self):
        outside = Path(self.temp.name) / "outside-resources"
        outside.mkdir()
        (outside / "secret.md").write_text("SENTINEL_OUTSIDE", encoding="utf-8")
        try:
            (self.root / "references" / "linked").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlinks are unavailable")
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '[External](references/linked/secret.md)\n', encoding="utf-8"
        )
        result = self.validate()
        self.assertTrue(result["errors"])
        self.assertNotIn("SENTINEL_OUTSIDE", str(result))

    def test_unbalanced_fence_unsafe_credential_and_maintainer_path_warn(self):
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '```bash\nbench --admin-password secret\n/home/alice/project\n', encoding="utf-8"
        )
        result = self.validate()
        self.assertGreaterEqual(len(result["warnings"]), 3)

    def test_compatibility_evidence_requires_recognized_fields_and_status(self):
        (self.root / "references" / "compatibility-evidence.json").write_text(
            '{"schema_version": 1, "products": [{"name": "frappe"}]}', encoding="utf-8"
        )
        result = self.validate()
        self.assertTrue(result["errors"])

    def test_malformed_compatibility_json_is_error(self):
        (self.root / "references" / "compatibility-evidence.json").write_text("{invalid", encoding="utf-8")
        self.assertTrue(self.validate()["errors"])

    def test_directory_name_check_is_opt_in_for_distributable_package(self):
        result = validator.validate(self.root, package_dir=self.root.parent / "wrong-name")
        self.assertTrue(any("directory name" in item["message"] for item in result["errors"]))

    def test_package_dir_must_be_the_package_root_actually_validated(self):
        package = self.root.parent / "staged" / "demo-skill"
        package.mkdir(parents=True)
        result = validator.validate(self.root, package_dir=package)
        self.assertTrue(any("same existing directory" in item["message"] for item in result["errors"]))

    def test_valid_staged_package_name_matches_frontmatter(self):
        result = validator.validate(self.root, package_dir=self.root)
        self.assertFalse(any("directory name" in item["message"] for item in result["errors"]))

    def test_symlinked_skill_is_rejected_without_reading_target(self):
        external = Path(self.temp.name) / "outside-skill.md"
        external.write_text("secret content", encoding="utf-8")
        (self.root / "SKILL.md").unlink()
        try:
            (self.root / "SKILL.md").symlink_to(external)
        except (OSError, NotImplementedError):
            self.skipTest("file symlinks are unavailable")
        result = self.validate()
        self.assertTrue(result["errors"])
        self.assertNotIn("secret content", str(result))

    def test_symlinked_reference_directory_is_not_scanned(self):
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        (outside / "leak.md").write_text("/home/alice/private", encoding="utf-8")
        shutil.rmtree(self.root / "references")
        try:
            (self.root / "references").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlinks are unavailable")
        result = self.validate()
        self.assertFalse(any("maintainer-specific" in item["message"] for item in result["warnings"]))

    def test_symlinked_evidence_is_rejected_without_reading_target(self):
        external = Path(self.temp.name) / "outside.json"
        external.write_text('{"synthetic_secret":"NOT FOR OUTPUT"}', encoding="utf-8")
        evidence = self.root / "references" / "compatibility-evidence.json"
        try:
            evidence.symlink_to(external)
        except (OSError, NotImplementedError):
            self.skipTest("file symlinks are unavailable")
        result = self.validate()
        self.assertTrue(result["errors"])
        self.assertNotIn("NOT FOR OUTPUT", str(result))

    def test_closing_fence_must_match_opening_marker(self):
        (self.root / "SKILL.md").write_text(
            '---\nname: demo-skill\ndescription: A sample skill used for validation tests.\n---\n'
            '```python\nprint("safe")\n~~~\n', encoding="utf-8"
        )
        self.assertTrue(any("code fence" in item["message"] for item in self.validate()["errors"]))


if __name__ == "__main__":
    unittest.main()
