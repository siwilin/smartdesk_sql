"""Reconcile fresh scoped PostgreSQL aggregates against the separately audited CSVs."""
import json
import hashlib
from provenance import validate_run, digest, latest_directory
import re
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = latest_directory(ROOT)


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), parse_float=Decimal)


def normalize(value):
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normalize(v) for v in value]
    if isinstance(value, str) and re.fullmatch(r'-?\d+(?:\.\d+)?', value):
        return Decimal(value)
    return value


def reconcile():
    manifest = validate_run(OUT, ROOT)
    path = OUT / 'reconciliation.json'
    # Older psql invocations can include command tags despite tuple-only mode.
    lines = path.read_text(encoding='utf-8-sig').splitlines()
    payloads = [line for line in lines if line.startswith('{')]
    if len(payloads) != 1:
        raise ValueError('Expected exactly one completed PostgreSQL aggregate payload')
    pg = json.loads(payloads[0], parse_float=Decimal)
    if manifest and pg.get('run_id') != manifest['run_id']:
        raise ValueError('Aggregate output belongs to a different run')
    csv = load_json(ROOT / 'results/local/audit.json')
    checks = []

    def check(label, actual, expected):
        passed = normalize(actual) == normalize(expected)
        checks.append({'check':label,'status':'PASS' if passed else 'FAIL',
                       **({} if passed else {'postgres':actual,'csv':expected})})

    check('scoped_database',pg['context']['database'],'smart_desk')
    check('transaction_read_only',pg['context']['read_only'],'on')
    current_hashes = {name:hashlib.sha256((ROOT/'data/raw'/f'{name}.csv').read_bytes()).hexdigest()
                      for name in ('Accounts','Sales','Forecasts')}
    check('csv_audit_matches_current_sources',csv['source_sha256'],current_hashes)
    for key in ('row_counts','orphans','fractional_units_rows','quarter_label_errors',
                'sales_rows_with_forecast_match','naive_account_category_join_rows'):
        check(key,pg[key],csv[key])
    for key in ('duplicate_accounts','duplicate_sales'):
        check(key,pg[key],len(csv[key]))
    for key in ('duplicate_forecast_candidates','duplicate_extended_forecasts','mismatches',
                'forecast_comparison','country_averages','eligible_industries'):
        actual = sorted(pg[key] or [], key=lambda r: json.dumps(r,sort_keys=True,default=str))
        expected = sorted(csv[key], key=lambda r: json.dumps(r,sort_keys=True,default=str))
        check(key,actual,expected)
    check('null_field_count',len(pg['null_fields']),25)
    for row in pg['null_fields']:
        check(f"nulls.{row['table_name']}.{row['field']}",row['nulls'],csv['nulls'][row['table_name']][row['field']])
    regional = {r['region']:r for r in csv['regional']}
    coverage = {(r['region'],int(r['year'])):r for r in csv['coverage']}
    for row in pg['regional']:
        region, year = row['region'], int(row['year'])
        for field in ('total','profit','product','services','units_sold'):
            check(f'regional.{region}.{year}.{field}',row[field],regional[region][f'{field}_{year}'])
        for field in ('rows','accounts','quarters'):
            check(f'coverage.{region}.{year}.{field}',row[field],coverage[(region,year)][field])
    expected_present = {(r['region'],int(r['year'])) for r in csv['coverage'] if r['rows']}
    check('regional_group_set',sorted((r['region'],int(r['year'])) for r in pg['regional']),sorted(expected_present))
    cohorts = {r['region']:r for r in csv['cohorts']}
    check('cohort_region_set',sorted(r['region'] for r in pg['cohorts']),sorted(cohorts))
    for row in pg['cohorts']:
        for key,value in row.items():
            if key != 'region':
                check(f"cohorts.{row['region']}.{key}",value,cohorts[row['region']][key])
    result = {'evidence_type':'manifest_bound_postgresql_reconciliation' if manifest else 'legacy_postgresql_aggregate_comparison',
              'run_id':manifest['run_id'] if manifest else None,
              'manifest_sha256':digest(OUT/'manifest.json') if manifest else None,
              'generated_at':datetime.now(timezone.utc).isoformat(),'database_context':pg['context'],
              'source_csv_sha256':csv['source_sha256'],
              'sql_sha256':manifest['sql_sha256'] if manifest else None,
              'checks_passed':sum(c['status']=='PASS' for c in checks),
              'checks_failed':sum(c['status']=='FAIL' for c in checks),'checks':checks}
    (OUT / 'verification.json').write_text(json.dumps(result,indent=2,default=str),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'checks'},indent=2,default=str))
    for c in checks:
        if c['status']=='FAIL':
            print(json.dumps(c,default=str))
    if result['checks_failed']:
        raise SystemExit(1)


if __name__ == '__main__':
    reconcile()
