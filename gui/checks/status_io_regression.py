"""Focused status-file/worker regressions; no optimizer is started."""
from pathlib import Path
import ctypes
import json
import os
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from gui import gui_utils, jobs


def locked():
    error=PermissionError('simulated Windows sharing lock')
    error.winerror=5
    return error


class StatusTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory(prefix='h2-status-test-')
        self.addCleanup(self.directory.cleanup)
        self.root=Path(self.directory.name)
        self.path=self.root/'status.json'
        gui_utils.atomic_json(self.path,{'state':'old'})

    def test_transient_lock_retries_complete_json_and_cleans_unique_temp(self):
        replace=os.replace
        calls=[]
        def operation(source,target):
            calls.append(source)
            if len(calls)<3:
                self.assertEqual(gui_utils.read_json(target),{'state':'old'})
                raise locked()
            replace(source,target)
        with patch.object(gui_utils.os,'replace',side_effect=operation),patch.object(gui_utils.time,'sleep'):
            gui_utils.atomic_json(self.path,{'state':'new','note':'H₂'})
        self.assertEqual(len(calls),3)
        self.assertEqual(gui_utils.read_json(self.path)['state'],'new')
        self.assertEqual(list(self.root.glob('*.tmp')),[])

    def test_persistent_lock_is_bounded_and_keeps_old_status(self):
        with patch.object(gui_utils.os,'replace',side_effect=locked()) as operation,patch.object(gui_utils.time,'sleep'):
            with self.assertRaises(PermissionError):gui_utils.atomic_json(self.path,{'state':'new'})
        self.assertEqual(operation.call_count,10)
        self.assertEqual(gui_utils.read_json(self.path),{'state':'old'})
        self.assertEqual(list(self.root.glob('*.tmp')),[])

    def test_other_io_errors_are_not_retried_or_hidden(self):
        with patch.object(gui_utils.os,'replace',side_effect=OSError('disk error')) as operation,patch.object(gui_utils.time,'sleep') as sleep:
            with self.assertRaisesRegex(OSError,'disk error'):gui_utils.atomic_json(self.path,{'state':'new'})
        self.assertEqual(operation.call_count,1)
        sleep.assert_not_called()
        self.assertEqual(gui_utils.read_json(self.path),{'state':'old'})

    @unittest.skipUnless(os.name=='nt','Windows file-sharing semantics')
    def test_real_windows_reader_lock_is_retried(self):
        kernel=ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
        kernel.CreateFileW.restype=ctypes.c_void_p
        kernel.CloseHandle.argtypes=[ctypes.c_void_p]
        handle=kernel.CreateFileW(str(self.path),0x80000000,1,None,3,0,None)
        self.assertNotEqual(handle,ctypes.c_void_p(-1).value)
        release=threading.Timer(.15,lambda:kernel.CloseHandle(handle))
        release.start()
        original=os.replace
        failures=[]
        def operation(source,target):
            try:return original(source,target)
            except OSError as exc:failures.append(exc.winerror);raise
        try:
            with patch.object(gui_utils.os,'replace',side_effect=operation):
                gui_utils.atomic_json(self.path,{'state':'new'})
        finally:release.join()
        self.assertTrue(failures)
        self.assertEqual(gui_utils.read_json(self.path),{'state':'new'})

    def worker_with_locked_progress(self,returncode, *, outcome_locked=False):
        status={'state':'queued','total_cases':1,'completed_cases':0}
        gui_utils.atomic_json(self.path,status)
        cases=self.root/'cases.csv';cases.write_text('fixture',encoding='utf-8')
        plan={'study_id':'fixture','site_id':'fixture','profile_id':'D0',
              'repo_root':str(self.root),'output_directory':str(self.root/'runs'),
              'cases':{'path':str(cases),'sha256':gui_utils.sha256(cases)},'optimization_count':1}
        gui_utils.atomic_json(self.root/'plan.json',{'execution_plans':[plan],'source_receipts':[]})
        (self.root/'plan.sha256').write_text(gui_utils.sha256(self.root/'plan.json'),encoding='ascii')
        process=Mock(returncode=returncode, pid=99999999)
        process.poll.side_effect=[None,None,returncode]
        def write(path,value):
            if value.get('state')=='running' and value.get('current_case'):raise locked()
            gui_utils.atomic_json(path,value)
        def read_outcomes(plan, *, require_complete=False, retry_read=False):
            if outcome_locked and not (require_complete or retry_read):
                raise locked()
            return []
        with patch.object(jobs,'atomic_json',side_effect=write),patch.object(jobs,'preflight_plan'), \
             patch.object(jobs,'_case_outcomes',side_effect=read_outcomes), \
             patch.object(jobs,'_command',return_value=['unused']), \
             patch.object(jobs.subprocess,'Popen',return_value=process),patch.object(jobs.time,'sleep'), \
             patch.object(jobs,'_completed',return_value=[self.root/'runs/baseline']), \
             patch.object(jobs,'_validate_outputs',return_value=([{'all_checks_passed':True}],False)) as validate:
            result=jobs.run_job(self.root)
        return result,validate

    def test_progress_lock_does_not_abandon_runner_or_validation(self):
        status,validate=self.worker_with_locked_progress(0)
        self.assertEqual(status['state'],'completed')
        self.assertEqual(status['completed_cases'],1)
        self.assertEqual(status['validation_status'],'passed')
        validate.assert_called_once()

    def test_manifest_read_lock_does_not_abandon_runner_or_validation(self):
        status,validate=self.worker_with_locked_progress(0, outcome_locked=True)
        self.assertEqual(status['state'],'completed')
        self.assertEqual(status['completed_cases'],1)
        validate.assert_called_once()

    def test_final_manifest_read_retries_then_checks_contents(self):
        plan={'output_directory':str(self.root)}
        with patch.object(jobs,'read_json',side_effect=[locked(), locked(), {'schema_version':'invalid'}]) as read, \
             patch.object(jobs.time,'sleep'):
            with self.assertRaisesRegex(ValueError,'Fallstatusvertrag'):
                jobs._case_outcomes(plan, require_complete=True)
            self.assertEqual(read.call_count,3)

    def test_persistent_final_manifest_lock_still_fails(self):
        plan={'output_directory':str(self.root)}
        with patch.object(jobs,'read_json',side_effect=locked()) as read, patch.object(jobs.time,'sleep'):
            with self.assertRaises(PermissionError):
                jobs._case_outcomes(plan, require_complete=True)
            self.assertEqual(read.call_count,10)

    def test_native_failure_remains_failed_even_when_progress_was_locked(self):
        status,validate=self.worker_with_locked_progress(1)
        self.assertEqual(status['state'],'failed')
        self.assertIn('Code 1',status['error'])
        validate.assert_not_called()


if __name__=='__main__':unittest.main(verbosity=2)
