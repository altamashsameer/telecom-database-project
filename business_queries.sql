-- Read-only examples for the fictional coursework database. AI-assisted.

-- Billing volume. Invoice amount is not cash collected; no payment table exists.
SELECT DATE_FORMAT(BillingDate, '%Y-%m') AS billing_month,
       COUNT(*) AS invoices,
       COUNT(DISTINCT CustomerID) AS billed_customers,
       SUM(TotalAmount) AS invoiced_amount
FROM billing
WHERE BillingDate IS NOT NULL
GROUP BY billing_month
ORDER BY billing_month;

-- Support cases by status. Measure at case grain, before joining feedback.
SELECT COALESCE(Status, 'Unspecified') AS case_status,
       COUNT(*) AS cases
FROM customersupport
GROUP BY case_status
ORDER BY case_status;

-- Network snapshots by technology. Count measurement coverage separately for
-- each metric; these are unweighted log averages, not end-user SLA results.
SELECT n.TechnologyType AS technology,
       COUNT(*) AS snapshots,
       COUNT(p.AvailabilityPercent) AS availability_readings,
       COUNT(p.AvgLatency) AS latency_readings,
       ROUND(AVG(p.AvailabilityPercent), 2) AS average_availability_pct,
       ROUND(AVG(p.AvgLatency), 2) AS average_recorded_latency
FROM networkperformance AS p
JOIN network AS n ON n.NetworkID = p.NetworkID
GROUP BY n.TechnologyType
ORDER BY technology;
