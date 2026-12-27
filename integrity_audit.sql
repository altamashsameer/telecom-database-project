-- Read-only integrity audit for the fictional coursework schema. AI-assisted.
-- Each row is a finding; an empty result for a check means it passed.
-- Uses information_schema for structure and the dump's own rows for data checks.

WITH missing_pk AS (
    SELECT 'missing_primary_key' AS check_name, t.TABLE_NAME AS detail
    FROM information_schema.TABLES AS t
    LEFT JOIN information_schema.TABLE_CONSTRAINTS AS tc
           ON tc.TABLE_SCHEMA = t.TABLE_SCHEMA
          AND tc.TABLE_NAME = t.TABLE_NAME
          AND tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
    WHERE t.TABLE_SCHEMA = DATABASE()
      AND t.TABLE_TYPE = 'BASE TABLE'
      AND tc.CONSTRAINT_NAME IS NULL
),
nullable_fk AS (
    SELECT 'nullable_foreign_key' AS check_name,
           CONCAT(k.TABLE_NAME, '.', k.COLUMN_NAME) AS detail
    FROM information_schema.KEY_COLUMN_USAGE AS k
    JOIN information_schema.COLUMNS AS c
      ON c.TABLE_SCHEMA = k.TABLE_SCHEMA
     AND c.TABLE_NAME = k.TABLE_NAME
     AND c.COLUMN_NAME = k.COLUMN_NAME
    WHERE k.TABLE_SCHEMA = DATABASE()
      AND k.REFERENCED_TABLE_NAME IS NOT NULL
      AND c.IS_NULLABLE = 'YES'
),
duplicate_plan_name AS (
    SELECT 'duplicate_plan_name' AS check_name,
           CONCAT(PlanName, ' (', COUNT(*), ' plan IDs)') AS detail
    FROM serviceplan
    GROUP BY PlanName
    HAVING COUNT(*) > 1
),
orphan_reference AS (
    SELECT 'orphan_reference' AS check_name,
           CONCAT('supportfeedback.CaseID=', f.CaseID) AS detail
    FROM supportfeedback AS f
    LEFT JOIN customersupport AS s ON s.CaseID = f.CaseID
    WHERE s.CaseID IS NULL
    UNION ALL
    SELECT 'orphan_reference',
           CONCAT('usagerecord.NetworkID=', u.NetworkID)
    FROM usagerecord AS u
    LEFT JOIN network AS n ON n.NetworkID = u.NetworkID
    WHERE n.NetworkID IS NULL
),
out_of_range_measurement AS (
    SELECT 'out_of_range_measurement' AS check_name,
           CONCAT('networkperformance.NetworkID=', p.NetworkID,
                  ' on ', p.LogTimestamp) AS detail
    FROM networkperformance AS p
    WHERE p.AvailabilityPercent NOT BETWEEN 0 AND 100
       OR p.AvgLatency < 0
    UNION ALL
    SELECT 'out_of_range_measurement',
           CONCAT('towerperformancelog.TowerID=', l.TowerID,
                  ' on ', l.LogTimestamp)
    FROM towerperformancelog AS l
    WHERE l.SignalStrength > 0
),
nonpositive_invoice AS (
    SELECT 'nonpositive_invoice' AS check_name,
           CONCAT('billing.BillID=', b.BillID) AS detail
    FROM billing AS b
    WHERE b.TotalAmount IS NULL OR b.TotalAmount <= 0
)
SELECT * FROM missing_pk
UNION ALL SELECT * FROM nullable_fk
UNION ALL SELECT * FROM duplicate_plan_name
UNION ALL SELECT * FROM orphan_reference
UNION ALL SELECT * FROM out_of_range_measurement
UNION ALL SELECT * FROM nonpositive_invoice
ORDER BY check_name, detail;
