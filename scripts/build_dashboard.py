"""Build a private academic snapshot or an independent public synthetic demo."""
import json
import hashlib
import argparse
from provenance import validate_run, digest, latest_directory
from pathlib import Path
from audit_data import audit, encode

ROOT = Path(__file__).resolve().parents[1]


def build(*, demo=False):
    payload = audit(demo=demo, output_dir=False if demo else None)
    verification_path = latest_directory(ROOT) / 'verification.json' if not demo else ROOT/'tmp/no-demo-verification'
    payload['postgres_verification'] = None
    if not demo and verification_path.exists():
        verification = json.loads(verification_path.read_text(encoding='utf-8'))
        try:
            manifest = validate_run(verification_path.parent, ROOT)
        except ValueError:
            manifest = None
        if (verification.get('checks_failed') == 0
                and manifest
                and verification.get('run_id') == manifest['run_id']
                and verification.get('manifest_sha256') == digest(verification_path.parent/'manifest.json')
                and verification.get('source_csv_sha256') == payload['audit']['source_sha256']
                and verification.get('sql_sha256')
                and all((ROOT/'sql/postgres'/name).exists() and
                        hashlib.sha256((ROOT/'sql/postgres'/name).read_bytes()).hexdigest() == digest
                        for name,digest in verification['sql_sha256'].items())):
            payload['postgres_verification'] = verification
    payload['demo'] = demo
    # Prevent an input string from terminating the embedded JSON script element.
    data = json.dumps(payload, default=encode).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    template = (ROOT / 'dashboard/template.html').read_text(encoding='utf-8')
    math_code = (ROOT/'dashboard/decimal.js').read_text(encoding='utf-8')
    template = template.replace('__DECIMAL_CODE__', math_code)
    target = ROOT / ('dashboard/demo/index.html' if demo else 'dashboard/dist/index.html')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(template.replace('__AUDIT_PAYLOAD__', data), encoding='utf-8', newline='\n')
    print(target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--demo',action='store_true',help='Use only independent synthetic data; output dashboard/demo/index.html')
    build(demo=parser.parse_args().demo)
