import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from parse_ddl import parse, render

SQL = Path(__file__).with_name('telecom_database.sql').read_text(encoding='utf-8')
TABLES = {table['name']: table for table in parse(SQL)}

SAMPLE = '''
CREATE TABLE `example` (
  `Id` int NOT NULL,
  `OwnerID` int DEFAULT NULL,
  `Amount` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`Id`),
  KEY `OwnerID` (`OwnerID`),
  CONSTRAINT `example_ibfk_1` FOREIGN KEY (`OwnerID`) REFERENCES `owner` (`OwnerID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
'''


class DumpTest(unittest.TestCase):
    def test_every_table_in_the_dump_is_parsed(self):
        self.assertEqual(len(TABLES), 12)
        self.assertEqual(sorted(TABLES), ['billing', 'customer', 'customersupport', 'network',
                                          'networkperformance', 'networktower',
                                          'satisfactionsurvey', 'serviceplan',
                                          'serviceplanreview', 'supportfeedback',
                                          'towerperformancelog', 'usagerecord'])
        self.assertEqual(sum(len(t['foreign_keys']) for t in TABLES.values()), 11)

    def test_keys_and_nullability_match_the_dump(self):
        self.assertEqual(TABLES['billing']['primary_key'], ['BillID'])
        self.assertEqual(TABLES['billing']['foreign_keys'][0]['references_table'], 'customer')
        self.assertEqual(TABLES['serviceplanreview']['primary_key'],
                         ['CustomerID', 'PlanID', 'ReviewDate'])
        self.assertEqual(len(TABLES['serviceplanreview']['foreign_keys']), 2)
        self.assertEqual(TABLES['supportfeedback']['primary_key'], [])
        self.assertEqual([c['name'] for c in TABLES['supportfeedback']['columns']],
                         ['CaseID', 'Rating', 'Comment'])
        signal = {c['name']: c for c in TABLES['towerperformancelog']['columns']}['SignalStrength']
        self.assertEqual((signal['type'], signal['nullable']), ('decimal(5,2)', True))


class ParseTest(unittest.TestCase):
    def test_reads_types_nullability_and_keys_from_one_table(self):
        [table] = parse(SAMPLE)
        self.assertEqual(table['name'], 'example')
        self.assertEqual(table['primary_key'], ['Id'])
        self.assertEqual(table['columns'], [
            {'name': 'Id', 'type': 'int', 'nullable': False},
            {'name': 'OwnerID', 'type': 'int', 'nullable': True},
            {'name': 'Amount', 'type': 'decimal(10,2)', 'nullable': True},
        ])
        self.assertEqual(table['foreign_keys'],
                         [{'column': 'OwnerID', 'references_table': 'owner',
                           'references_column': 'OwnerID'}])

    def test_render_marks_keys_and_says_when_none_is_declared(self):
        text = render(parse(SAMPLE) + [{'name': 'nokey', 'columns': [
            {'name': 'A', 'type': 'int', 'nullable': True}], 'primary_key': [], 'foreign_keys': []}])
        self.assertIn('## example', text)
        self.assertIn('| `Id` | int | no | PK |', text)
        self.assertIn('FK to owner.OwnerID', text)
        self.assertIn('Primary key: none declared', text)
        self.assertIn('1 without a primary key', text)


class CommandTest(unittest.TestCase):
    def test_writes_the_dictionary_and_refuses_an_empty_file(self):
        script = Path(__file__).with_name('parse_ddl.py')
        with TemporaryDirectory() as directory:
            directory = Path(directory)
            dump = directory / 'dump.sql'
            out = directory / 'dictionary.md'
            dump.write_text(SAMPLE, encoding='utf-8')
            ok = subprocess.run([sys.executable, str(script), str(dump), str(out)],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn('Wrote 1 tables', ok.stdout)
            self.assertIn('## example', out.read_text(encoding='utf-8'))
            dump.write_text('select 1;', encoding='utf-8')
            empty = subprocess.run([sys.executable, str(script), str(dump), str(out)],
                                   capture_output=True, text=True)
            self.assertEqual(empty.returncode, 2)
            self.assertIn('no CREATE TABLE statements', empty.stderr)
