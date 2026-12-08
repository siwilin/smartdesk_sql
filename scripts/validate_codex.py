"""Validate native startup with the installed Codex CLI; no model call or login change."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_agents import validate


def discover() -> str:
    command = shutil.which('codex')
    if command:
        return command
    candidates = list((Path.home() / '.vscode/extensions').glob(
        'openai.chatgpt-*/bin/windows-x86_64/codex.exe'))
    if not candidates:
        raise ValueError('Codex not on PATH or in VS Code extensions; use --codex-exe.')
    return str(max(candidates, key=lambda p: p.stat().st_mtime))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--codex-exe')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        errors = validate(root)
        if errors:
            raise ValueError('; '.join(errors))
        cli = args.codex_exe or discover()
        # Trust ONLY this authored root for THIS validation process; no global config write.
        # This ensures an untrusted-project skip cannot produce a misleading startup PASS.
        trust_key = 'projects.' + json.dumps(root.as_posix(), ensure_ascii=False) + '.trust_level="trusted"'
        version = subprocess.run([cli, '--version'], capture_output=True, text=True,
                                 encoding='utf-8', errors='replace', timeout=30)
        version.check_returncode()
        result = subprocess.run([cli, '--cd', str(root), '--strict-config', '-c', trust_key,
                                 'app-server', '--print-startup-config'],
                                capture_output=True, text=True, encoding='utf-8',
                                errors='replace', timeout=60)
        if result.returncode:
            print(result.stderr.strip(), file=sys.stderr)
            print(result.stdout.strip(), file=sys.stderr)
            raise ValueError(f'Native startup rejected configuration (exit {result.returncode}).')
        payload = json.loads(result.stdout)
        if not payload.get('appServerVersion'):
            raise ValueError('Unexpected native validation response; do not infer PASS.')
        print(version.stdout.strip())
        print(json.dumps({'status': 'PASS', 'native_startup': payload['appServerVersion'],
                          'trust': 'this process only', 'live_agent_execution': 'NOT RUN'}))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(f'FAIL: {exc}') from exc


if __name__ == '__main__':
    main()
