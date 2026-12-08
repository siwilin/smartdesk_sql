"""Data-contract regressions and reconciliation against labelled academic findings."""
import sys
import os
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_data import audit, total, pct


@unittest.skipUnless(os.environ.get('SMART_DESK_ACADEMIC_TESTS') == '1', 'Opt-in academic regression; public tests use synthetic fixtures')
class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit()
        cls.a = cls.data['audit']

    def test_unknown_is_not_zero(self):
        self.assertIsNone(total([], 'v'))
        self.assertIsNone(total([{'v':Decimal('10')},{'v':None}], 'v'))
        self.assertEqual(total([{'v':Decimal('0')}], 'v'), Decimal('0'))
        self.assertIsNone(pct(Decimal('1'), Decimal('0')))
        self.assertIsNone(pct(None, Decimal('1')))

    def test_sources_and_grain(self):
        self.assertEqual(self.a['row_counts'], {'accounts':188,'sales':159,'forecasts':135})
        self.assertEqual(self.a['orphans'], {'sales':0,'forecasts':0})
        self.assertFalse(self.a['duplicate_sales'])
        self.assertEqual(len(self.a['duplicate_forecast_candidates']),7)
        self.assertEqual(sum(r['rows'] for r in self.a['duplicate_forecast_candidates']),14)
        self.assertFalse(self.a['duplicate_extended_forecasts'])
        self.assertEqual(self.a['fractional_units_rows'],144)
        self.assertEqual(self.a['quarter_label_errors'],0)
        self.assertTrue(all(self.a['original_archive_byte_match'].values()))

    def test_corrected_findings(self):
        r={r['region']:r for r in self.a['regional']}
        self.assertEqual(r['NAM']['total_delta'],Decimal('19775540.00'))
        self.assertEqual(r['EMEA']['total_delta'],Decimal('8452751.00'))
        self.assertEqual(r['APAC']['total_delta'],Decimal('-4777430.00'))
        self.assertIsNone(r['NAM']['services_2020'])
        self.assertIsNone(r['NAM']['services_growth_pct'])
        self.assertIsNone(r['LATAM']['total_growth_pct'])
        self.assertEqual(self.a['nulls']['sales']['support'],2)
        self.assertEqual(self.a['mismatches'][0]['difference'],Decimal('-1.00'))
        f={r['category']:r for r in self.a['forecast_comparison']}
        self.assertEqual(f['Break room']['max_age_days'],Decimal('378'))
        self.assertEqual(f['Break room']['forecast_profit_2022'],Decimal('33107609.00'))
        self.assertEqual(f['Chairs']['forecast_profit_2022'],Decimal('4343857.00'))

    def test_account_bridge_identity(self):
        r={r['region']:r for r in self.a['regional']}
        for c in self.a['cohorts']:
            if r[c['region']]['total_delta'] is not None:
                self.assertEqual(c['bridge_delta'],r[c['region']]['total_delta'])
        self.assertEqual(len(self.a['matched_account_category_quarter_cells']),1)
        self.assertEqual(self.a['sales_rows_with_forecast_match'],72)
        self.assertEqual(self.a['naive_account_category_join_rows'],83)

    def test_payload_excludes_contacts(self):
        for row in self.data['sales'] + self.data['forecasts']:
            self.assertNotIn('contact_email',row)
            self.assertNotIn('account_executive',row)
            self.assertNotIn('account',row)


if __name__ == '__main__':
    unittest.main()
