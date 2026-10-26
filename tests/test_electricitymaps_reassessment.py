"""Full-calendar SOFTWARE-ONLY fixtures, never provider or research results."""
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_electricitymaps_emission_factors as em
import reassess_h2_grid_emissions as runner


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


class ElectricityMapsReassessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.master_tmp = tempfile.TemporaryDirectory(prefix='em_release_software_master_', dir=Path.cwd())
        cls.master = Path(cls.master_tmp.name)
        cls.target = [datetime(2023,12,31,23,tzinfo=timezone.utc)+timedelta(hours=i) for i in range(8784)]
        for year, count in [(2023,8760),(2024,8784)]:
            path=cls.master/f'snapshots_2026-02-10_DE-{year}-hourly.csv'
            with path.open('w',encoding='utf-8',newline='') as stream:
                writer=csv.writer(stream);writer.writerow(em.HEADER)
                for i in range(count):
                    stamp=datetime(year,1,1)+timedelta(hours=i)
                    writer.writerow([stamp.isoformat(timespec='microseconds'),'Germany','Germany','DE','7.125','9.250','80','70','software-only.invalid','false',''])
        with (cls.master/'model.csv').open('w',encoding='utf-8',newline='') as stream:
            writer=csv.writer(stream);writer.writerow(['timestamp'])
            writer.writerows([[stamp.isoformat()] for stamp in cls.target])

    @classmethod
    def tearDownClass(cls):
        cls.master_tmp.cleanup()

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='em_release_software_case_',dir=Path.cwd())
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.sources=[]
        for source in self.master.iterdir():
            target=self.root/source.name;shutil.copyfile(source,target)
            if source.suffix=='.csv' and source.name!='model.csv':self.sources.append(target)
        self.model=self.root/'model.csv'
        result=em.prepare_csvs(self.sources, expected_source_sha256={path:sha(path) for path in self.sources},
            expected_zone='DE',model_input_path=self.model,expected_model_sha256=sha(self.model))
        self.assertTrue(result.report['preparation_completed'])
        self.preparation=self.root/'prepared';em.write_preparation(result,self.preparation)
        self.report_path=self.preparation/'preparation_report.json'
        self.csv_path=self.preparation/'electricitymaps_factors_unreleased.csv'
        self.code=self.root/'processing.py';shutil.copyfile(Path(em.__file__),self.code)
        self.decision=self.root/'decision.json'
        put_json(self.decision,{'schema_version':'electricitymaps-source-specific-review-1',
            'status':'accepted_for_provider_reported_direct_reference','complete_ghg_or_lca_equivalence_claimed':False,
            'limitations':['SOFTWARE FIXTURE ONLY, no scientific approval.']})
        self.release_id='SOFTWARE_ONLY_NOT_RESEARCH'
        self.receipt_path=self.root/'receipt.json'
        self.receipt={'schema_version':'electricitymaps-direct-consumption-release-1','release_id':self.release_id,
            'provider':'Electricity Maps','zone':'DE_LU','source_zone':'DE','scope':'Operational','mix':'Consumption',
            'unit':'kg_CO2e/MWh','interval_semantics':'interval_start','interval_minutes':60,'local_model_year':2024,
            'metric_id':'electricitymaps_provider_direct_grid_contribution','source_refs':['Q028','Q030','Q031','Q032'],
            'accepted_quality_statuses':['SourceNotEstimated'],'method_version':'SYNTHETIC SOFTWARE FIXTURE',
            'decision':self.bind(self.decision),'evidence':{key:self.bind(self.decision) for key in ('interval_semantics','method_and_scope','quality_policy','spatial_scope')},
            'processing_code':self.bind(self.code),'preparation_report':self.bind(self.report_path),
            'csv':self.bind(self.csv_path),'source_files':[self.bind(path) for path in self.sources]}
        self.registry=self.root/'input_data/h2_dynamic_factor_releases.json'
        self.save_receipt()

    def bind(self,path):
        return {'file':path.relative_to(self.root).as_posix(),'sha256':sha(path)}

    def save_receipt(self):
        put_json(self.receipt_path,self.receipt)
        put_json(self.registry,{'schema_version':'1.0','releases':{self.release_id:{'receipt':self.receipt_path.name,'sha256':sha(self.receipt_path)}}})

    def load(self,zone='DE_LU'):
        with patch.object(runner,'REPO_ROOT',self.root),patch.object(runner,'RELEASE_REGISTRY',self.registry):
            return runner.registered_factors(self.release_id,zone,{})

    def mutate_prepared(self,change):
        with self.csv_path.open(encoding='utf-8',newline='') as stream:
            reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        change(rows)
        with self.csv_path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
        report=json.loads(self.report_path.read_text(encoding='utf-8'))
        report['output']['sha256']=sha(self.csv_path);put_json(self.report_path,report)
        self.receipt['csv']=self.bind(self.csv_path);self.receipt['preparation_report']=self.bind(self.report_path)
        self.save_receipt()

    def test_registered_full_year_preserves_de_zone_and_original_csv_line(self):
        rows,binding=self.load()
        self.assertEqual(len(rows),8784)
        self.assertEqual(rows[0]['timestamp'],'2023-12-31T23:00:00Z')
        self.assertEqual(rows[-1]['timestamp'],'2024-12-31T22:00:00Z')
        self.assertEqual(rows[0]['factor_source_original_csv_row'],8761)
        self.assertEqual(rows[1]['factor_source_original_csv_row'],2)
        self.assertEqual(rows[0]['factor_source_zone'],'DE')
        self.assertEqual(rows[0]['factor_source_model_calendar_zone'],'DE_LU')
        self.assertNotIn('factor_source_cell',rows[0])
        self.assertEqual(binding['quality_counts'],{'SourceNotEstimated':8784})

    def test_wrong_model_zone_rejected(self):
        with self.assertRaises(runner.AuditError):self.load('ES')

    def test_wrong_source_zone_is_not_renamed(self):
        self.receipt['source_zone']='DE_LU';self.save_receipt()
        with self.assertRaises(runner.AuditError):self.load()

    def test_source_change_is_detected(self):
        with self.sources[0].open('ab') as stream:stream.write(b'\n')
        with self.assertRaises(runner.AuditError):self.load()

    def test_forged_normalized_value_cannot_hide_behind_new_csv_hash(self):
        self.mutate_prepared(lambda rows:rows[0].__setitem__('factor_kg_co2e_per_mwh','700'))
        with self.assertRaises(runner.AuditError):self.load()

    def test_wrong_original_line_cannot_hide_behind_new_csv_hash(self):
        self.mutate_prepared(lambda rows:rows[0].__setitem__('source_csv_row','8760'))
        with self.assertRaises(runner.AuditError):self.load()

    def test_changed_original_quality_category_rejected(self):
        self.mutate_prepared(lambda rows:rows[0].__setitem__('quality_status','Actual'))
        with self.assertRaises(runner.AuditError):self.load()

    def test_estimated_policy_is_not_silently_enabled(self):
        self.receipt['accepted_quality_statuses']=['SourceEstimated'];self.save_receipt()
        with self.assertRaises(runner.AuditError):self.load()

    def test_review_must_preserve_bounded_scope(self):
        decision=json.loads(self.decision.read_text(encoding='utf-8'))
        decision['complete_ghg_or_lca_equivalence_claimed']=True;put_json(self.decision,decision)
        self.receipt['decision']=self.bind(self.decision)
        self.receipt['evidence']={key:self.bind(self.decision) for key in self.receipt['evidence']};self.save_receipt()
        with self.assertRaises(runner.AuditError):self.load()

    def test_registered_processing_code_must_match_current_adapter(self):
        self.code.write_text('# software-only altered processing code',encoding='utf-8')
        self.receipt['processing_code']=self.bind(self.code);self.save_receipt()
        with self.assertRaises(runner.AuditError):self.load()

    def test_both_source_files_must_be_registered(self):
        self.receipt['source_files']=self.receipt['source_files'][:1];self.save_receipt()
        with self.assertRaises(runner.AuditError):self.load()

    def test_diagnostic_mode_still_never_multiplies(self):
        with patch.object(runner,'check_parent',return_value={'report':{'zone':'DE_LU'}}),patch.object(runner,'calculate_grid_emissions') as arithmetic:
            result=runner.assess(self.root/'fake_parent',self.root/'fake_archive.json',expected_archive_sha256='0'*64,preparation_directory=self.preparation)
        arithmetic.assert_not_called()
        self.assertEqual(result.report['assessment_status'],'blocked')
        self.assertEqual(result.report['blocker']['code'],'unreleased_preparation')
        self.assertEqual(result.report['diagnostic_factor_rows'],8784)
        self.assertFalse(result.report['new_emission_result_created'])

    def test_registered_assessment_keeps_provider_scope_and_source_trace(self):
        parent={'report':{'zone':'DE_LU'},'hourly':[{'timestamp':stamp.isoformat(),'grid_import_mwh':'1','h2_demand_kg':'1'} for stamp in self.target],
                'summary':{'annualization_factor':'1','annual_h2_delivered_kg':'8784'}}
        parent_path=self.root/'fake_parent';parent_path.mkdir();(parent_path/'hourly_operation.csv').write_text('SOFTWARE ONLY',encoding='utf-8')
        with patch.object(runner,'check_parent',return_value=parent),patch.object(runner,'REPO_ROOT',self.root),patch.object(runner,'RELEASE_REGISTRY',self.registry):
            result=runner.assess(parent_path,self.root/'fake_archive.json',expected_archive_sha256='0'*64,release_id=self.release_id)
        self.assertEqual(result.report['assessment_status'],'evaluated',result.report)
        self.assertTrue(result.report['arithmetic_checks']['passed'])
        self.assertEqual(len(result.hourly),8784)
        self.assertEqual(result.hourly[0]['factor_source_original_csv_row'],8761)
        self.assertEqual(result.hourly[0]['quality_status'],'SourceNotEstimated')
        self.assertIn('provider-reported Direct',result.summary['scope'])
        self.assertFalse(result.report['solver_run'])


if __name__=='__main__':
    unittest.main()
