"""Tests that sensitive columns are removed before documents are embedded or saved."""
from pathlib import Path

from ingest import read_text, remove_columns

HR_FILE = Path("docs/hr_employee_records.md")


def test_salaries_are_removed_from_hr_records():
    cleaned = remove_columns(read_text(HR_FILE))
    assert "Salary" not in cleaned
    assert "98,000" not in cleaned


def test_other_columns_are_kept():
    cleaned = remove_columns(read_text(HR_FILE))
    assert "Jane Doe" in cleaned