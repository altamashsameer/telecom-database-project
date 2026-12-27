"""Assert the documented integrity findings against a loaded copy of the dump."""

from pathlib import Path
import subprocess
import sys
import unittest

SQL = Path(__file__).with_name('integrity_audit.sql')
EXPECTED = [
    ['duplicate_plan_name', 'Basic Plan (4 plan IDs)'],
    ['duplicate_plan_name', 'Family Saver (2 plan IDs)'],
    ['duplicate_plan_name', 'Premium Plan (3 plan IDs)'],
    ['missing_primary_key', 'supportfeedback'],
    ['nullable_foreign_key', 'billing.CustomerID'],
    ['nullable_foreign_key', 'customersupport.CustomerID'],
    ['nullable_foreign_key', 'networktower.NetworkID'],
    ['nullable_foreign_key', 'usagerecord.CustomerID'],
    ['nullable_foreign_key', 'usagerecord.NetworkID'],
]


class IntegrityChecks(unittest.TestCase):
    def test_findings_match_the_documented_contract(self):
        result = subprocess.run(
            ['mysql', *MYSQL_ARGS, '--batch', '--skip-column-names'],
            input=SQL.read_text(encoding='utf-8'),
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr.strip())
        rows = [line.split('\t') for line in result.stdout.splitlines()]
        self.assertEqual(rows, EXPECTED)


if __name__ == '__main__':
    MYSQL_ARGS = sys.argv[1:]
    if not MYSQL_ARGS:
        raise SystemExit('Usage: python3 check_integrity.py [mysql connection options] database')
    unittest.main(argv=[sys.argv[0]], verbosity=2)
