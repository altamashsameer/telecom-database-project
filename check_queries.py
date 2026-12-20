"""Check reports against the original fictional dump loaded into MySQL."""

from pathlib import Path
import subprocess
import sys
import unittest

SQL = Path(__file__).with_name('business_queries.sql')
EXPECTED = [
    ['2024-12', '10', '10', '229.90'],
    ['Closed', '8'],
    ['Open', '2'],
    ['4G', '5', '5', '5', '98.30', '15.84'],
    ['5G', '5', '5', '5', '99.18', '12.62'],
]


class QueryChecks(unittest.TestCase):
    def test_coursework_report_rows(self):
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
        raise SystemExit('Usage: python3 check_queries.py [mysql connection options] database')
    unittest.main(argv=[sys.argv[0]], verbosity=2)
