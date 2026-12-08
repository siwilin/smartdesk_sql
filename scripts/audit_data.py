"""Reproducible CSV audit with Decimal arithmetic. No database or external service."""
import csv
import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMERIC = {'year', 'maintenance', 'parts', 'product', 'profit', 'support', 'total',
           'units_sold', 'forecast', 'opportunity_age'}


def load(name, data_dir=None):
    with ((data_dir or ROOT / 'data/raw') / f'{name}.csv').open(encoding='utf-8-sig', newline='') as source:
        return [{k.lower(): (None if not v.strip() else Decimal(v) if k.lower() in NUMERIC else v)
                 for k, v in row.items()} for row in csv.DictReader(source)]


def total(rows, field):
    """Strict aggregate: missing values invalidate the aggregate; empty is missing."""
    values = [r[field] for r in rows]
    return sum(values, Decimal(0)) if values and all(v is not None for v in values) else None


def pct(current, baseline):
    if current is None or baseline is None or baseline == 0:
        return None
    return ((current - baseline) * 100 / baseline).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)


def groups(rows, keys):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[k] for k in keys)].append(row)
    return result


def duplicates(rows, keys):
    return [{**dict(zip(keys, key)), 'rows': len(value)} for key, value in groups(rows, keys).items() if len(value) > 1]


def encode(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(type(value).__name__)


def audit(*, demo=False, data_dir=None, output_dir=None):
    data_dir = Path(data_dir) if data_dir else ROOT/'data/raw'
    if demo:
        from demo_data import dataset
        accounts, sales, forecasts = dataset()
    else:
        accounts, sales, forecasts = (load(n, data_dir) for n in ('Accounts', 'Sales', 'Forecasts'))
    source_hashes = {name:hashlib.sha256(json.dumps(rows,sort_keys=True,default=encode).encode()).hexdigest()
                     if demo else hashlib.sha256((data_dir/f'{name}.csv').read_bytes()).hexdigest()
                     for name,rows in zip(('Accounts','Sales','Forecasts'),(accounts,sales,forecasts))}
    account_duplicates = duplicates(accounts, ['account'])
    if account_duplicates or any(a['account'] is None for a in accounts):
        raise ValueError('Ambiguous account dimension: refusing fact enrichment')
    dimension = {a['account']: a for a in accounts}
    orphans = {name: sum(r['account'] not in dimension for r in rows)
               for name, rows in [('sales', sales), ('forecasts', forecasts)]}
    if any(orphans.values()):
        raise ValueError(f'Orphan facts: {orphans}')
    for r in sales + forecasts:
        r.update({k: dimension[r['account']][k] for k in ('region', 'country', 'industry')})
    nulls = {name: {k: sum(r[k] is None for r in rows) for k in rows[0]}
             for name, rows in [('accounts', accounts), ('sales', sales), ('forecasts', forecasts)]}
    mismatches = []
    missing_components = []
    for r in sales:
        components = [r[k] for k in ('product', 'maintenance', 'parts', 'support')]
        r['services'] = (r['maintenance'] + r['parts'] + r['support']
                         if all(r[k] is not None for k in ('maintenance', 'parts', 'support')) else None)
        if any(v is None for v in components):
            missing_components.append({k:r[k] for k in ('account','category','quarter','total','product','maintenance','parts','support')})
        if r['total'] is not None and all(x is not None for x in components):
            difference = r['total'] - sum(components)
            if difference:
                mismatches.append({k: r[k] for k in ('account', 'category', 'quarter', 'total')} |
                                  {'component_sum': sum(components), 'difference': difference})
    coverage, regional, cohorts = [], [], []
    for region in sorted({r['region'] for r in sales}):
        regional_rows = [r for r in sales if r['region'] == region]
        by_year = {y: [r for r in regional_rows if r['year'] == y] for y in (2020, 2021)}
        account_sets = {y: {r['account'] for r in rows} for y, rows in by_year.items()}
        common = account_sets[2020] & account_sets[2021]
        quarter_sets = {y: {r['quarter_of_year'] for r in rows} for y, rows in by_year.items()}
        full_quarters = all(q == {'Q1', 'Q2', 'Q3', 'Q4'} for q in quarter_sets.values())
        status = ('missing_year' if not all(by_year.values()) else
                  'incomplete_quarters' if not full_quarters else
                  'account_mix_changed' if account_sets[2020] != account_sets[2021] else
                  'regional_quarters_and_accounts_match_cell_coverage_unverified')
        record = {'region': region, 'coverage_status': status}
        for y, rows in by_year.items():
            coverage.append({'region': region, 'year': y, 'rows': len(rows),
                             'accounts': len(account_sets[y]), 'quarters': sorted(quarter_sets[y]),
                             'complete_account_category_cells': sum(
                                 {r['quarter_of_year'] for r in cell} == {'Q1','Q2','Q3','Q4'}
                                 for cell in groups(rows, ['account','category']).values()),
                             'account_category_cells': len(groups(rows, ['account','category']))})
            for metric in ('total', 'profit', 'product', 'services', 'units_sold'):
                record[f'{metric}_{y}'] = total(rows, metric)
        for metric in ('total', 'profit', 'product', 'services'):
            a, b = record[f'{metric}_2020'], record[f'{metric}_2021']
            record[f'{metric}_delta'] = b - a if a is not None and b is not None else None
            record[f'{metric}_growth_pct'] = pct(b, a)
        regional.append(record)
        retained = {y: [r for r in rows if r['account'] in common] for y, rows in by_year.items()}
        # Exact identity: observed delta = retained-account delta + incoming - outgoing.
        old = [r for r in by_year[2020] if r['account'] not in common]
        new = [r for r in by_year[2021] if r['account'] not in common]
        cohort = {'region': region, 'retained_accounts': len(common),
                  'incoming_accounts': len(account_sets[2021] - common),
                  'outgoing_accounts': len(account_sets[2020] - common),
                  'incoming_sales': sum((r['total'] for r in new), Decimal(0)),
                  'outgoing_sales': sum((r['total'] for r in old), Decimal(0))}
        for y in (2020, 2021):
            cohort[f'retained_sales_{y}'] = total(retained[y], 'total')
        cohort['retained_sales_growth_pct'] = pct(cohort['retained_sales_2021'], cohort['retained_sales_2020'])
        cohort['retained_account_delta'] = ((cohort['retained_sales_2021'] - cohort['retained_sales_2020']) if common else Decimal(0))
        cohort['bridge_delta'] = cohort['retained_account_delta'] + cohort['incoming_sales'] - cohort['outgoing_sales']
        if record['total_delta'] is not None:
            assert cohort['bridge_delta'] == record['total_delta']
        cohorts.append(cohort)
    matched_cells = []
    for key, rows in groups([r for r in sales if r['year'] in (2020,2021)], ['region','account','category','quarter_of_year']).items():
        years = {int(r['year']) for r in rows}
        if years == {2020,2021}:
            matched_cells.append({'region':key[0], 'sales_2020':total([r for r in rows if r['year']==2020],'total'),
                                  'sales_2021':total([r for r in rows if r['year']==2021],'total')})
    archive_path = ROOT.parent/'descargados/tarea base datos sql/Tarea bases de datos SQL.zip'
    archive_match = {}
    if not demo and archive_path.exists():
        with zipfile.ZipFile(archive_path) as z:
            for name in ('Accounts','Sales','Forecasts'):
                entry = next(n for n in z.namelist() if n.endswith('/Datasets/'+name+'.csv'))
                archive_match[name] = z.read(entry) == (data_dir/f'{name}.csv').read_bytes()
    forecast_output = []
    for category in sorted({r['category'] for r in sales + forecasts}):
        s = [r for r in sales if r['year'] == 2021 and r['category'] == category]
        f = [r for r in forecasts if r['year'] == 2022 and r['category'] == category]
        ages = [r['opportunity_age'] for r in f if r['opportunity_age'] is not None]
        forecast_output.append({'category': category, 'actual_profit_2021': total(s, 'profit'),
                                'forecast_profit_2022': total(f, 'forecast'),
                                'min_age_days': min(ages) if ages else None,
                                'max_age_days': max(ages) if ages else None,
                                'forecast_rows': len(f), 'sales_rows': len(s)})
    country = []
    for key, rows in groups([r for r in sales if r['region'] in ('APAC','EMEA')], ['region','country']).items():
        country.append(dict(zip(['region','country'], key)) | {'rows': len(rows), 'accounts': len({r['account'] for r in rows}),
                        **{f'{k}_non_null_rows': sum(r[k] is not None for r in rows) for k in ('total','profit','units_sold')},
                        **{f'average_{k}': (sum((r[k] for r in rows if r[k] is not None), Decimal(0)) /
                           sum(r[k] is not None for r in rows)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
                           if any(r[k] is not None for r in rows) else None for k in ('total','profit','units_sold')}})
    eligible = {r['account'] for r in forecasts if r['prediction_category'] == 'Commit' and r['forecast'] is not None and r['forecast'] > 500000}
    industry = [{'industry': key[0], 'profit': total(rows, 'profit'), 'sales_rows': len(rows)}
                for key, rows in groups([r for r in sales if r['account'] in eligible], ['industry']).items()]
    candidates = Counter((r['account'], r['category']) for r in forecasts)
    naive_join_rows = sum(candidates[r['account'], r['category']] for r in sales)
    result = {'evidence_type': 'synthetic_demo_not_business_evidence' if demo else 'fresh_csv_audit_not_postgresql',
              'dataset_mode':'synthetic' if demo else 'academic',
              'generated_at': None if demo else datetime.now(timezone.utc).isoformat(),
              'source_sha256': source_hashes,
              'row_counts': {'accounts': len(accounts), 'sales': len(sales), 'forecasts': len(forecasts)},
              'original_archive_byte_match': archive_match,
              'sales_year_counts': {str(k[0]):len(v) for k,v in groups(sales,['year']).items()},
              'nulls': nulls, 'orphans': orphans, 'duplicate_accounts': account_duplicates,
              'duplicate_sales': duplicates(sales, ['account','category','quarter']),
              'duplicate_forecast_candidates': duplicates(forecasts, ['account','category','year']),
              'duplicate_extended_forecasts': duplicates(forecasts, ['account','category','year','prediction_category','opportunity_age']),
              'prediction_categories': dict(Counter(r['prediction_category'] for r in forecasts)),
              'fractional_units_rows': sum(r['units_sold'] is not None and r['units_sold'] != r['units_sold'].to_integral_value() for r in sales),
              'quarter_label_errors': sum(r['quarter'] != f"{r['year']} {r['quarter_of_year']}" or r['quarter_of_year'] not in {'Q1','Q2','Q3','Q4'} for r in sales),
              'mismatches': mismatches, 'missing_components':missing_components,
              'matched_account_category_quarter_cells':matched_cells,
              'coverage': coverage, 'regional': regional,
              'cohorts': cohorts, 'forecast_comparison': forecast_output, 'country_averages': country,
              'eligible_industries': sorted(industry, key=lambda x: x['profit'], reverse=True),
              'naive_account_category_join_rows': naive_join_rows,
              'sales_rows_with_forecast_match':sum(candidates[r['account'],r['category']]>0 for r in sales),
              'q1': [{ 'category': key[0], **{k:total(rows,k) for k in ('total','profit','units_sold','support')}}
                     for key, rows in groups([r for r in sales if r['account']=='Adabs Entertainment' and r['year']==2020], ['category']).items()],
              'ranges': {f'{name}.{k}': {'min':min(r[k] for r in rows if r[k] is not None),
                                       'max':max(r[k] for r in rows if r[k] is not None),
                                       'negative_rows':sum(r[k] is not None and r[k]<0 for r in rows)}
                         for name,rows,keys in [('sales',sales,['total','profit','units_sold']),('forecasts',forecasts,['forecast','opportunity_age'])] for k in keys}}
    if output_dir is not False:
        out = Path(output_dir) if output_dir else ROOT/'results/local'
        out.mkdir(parents=True, exist_ok=True)
        (out/'audit.json').write_text(json.dumps(result, indent=2, default=encode), encoding='utf-8')
    # Dashboard payload excludes account names, contacts and executives.
    safe_sales = [{k:r[k] for k in ('region','country','industry','category','year','quarter_of_year','total','profit','product','services','units_sold')} for r in sales]
    # Dataset-local pseudonyms support filtered distinct-account counts without contacts.
    account_ids = {name:f'account-{i}' for i,name in enumerate(sorted(dimension))}
    for safe, original in zip(safe_sales,sales):
        safe['account_id'] = account_ids[original['account']]
    safe_forecasts = [{k:r[k] for k in ('region','category','prediction_category','year','forecast','opportunity_age')} for r in forecasts]
    payload = {'audit':result,'sales':safe_sales,'forecasts':safe_forecasts}
    return payload


if __name__ == '__main__':
    data = audit()
    print(json.dumps({k:data['audit'][k] for k in ('row_counts','coverage','cohorts','forecast_comparison','mismatches','naive_account_category_join_rows')}, indent=2, default=encode))
