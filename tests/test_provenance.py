"""Manufactured run fixtures test validation; they are not database execution evidence."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from provenance import digest, validate_run


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.out=self.root/'run'
        self.out.mkdir()
        sql=self.root/'sql/postgres'
        sql.mkdir(parents=True)
        self.names=['01_validation.sql','02_analysis.sql','03_followup_checks.sql','04_consolidation_audit.sql','05_reconciliation_export.sql']
        for n in self.names:(sql/n).write_text('SELECT 1;',encoding='utf-8')
        for n in ['review.txt','executed_review.sql','executed_export.sql']:(self.out/n).write_text('fixture',encoding='utf-8')
        (self.out/'reconciliation.json').write_text(json.dumps({'run_id':'fixture-1'}),encoding='utf-8')
        self.manifest=dict(schema_version=1,status='completed',run_id='fixture-1',
                           sql_sha256={n:digest(sql/n) for n in self.names},
                           output_sha256={n:digest(self.out/n) for n in ['review.txt','reconciliation.json','executed_review.sql','executed_export.sql']})
        self.save()

    def save(self):
        (self.out/'manifest.json').write_text(json.dumps(self.manifest),encoding='utf-8')

    def test_valid_fixture(self):self.assertEqual(validate_run(self.out,self.root)['run_id'],'fixture-1')
    def test_legacy_is_not_promoted(self):
        (self.out/'manifest.json').unlink()
        self.assertIsNone(validate_run(self.out,self.root))
    def test_sql_change_rejected(self):
        (self.root/'sql/postgres/02_analysis.sql').write_text('SELECT 2;',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'SQL changed'):validate_run(self.out,self.root)
    def test_output_tampering_rejected(self):
        (self.out/'review.txt').write_text('different',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'output changed'):validate_run(self.out,self.root)
    def test_incomplete_sql_set_rejected(self):
        self.manifest['sql_sha256'].pop(self.names[0]);self.save()
        with self.assertRaisesRegex(ValueError,'SQL input set'):validate_run(self.out,self.root)
    def test_cross_run_output_rejected_even_with_matching_hash(self):
        p=self.out/'reconciliation.json'
        p.write_text(json.dumps({'run_id':'other-run'}),encoding='utf-8')
        self.manifest['output_sha256']['reconciliation.json']=digest(p);self.save()
        with self.assertRaisesRegex(ValueError,'different run'):validate_run(self.out,self.root)
