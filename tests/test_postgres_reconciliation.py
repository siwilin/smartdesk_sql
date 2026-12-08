"""Offline regressions for the evidence comparator; never opens a DB connection."""
import contextlib
import io
import json
from pathlib import Path
import sys
import os
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import reconcile_postgres as reconciliation


class ReconciliationTests(unittest.TestCase):
    def test_numeric_comparison_preserves_null_and_decimal_precision(self):
        self.assertEqual(reconciliation.normalize('0.01'),reconciliation.normalize('0.010'))
        self.assertNotEqual(reconciliation.normalize(None),reconciliation.normalize('0'))
        self.assertNotEqual(reconciliation.normalize('100.01'),reconciliation.normalize('100.02'))

    @unittest.skipUnless(os.environ.get('SMART_DESK_ACADEMIC_TESTS') == '1' and (reconciliation.OUT/'reconciliation.json').exists(),'Opt-in private evidence regression')
    def test_divergence_is_detected(self):
        source = json.loads((reconciliation.OUT/'reconciliation.json').read_text(encoding='utf-8'))
        source['row_counts']['sales'] += 1
        with tempfile.TemporaryDirectory(dir=reconciliation.ROOT/'tmp') as directory:
            out = Path(directory)
            (out/'reconciliation.json').write_text(json.dumps(source),encoding='utf-8')
            with patch.object(reconciliation,'OUT',out),contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit):
                    reconciliation.reconcile()
            result = json.loads((out/'verification.json').read_text(encoding='utf-8'))
            self.assertEqual(result['checks_failed'],1)
            self.assertEqual([r['check'] for r in result['checks'] if r['status']=='FAIL'],['row_counts'])


if __name__ == '__main__':
    unittest.main()
