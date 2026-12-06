#!/usr/bin/env python3
"""Maintainer-only structural checks for an Agent Skill package."""

from __future__ import annotations

import argparse
import itertools
import json
import os
import re
import shutil
import stat
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    import yaml
except ImportError:
    yaml = None


NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]*)\)|<((?:\.\.?/)[^>]*)>")
ALLOWED_EVIDENCE_STATUSES = {
    "source-inspected", "documented", "runtime-verified", "conditional-metadata-only",
    "partial-source-inspected", "unverified", "unknown",
}
ALLOWED_OVERALL_STATUSES = {"verified", "unverified", "conditional", "best-effort"}
ABSOLUTE_PATH_RE = re.compile(r"(?i)(?:/home/[a-z0-9._-]+/|/Users/[a-z0-9._-]+/|[A-Z]:\\Users\\[a-z0-9._-]+\\)")
CREDENTIAL_PATTERNS = [
    re.compile(r"(?i)--(?:admin|db-root)-password\s+(?![<\[])[^\s`]+"),
    re.compile(r"(?i)bench\s+set-config\s+-g\s+(?:root_password|db_password)\s+(?![<\[])[^\s`]+"),
    re.compile(r"(?i)(?:password|api[_-]?key|secret|token)\s*[:=]\s*['\"](?!<|\$\{)[^'\"]{4,}['\"]"),
]
MAX_MARKDOWN_FILES = 2000
MAX_MARKDOWN_DEPTH = 10
MAX_FILE_BYTES = 1024 * 1024


def _finding(level: str, path: str, message: str) -> dict:
    return {"path": path, "message": message}


def _local_target(raw: str) -> str | None:
    value = raw.strip()
    if not value:
        raise ValueError("empty link target")
    if value.startswith("<"):
        if not value.endswith(">") or len(value) < 2:
            raise ValueError("malformed angle-bracket link target")
        value = value[1:-1]
    if any(ord(char) < 32 for char in value) or "\\" in value:
        raise ValueError("invalid characters in link target")
    try:
        parsed = urlsplit(value)
    except ValueError as exc:
        raise ValueError("malformed URL in link target") from exc
    if parsed.scheme or parsed.netloc:
        return None
    if not parsed.path:
        if parsed.fragment:
            return None
        raise ValueError("link target has no path")
    decoded = unquote(parsed.path)
    if "\x00" in decoded:
        raise ValueError("invalid null byte in link target")
    return decoded


def _frontmatter(text: str) -> tuple[str | None, str | None]:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return None, "SKILL.md must begin with YAML frontmatter delimited by ---"
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError:
        return None, "YAML frontmatter closing delimiter is missing"
    return "\n".join(lines[1:end]), None


def _lstat_within(path: Path, boundary: Path) -> os.stat_result | None:
    try:
        relative = path.relative_to(boundary)
        current = boundary
        metadata = current.lstat()
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
            return None
        for index, part in enumerate(relative.parts):
            if part in {".", ".."}:
                return None
            current = current / part
            metadata = current.lstat()
            if stat.S_ISLNK(metadata.st_mode):
                return None
            if index < len(relative.parts) - 1 and not stat.S_ISDIR(metadata.st_mode):
                return None
        return metadata
    except (OSError, ValueError):
        return None


def _is_regular_file(path: Path, boundary: Path) -> bool:
    metadata = _lstat_within(path, boundary)
    return metadata is not None and stat.S_ISREG(metadata.st_mode)


def _is_directory(path: Path, boundary: Path) -> bool:
    metadata = _lstat_within(path, boundary)
    return metadata is not None and stat.S_ISDIR(metadata.st_mode)


def _read_bounded(path: Path, boundary: Path, limit: int = MAX_FILE_BYTES) -> str | None:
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
        return content.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    finally:
        if descriptor is not None:
            os.close(descriptor)


def _markdown_files(root: Path) -> tuple[list[Path], bool]:
    result = []
    visited = 0
    truncated = False
    skill = root / "SKILL.md"
    if _is_regular_file(skill, root):
        result.append(skill)
    for folder in (root / "references", root / "assets"):
        if not _is_directory(folder, root):
            try:
                folder_direct_metadata = folder.lstat()
            except OSError:
                folder_direct_metadata = None
            if folder_direct_metadata is not None:
                truncated = True
            continue
        pending = [(folder, 0)]
        while pending:
            current, depth = pending.pop()
            try:
                with os.scandir(current) as scan:
                    entries = sorted(
                        itertools.islice(scan, MAX_MARKDOWN_FILES - visited + 1),
                        key=lambda item: item.name.casefold(),
                    )
            except OSError:
                truncated = True
                continue
            for entry in entries:
                visited += 1
                if visited > MAX_MARKDOWN_FILES:
                    truncated = True
                    return sorted(set(result)), truncated
                try:
                    if entry.is_symlink():
                        truncated = True
                        continue
                    if entry.is_file(follow_symlinks=False):
                        if entry.name.casefold().endswith(".md"):
                            result.append(Path(entry.path))
                    elif entry.is_dir(follow_symlinks=False):
                        if depth < MAX_MARKDOWN_DEPTH:
                            pending.append((Path(entry.path), depth + 1))
                        else:
                            truncated = True
                except OSError:
                    truncated = True
                    continue
    return sorted(set(result)), truncated


def validate(root: Path, package_dir: Path | None = None) -> dict:
    result = {"schema_version": 1, "root": ".", "errors": [], "warnings": [], "info": []}
    try:
        root = root.expanduser().resolve(strict=True)
    except (OSError, RuntimeError):
        result["errors"].append(_finding("error", ".", "Package root is unavailable or cannot be resolved."))
        return result
    if not _is_directory(root, root):
        result["errors"].append(_finding("error", ".", "Package root must be an existing directory."))
        return result
    skill = root / "SKILL.md"
    if not _is_regular_file(skill, root):
        result["errors"].append(_finding("error", "SKILL.md", "Required regular SKILL.md file is missing."))
        return result
    text = _read_bounded(skill, root)
    if text is None:
        result["errors"].append(_finding("error", "SKILL.md", "SKILL.md could not be read."))
        return result
    frontmatter, error = _frontmatter(text)
    metadata = None
    if error:
        result["errors"].append(_finding("error", "SKILL.md", error))
    elif yaml is None:
        result["errors"].append(_finding("error", "SKILL.md", "PyYAML is required for safe YAML validation; install maintainer requirements explicitly."))
    else:
        try:
            metadata = yaml.safe_load(frontmatter)
            if not isinstance(metadata, dict):
                raise ValueError("frontmatter must be a YAML mapping")
        except Exception as exc:
            result["errors"].append(_finding("error", "SKILL.md", f"Invalid YAML frontmatter: {type(exc).__name__}."))

    if isinstance(metadata, dict):
        name = metadata.get("name")
        description = metadata.get("description")
        if not isinstance(name, str) or not 1 <= len(name) <= 64 or not NAME_RE.fullmatch(name):
            result["errors"].append(_finding("error", "SKILL.md", "name must be 1-64 lowercase alphanumeric/hyphen characters, with no edge or repeated hyphens."))
        if not isinstance(description, str) or not description.strip() or len(description) > 1024:
            result["errors"].append(_finding("error", "SKILL.md", "description must contain 1-1024 characters."))
        if package_dir is not None and isinstance(name, str):
            if package_dir.name != name:
                result["errors"].append(_finding("error", ".", "Distributable package directory name does not match frontmatter name."))
            try:
                actual_package = package_dir.expanduser().resolve(strict=True)
                if not _is_directory(actual_package, actual_package) or actual_package != root:
                    result["errors"].append(_finding("error", ".", "--package-dir must be the same existing directory as the package root being validated."))
            except (OSError, RuntimeError):
                result["errors"].append(_finding("error", ".", "--package-dir must be the same existing directory as the package root being validated."))
        elif isinstance(name, str):
            result["info"].append(_finding("info", ".", "Directory-name comparison skipped; pass --package-dir for the actual distributable directory."))

    docs, markdown_truncated = _markdown_files(root)
    if markdown_truncated:
        result["warnings"].append(_finding("warning", ".", "Markdown traversal was incomplete because of an access error or its depth/entry limit; some bundled documents may not have been checked."))
    for path in docs:
        rel = path.relative_to(root).as_posix()
        content = _read_bounded(path, root)
        if content is None:
            result["warnings"].append(_finding("warning", rel, "File could not be read; content checks were skipped."))
            continue
        fence_open = None
        unbalanced_fence = False
        for line in content.splitlines():
            match = re.match(r"^\s*(`{3,}|~{3,})", line)
            if not match:
                continue
            marker = match.group(1)
            if fence_open is None:
                fence_open = (marker[0], len(marker))
            elif marker[0] == fence_open[0] and len(marker) >= fence_open[1]:
                fence_open = None
        unbalanced_fence = fence_open is not None
        if unbalanced_fence:
            result["errors"].append(_finding("error", rel, "Markdown code fence count is unbalanced."))
        for match in LINK_RE.finditer(content):
            raw = match.group(1) or match.group(2) or ""
            try:
                target = _local_target(raw)
            except ValueError as exc:
                result["errors"].append(_finding("error", rel, f"Malformed local link target: {exc}."))
                continue
            if target is None:
                continue
            try:
                destination = Path(os.path.abspath(path.parent / target))
            except (OSError, RuntimeError):
                result["errors"].append(_finding("error", rel, f"Local link could not be safely resolved: {target}"))
                continue
            try:
                destination.relative_to(root)
            except ValueError:
                result["errors"].append(_finding("error", rel, f"Local link escapes the package root: {target}"))
                continue
            metadata = _lstat_within(destination, root)
            if metadata is None:
                result["errors"].append(_finding("error", rel, f"Local link target is missing or traverses a symlink: {target}"))
            elif not (stat.S_ISREG(metadata.st_mode) or stat.S_ISDIR(metadata.st_mode)):
                result["errors"].append(_finding("error", rel, f"Local link target must be a regular file or directory: {target}"))

        if ABSOLUTE_PATH_RE.search(content):
            result["warnings"].append(_finding("warning", rel, "Contains a maintainer-specific absolute path pattern."))
        for pattern in CREDENTIAL_PATTERNS:
            if pattern.search(content):
                result["warnings"].append(_finding("warning", rel, "Heuristic credential scan found a potentially unsafe literal; manual review is required."))
                break

    evidence_path = root / "references" / "compatibility-evidence.json"
    evidence_metadata = None
    references_metadata = _lstat_within(root / "references", root)
    try:
        references_direct_metadata = (root / "references").lstat()
    except OSError:
        references_direct_metadata = None
    if references_metadata is None and references_direct_metadata is not None and stat.S_ISLNK(references_direct_metadata.st_mode):
        result["errors"].append(_finding("error", "references", "Reference directory must not be a symlink."))
    elif references_metadata is not None and stat.S_ISDIR(references_metadata.st_mode):
        try:
            evidence_path.lstat()
            evidence_present = True
        except FileNotFoundError:
            evidence_present = False
        except OSError:
            evidence_present = True
        if evidence_present:
            evidence_metadata = _lstat_within(evidence_path, root)
            if evidence_metadata is None or not stat.S_ISREG(evidence_metadata.st_mode):
                result["errors"].append(_finding("error", "references/compatibility-evidence.json", "Evidence JSON must be a regular file without symlinked path components."))
                evidence_metadata = None
    else:
        evidence_metadata = None
    if evidence_metadata is not None:
        try:
            evidence_text = _read_bounded(evidence_path, root)
            if evidence_text is None:
                raise ValueError("evidence file is not a bounded regular file")
            evidence = json.loads(evidence_text)
            if not isinstance(evidence, dict) or evidence.get("schema_version") != 1 or not isinstance(evidence.get("products"), list):
                raise ValueError("required top-level evidence fields are missing")
            for index, product in enumerate(evidence["products"]):
                if not isinstance(product, dict) or not product.get("name") or not product.get("evidence_status") or not product.get("overall_compatibility"):
                    result["errors"].append(_finding("error", "references/compatibility-evidence.json", f"Product entry {index} lacks name/evidence_status/overall_compatibility."))
                    continue
                if product["evidence_status"] not in ALLOWED_EVIDENCE_STATUSES:
                    result["errors"].append(_finding("error", "references/compatibility-evidence.json", f"Product entry {index} has an unknown evidence_status."))
                if product["overall_compatibility"] not in ALLOWED_OVERALL_STATUSES:
                    result["errors"].append(_finding("error", "references/compatibility-evidence.json", f"Product entry {index} has an unknown overall_compatibility status."))
                claims = product.get("claims", [])
                if not isinstance(claims, list):
                    result["errors"].append(_finding("error", "references/compatibility-evidence.json", f"Product entry {index} claims must be a list."))
                    continue
                for claim_index, claim in enumerate(claims):
                    if not isinstance(claim, dict) or not claim.get("topic") or not claim.get("finding") or claim.get("status") not in ALLOWED_EVIDENCE_STATUSES:
                        result["errors"].append(_finding("error", "references/compatibility-evidence.json", f"Claim {index}.{claim_index} has missing or inconsistent evidence fields."))
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            result["errors"].append(_finding("error", "references/compatibility-evidence.json", "Evidence JSON is malformed or missing required fields."))
    elif references_metadata is not None and stat.S_ISDIR(references_metadata.st_mode):
        result["info"].append(_finding("info", "references/compatibility-evidence.json", "No compatibility evidence JSON is bundled; skipped."))

    official = shutil.which("skills-ref") or shutil.which("agentskills-validator")
    if official:
        result["info"].append(_finding("info", ".", f"Official validator available at {official}; not executed by this local structural check."))
    else:
        result["info"].append(_finding("info", ".", "Official Agent Skills validator was not found; local checks are complementary, not equivalent."))
    result["warnings"].append(_finding("warning", ".", "Heuristic path/credential scans do not prove code safety; structural validation does not prove technical correctness."))
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Maintainer-only structural validation for an Agent Skill package.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="skill package root")
    parser.add_argument("--package-dir", type=Path, help="actual distributable directory; enables spec name-directory check")
    parser.add_argument("--json", action="store_true", help="emit machine-readable findings")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    result = validate(args.root, args.package_dir)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for level in ("errors", "warnings", "info"):
            for item in result[level]:
                label = {"errors": "ERROR", "warnings": "WARNING", "info": "INFO"}[level]
                print(f"{label}: {item['path']}: {item['message']}")
        print(f"Summary: {len(result['errors'])} errors, {len(result['warnings'])} warnings, {len(result['info'])} info")
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
