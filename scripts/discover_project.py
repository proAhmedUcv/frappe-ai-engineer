#!/usr/bin/env python3
"""Read-only, bounded discovery of Frappe source workspaces.

This tool parses selected text metadata and directory names only. It never imports
project code, reads site configuration, accesses a database, or runs Bench.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python before 3.11: TOML values remain unknown.
    tomllib = None


SCHEMA_VERSION = 1
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build", "sites"}
SITE_METADATA_NAMES = {"assets", "backups", "public", "private", "README.md", ".gitkeep"}
MAX_APPS = 40
MAX_DOCTYPES = 80
MAX_FILE_BYTES = 64 * 1024
MAX_DIRECTORY_ENTRIES = 1000
MAX_OUTPUT_BYTES = 256 * 1024
SAFE_VERSION = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+!-]{0,79}$")


class DiscoveryError(Exception):
    """An invalid option or unsafe/unavailable discovery root."""


def _relative(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix() or "."
    except ValueError:
        return "outside-selected-root"


def _lstat_within(path: Path, boundary: Path) -> os.stat_result | None:
    try:
        relative = path.relative_to(boundary)
        current = boundary
        current_stat = current.lstat()
        if stat.S_ISLNK(current_stat.st_mode) or not stat.S_ISDIR(current_stat.st_mode):
            return None
        if not relative.parts:
            return current_stat
        for index, part in enumerate(relative.parts):
            if part in {".", ".."}:
                return None
            current = current / part
            current_stat = current.lstat()
            if stat.S_ISLNK(current_stat.st_mode):
                return None
            if index < len(relative.parts) - 1 and not stat.S_ISDIR(current_stat.st_mode):
                return None
        return current_stat
    except (OSError, ValueError):
        return None


def _is_regular_file(path: Path, boundary: Path) -> bool:
    metadata = _lstat_within(path, boundary)
    return metadata is not None and stat.S_ISREG(metadata.st_mode)


def _is_directory(path: Path, boundary: Path) -> bool:
    metadata = _lstat_within(path, boundary)
    return metadata is not None and stat.S_ISDIR(metadata.st_mode)


def _probable_bench_root(root: Path, max_ancestors: int = 4) -> Path | None:
    candidate = root
    for _ in range(max_ancestors + 1):
        if _is_directory(candidate / "apps", candidate) and _is_directory(candidate / "sites", candidate):
            return candidate
        parent = candidate.parent
        if parent == candidate:
            break
        candidate = parent
    return None


def _read_text(path: Path, boundary: Path, limit: int = MAX_FILE_BYTES) -> str | None:
    if not _is_regular_file(path, boundary):
        return None
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = None
    try:
        descriptor = os.open(path, flags)
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > limit:
            return None
        chunks = []
        remaining = limit + 1
        while remaining:
            chunk = os.read(descriptor, min(remaining, 16 * 1024))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        content = b"".join(chunks)
        if len(content) > limit:
            return None
        return content.decode("utf-8", errors="replace")
    except OSError:
        return None
    finally:
        if descriptor is not None:
            os.close(descriptor)


def _dirs(
    path: Path,
    boundary: Path,
    limit: int = MAX_APPS,
    incomplete: set[str] | None = None,
) -> list[Path]:
    if not _is_directory(path, boundary):
        if incomplete is not None:
            incomplete.add("directory-list-error")
        return []
    try:
        with os.scandir(path) as scan:
            entries = sorted(itertools.islice(scan, MAX_DIRECTORY_ENTRIES + 1), key=lambda item: item.name.casefold())
    except OSError:
        if incomplete is not None:
            incomplete.add("directory-list-error")
        return []
    result = []
    if len(entries) > MAX_DIRECTORY_ENTRIES and incomplete is not None:
        incomplete.add("directory-entry-limit")
    for entry in entries[:MAX_DIRECTORY_ENTRIES]:
        try:
            if entry.is_symlink():
                if incomplete is not None:
                    incomplete.add("symlink-entry")
                continue
            if not entry.is_dir(follow_symlinks=False):
                if not entry.is_file(follow_symlinks=False) and incomplete is not None:
                    incomplete.add("nonregular-entry")
                continue
            if entry.name in SKIP_DIRS:
                if incomplete is not None:
                    incomplete.add("pruned-directory")
                continue
            if len(result) >= limit:
                if incomplete is not None:
                    incomplete.add("directory-count-limit")
                break
            else:
                result.append(Path(entry.path))
        except OSError:
            if incomplete is not None:
                incomplete.add("directory-entry-error")
            continue
    return result


def _walk(root: Path, max_depth: int, max_entries: int) -> tuple[list[Path], set[str]]:
    files: list[Path] = []
    truncation_reasons: set[str] = set()
    visited = 0
    pending = [(root, 0)]
    while pending:
        current, depth = pending.pop()
        try:
            with os.scandir(current) as scan:
                entries = sorted(itertools.islice(scan, max_entries - visited + 1), key=lambda item: item.name.casefold())
        except OSError:
            truncation_reasons.add("access-error")
            continue
        for entry in entries:
            if visited >= max_entries:
                truncation_reasons.add("entry-limit")
                return files, truncation_reasons
            visited += 1
            try:
                if entry.is_symlink():
                    truncation_reasons.add("symlink-entry")
                    continue
                if entry.is_file(follow_symlinks=False):
                    files.append(Path(entry.path))
                elif entry.is_dir(follow_symlinks=False) and entry.name not in SKIP_DIRS:
                    if depth < max_depth:
                        pending.append((Path(entry.path), depth + 1))
                    else:
                        truncation_reasons.add("depth-limit")
                elif entry.is_dir(follow_symlinks=False) and entry.name in SKIP_DIRS:
                    truncation_reasons.add("pruned-directory")
                elif not entry.is_file(follow_symlinks=False):
                    truncation_reasons.add("nonregular-entry")
            except OSError:
                truncation_reasons.add("directory-entry-error")
                continue
    return files, truncation_reasons


def _git_facts(root: Path) -> dict:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_PAGER": "cat",
        "GIT_EXTERNAL_DIFF": "",
    })

    def run(args: list[str]) -> str | None:
        try:
            completed = subprocess.run(
                ["git", "-c", "core.fsmonitor=false", "-c", "diff.external=", *args],
                cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, timeout=2, check=False, shell=False,
            )
            if completed.returncode == 0 and len(completed.stdout) <= 4096:
                return completed.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return None
        return None

    top = run(["rev-parse", "--show-toplevel"])
    if top is None:
        return {"available": False, "revision": "unknown", "branch": "unknown", "tracked_changes": "unknown"}
    rev = run(["rev-parse", "--verify", "HEAD"])
    branch = run(["branch", "--show-current"])
    git_root = Path(top)
    return {
        "available": True,
        "repository_root": _relative(git_root, root),
        "revision": rev if rev and re.fullmatch(r"[0-9a-fA-F]{7,64}", rev) else "unknown",
        "branch": branch if branch and re.fullmatch(r"[A-Za-z0-9._/-]{1,120}", branch) else "unknown",
        "tracked_changes": "unknown",
        "untracked_changes": "not-checked",
    }


def _declared_version(package_init: Path, boundary: Path, incomplete: set[str]) -> str:
    present = _is_regular_file(package_init, boundary)
    source = _read_text(package_init, boundary, 16 * 1024)
    if source is None:
        if present:
            incomplete.add("metadata-read-error")
        return "unknown"
    match = re.search(r"^\s*__version__\s*=\s*['\"]([^'\"]{1,80})['\"]", source, re.MULTILINE)
    if match and SAFE_VERSION.fullmatch(match.group(1)):
        return match.group(1)
    return "unknown"


def _app_record(app_root: Path, root: Path, files: list[Path], incomplete: set[str]) -> dict:
    repository_name = app_root.name
    inner = app_root / repository_name
    if _is_regular_file(app_root / "hooks.py", root) or _is_regular_file(app_root / "modules.txt", root):
        inner = app_root
    elif not _is_regular_file(inner / "hooks.py", root) and not _is_regular_file(inner / "modules.txt", root):
        inner = next((p for p in _dirs(app_root, root, incomplete=incomplete) if _is_regular_file(p / "hooks.py", root) or _is_regular_file(p / "modules.txt", root)), inner)
    name = inner.name if inner != app_root / repository_name or _is_regular_file(inner / "hooks.py", root) else repository_name
    hooks = inner / "hooks.py"
    doc_dirs: set[Path] = set()
    for p in files:
        try:
            relative_parts = p.relative_to(inner).parts
        except ValueError:
            continue
        if len(relative_parts) == 4 and relative_parts[1] == "doctype" and relative_parts[3] == f"{relative_parts[2]}.json":
            payload = _read_text(p, root)
            if payload is None:
                incomplete.add("doctype-metadata-unavailable")
                continue
            try:
                metadata = json.loads(payload)
            except json.JSONDecodeError:
                incomplete.add("doctype-metadata-malformed")
                continue
            if isinstance(metadata, dict) and metadata.get("doctype") == "DocType" and isinstance(metadata.get("name"), str) and metadata["name"].strip():
                doc_dirs.add(p.parent)
    doctypes = sorted({p.name for p in doc_dirs})
    if len(doctypes) > MAX_DOCTYPES:
        incomplete.add("doctype-count-limit")
    doctypes = doctypes[:MAX_DOCTYPES]
    pyproject_path = app_root / "pyproject.toml"
    pyproject_present = _is_regular_file(pyproject_path, root)
    pyproject = _read_text(pyproject_path, root)
    if pyproject_present and pyproject is None:
        incomplete.add("metadata-read-error")
    metadata = {}
    if pyproject and tomllib:
        try:
            parsed = tomllib.loads(pyproject)
            project = parsed.get("project", {})
            version = project.get("version")
            if isinstance(version, str) and SAFE_VERSION.fullmatch(version):
                metadata["version"] = version
            dependencies = project.get("dependencies", [])
            constraint_re = re.compile(r"(?i)^\s*(frappe|erpnext|hrms)\s*((?:[<>=!~][0-9.*!,<>=~ ]*)?)\s*$")
            relevant = []
            for dep in dependencies:
                match = constraint_re.fullmatch(dep) if isinstance(dep, str) else None
                if match:
                    relevant.append(f"{match.group(1).lower()}{match.group(2)}")
            if relevant:
                metadata["framework_dependency_constraints"] = relevant[:10]
        except (ValueError, TypeError):
            metadata["parse_status"] = "malformed"
    manifest_present = _is_regular_file(app_root / "package.json", root)
    frontend = any(_is_directory(inner / folder, root) for folder in ("public", "templates", "www")) or manifest_present
    controller_files = [p for p in files if p.suffix == ".py" and p.parent.parent.name == "doctype" and p.stem == p.parent.name]
    client_script_files = [p for p in files if p.suffix == ".js" and p.parent.parent.name == "doctype"]
    return {
        "name": name,
        "path": _relative(app_root, root),
        "application_source_detected": _is_regular_file(hooks, root) or _is_regular_file(inner / "modules.txt", root),
        "source_declared_version": _declared_version(inner / "__init__.py", root, incomplete),
        "metadata": metadata,
        "evidence": ["hooks.py" if _is_regular_file(hooks, root) else "no-hooks.py", "package __init__.py inspected as text"],
        "structure": {
            "hooks": _is_regular_file(hooks, root),
            "fixtures": _is_directory(inner / "fixtures", root),
            "patches": _is_regular_file(inner / "patches.txt", root) or _is_directory(inner / "patches", root),
            "tests": any("test" in part.casefold() for p in files for part in p.relative_to(app_root).parts),
            "doctype_count": len(doctypes),
            "doctype_directories": doctypes,
            "controllers": bool(controller_files),
            "client_scripts": bool(client_script_files),
            "frontend_structure": frontend,
            "pyproject": _is_regular_file(pyproject_path, root),
            "setup_cfg": _is_regular_file(app_root / "setup.cfg", root),
            "setup_py_present": _is_regular_file(app_root / "setup.py", root),
            "package_json": manifest_present,
            "javascript_lockfiles": [name for name in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock") if _is_regular_file(app_root / name, root)],
            "requirements_file_present": any(_is_regular_file(app_root / n, root) for n in ("requirements.txt", "dev-requirements.txt")),
        },
    }


def discover(root: Path, *, max_depth: int = 5, max_entries: int = 1000,
             include_site_identifiers: bool = False) -> dict:
    try:
        root = root.expanduser().resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise DiscoveryError("Selected root is unavailable or cannot be resolved") from exc
    if not _is_directory(root, root):
        raise DiscoveryError("Selected root must be a directory")
    if not 0 <= max_depth <= 12 or not 1 <= max_entries <= 10000:
        raise DiscoveryError("Depth must be 0..12 and entry limit 1..10000")

    files, truncation_reasons = _walk(root, max_depth, max_entries)
    paths = {p.relative_to(root).as_posix() for p in files}
    probable_bench_root = _probable_bench_root(root)
    bench_scope_root = probable_bench_root or (root if _is_directory(root / "apps", root) or _is_directory(root / "sites", root) else None)
    apps_path = bench_scope_root / "apps" if bench_scope_root else root / "apps"
    sites_path = bench_scope_root / "sites" if bench_scope_root else root / "sites"
    safe_apps_dir = bench_scope_root is not None and _is_directory(apps_path, bench_scope_root)
    listing_errors: set[str] = set()
    bench_apps_scan = _dirs(apps_path, bench_scope_root, MAX_APPS + 1, listing_errors) if safe_apps_dir else []
    bench_apps = bench_apps_scan[:MAX_APPS]
    detected_apps = []
    for candidate in bench_apps:
        if _is_regular_file(candidate / candidate.name / "hooks.py", bench_scope_root) or _is_regular_file(candidate / candidate.name / "modules.txt", bench_scope_root):
            detected_apps.append(candidate)
    source_candidates = []
    if _is_regular_file(root / "hooks.py", root) or _is_regular_file(root / root.name / "hooks.py", root) or any(
        _is_regular_file(p / "hooks.py", root) or _is_regular_file(p / "modules.txt", root) for p in _dirs(root, root, incomplete=listing_errors)
    ):
        source_candidates.append(root)
    for marker, app in (("frappe/hooks.py", "frappe"), ("erpnext/hooks.py", "erpnext"), ("hrms/hooks.py", "hrms")):
        for p in files:
            if p.relative_to(root).as_posix().endswith(marker):
                candidate = p.parent.parent
                if candidate not in source_candidates:
                    source_candidates.append(candidate)
    if bench_scope_root == root:
        for candidate in detected_apps:
            if candidate not in source_candidates:
                source_candidates.append(candidate)

    safe_sites_dir = bench_scope_root is not None and _is_directory(sites_path, bench_scope_root)
    is_bench = bool(bench_scope_root == root and safe_apps_dir and safe_sites_dir)
    has_frappe = any(p.endswith("frappe/hooks.py") for p in paths)
    has_erpnext = any(p.endswith("erpnext/hooks.py") for p in paths)
    has_hrms = any(p.endswith("hrms/hooks.py") for p in paths)
    if is_bench:
        classification = "bench"
    elif root.name == "frappe" and has_frappe or _is_regular_file(root / "frappe" / "hooks.py", root):
        classification = "framework-source"
    elif root.name == "erpnext" and has_erpnext or _is_regular_file(root / "erpnext" / "hooks.py", root):
        classification = "erpnext-source"
    elif root.name == "hrms" and has_hrms or _is_regular_file(root / "hrms" / "hooks.py", root):
        classification = "hrms-source"
    elif len(source_candidates) == 1:
        classification = "standalone-app"
    elif len(source_candidates) > 1:
        classification = "multi-app-source"
    elif safe_apps_dir or safe_sites_dir:
        classification = "partial-bench"
    else:
        classification = "insufficient-evidence"

    app_records = []
    for candidate in source_candidates[:MAX_APPS]:
        app_records.append(_app_record(candidate, root, [p for p in files if candidate in p.parents or p == candidate], listing_errors))
    site_ids: list[str] | str = "not-requested"
    site_dirs_scan = []
    if include_site_identifiers:
        site_ids = []
        site_dirs_scan = _dirs(sites_path, bench_scope_root, MAX_APPS + 1, listing_errors) if safe_sites_dir else []
        for path in site_dirs_scan[:MAX_APPS]:
            if path.name not in SITE_METADATA_NAMES and not path.name.startswith("."):
                site_ids.append(path.name[:128])

    unknowns = []
    if not app_records:
        unknowns.append("No source application structure could be confirmed.")
    unknowns.append("Applications installed on any site are unknown; no site configuration or database was inspected.")
    unknowns.append("Runtime-observed framework and application versions are unavailable.")
    unknowns.append("Untracked Git changes were not checked.")
    warnings = []
    if "entry-limit" in truncation_reasons:
        warnings.append("Filesystem scan reached the entry limit; discovery is incomplete and some evidence may be missing.")
    if "depth-limit" in truncation_reasons:
        warnings.append("Filesystem scan reached the depth limit; discovery is incomplete and deeper evidence may be missing.")
    if "access-error" in truncation_reasons:
        warnings.append("Filesystem scan could not inspect one or more directories; discovery is incomplete and evidence may be missing.")
    if "directory-entry-error" in truncation_reasons or "nonregular-entry" in truncation_reasons:
        warnings.append("One or more filesystem entries could not be inspected as regular files or directories; discovery is incomplete.")
    if "symlink-entry" in truncation_reasons:
        warnings.append("Symlinked paths were not followed; some workspace evidence may be unavailable.")
    if "pruned-directory" in truncation_reasons:
        warnings.append("One or more intentionally excluded directories were pruned; discovery is not exhaustive.")
    if "directory-list-error" in listing_errors:
        warnings.append("One or more app/site directory listings were inaccessible; discovery is incomplete and evidence may be missing.")
    if len(bench_apps_scan) > MAX_APPS:
        warnings.append(f"Bench app-directory listing is capped at {MAX_APPS}; discovery may omit additional directories.")
    if include_site_identifiers and len(site_dirs_scan) > MAX_APPS:
        warnings.append(f"Site-identifier listing is capped at {MAX_APPS}; additional directory names were omitted.")
    if len(source_candidates) > MAX_APPS:
        warnings.append(f"Source application reporting is capped at {MAX_APPS}; additional applications may be omitted.")
    if "doctype-count-limit" in listing_errors:
        warnings.append(f"DocType directory names are capped at {MAX_DOCTYPES} per application.")
    if tomllib is None:
        warnings.append("TOML metadata was not parsed because this Python runtime has no tomllib module.")
    if include_site_identifiers:
        warnings.append("Site identifiers are directory names only; installation membership and environment are not inferred.")

    container_markers = [name for name in (
        "Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml",
        ".devcontainer/devcontainer.json", ".dockerignore",
    ) if name in paths]

    git_facts = _git_facts(root)
    if listing_errors:
        warnings.append("One or more bounded directory or metadata checks were skipped; absence of detected evidence is not conclusive.")
    if "symlink-entry" in listing_errors:
        warnings.append("Symlinked paths were not followed; some workspace evidence may be unavailable.")
    if "pruned-directory" in listing_errors:
        warnings.append("One or more intentionally excluded directories were pruned; discovery is not exhaustive.")
    if "directory-entry-limit" in listing_errors:
        warnings.append(f"A directory listing reached the {MAX_DIRECTORY_ENTRIES}-entry scan limit; discovery is incomplete.")
    if "directory-count-limit" in listing_errors:
        warnings.append("An app/site directory listing reached its result limit; additional directories may be omitted.")
    if "doctype-metadata-unavailable" in listing_errors or "doctype-metadata-malformed" in listing_errors or "metadata-read-error" in listing_errors:
        warnings.append("One or more bounded metadata files were unavailable or malformed; related discovery fields may be incomplete.")
    evidence = ["bounded directory and filename inspection", "allowlisted package metadata read as text", "read-only Git revision and branch commands when a repository is available"]
    return {
        "schema_version": SCHEMA_VERSION,
        "workspace": {
            "classification": classification,
            "root": ".",
            "evidence": ["workspace structure", "source markers"],
            "container_or_mount_markers": container_markers,
            "runtime_environment": "unknown",
        },
        "repository": {"git": git_facts},
        "bench": {
            "root": "." if bench_scope_root == root else "outside-selected-root" if probable_bench_root else "unknown",
            "apps_present": [p.name for p in bench_apps[:MAX_APPS]],
            "apps_available_in_bench": [p.name for p in detected_apps[:MAX_APPS]],
            "site_directory_present": safe_sites_dir,
        },
        "applications": app_records,
        "sites": {"identifiers": site_ids, "installed_apps": "unknown"},
        "evidence": evidence,
        "unknowns": unknowns,
        "warnings": warnings,
        "limitations": ["No project code was imported or executed.", "No application runtime configuration, environment, site, database, or network access was performed.", "Git revision and branch inspection depends on the Git executable resolved from PATH; dirty state is not checked because Git diff can invoke repository-configured clean filters.", "Filesystem checks reject observed symlink components, but path-based inspection remains subject to time-of-check/time-of-use races and is not a formal sandbox."],
        "limits": {"max_depth": max_depth, "max_entries": max_entries, "metadata_file_bytes": MAX_FILE_BYTES},
    }


def render(result: dict, *, pretty: bool = False, max_output_bytes: int = 64 * 1024) -> str:
    if not 256 <= max_output_bytes <= MAX_OUTPUT_BYTES:
        raise DiscoveryError("--max-output-bytes must be between 256 and 262144")
    output = json.dumps(result, ensure_ascii=False, indent=2 if pretty else None, separators=None if pretty else (",", ":"))
    if len(output.encode("utf-8")) > max_output_bytes:
        raise DiscoveryError("JSON output exceeds --max-output-bytes; reduce scan limits or use a narrower root")
    return output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only, bounded discovery of Frappe source workspaces.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="workspace directory to inspect (default: current directory)")
    parser.add_argument("--max-depth", type=int, default=5, help="directory depth limit (0..12; default: 5)")
    parser.add_argument("--max-entries", type=int, default=1000, help="file entry limit (1..10000; default: 1000)")
    parser.add_argument("--max-output-bytes", type=int, default=64 * 1024, help="maximum JSON size (256..262144; default: 65536)")
    parser.add_argument("--include-site-identifiers", action="store_true", help="include immediate site directory names only; no configs are read")
    parser.add_argument("--pretty", action="store_true", help="indent JSON for human review")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = discover(args.root, max_depth=args.max_depth, max_entries=args.max_entries,
                          include_site_identifiers=args.include_site_identifiers)
        print(render(result, pretty=args.pretty, max_output_bytes=args.max_output_bytes))
        return 0
    except DiscoveryError as exc:
        print(f"discover_project: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
