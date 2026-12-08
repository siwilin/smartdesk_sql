"""Portable tests: no private CSVs, PostgreSQL, credentials or PDF tools."""
import sys
import unittest
from decimal import Decimal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_data import audit, total, pct
from demo_data import dataset


class PublicDemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = audit(demo=True,output_dir=False)
        cls.a = cls.payload['audit']

    def test_is_independent_and_repeatable(self):
        self.assertEqual(dataset(),dataset())
        self.assertEqual(self.a['dataset_mode'],'synthetic')
        self.assertEqual(self.a['original_archive_byte_match'],{})
        self.assertEqual(len(dataset()[0]),12)
        self.assertEqual(len(dataset()[2]),49)

    def test_signed_and_precise_fixture(self):
        sales = dataset()[1]
        self.assertEqual([r['total'] for r in sales if r['total']<0],[Decimal('-1.50')])
        self.assertIn(Decimal('1.2345'),[r['units_sold'] for r in sales])

    def test_missing_is_unknown(self):
        self.assertIsNone(total([], 'x'))
        self.assertIsNone(total([{'x':None},{'x':Decimal(2)}],'x'))
        self.assertEqual(total([{'x':Decimal(0)}],'x'),0)
        self.assertIsNone(pct(Decimal(1),Decimal(0)))
        nam=next(r for r in self.a['regional'] if r['region']=='NAM')
        self.assertIsNone(nam['services_2020'])
        self.assertIsNone(nam['services_growth_pct'])

    def test_grain_and_coverage(self):
        self.assertEqual(self.a['duplicate_sales'],[])
        self.assertEqual(self.a['duplicate_extended_forecasts'],[])
        self.assertEqual(len(self.a['duplicate_forecast_candidates']),1)
        self.assertEqual(self.a['quarter_label_errors'],0)
        self.assertEqual(self.a['orphans'],{'sales':0,'forecasts':0})
        self.assertIsNone(next(r for r in self.a['regional'] if r['region']=='LATAM')['total_2020'])

    def test_bridge_identity_and_no_contacts(self):
        regions={r['region']:r for r in self.a['regional']}
        for r in self.a['cohorts']:
            if regions[r['region']]['total_delta'] is not None:
                self.assertEqual(r['retained_account_delta']+r['incoming_sales']-r['outgoing_sales'],regions[r['region']]['total_delta'])
        for row in self.payload['sales']+self.payload['forecasts']:
            self.assertNotIn('contact_email',row)
            self.assertNotIn('account',row)
