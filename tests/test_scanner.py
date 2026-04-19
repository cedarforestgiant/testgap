from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from testgap.scanner import default_scaffold_path
from testgap.scanner import generate_test_stub
from testgap.scanner import scan_project
from testgap.scanner import scaffold_missing_tests


class ScanProjectTests(unittest.TestCase):
    def test_detects_tested_and_untested_modules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            self._write(root / "src" / "app" / "tested.py", "def tested():\n    return True\n")
            self._write(root / "src" / "app" / "untested.py", "def untested():\n    return False\n")
            self._write(root / "tests" / "app" / "test_tested.py", "import unittest\n")

            result = scan_project(root)

            tested = [status.source.relative_to(root).as_posix() for status in result.sources if status.tested]
            untested = [status.source.relative_to(root).as_posix() for status in result.untested]

            self.assertEqual(tested, ["src/app/tested.py"])
            self.assertEqual(untested, ["src/app/untested.py"])

    def test_ignores_hidden_dirs_and_test_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            self._write(root / ".venv" / "lib.py", "def skip():\n    return None\n")
            self._write(root / "tests" / "test_real.py", "import unittest\n")
            self._write(root / "pkg" / "__init__.py", "")
            self._write(root / "pkg" / "service.py", "def run():\n    return 1\n")

            result = scan_project(root)
            sources = [status.source.relative_to(root).as_posix() for status in result.sources]

            self.assertEqual(sources, ["pkg/service.py"])

    def test_scaffold_creates_placeholder_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            self._write(root / "src" / "payments" / "gateway.py", "def charge():\n    return 'ok'\n")

            created = scaffold_missing_tests(root)
            expected_path = root / "tests" / "payments" / "test_gateway.py"

            self.assertEqual(created, [expected_path])
            self.assertTrue(expected_path.exists())
            self.assertIn("TestGateway", expected_path.read_text(encoding="utf-8"))

    def test_stub_mentions_module_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            source = root / "src" / "core" / "risk_score.py"
            self._write(source, "def score():\n    return 0\n")

            stub = generate_test_stub(source, root)

            self.assertIn("core.risk_score", stub)
            self.assertEqual(default_scaffold_path(source, root), root / "tests" / "core" / "test_risk_score.py")

    @staticmethod
    def _write(path: Path, contents: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
