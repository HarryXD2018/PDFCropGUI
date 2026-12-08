from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from autocrop import main, parse_args, resolve_output


class ParseArgsTests(unittest.TestCase):
    def test_overwrite_is_off_by_default(self) -> None:
        args = parse_args(["doc.pdf"])
        self.assertFalse(args.overwrite)

    def test_overwrite_flag(self) -> None:
        args = parse_args(["doc.pdf", "--overwrite"])
        self.assertTrue(args.overwrite)

    def test_overwrite_rejects_output_options(self) -> None:
        for extra in (["-o", "out.pdf"], ["-d", "out"]):
            with self.subTest(extra=extra), self.assertRaises(SystemExit) as context:
                parse_args(["doc.pdf", "--overwrite", *extra])
            self.assertEqual(context.exception.code, 2)

    def test_output_and_output_dir_still_mutually_exclusive(self) -> None:
        with self.assertRaises(SystemExit) as context:
            parse_args(["doc.pdf", "-o", "out.pdf", "-d", "out"])
        self.assertEqual(context.exception.code, 2)


class ResolveOutputTests(unittest.TestCase):
    def test_default_suffix(self) -> None:
        args = parse_args(["a/doc.pdf"])
        self.assertEqual(resolve_output(Path("a/doc.pdf"), args), Path("a/doc_cropped.pdf"))

    def test_overwrite_targets_source(self) -> None:
        args = parse_args(["a/doc.pdf", "--overwrite"])
        self.assertEqual(resolve_output(Path("a/doc.pdf"), args), Path("a/doc.pdf"))

    def test_overwrite_keeps_original_extension(self) -> None:
        args = parse_args(["a/scan.PDF", "--overwrite", "--suffix", "_x"])
        self.assertEqual(resolve_output(Path("a/scan.PDF"), args), Path("a/scan.PDF"))


class MainTests(unittest.TestCase):
    def test_missing_input_reports_failure(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.pdf"
            self.assertEqual(main([str(missing), "--pdfcrop", "/bin/true"]), 1)


if __name__ == "__main__":
    unittest.main()
