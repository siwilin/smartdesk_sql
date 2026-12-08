-- Aggregate evidence export; no contacts, credentials or full table dumps.
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SET LOCAL statement_timeout = '30s';
SET LOCAL search_path = public, pg_catalog;
WITH enriched AS (
 SELECT s.*,a.region,a.country,a.industry FROM public.sales s JOIN public.accounts a USING(account)
), regional AS (
 SELECT region,year,COUNT(*) AS rows,COUNT(DISTINCT account) AS accounts,
 array_agg(DISTINCT quarter_of_year ORDER BY quarter_of_year) AS quarters,
 SUM(total) AS total,SUM(profit) AS profit,SUM(product) AS product,SUM(units_sold) AS units_sold,
 CASE WHEN COUNT(*) FILTER(WHERE maintenance IS NULL OR support IS NULL OR parts IS NULL)=0
 THEN SUM(maintenance+support+parts) END AS services
 FROM enriched WHERE year IN (2020,2021) GROUP BY region,year
), sales_2021 AS (
 SELECT category,SUM(profit) AS actual_profit_2021,COUNT(*) AS sales_rows FROM public.sales WHERE year=2021 GROUP BY category
), forecasts_2022 AS (
 SELECT category,SUM(forecast) AS forecast_profit_2022,MIN(opportunity_age) AS min_age_days,
 MAX(opportunity_age) AS max_age_days,COUNT(*) AS forecast_rows FROM public.forecasts WHERE year=2022 GROUP BY category
), forecast_comparison AS (
 SELECT COALESCE(s.category,f.category) AS category,s.actual_profit_2021,f.forecast_profit_2022,
 f.min_age_days,f.max_age_days,f.forecast_rows,s.sales_rows
 FROM sales_2021 s FULL JOIN forecasts_2022 f USING(category)
), null_fields AS (
 SELECT table_name,field,COUNT(*) FILTER(WHERE value='null'::jsonb OR value='""'::jsonb) AS nulls
 FROM (SELECT 'accounts' AS table_name,to_jsonb(a) AS row FROM public.accounts a
 UNION ALL SELECT 'sales',to_jsonb(s) FROM public.sales s
 UNION ALL SELECT 'forecasts',to_jsonb(f) FROM public.forecasts f) t
 CROSS JOIN LATERAL jsonb_each(t.row) e(field,value) GROUP BY table_name,field
), candidate_forecasts AS (
 SELECT account,category,year,COUNT(*) AS rows FROM public.forecasts GROUP BY account,category,year HAVING COUNT(*)>1
), extended_forecasts AS (
 SELECT account,category,year,prediction_category,opportunity_age,COUNT(*) AS rows
 FROM public.forecasts GROUP BY account,category,year,prediction_category,opportunity_age HAVING COUNT(*)>1
), countries AS (
 SELECT region,country,COUNT(*) AS rows,COUNT(DISTINCT account) AS accounts,
 COUNT(total) AS total_non_null_rows,COUNT(profit) AS profit_non_null_rows,COUNT(units_sold) AS units_sold_non_null_rows,
 ROUND(AVG(total),2) AS average_total,ROUND(AVG(profit),2) AS average_profit,ROUND(AVG(units_sold),2) AS average_units_sold
 FROM enriched WHERE region IN ('APAC','EMEA') GROUP BY region,country
), industries AS (
 SELECT industry,SUM(profit) AS profit,COUNT(*) AS sales_rows FROM enriched s
 WHERE EXISTS(SELECT 1 FROM public.forecasts f WHERE f.account=s.account AND f.prediction_category='Commit' AND f.forecast>500000)
 GROUP BY industry
), account_year AS (
 SELECT region,account,year,SUM(total) AS sales FROM enriched WHERE year IN(2020,2021) GROUP BY region,account,year
), paired AS (
 SELECT COALESCE(a.region,b.region) AS region,a.account AS account_2020,b.account AS account_2021,a.sales AS sales_2020,b.sales AS sales_2021
 FROM (SELECT * FROM account_year WHERE year=2020) a FULL JOIN (SELECT * FROM account_year WHERE year=2021) b USING(region,account)
), cohorts AS (
 SELECT region,COUNT(*) FILTER(WHERE account_2020 IS NOT NULL AND account_2021 IS NOT NULL) AS retained_accounts,
 COUNT(*) FILTER(WHERE account_2020 IS NULL) AS incoming_accounts,COUNT(*) FILTER(WHERE account_2021 IS NULL) AS outgoing_accounts,
 COALESCE(SUM(sales_2021) FILTER(WHERE account_2020 IS NULL),0) AS incoming_sales,
 COALESCE(SUM(sales_2020) FILTER(WHERE account_2021 IS NULL),0) AS outgoing_sales,
 SUM(sales_2020) FILTER(WHERE account_2021 IS NOT NULL) AS retained_sales_2020,
 SUM(sales_2021) FILTER(WHERE account_2020 IS NOT NULL) AS retained_sales_2021
 FROM paired GROUP BY region
)
SELECT jsonb_build_object(
 'context',jsonb_build_object('database',current_database(),'read_only',current_setting('transaction_read_only'),'timestamp',transaction_timestamp(),'server_version',current_setting('server_version')),
 'row_counts',jsonb_build_object('accounts',(SELECT COUNT(*) FROM public.accounts),'sales',(SELECT COUNT(*) FROM public.sales),'forecasts',(SELECT COUNT(*) FROM public.forecasts)),
 'duplicate_accounts',(SELECT COUNT(*) FROM(SELECT account FROM public.accounts GROUP BY account HAVING COUNT(*)>1) d),
 'duplicate_sales',(SELECT COUNT(*) FROM(SELECT account,category,quarter FROM public.sales GROUP BY account,category,quarter HAVING COUNT(*)>1) d),
 'orphans',jsonb_build_object('sales',(SELECT COUNT(*) FROM public.sales s WHERE NOT EXISTS(SELECT 1 FROM public.accounts a WHERE a.account=s.account)),
 'forecasts',(SELECT COUNT(*) FROM public.forecasts f WHERE NOT EXISTS(SELECT 1 FROM public.accounts a WHERE a.account=f.account))),
 'null_fields',(SELECT jsonb_agg(to_jsonb(n) ORDER BY table_name,field) FROM null_fields n),
 'fractional_units_rows',(SELECT COUNT(*) FROM public.sales WHERE units_sold<>trunc(units_sold)),
 'quarter_label_errors',(SELECT COUNT(*) FROM public.sales WHERE quarter IS DISTINCT FROM year::text||' '||quarter_of_year OR quarter_of_year NOT IN('Q1','Q2','Q3','Q4') OR quarter_of_year IS NULL),
 'duplicate_forecast_candidates',COALESCE((SELECT jsonb_agg(to_jsonb(f) ORDER BY account,category,year) FROM candidate_forecasts f),'[]'::jsonb),
 'duplicate_extended_forecasts',COALESCE((SELECT jsonb_agg(to_jsonb(f)) FROM extended_forecasts f),'[]'::jsonb),
 'regional',(SELECT jsonb_agg(to_jsonb(r) ORDER BY region,year) FROM regional r),
 'cohorts',(SELECT jsonb_agg(to_jsonb(c) ORDER BY region) FROM cohorts c),
 'forecast_comparison',(SELECT jsonb_agg(to_jsonb(f) ORDER BY category) FROM forecast_comparison f),
 'country_averages',(SELECT jsonb_agg(to_jsonb(c) ORDER BY region,country) FROM countries c),
 'eligible_industries',(SELECT jsonb_agg(to_jsonb(i) ORDER BY industry) FROM industries i),
 'mismatches',(SELECT jsonb_agg(jsonb_build_object('account',account,'category',category,'quarter',quarter,'total',total,
 'component_sum',product+maintenance+parts+support,'difference',total-product-maintenance-parts-support))
 FROM public.sales WHERE total<>product+maintenance+parts+support),
 'sales_rows_with_forecast_match',(SELECT COUNT(*) FROM public.sales s WHERE EXISTS(SELECT 1 FROM public.forecasts f WHERE f.account=s.account AND f.category=s.category)),
 'naive_account_category_join_rows',(SELECT COUNT(*) FROM public.sales s JOIN public.forecasts f USING(account,category))
);
ROLLBACK;
