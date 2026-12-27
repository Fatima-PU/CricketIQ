"""Small synthetic cross-report examples. No local archive or network is needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from analysis.audit_report import coverage_table
from analysis.compile_audit import (compile_report, reconcile_fixtures, reconcile_tables,
                                    reconcile_windows, save_or_check)


def table_example():
    table = dict(id="T", rows=2, columns=1, path="example.csv", sha256="example")
    schema = dict(tables=[dict(table, fields=[{"source_header": ""}])],
                  table_count=1, row_count=2, column_positions=1)
    quality = dict(tables=[dict(table, fields=[{"header": ""}])],
                   totals=dict(files=1, rows=2, columns=1, cells=2))
    scope = dict(sources={"T": dict(file="example.csv", rows=2, checked_headers=[""])})
    return schema, quality, scope


def group(a, b, singles, pairs):
    return dict(labels=a+b, side_a=a, side_b=b, from_one_innings=singles, from_two_innings=pairs)


def fixture_example():
    calendar = {"2022": dict(team_list_keys=2, all_dated_keys=3),
                "2023": dict(team_list_keys=1, all_dated_keys=1)}
    fix = dict(one_innings=1, two_innings=2, team_innings=5, team_keys=3,
               all_dated_keys=4, other_keys=1, calendar_years=calendar,
               outcomes={"consistent": 2, "tied": 1})
    early = dict(group(1, 0, 1, 0), last="2022-12-31")
    late = dict(group(0, 1, 0, 1), first="2023-01-01")
    sample = dict(innings=5, candidate_keys=3, excluded={"tied": 1},
                  overall=group(1, 1, 1, 1), earlier=early, later=late, cutoff="2023-01-01",
                  by_year={"2022": early.copy(), "2023": late.copy()})
    return fix, sample


class TestDataAudit(unittest.TestCase):
    def test_table_identity_and_blank_source_header(self):
        schema, quality, scope = table_example()
        self.assertEqual(reconcile_tables(schema, quality, scope)["T"]["rows"], 2)
        quality["tables"][0]["fields"][0]["header"] = "Unnamed: 0"
        with self.assertRaisesRegex(ValueError, "headers"):
            reconcile_tables(schema, quality, scope)

    def test_mismatched_table_hash(self):
        schema, quality, scope = table_example()
        quality["tables"][0]["sha256"] = "different"
        with self.assertRaisesRegex(ValueError, "identity"):
            reconcile_tables(schema, quality, scope)

    def test_totals_use_per_table_cell_counts(self):
        schema, quality, scope = table_example()
        quality["totals"]["cells"] += 1
        with self.assertRaisesRegex(ValueError, "totals"):
            reconcile_tables(schema, quality, scope)

    def test_distinct_populations_and_calendar(self):
        fix, sample = fixture_example()
        reconcile_fixtures(fix, sample)
        reconcile_windows(sample)
        table = coverage_table(fix, sample)
        self.assertIn("| 2022 | 3 | 2 | 1 | 1 | 1 |", table)
        self.assertIn("| **Total** | 4 | 3 | 1 | 1 | 2 |", table)
        fix["calendar_years"]["2023"]["team_list_keys"] = 2
        with self.assertRaisesRegex(ValueError, "Calendar"):
            reconcile_fixtures(fix, sample)

    def test_double_counted_pair(self):
        fix, sample = fixture_example()
        sample["candidate_keys"] = sample["innings"]
        with self.assertRaisesRegex(ValueError, "Innings"):
            reconcile_fixtures(fix, sample)

    def test_unresolved_outcome_cannot_be_counted_as_tied(self):
        fix, sample = fixture_example()
        sample["excluded"] = {"unresolved": 1}
        fix["outcomes"] = {"consistent": 2, "unresolved": 1}
        with self.assertRaisesRegex(ValueError, "unresolved"):
            reconcile_fixtures(fix, sample)

    def test_same_day_cannot_cross_boundary(self):
        _, sample = fixture_example()
        sample["earlier"]["last"] = sample["later"]["first"]
        with self.assertRaisesRegex(ValueError, "time windows"):
            reconcile_windows(sample)

    def test_yearly_class_counts_must_align(self):
        _, sample = fixture_example()
        sample["by_year"]["2022"] = group(0, 1, 1, 0)
        with self.assertRaisesRegex(ValueError, "window totals"):
            reconcile_windows(sample)

    def test_unreviewed_archive_stops_before_reading(self):
        with self.assertRaisesRegex(ValueError, "archive"):
            compile_report(None, {"archive_sha256": "different"}, None)

    def test_report_check_and_exclusive_write(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "report.md"
            with self.assertRaisesRegex(ValueError, "Missing"):
                save_or_check("A\n", path)
            self.assertFalse(path.exists())
            save_or_check("A\n", path, write=True)
            self.assertEqual(path.read_bytes(), b"A\n")
            path.write_bytes(b"\xef\xbb\xbfA\r\n")
            save_or_check("A\n", path)
            with self.assertRaisesRegex(ValueError, "Preserved"):
                save_or_check("B\n", path, write=True)
            self.assertEqual(path.read_bytes(), b"\xef\xbb\xbfA\r\n")
