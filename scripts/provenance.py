"""Validate immutable execution-time manifests; never infer a run from current SQL."""
import hashlib
import json
import re
from pathlib import Path


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def latest_directory(project):
    base = Path(project)/'results/local/postgres'
    pointer = base/'latest-run.json'
    if not pointer.exists():
        return base
    run_id = json.loads(pointer.read_text(encoding='utf-8-sig'))['run_id']
    if not re.fullmatch(r'[0-9a-f]{32}',run_id):
        raise ValueError('Invalid run identifier')
    return base/'runs'/run_id


def validate_run(directory, project):
    directory, project = Path(directory), Path(project)
    path = directory/'manifest.json'
    if not path.exists():
        return None  # Legacy outputs remain legacy; do not manufacture a manifest.
    manifest = json.loads(path.read_text(encoding='utf-8-sig'))
    if manifest.get('schema_version') != 1 or manifest.get('status') != 'completed' or not manifest.get('run_id'):
        raise ValueError('Incomplete execution manifest')
    required = {'01_validation.sql','02_analysis.sql','03_followup_checks.sql','04_consolidation_audit.sql','05_reconciliation_export.sql'}
    if set(manifest.get('sql_sha256',{})) != required:
        raise ValueError('Unexpected SQL input set')
    for name,value in manifest['sql_sha256'].items():
        if digest(project/'sql/postgres'/name) != value:
            raise ValueError(f'SQL changed since execution: {name}')
    expected_outputs = {'review.txt','reconciliation.json','executed_review.sql','executed_export.sql'}
    if set(manifest.get('output_sha256',{})) != expected_outputs:
        raise ValueError('Incomplete execution/output set')
    for name,value in manifest['output_sha256'].items():
        if digest(directory/name) != value:
            raise ValueError(f'Execution output changed: {name}')
    lines=(directory/'reconciliation.json').read_text(encoding='utf-8-sig').splitlines()
    payloads=[line for line in lines if line.startswith('{')]
    if len(payloads)!=1 or json.loads(payloads[0]).get('run_id')!=manifest['run_id']:
        raise ValueError('Aggregate output belongs to a different run')
    return manifest
