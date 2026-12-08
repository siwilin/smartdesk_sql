"""Validate the repository's native Codex registry without model calls or DB access."""

import argparse
from pathlib import Path
import tomllib


ROLES = {
    'coordinator', 'prompt-reviewer', 'source-ingestion',
    'data-modeling-metrics', 'quality-reproducibility',
    'statistical-reviewer', 'delivery-review',
}
READ_ONLY = {'prompt-reviewer', 'statistical-reviewer', 'delivery-review'}


def validate(root: Path) -> list[str]:
    """Return contract errors; TOML syntax alone is not runtime validation."""
    errors = []
    config_dir = root / '.codex'
    config = tomllib.loads((config_dir / 'config.toml').read_text(encoding='utf-8'))
    if set(config) != {'model_reasoning_effort', 'service_tier', 'agents'}:
        errors.append('Unexpected top-level keys; check for legacy project/execution metadata.')
    if config.get('model_reasoning_effort') != 'medium' or config.get('service_tier') != 'default':
        errors.append('Expected medium effort and standard service tier.')
    agents = config.get('agents', {})
    if agents.get('enabled') is not True or agents.get('max_concurrent_threads_per_session') != 2:
        errors.append('Native agents must be enabled with a two-child limit.')
    registered = set(agents) - {'enabled', 'max_concurrent_threads_per_session'}
    if registered != ROLES:
        errors.append('Registered roles differ from the documented catalogue.')
    paths = set()
    for role in sorted(registered):
        entry = agents[role]
        if not isinstance(entry, dict) or set(entry) != {'description', 'config_file'}:
            errors.append(f'{role}: expected description and config_file.')
            continue
        if not entry['description'].strip():
            errors.append(f'{role}: empty description.')
        path = (config_dir / entry['config_file']).resolve()
        if not path.is_relative_to((config_dir / 'agents').resolve()):
            errors.append(f'{role}: role file escapes .codex/agents.')
            continue
        if path in paths:
            errors.append(f'{role}: shares a role file with another role.')
        paths.add(path)
        if not path.is_file():
            errors.append(f'{role}: missing role file.')
            continue
        layer = tomllib.loads(path.read_text(encoding='utf-8'))
        if set(layer) - {'developer_instructions', 'model_reasoning_effort', 'sandbox_mode'}:
            errors.append(f'{role}: unsupported or obsolete layer keys.')
        if not layer.get('developer_instructions', '').startswith(f'Role: {role}.'):
            errors.append(f'{role}: missing role-specific developer instructions.')
        if layer.get('model_reasoning_effort') != 'medium':
            errors.append(f'{role}: unexpected effort.')
        if role in READ_ONLY and layer.get('sandbox_mode') != 'read-only':
            errors.append(f'{role}: reviewer must request read-only sandbox.')
        if layer.get('sandbox_mode') not in (None, 'read-only'):
            errors.append(f'{role}: do not elevate inherited permissions.')
    if paths != {p.resolve() for p in (config_dir / 'agents').glob('*.toml')}:
        errors.append('Orphan or duplicate role layers detected.')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        errors = validate(args.root)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise SystemExit(f'FAIL: {exc}') from exc
    if errors:
        raise SystemExit('\n'.join(f'FAIL: {error}' for error in errors))
    print('PASS: 7 registered roles; 2-child limit; medium effort; standard speed; 3 read-only reviewers.')
    print('Static contract only. Also run Codex --strict-config and the native role smoke test.')


if __name__ == '__main__':
    main()
