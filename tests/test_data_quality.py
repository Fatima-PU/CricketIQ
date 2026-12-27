"""Tiny synthetic checks for Step 02.3. No external files or services required."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from analysis.audit_quality import audit, exact_overlaps, inspect_table, read_table, reports


def table(text):
    return read_table(text.encode("utf-8"))


def profile(text):
    return inspect_table(table(text), {"id": "sample", "path": "sample.csv"})


class TestDataQuality(unittest.TestCase):
    def test_blank_and_text_markers_are_separate(self):
        t = profile("id,item\n1,\n2,   \n3,-\n4,NA\n5,0\n6,none\n7,2016-2024\n8,145*\n")
        field = t["fields"][1]
        self.assertEqual(field["counts"]["empty"], 1)
        self.assertEqual(field["counts"]["space_only"], 1)
        self.assertEqual(field["counts"]["blank"], 2)
        self.assertEqual(field["counts"]["dash"], 1)
        self.assertEqual(field["other_tokens"], {"NA": 1, "none": 1})
        self.assertEqual(field["pct"]["blank"], 25.0)
        self.assertEqual(t["pct"]["blank"], 12.5)

    def test_whitespace_is_detected_without_edits(self):
        frame = table("value,other\n - ,A  B\n Q,  \nA B,normal\n")
        original = frame.copy(deep=True)
        t = inspect_table(frame, {})
        self.assertEqual(t["counts"]["edge_space"], 2)
        self.assertEqual(t["counts"]["repeated_space"], 1)
        self.assertEqual(t["counts"]["dash"], 1)
        self.assertEqual(t["counts"]["blank"], 1)
        self.assertTrue(original.equals(frame))

    def test_row_counts_are_different_from_cell_counts(self):
        t = profile("a,b\n-,-\n8,9\n")
        self.assertEqual(t["counts"]["dash"], 2)
        self.assertEqual(t["rows_with_dash"], 1)
        self.assertEqual(t["fields"][0]["pct"]["dash"], 50.0)

    def test_exact_duplicates_count_copies_after_first(self):
        t = profile("a,b\n1,45*\n1,45*\n1,45*\n1,45\n1,045\n1,45 \n2,0\n2,0\n")
        self.assertEqual(t["exact_duplicate_extras"], 3)
        self.assertEqual(t["duplicate_groups"], 2)
        self.assertEqual(t["records_in_duplicate_groups"], 5)
        self.assertEqual(t["exact_duplicate_pct"], 37.5)

    def test_only_same_headers_and_identical_values_can_overlap(self):
        group = {
            "A": table("x,y\nA,11*\nA,22\nA,22\n"),
            "B": table("x,y\nA,22\nA,22\nA,11\n"),
            "C": table("y,x\nA,22\n"),
        }
        comparisons = exact_overlaps(group)
        self.assertEqual(len(comparisons), 1)
        self.assertEqual(comparisons[0]["first_record_pairs"], [[2, 1]])
        self.assertEqual(comparisons[0]["shared_distinct_rows"], 1)

    def test_unnamed_header_is_not_a_missing_data_cell(self):
        t = profile(",Team\nMatch # 1,0\nMatch # 2,1\n")
        self.assertEqual(t["fields"][0]["header"], "")
        self.assertEqual(t["cells"], 4)
        self.assertEqual(t["counts"]["blank"], 0)
        with self.assertRaisesRegex(ValueError, "width"):
            table("A,B\n1,2,3\n")

    def test_summary_rate_uses_all_data_cells_and_hashes_are_checked(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".gitkeep").touch()
            records = []
            for name, data in [("A", b"item\n-\n"), ("B", b"item\n1\n2\n3\n")]:
                path = root / f"{name}.csv"
                path.write_bytes(data)
                records.append({"id": name, "path": path.name, "sha256": sha256(data).hexdigest()})
            manifest = {"files": records, "source": "synthetic", "archive_sha256": "fixture"}
            info = audit(root, manifest)
            self.assertEqual(info["totals"]["pct"]["dash"], 25.0)
            self.assertEqual((root / "A.csv").read_bytes(), b"item\n-\n")
            (root / "B.csv").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                audit(root, manifest)

    def test_report_check_detects_changes_and_preserves_existing_work(self):
        with TemporaryDirectory() as temp:
            raw = Path(temp) / "raw"
            raw.mkdir()
            (raw / ".gitkeep").touch()
            data = b"id,field\n1,NA\n"
            (raw / "table.csv").write_bytes(data)
            manifest = {"source": "synthetic", "archive_sha256": "fixture",
                        "files": [{"id": "X", "path": "table.csv", "sha256": sha256(data).hexdigest()}]}
            result = audit(raw, manifest)
            out = Path(temp) / "out"
            reports(result, out, write=True)
            reports(audit(raw, manifest), out)
            self.assertEqual(json.loads((out / "data_quality.json").read_text(encoding="utf-8")), result)
            report = out / "data_quality.md"
            report.write_bytes(b"personal notes")
            with self.assertRaisesRegex(ValueError, "conflicting"):
                reports(result, out, write=True)
            self.assertEqual(report.read_bytes(), b"personal notes")
