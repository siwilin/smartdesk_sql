-- Run only against the existing local smart_desk/public database.
-- No writes, imports, keys, constraints or deduplication. Use an idle connection.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '30s';
SELECT 'A00_context' AS output_id, current_database(), current_setting('transaction_read_only');

-- A01: all fields, including dimension labels and every numeric component.
SELECT 'A01_nulls' AS output_id, table_name, field,
       COUNT(*) FILTER (WHERE value = 'null'::jsonb OR value = '""'::jsonb) AS null_or_empty
FROM (
 SELECT 'accounts' AS table_name, to_jsonb(a) AS row FROM public.accounts a
 UNION ALL SELECT 'sales', to_jsonb(s) FROM public.sales s
 UNION ALL SELECT 'forecasts', to_jsonb(f) FROM public.forecasts f
) t CROSS JOIN LATERAL jsonb_each(t.row) e(field,value)
GROUP BY table_name,field ORDER BY table_name,field;

-- A02: dimension cardinality and fact coverage. Review before downstream joins.
SELECT 'A02_duplicate_accounts' AS output_id, account, COUNT(*) AS rows
FROM public.accounts GROUP BY account HAVING COUNT(*) > 1 OR account IS NULL;
SELECT 'A02_join_cardinality' AS output_id, 'sales' AS fact,
       (SELECT COUNT(*) FROM public.sales) AS source_rows, COUNT(*) AS left_join_rows,
       COUNT(*) FILTER (WHERE a.account IS NULL) AS unmatched_rows
FROM public.sales s LEFT JOIN public.accounts a USING(account)
UNION ALL
SELECT 'A02_join_cardinality','forecasts',(SELECT COUNT(*) FROM public.forecasts),
       COUNT(*),COUNT(*) FILTER (WHERE a.account IS NULL)
FROM public.forecasts f LEFT JOIN public.accounts a USING(account);

-- A03: explicit expected region-year grid; zero rows denotes absent coverage.
WITH grid AS (
 SELECT a.region,y.year FROM (SELECT DISTINCT region FROM public.accounts) a
 CROSS JOIN (VALUES(2020),(2021)) y(year)
), cells AS (
 SELECT a.region,s.year,s.account,s.category,COUNT(DISTINCT s.quarter_of_year) AS quarters
 FROM public.sales s JOIN public.accounts a USING(account)
 WHERE s.year IN (2020,2021) GROUP BY a.region,s.year,s.account,s.category
)
SELECT 'A03_coverage' AS output_id,g.region,g.year,COUNT(s.account) AS sales_rows,
       COUNT(DISTINCT s.account) AS accounts,
       array_agg(DISTINCT s.quarter_of_year ORDER BY s.quarter_of_year)
         FILTER(WHERE s.account IS NOT NULL) AS observed_quarters,
       (SELECT COUNT(*) FROM cells c WHERE c.region=g.region AND c.year=g.year AND c.quarters=4) AS full_quarter_cells
FROM grid g LEFT JOIN (public.sales s JOIN public.accounts a USING(account))
 ON a.region=g.region AND s.year=g.year
GROUP BY g.region,g.year ORDER BY g.region,g.year;
SELECT 'A03_quarter_errors' AS output_id,account,category,quarter,year,quarter_of_year
FROM public.sales WHERE quarter IS DISTINCT FROM year::text || ' ' || quarter_of_year
 OR quarter_of_year NOT IN ('Q1','Q2','Q3','Q4') OR quarter_of_year IS NULL;

-- A04: one row per account/year before full joining, so no fact multiplication.
-- "incoming/outgoing" refer only to presence in the extract, never acquisition/churn.
WITH account_year AS (
 SELECT a.region,s.account,s.year,SUM(s.total) AS sales
 FROM public.sales s JOIN public.accounts a USING(account)
 WHERE s.year IN (2020,2021) GROUP BY a.region,s.account,s.year
), paired AS (
 SELECT COALESCE(a.region,b.region) AS region,a.account AS account_2020,b.account AS account_2021,
        a.sales AS sales_2020,b.sales AS sales_2021
 FROM (SELECT * FROM account_year WHERE year=2020) a
 FULL JOIN (SELECT * FROM account_year WHERE year=2021) b USING(region,account)
)
SELECT 'A04_account_bridge' AS output_id,region,
 COUNT(*) FILTER(WHERE account_2020 IS NOT NULL AND account_2021 IS NOT NULL) AS overlap_accounts,
 COUNT(*) FILTER(WHERE account_2020 IS NULL) AS incoming_accounts,
 COUNT(*) FILTER(WHERE account_2021 IS NULL) AS outgoing_accounts,
 SUM(sales_2021-sales_2020) FILTER(WHERE account_2020 IS NOT NULL AND account_2021 IS NOT NULL) AS overlap_delta,
 SUM(sales_2021) FILTER(WHERE account_2020 IS NULL) AS incoming_sales,
 SUM(sales_2020) FILTER(WHERE account_2021 IS NULL) AS outgoing_sales
FROM paired GROUP BY region ORDER BY region;

-- A05: strict matched account/category/quarter-of-year cells, still sample-based.
WITH cells AS (
 SELECT a.region,s.account,s.category,s.quarter_of_year,s.year,SUM(s.total) AS sales
 FROM public.sales s JOIN public.accounts a USING(account)
 WHERE s.year IN (2020,2021) GROUP BY a.region,s.account,s.category,s.quarter_of_year,s.year
)
SELECT 'A05_matched_cells' AS output_id,a.region,COUNT(*) AS matched_cells,
 SUM(a.sales) AS sales_2020,SUM(b.sales) AS sales_2021
FROM cells a JOIN cells b USING(region,account,category,quarter_of_year)
WHERE a.year=2020 AND b.year=2021 GROUP BY a.region;

-- A06: distinguish missing inputs from a proven mismatch; retain imported totals.
SELECT 'A06_components' AS output_id,account,category,quarter,product,maintenance,parts,support,total,
 total-(product+maintenance+parts+support) AS difference,
 CASE WHEN product IS NULL OR maintenance IS NULL OR parts IS NULL OR support IS NULL OR total IS NULL
      THEN 'indeterminate' ELSE 'mismatch' END AS status
FROM public.sales
WHERE product IS NULL OR maintenance IS NULL OR parts IS NULL OR support IS NULL OR total IS NULL
 OR total <> product+maintenance+parts+support;

-- A07: seven groups != seven rows. Extended uniqueness is observed only.
SELECT 'A07_candidate_keys' AS output_id,account,category,year,COUNT(*) AS rows
FROM public.forecasts GROUP BY account,category,year HAVING COUNT(*)>1;
SELECT 'A07_extended_keys' AS output_id,account,category,year,prediction_category,opportunity_age,COUNT(*) AS rows
FROM public.forecasts GROUP BY account,category,year,prediction_category,opportunity_age HAVING COUNT(*)>1;
SELECT 'A07_sales_keys' AS output_id,account,category,quarter,COUNT(*) AS rows
FROM public.sales GROUP BY account,category,quarter HAVING COUNT(*)>1;
-- A08: compare a direct join to the matching-row denominator, not all sales rows.
SELECT 'A08_fact_join_risk' AS output_id,
 (SELECT COUNT(*) FROM public.sales s WHERE EXISTS(SELECT 1 FROM public.forecasts f
   WHERE f.account=s.account AND f.category=s.category)) AS matched_sales_rows,
 (SELECT COUNT(*) FROM public.sales s JOIN public.forecasts f USING(account,category)) AS direct_join_rows;

-- A09: inspect stage totals without interpreting stages as calibrated probabilities.
SELECT 'A09_forecast_stage' AS output_id,category,year,prediction_category,
 COUNT(*) AS entries,COUNT(forecast) AS non_null_forecasts,SUM(forecast) AS projected_profit,
 MIN(opportunity_age) AS min_age_days,MAX(opportunity_age) AS max_age_days
FROM public.forecasts GROUP BY category,year,prediction_category ORDER BY category,year,prediction_category;
ROLLBACK;
