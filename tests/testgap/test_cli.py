from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from testgap.cli import main


class CliTests(unittest.TestCase):
    def test_scan_reports_missing_tests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            self._write(root / "src" / "billing.py", "def total() -> int:\n    return 42\n")

            exit_code, output = self._run_cli(["scan", str(root)])

            self.assertEqual(exit_code, 1)
            self.assertIn("Found 1 file(s) without matching tests:", output)
            self.assertIn("src/billing.py -> tests/test_billing.py", output)

    def test_scaffold_dry_run_lists_files_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            target = root / "tests" / "payments" / "test_gateway.py"
            self._write(root / "src" / "payments" / "gateway.py", "def charge() -> str:\n    return 'ok'\n")

            exit_code, output = self._run_cli(["scaffold", str(root), "--dry-run"])

            self.assertEqual(exit_code, 0)
            self.assertIn("Would create tests/payments/test_gateway.py", output)
            self.assertFalse(target.exists())

    @staticmethod
    def _run_cli(argv: list[str]) -> tuple[int, str]:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = main(argv)
        return exit_code, buffer.getvalue()

    @staticmethod
    def _write(path: Path, contents: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")


    def test_scaffold_reports_nothing_when_all_files_are_tested(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir).resolve()
            self._write(root / "src" / "service.py", "def run() -> int:\n    return 1\n")
            self._write(root / "tests" / "test_service.py", "import unittest\n")

            exit_code, output = self._run_cli(["scaffold", str(root), "--dry-run"])

            self.assertEqual(exit_code, 0)
            self.assertIn("Nothing to scaffold.", output)

if __name__ == "__main__":
    unittest.main()
