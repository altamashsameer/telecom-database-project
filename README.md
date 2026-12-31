# Telecom database coursework

A MySQL Workbench coursework project that models billing, customer support, service plans and network operations for a fictional telecom provider. All customer records are made-up examples. The original SQL dump and ER diagram are preserved. The added reporting queries, checks and documentation were developed with AI assistance.

![Original coursework entity relationship diagram](ER%20diagram.png)

## Schema at a glance

| Area | Tables | How the records connect |
| --- | --- | --- |
| Billing | `customer`, `billing` | One row per invoice in `billing`, linked by `CustomerID`. No payment status or payment table is provided. |
| Support | `customersupport`, `supportfeedback`, `satisfactionsurvey` | Cases link to customers; feedback links by `CaseID`. Feedback has no unique key on `CaseID`, so count cases before joining it. Surveys are keyed by customer and date. |
| Service plans | `serviceplan`, `serviceplanreview` | Review keys include customer, plan and date. Reviews do not establish a subscription, and plan names in the dump repeat across IDs. |
| Network | `network`, `networkperformance`, `networktower`, `towerperformancelog`, `usagerecord` | Network and tower logs are keyed by ID and timestamp. Usage records connect customers to networks, but lack a timestamp and usage quantity. |

## Run the example

Use MySQL 8 and a new, disposable schema. **The original dump includes `DROP TABLE` statements. Do not import it into a database you care about.** This workflow was verified on MySQL 8.4.9.

```sh
mysql -u root -p -e 'CREATE DATABASE telecom_demo;'
mysql -u root -p telecom_demo < telecom_database.sql
mysql -u root -p telecom_demo < business_queries.sql
```

With Python 3 and the MySQL CLI on your path, verify the exact report output against the unchanged sample data. For the check, use an existing MySQL login path named `local` or substitute your own connection options:

```sh
python3 check_queries.py --login-path=local telecom_demo
```

## Data dictionary

[data_dictionary.md](data_dictionary.md) lists every table with its columns, types, nullability, primary key and foreign keys. It is generated from the dump itself, so it cannot drift from the schema that ships with the project. Regenerate it after any schema change:

```sh
python3 parse_ddl.py
python3 -m unittest test_parse_ddl -v
```

The generator reads only the `CREATE TABLE` statements; it does not connect to a database. It finds 12 tables, 11 foreign keys and the one table without a primary key that the integrity audit flags.

## Integrity audit

`integrity_audit.sql` reports structural and data problems and prints nothing for a check that passes. Load the dump into a disposable schema, then run it:

```sh
mysql -u root -p telecom_demo < integrity_audit.sql
python3 check_integrity.py --login-path=local telecom_demo
```

It currently flags one table without a primary key, five nullable foreign-key columns and three plan names reused across IDs. [integrity_findings.md](integrity_findings.md) explains each finding, what it breaks and its limits. The audit is read-only and the dump is unchanged.

## What the sample shows

December 2024 has 10 invoices totaling 229.90 in the dump's unspecified currency. There are two open and eight closed support cases. The network report gives average recorded availability and latency by technology, with counts of the readings behind each average. These are a handful of fictional snapshots, so the results do not represent production service levels or customer behavior.
