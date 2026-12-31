"""Build a data dictionary from the coursework SQL dump.

Parses the dump's CREATE TABLE statements only; it does not connect to a
database. The dump stays the source of truth, so the dictionary cannot drift
from the schema that ships with the project.
"""
import argparse
from pathlib import Path
import re

CREATE = re.compile(r'CREATE TABLE `(?P<name>[^`]+)` \((?P<body>.*?)\n\) ENGINE', re.S)
COLUMN = re.compile(r'^\s*`(?P<name>[^`]+)`\s+(?P<type>[a-z]+(?:\([^)]*\))?)(?P<rest>.*)$', re.I)
PRIMARY = re.compile(r'^\s*PRIMARY KEY \((?P<cols>[^)]+)\)', re.I)
FOREIGN = re.compile(
    r'^\s*CONSTRAINT `[^`]+` FOREIGN KEY \((?P<col>[^)]+)\) '
    r'REFERENCES `(?P<table>[^`]+)` \((?P<ref>[^)]+)\)', re.I)


def parse(sql):
    tables = []
    for match in CREATE.finditer(sql):
        table = {'name': match.group('name'), 'columns': [], 'primary_key': [], 'foreign_keys': []}
        for line in match.group('body').splitlines():
            line = line.rstrip(',')
            if not line.strip():
                continue
            primary = PRIMARY.match(line)
            if primary:
                table['primary_key'] = [c.strip(' `') for c in primary.group('cols').split(',')]
                continue
            foreign = FOREIGN.match(line)
            if foreign:
                table['foreign_keys'].append({
                    'column': foreign.group('col').strip(' `'),
                    'references_table': foreign.group('table'),
                    'references_column': foreign.group('ref').strip(' `'),
                })
                continue
            column = COLUMN.match(line)
            if column:
                rest = column.group('rest')
                table['columns'].append({
                    'name': column.group('name'),
                    'type': column.group('type'),
                    'nullable': 'NOT NULL' not in rest.upper(),
                })
        tables.append(table)
    return tables


def render(tables):
    lines = ['# Data dictionary', '',
             'Generated from `telecom_database.sql` by `parse_ddl.py`; do not edit by hand. '
             'All rows in the dump are fictional. AI-assisted.', '',
             f'{len(tables)} tables. '
             f'{sum(1 for t in tables if not t["primary_key"])} without a primary key. '
             f'{sum(len(t["foreign_keys"]) for t in tables)} foreign keys.', '']
    for table in tables:
        lines.append(f'## {table["name"]}')
        lines.append('')
        key_note = ', '.join(table['primary_key']) or 'none declared'
        lines.append(f'Primary key: {key_note}')
        lines.append('')
        lines.append('| Column | Type | Nullable | Key |')
        lines.append('| --- | --- | --- | --- |')
        foreign = {fk['column']: f'FK to {fk["references_table"]}.{fk["references_column"]}'
                   for fk in table['foreign_keys']}
        for column in table['columns']:
            keys = []
            if column['name'] in table['primary_key']:
                keys.append('PK')
            if column['name'] in foreign:
                keys.append(foreign[column['name']])
            lines.append('| `{name}` | {type} | {nullable} | {keys} |'.format(
                name=column['name'], type=column['type'],
                nullable='yes' if column['nullable'] else 'no',
                keys='; '.join(keys) or ''))
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sql', nargs='?', default='telecom_database.sql', type=Path)
    parser.add_argument('output', nargs='?', default='data_dictionary.md', type=Path)
    args = parser.parse_args()
    tables = parse(args.sql.read_text(encoding='utf-8'))
    if not tables:
        parser.error(f'no CREATE TABLE statements found in {args.sql}')
    args.output.write_text(render(tables), encoding='utf-8')
    print(f'Wrote {len(tables)} tables to {args.output}')


if __name__ == '__main__':
    main()
