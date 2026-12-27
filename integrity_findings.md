# Integrity audit

`integrity_audit.sql` returns one row per finding, so a check that passes adds no output. It reads structure from `information_schema` and data from the tables, and it changes nothing. The audit and this note were developed with AI assistance; the underlying schema and rows are the coursework's own fictional sample data.

```sh
mysql -u root -p telecom_demo < integrity_audit.sql
python3 check_integrity.py --login-path=local telecom_demo
```

The second command asserts the exact findings below, so an unintended change to the schema or the sample rows fails loudly.

## Findings in the sample data

| Check | Result | Why it matters |
| --- | --- | --- |
| `missing_primary_key` | `supportfeedback` | `CaseID` is indexed but not unique, so one case could collect several feedback rows. Any join from cases to feedback can silently multiply case counts. |
| `nullable_foreign_key` | `billing.CustomerID`, `customersupport.CustomerID`, `networktower.NetworkID`, `usagerecord.CustomerID`, `usagerecord.NetworkID` | The foreign keys are enforced, but the columns accept `NULL`. A row can pass the constraint while pointing at no parent, which breaks customer and network roll-ups. |
| `duplicate_plan_name` | `Basic Plan` on 4 plan IDs, `Premium Plan` on 3, `Family Saver` on 2 | The plan name is a label, not a key. Grouping or joining on `PlanName` merges distinct plans and inflates review counts. Group by `PlanID` and join the name for display. |

Three further checks found nothing on this dump: `orphan_reference` (support feedback and usage rows whose parent is missing), `out_of_range_measurement` (availability outside 0 to 100, negative latency, non-negative tower signal strength) and `nonpositive_invoice` (a null or non-positive invoice amount). They exist to catch a bad future edit rather than to describe the current data.

## Limits

The audit checks a handful of relationships and ranges that the coursework uses. It is not a full constraint review: it does not test every column, measure key coverage, or compare row counts across tables. `NULL` foreign keys and duplicate plan names are recorded here as observations about the original sample data; the audit does not repair them and the dump is unchanged.
