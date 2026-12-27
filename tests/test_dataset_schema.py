"""Small synthetic fixtures for file integrity and schema inspection."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from analysis.inspect_dataset import inspect_csv, inventory, reports
from scripts.setup_dataset import check_files, install


class TestDatasetSchema(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "raw"
        self.root.mkdir()
        (self.root / ".gitkeep").touch()
        self.archive = self.root.parent / "test.zip"
        samples = {"group/a.csv": b"Player,Runs\nA,91*\nB,08\n",
                   "group/b.csv": b",Team\nMatch # 1,0\nMatch # 2,1\n"}
        with ZipFile(self.archive, "w") as z:
            for name, data in samples.items():
                z.writestr(name, data)
        self.info = {
            "source": "synthetic", "archive_sha256": sha256(self.archive.read_bytes()).hexdigest(),
            "files": [{"path": name, "sha256": sha256(data).hexdigest(), "id": name, "grain": "Test row"}
                      for name, data in samples.items()],
        }

    def test_source_tokens_and_blank_header(self):
        data = inspect_csv(b"\xef\xbb\xbf,Score,Note\n01,91*,NA\n02,-,\n")
        self.assertEqual(data["fields"][0]["source_header"], "")
        self.assertEqual(data["fields"][0]["pandas_header"], "Unnamed: 0")
        self.assertEqual(data["sample_rows"], [["01", "91*", "NA"], ["02", "-", ""]])

    def test_inferred_types_are_separate_from_examples(self):
        data = inspect_csv(b"Count,Rate,Label\n3,4.00,\"A, B\"\n5,5.25,C\n")
        self.assertEqual([c["inferred_family"] for c in data["fields"]], ["integer", "float", "text"])
        self.assertEqual(data["sample_rows"][0], ["3", "4.00", "A, B"])

    def test_invalid_input_stops(self):
        for raw in (b"", b"A,B\n", b"A,B\n1\n", b"A\n\xff\n"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                inspect_csv(raw)

    def test_wrong_archive_leaves_raw_untouched(self):
        self.archive.write_bytes(self.archive.read_bytes() + b"X")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            install(self.root, self.archive, self.info)
        self.assertEqual(list(self.root.iterdir()), [self.root / ".gitkeep"])

    def test_conflict_prevents_partial_extraction(self):
        conflict = self.root / "group/b.csv"
        conflict.parent.mkdir()
        conflict.write_bytes(b"preserve")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            install(self.root, self.archive, self.info)
        self.assertEqual(conflict.read_bytes(), b"preserve")
        self.assertFalse((self.root / "group/a.csv").exists())

    def test_repeat_install_and_checksum_change(self):
        self.assertEqual(install(self.root, self.archive, self.info), 2)
        self.assertEqual(install(self.root, self.archive, self.info), 0)
        (self.root / "group/a.csv").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            inventory(self.root, self.info)

    def test_missing_and_extra_files_are_reported(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            check_files(self.root, self.info["files"])
        (self.root / "other.csv").touch()
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            check_files(self.root, self.info["files"])

    def test_repeatable_inspection_and_report_protection(self):
        install(self.root, self.archive, self.info)
        result = inventory(self.root, self.info)
        self.assertEqual((result["table_count"], result["row_count"], result["column_positions"]), (2, 4, 4))
        out = self.root.parent / "reports"
        reports(result, out, write=True)
        reports(inventory(self.root, self.info), out)
        report = out / "dataset_schema.md"
        report.write_bytes(b"manual edits")
        with self.assertRaisesRegex(ValueError, "differs"):
            reports(result, out, write=True)
        self.assertEqual(report.read_bytes(), b"manual edits")
        check_files(self.root, self.info["files"])
