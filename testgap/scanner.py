from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


IGNORED_DIR_NAMES = {
    ".git",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}

SOURCE_ROOT_HINTS = {"src", "app", "lib"}


@dataclass(frozen=True)
class SourceFileStatus:
    source: Path
    tested: bool
    candidate_tests: tuple[Path, ...]


@dataclass(frozen=True)
class ScanResult:
    root: Path
    sources: tuple[SourceFileStatus, ...]

    @property
    def untested(self) -> tuple[SourceFileStatus, ...]:
        return tuple(status for status in self.sources if not status.tested)


def scan_project(root: Path) -> ScanResult:
    root = root.resolve()
    sources: list[SourceFileStatus] = []

    for path in sorted(root.rglob("*.py")):
        if not _is_source_file(path, root):
            continue

        candidates = candidate_test_paths(path, root)
        tested = any(candidate.exists() for candidate in candidates)
        sources.append(SourceFileStatus(source=path, tested=tested, candidate_tests=candidates))

    return ScanResult(root=root, sources=tuple(sources))


def scaffold_missing_tests(root: Path, dry_run: bool = False) -> list[Path]:
    result = scan_project(root)
    created: list[Path] = []

    for status in result.untested:
        target = default_scaffold_path(status.source, result.root)
        created.append(target)
        if dry_run:
            continue

        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            continue
        target.write_text(generate_test_stub(status.source, result.root), encoding="utf-8")

    return created


def candidate_test_paths(source: Path, root: Path) -> tuple[Path, ...]:
    normalized = _normalized_source_path(source, root)
    stem = normalized.stem
    parent = normalized.parent
    flat_name = "_".join((*parent.parts, stem)) if parent.parts else stem

    candidates = [
        root / "tests" / parent / f"test_{stem}.py",
        root / "tests" / parent / f"{stem}_test.py",
        root / "tests" / f"test_{stem}.py",
        root / "tests" / f"{stem}_test.py",
        root / parent / f"test_{stem}.py",
        root / parent / f"{stem}_test.py",
        root / "tests" / f"test_{flat_name}.py",
        root / "tests" / f"{flat_name}_test.py",
    ]

    unique_candidates: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        unique_candidates.append(candidate)
    return tuple(unique_candidates)


def default_scaffold_path(source: Path, root: Path) -> Path:
    normalized = _normalized_source_path(source, root)
    return root / "tests" / normalized.parent / f"test_{normalized.stem}.py"


def generate_test_stub(source: Path, root: Path) -> str:
    normalized = _normalized_source_path(source, root)
    module_path = ".".join(normalized.with_suffix("").parts)
    class_name = "".join(part.capitalize() for part in normalized.stem.split("_"))

    return (
        "import unittest\n\n"
        f"# TODO: import something from {module_path}\n\n"
        f"class Test{class_name}(unittest.TestCase):\n"
        "    def test_placeholder(self) -> None:\n"
        '        self.fail("Replace with a real assertion")\n'
    )


def _is_source_file(path: Path, root: Path) -> bool:
    rel = path.relative_to(root)

    if any(part in IGNORED_DIR_NAMES for part in rel.parts):
        return False
    if any(part.startswith(".") for part in rel.parts):
        return False
    if "tests" in rel.parts:
        return False
    if path.name == "__init__.py":
        return False
    if path.name == "conftest.py":
        return False
    if path.name.startswith("test_") or path.name.endswith("_test.py"):
        return False

    return True


def _normalized_source_path(source: Path, root: Path) -> Path:
    rel = source.relative_to(root)
    if rel.parts and rel.parts[0] in SOURCE_ROOT_HINTS and len(rel.parts) > 1:
        return Path(*rel.parts[1:])
    return rel
