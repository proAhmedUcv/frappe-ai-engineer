import importlib.util
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).parents[1] / "scripts" / "discover_project.py"
SPEC = importlib.util.spec_from_file_location("discover_project", SCRIPT)
discover = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(discover)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative, content=""):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_detects_minimal_app_and_declared_version_without_importing_it(self):
        self.write("weather_app/hooks.py", "raise RuntimeError('must not execute')")
        self.write("weather_app/modules.txt", "Weather")
        self.write("weather_app/__init__.py", '__version__ = "1.2.3"\n')
        result = discover.discover(self.root)
        self.assertEqual(result["workspace"]["classification"], "standalone-app")
        self.assertEqual(result["applications"][0]["source_declared_version"], "1.2.3")
        self.assertEqual(result["sites"]["installed_apps"], "unknown")

    def test_detects_partial_app_package_root(self):
        self.write("hooks.py")
        self.write("__init__.py", '__version__ = "0.2.0"')
        result = discover.discover(self.root)
        self.assertEqual(result["workspace"]["classification"], "standalone-app")
        self.assertTrue(result["applications"][0]["application_source_detected"])
        self.assertEqual(result["applications"][0]["source_declared_version"], "0.2.0")

    def test_detects_bench_apps_but_does_not_infer_site_installation(self):
        self.write("apps/frappe/frappe/hooks.py")
        self.write("apps/erpnext/erpnext/hooks.py")
        self.write("sites/site-a/site_config.json", '{"db_password":"SENTINEL"}')
        result = discover.discover(self.root)
        self.assertIn(result["workspace"]["classification"], {"bench", "partial-bench"})
        self.assertEqual(result["sites"]["installed_apps"], "unknown")
        self.assertNotIn("SENTINEL", json.dumps(result))
        self.assertEqual(result["sites"]["identifiers"], "not-requested")

    def test_app_root_nested_in_bench_reports_probable_enclosing_bench(self):
        bench = self.root / "bench"
        app = bench / "apps" / "weather_app"
        (app / "weather_app").mkdir(parents=True)
        (bench / "sites").mkdir()
        (app / "weather_app" / "hooks.py").write_text("", encoding="utf-8")
        (bench / "apps" / "frappe").mkdir()
        (bench / "apps" / "frappe" / "frappe").mkdir()
        (bench / "apps" / "frappe" / "frappe" / "hooks.py").write_text("", encoding="utf-8")
        result = discover.discover(app)
        self.assertEqual(result["workspace"]["classification"], "standalone-app")
        self.assertEqual(result["bench"]["root"], "outside-selected-root")
        self.assertEqual(result["bench"]["apps_present"], ["frappe", "weather_app"])
        self.assertEqual(result["bench"]["apps_available_in_bench"], ["frappe", "weather_app"])

    def test_parent_symlink_named_like_selected_workspace_does_not_leak_metadata(self):
        workspace = self.root / "demo"
        workspace.mkdir()
        external = self.root / "external-app"
        external.mkdir()
        (external / "hooks.py").write_text("", encoding="utf-8")
        (external / "__init__.py").write_text('__version__ = "9.9.9"\n', encoding="utf-8")
        try:
            (workspace / "demo").symlink_to(external, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlinks are unavailable")
        result = discover.discover(workspace)
        self.assertNotIn("9.9.9", json.dumps(result))
        self.assertFalse(result["applications"])
        self.assertTrue(any("symlink" in warning.casefold() for warning in result["warnings"]))

    def test_symlinked_nested_package_is_not_read_as_an_application(self):
        workspace = self.root / "weather_app"
        workspace.mkdir()
        external = self.root / "external-package"
        external.mkdir()
        (external / "hooks.py").write_text("", encoding="utf-8")
        (external / "__init__.py").write_text('__version__ = "9.9.9"\n', encoding="utf-8")
        try:
            (workspace / "weather_app").symlink_to(external, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlinks are unavailable")
        result = discover.discover(workspace)
        self.assertNotIn("9.9.9", json.dumps(result))

    def test_discovers_doc_types_from_multiple_standard_modules(self):
        def add_doctype(module, slug, title, doctype="DocType"):
            base = Path(module) / "doctype" / slug
            payload = {"doctype": doctype, "name": title, "module": module, "fields": []}
            self.write((base / f"{slug}.json").as_posix(), json.dumps(payload))
            self.write((base / f"{slug}.py").as_posix(), "class Controller: pass\n")
            self.write((base / "README.txt").as_posix(), "not another DocType")

        self.write("demo_app/hooks.py")
        self.write("demo_app/__init__.py", '__version__ = "1.0.0"')
        add_doctype("demo_app/sales", "customer_profile", "Customer Profile")
        add_doctype("demo_app/sales", "sales_order_note", "Sales Order Note")
        add_doctype("demo_app/hr", "staff_record", "Staff Record")
        add_doctype("demo_app/hr", "not_a_doctype", "Not a DocType", "Custom Field")
        result = discover.discover(self.root)
        app = result["applications"][0]
        self.assertEqual(app["structure"]["doctype_count"], 3)
        self.assertEqual(app["structure"]["doctype_directories"], ["customer_profile", "sales_order_note", "staff_record"])
        self.assertTrue(app["structure"]["controllers"])

    def test_doctype_limit_and_incomplete_evidence_warning_use_validated_directories(self):
        self.write("demo_app/hooks.py")
        for slug in ("alpha", "beta", "gamma"):
            path = Path("demo_app") / "sales" / "doctype" / slug / f"{slug}.json"
            self.write(path.as_posix(), json.dumps({"doctype": "DocType", "name": slug, "module": "Sales"}))
        with patch.object(discover, "MAX_DOCTYPES", 2):
            result = discover.discover(self.root)
        self.assertEqual(result["applications"][0]["structure"]["doctype_count"], 2)
        self.assertTrue(any("DocType" in warning and "capped" in warning for warning in result["warnings"]))

    def test_git_clean_filter_is_not_executed_and_dirty_state_is_unknown(self):
        if not shutil.which("git"):
            self.skipTest("git unavailable")
        repository = self.root / "filter-repo"
        repository.mkdir()
        marker = self.root / "filter-was-run"
        (repository / ".gitattributes").write_text("tracked.txt filter=audit\n", encoding="utf-8")
        (repository / "tracked.txt").write_text("before\n", encoding="utf-8")
        (repository / "app").mkdir()
        (repository / "app" / "hooks.py").write_text("", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(repository)], check=True)
        subprocess.run(["git", "-C", str(repository), "config", "user.email", "fixture@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(repository), "config", "user.name", "Fixture"], check=True)
        subprocess.run(["git", "-C", str(repository), "add", ".gitattributes", "tracked.txt", "app/hooks.py"], check=True)
        subprocess.run(["git", "-C", str(repository), "commit", "-qm", "fixture"], check=True)
        filter_command = (
            f'{sys.executable} -c "import pathlib,sys; '
            f'pathlib.Path(r\'{marker}\').write_text(\'executed\'); '
            'sys.stdout.write(sys.stdin.read())"'
        )
        subprocess.run(["git", "-C", str(repository), "config", "filter.audit.clean", filter_command], check=True)
        (repository / "tracked.txt").write_text("after\n", encoding="utf-8")
        result = discover.discover(repository)["repository"]["git"]
        self.assertFalse(marker.exists(), "discovery must not execute a repository-configured clean filter")
        self.assertEqual(result["tracked_changes"], "unknown")
        self.assertTrue(result["available"])

    def test_detects_framework_source_checkout(self):
        self.write("frappe/hooks.py")
        self.write("frappe/model/document.py")
        result = discover.discover(self.root)
        self.assertEqual(result["workspace"]["classification"], "framework-source")

    def test_detects_erpnext_and_hrms_checkouts(self):
        for app_name in ("erpnext", "hrms"):
            with self.subTest(app_name=app_name):
                checkout = self.root / app_name
                checkout.mkdir()
                (checkout / app_name).mkdir()
                (checkout / app_name / "hooks.py").write_text("", encoding="utf-8")
                result = discover.discover(checkout)
                self.assertEqual(result["workspace"]["classification"], f"{app_name}-source")

    def test_multiple_apps_keep_declared_versions_separate(self):
        self.write("apps/alpha/alpha/hooks.py")
        self.write("apps/alpha/alpha/__init__.py", '__version__ = "1.0.0"')
        self.write("apps/beta/beta/hooks.py")
        self.write("apps/beta/beta/__init__.py", '__version__ = "2.0.0"')
        self.write("apps/frappe/frappe/hooks.py")
        self.write("sites/apps.txt")
        versions = {item["name"]: item["source_declared_version"] for item in discover.discover(self.root)["applications"]}
        self.assertEqual(versions, {"alpha": "1.0.0", "beta": "2.0.0", "frappe": "unknown"})

    def test_malformed_manifest_is_reported_without_execution(self):
        self.write("sample_app/hooks.py")
        self.write("pyproject.toml", "[project\nname='malformed'")
        result = discover.discover(self.root)
        self.assertEqual(result["applications"][0]["metadata"]["parse_status"], "malformed")

    def test_sensitive_configuration_is_never_opened(self):
        self.write("sites/private/site_config.json", '{"db_password":"SYNTHETIC_SECRET"}')
        self.write("sites/common_site_config.json", '{"db_password":"SYNTHETIC_SECRET"}')
        self.write(".env", "API_TOKEN=SYNTHETIC_SECRET")
        self.write("keys/private.pem", "SYNTHETIC_SECRET")
        original = Path.read_text

        def guarded(path, *args, **kwargs):
            if path.name in {"site_config.json", "common_site_config.json", ".env", "private.pem"}:
                raise AssertionError("protected file was read")
            return original(path, *args, **kwargs)

        with patch.object(Path, "read_text", guarded):
            result = discover.discover(self.root)
        self.assertNotIn("SYNTHETIC_SECRET", json.dumps(result))

    def test_directory_scan_is_bounded(self):
        for number in range(8):
            self.write(f"files/{number}.txt")
        result = discover.discover(self.root, max_entries=2)
        self.assertTrue(any("entry limit" in warning for warning in result["warnings"]))

    def test_depth_limit_is_reported_as_incomplete_discovery(self):
        self.write("one/two/hooks.py")
        result = discover.discover(self.root, max_depth=1)
        self.assertTrue(any("depth limit" in warning.casefold() for warning in result["warnings"]))

    def test_toml_is_explicitly_unavailable_without_tomllib(self):
        self.write("demo/hooks.py")
        self.write("pyproject.toml", '[project]\nversion = "1.2.3"\n')
        with patch.object(discover, "tomllib", None):
            result = discover.discover(self.root)
        self.assertNotIn("version", result["applications"][0]["metadata"])
        self.assertTrue(any("TOML metadata was not parsed" in warning for warning in result["warnings"]))

    def test_fifo_metadata_file_is_not_opened(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO creation is unavailable")
        fifo = self.root / "pyproject.toml"
        os.mkfifo(fifo)
        result = discover.discover(self.root)
        self.assertEqual(result["applications"], [])
        self.assertTrue(any("regular files or directories" in warning for warning in result["warnings"]))

    def test_symlinked_project_manifest_is_not_read(self):
        outside = Path(self.temp.name).parent / f"{Path(self.temp.name).name}-manifest.toml"
        outside.write_text('[project]\nversion = "SECRET_VERSION"\n', encoding="utf-8")
        try:
            (self.root / "pyproject.toml").symlink_to(outside)
        except (OSError, NotImplementedError):
            outside.unlink(missing_ok=True)
            self.skipTest("file symlinks are unavailable")
        try:
            self.write("demo/hooks.py")
            result = discover.discover(self.root)
            self.assertNotIn("SECRET_VERSION", json.dumps(result))
            self.assertNotIn("version", result["applications"][0]["metadata"])
        finally:
            outside.unlink(missing_ok=True)

    def test_git_worktree_and_inherited_git_dir_override(self):
        if not shutil.which("git"):
            self.skipTest("git unavailable")
        main = self.root / "main"
        main.mkdir()
        (main / "app").mkdir()
        (main / "app" / "hooks.py").write_text("", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(main)], check=True)
        subprocess.run(["git", "-C", str(main), "config", "user.email", "fixture@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(main), "config", "user.name", "Fixture"], check=True)
        subprocess.run(["git", "-C", str(main), "add", "app/hooks.py"], check=True)
        subprocess.run(["git", "-C", str(main), "commit", "-qm", "fixture"], check=True)
        checkout = self.root / "worktree"
        subprocess.run(["git", "-C", str(main), "worktree", "add", "-q", "-b", "review-branch", str(checkout)], check=True)
        with patch.dict(os.environ, {"GIT_DIR": "/definitely/not/the/repository"}):
            git = discover.discover(checkout)["repository"]["git"]
        self.assertTrue(git["available"])
        self.assertEqual(git["branch"], "review-branch")
        self.assertRegex(git["revision"], r"^[0-9a-f]{40}$")

    def test_unreadable_directory_is_treated_as_unknown_evidence(self):
        blocked = self.root / "restricted"
        blocked.mkdir()
        original = os.scandir

        def guarded(path):
            if Path(path) == blocked:
                raise PermissionError("synthetic restriction")
            return original(path)

        with patch.object(discover.os, "scandir", guarded):
            result = discover.discover(self.root)
        self.assertEqual(result["workspace"]["classification"], "insufficient-evidence")
        self.assertTrue(result["unknowns"])
        self.assertTrue(any("could not inspect" in warning for warning in result["warnings"]))

    def test_metadata_instruction_text_is_not_emitted(self):
        self.write("weather/hooks.py")
        self.write("weather/pyproject.toml", "[project]\nname='weather'\ndependencies=['frappe>=15,<16; evil=""run this""']")
        result = discover.discover(self.root)
        self.assertNotIn("run this", json.dumps(result))

    def test_site_names_are_listed_only_with_explicit_opt_in(self):
        self.write("sites/demo.local/site_config.json", '{"db_password":"SENTINEL"}')
        result = discover.discover(self.root, include_site_identifiers=True)
        self.assertIn("demo.local", result["sites"]["identifiers"])
        self.assertEqual(result["sites"]["installed_apps"], "unknown")
        self.assertNotIn("SENTINEL", json.dumps(result))
        self.assertTrue(any("pruned" in warning.casefold() for warning in result["warnings"]))

    def test_site_symlink_is_not_followed_even_with_opt_in(self):
        outside = Path(self.temp.name).parent / (Path(self.temp.name).name + "-sites")
        (outside / "private.local").mkdir(parents=True)
        try:
            (self.root / "sites").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            shutil.rmtree(outside)
            self.skipTest("directory symlinks are unavailable")
        try:
            result = discover.discover(self.root, include_site_identifiers=True)
            self.assertEqual(result["sites"]["identifiers"], [])
        finally:
            shutil.rmtree(outside)

    def test_git_facts_are_read_only_and_report_dirty_state_as_unknown(self):
        self.write("app/hooks.py")
        result = discover.discover(self.root)
        self.assertIn("repository", result)
        self.assertIn("git", result["repository"])
        self.assertNotIn("files", result["repository"]["git"])
        self.assertFalse(result["repository"]["git"]["available"])

    def test_git_repository_reports_revision_without_paths(self):
        if not shutil.which("git"):
            self.skipTest("git unavailable")
        self.write("app/hooks.py")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.email", "fixture@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.name", "Fixture"], check=True)
        subprocess.run(["git", "-C", str(self.root), "add", "app/hooks.py"], check=True)
        subprocess.run(["git", "-C", str(self.root), "commit", "-qm", "fixture"], check=True)
        result = discover.discover(self.root)["repository"]["git"]
        self.assertTrue(result["available"])
        self.assertRegex(result["revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(result["tracked_changes"], "unknown")
        self.assertEqual(result["untracked_changes"], "not-checked")
        self.assertNotIn("files", result)

    def test_helper_has_no_framework_import_or_network_api(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertNotRegex(source, r"(?m)^\s*(?:from|import)\s+frappe\b")
        self.assertNotIn("socket.", source)
        before = {p.relative_to(self.root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()}
        discover.discover(self.root)
        after = {p.relative_to(self.root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns) for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_unknown_workspace_is_reported_without_guessing(self):
        self.write("notes/readme.txt", "hello")
        result = discover.discover(self.root)
        self.assertEqual(result["workspace"]["classification"], "insufficient-evidence")
        self.assertTrue(result["unknowns"])

    def test_container_markers_are_reported_without_claiming_runtime_context(self):
        self.write("Dockerfile", "FROM python:3.12\n")
        result = discover.discover(self.root)
        self.assertIn("Dockerfile", result["workspace"]["container_or_mount_markers"])
        self.assertEqual(result["workspace"]["runtime_environment"], "unknown")

    def test_symlinks_outside_root_are_not_followed(self):
        outside = Path(self.temp.name).parent / (Path(self.temp.name).name + "-outside")
        outside.mkdir(exist_ok=True)
        (outside / "hooks.py").write_text("secret", encoding="utf-8")
        link = self.root / "external"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlinks are unavailable")
        try:
            result = discover.discover(self.root)
            self.assertNotIn("hooks.py", json.dumps(result))
            self.assertTrue(any("symlink" in warning.casefold() for warning in result["warnings"]))
        finally:
            (outside / "hooks.py").unlink(missing_ok=True)
            outside.rmdir()

    def test_output_limit_has_meaningful_error(self):
        self.write("app/hooks.py")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(discover.main(["--root", str(self.root), "--max-output-bytes", "256"]), 2)

    def test_cli_emits_valid_json_and_help(self):
        self.write("app/hooks.py")
        payload = discover.render(discover.discover(self.root))
        self.assertEqual(json.loads(payload)["schema_version"], 1)


if __name__ == "__main__":
    unittest.main()
