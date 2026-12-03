"""Offline installer rendering and pre-mutation rejection checks."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import types
import unittest
from unittest.mock import patch

SPEC=importlib.util.spec_from_file_location('installer',Path(__file__).resolve().parents[1]/'scripts/install_ntp_node.py')
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)


class InstallerTests(unittest.TestCase):
    def test_package_wait_retains_live_streams_and_terminal_failure(self):
        for status in (0, 7):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as name:
                obj=m.Installer({'operation_id':'fixture'},'digest')
                obj.root=Path(name);obj.packages=['reviewed.deb']
                native=m.subprocess.Popen
                def launch(argv,**kwargs):
                    self.assertEqual(argv[0],'/usr/bin/dpkg')
                    self.assertTrue(kwargs['start_new_session'])
                    self.assertEqual(kwargs['stdin'],subprocess.DEVNULL)
                    child=native([sys.executable,'-c',
                        'import sys; print("out",flush=True); print("err",file=sys.stderr,flush=True); sys.exit('+str(status)+')'],**kwargs)
                    wait=child.wait
                    def checked_wait(*args,**kw):
                        self.assertFalse(args);self.assertFalse(kw)
                        return wait()
                    child.wait=checked_wait
                    return child
                with patch.object(obj,'save'),patch.object(m.subprocess,'Popen',side_effect=launch):
                    if status:
                        with self.assertRaisesRegex(RuntimeError,'dpkg failed'):obj.install_packages({})
                    else:obj.install_packages({})
                    with self.assertRaisesRegex(ValueError,'no replay'):obj.install_packages({})
                self.assertEqual(obj.state['package_process']['returncode'],status)
                self.assertEqual((obj.root/'dpkg.stdout').read_text(),'out\n')
                self.assertEqual((obj.root/'dpkg.stderr').read_text(),'err\n')
                self.assertEqual((obj.root/'dpkg.stdout').stat().st_mode & 0o777,0o600)

    def test_interruption_leaves_package_alive_and_blocks_recovery(self):
        with tempfile.TemporaryDirectory() as name:
            obj=m.Installer({'operation_id':'fixture','hostname':'fixture',
                'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip()},'digest')
            obj.root=Path(name);obj.packages=['reviewed.deb'];children=[]
            native=m.subprocess.Popen
            def launch(argv,**kwargs):
                child=native([sys.executable,'-c','import time; print("partial",flush=True); time.sleep(30)'],**kwargs)
                children.append(child)
                def interrupted_wait():
                    deadline=time.monotonic()+3
                    while not (obj.root/'dpkg.stdout').read_bytes():
                        if time.monotonic()>deadline:raise AssertionError('child output was not retained during execution')
                        time.sleep(0.01)
                    raise InterruptedError('controller interrupted')
                child.wait=interrupted_wait
                return child
            try:
                with patch.object(obj,'save',side_effect=lambda:(obj.root/'state.json').write_text(json.dumps(obj.state))),patch.object(m.subprocess,'Popen',side_effect=launch):
                    with self.assertRaises(InterruptedError):obj.install_packages({})
                self.assertIsNone(children[0].poll())
                self.assertEqual((obj.root/'dpkg.stdout').read_text(),'partial\n')
                obj.state=json.loads((obj.root/'state.json').read_text())
                self.assertEqual(obj.state['package_process']['status'],'uncertain')
                with patch.object(m.os,'geteuid',return_value=0),patch.object(m.socket,'gethostname',return_value='fixture'),patch.object(obj,'ctl') as ctl:
                    for status in ('launch-intent','running','uncertain'):
                        obj.state['package_process']['status']=status
                        with self.assertRaisesRegex(ValueError,'outcome uncertain'):obj.recover()
                    ctl.assert_not_called()
            finally:
                for child in children:
                    child.terminate()
                    subprocess.Popen.wait(child,timeout=5)

    def test_dual_stack_config_has_one_literal_port_per_address(self):
        raw=m.node_config('node.example',['192.0.2.51','fd00::51'],['192.0.2.83','fd00::83']).decode()
        self.assertIn('port 192.0.2.51:4949\n',raw);self.assertIn('port [fd00::51]:4949\n',raw)
        self.assertIn('allow ^192\\.0\\.2\\.83$\n',raw);self.assertNotIn('host *',raw)
        for hosts,allows in [(['*'],['192.0.2.1']),([],['192.0.2.1']),(['127.0.0.1'],[])]:
            with self.assertRaises(ValueError):m.node_config('node.example',hosts,allows)

    def test_nonroot_and_bad_host_recovery_submit_no_command(self):
        spec={'operation_id':'fixture','hostname':'expected','boot_id':'expected'}
        obj=m.Installer(spec,'digest')
        with patch.object(m.os,'geteuid',return_value=1000),patch.object(obj,'command') as command:
            with self.assertRaisesRegex(ValueError,'root/schema/profile'):obj.preflight()
            with self.assertRaisesRegex(ValueError,'recovery root/host/boot'):obj.recover()
            command.assert_not_called()
        with patch.object(m.os,'geteuid',return_value=0),patch.object(m.socket,'gethostname',return_value='foreign'),patch.object(obj,'command') as command:
            with self.assertRaisesRegex(ValueError,'recovery root/host/boot'):obj.recover()
            command.assert_not_called()

    def test_operation_identity_and_protected_set(self):
        with self.assertRaises(ValueError):m.Installer({'operation_id':'../outside'},'digest')
        obj=m.Installer({'operation_id':'fixture','schema':1,'profile':'ntp',
            'service_identity':{'ActiveState':'active','SubState':'running','MainPID':'42'},'protected_files':{}},'digest')
        with patch.object(m.os,'geteuid',return_value=0),patch.object(obj,'command') as command:
            with self.assertRaisesRegex(ValueError,'complete protected'):obj.preflight()
            command.assert_not_called()

    def test_foundation_selects_complete_generic_set_without_ntp_readers(self):
        profile=json.loads((Path(__file__).parents[1]/'node/profiles/ntp/profile.json').read_text())
        names,settings=m.foundation_selection(profile)
        self.assertEqual(len(names),29)
        self.assertNotIn(b'root',settings)
        self.assertNotIn(b'[ntp_',settings)
        self.assertEqual(m.package_target('if_err_eth0'),'if_err_')
        self.assertEqual(m.package_target('if_wlan0'),'if_')
        profile['package_plugins'].append('../foreign')
        with self.assertRaises(ValueError):m.foundation_selection(profile)

    def test_foundation_protects_bootstrap_and_timeout_retains_output(self):
        obj=m.Installer({'operation_id':'foundation','profile':'ntp-foundation'},'digest')
        with patch.object(obj,'ctl',return_value='MainPID=123') as ctl:
            obj.identity()
            self.assertEqual(ctl.call_args.args[1],'systemd-timesyncd.service')
        obj.owns_root=True
        error=subprocess.TimeoutExpired(['native'],120,output=b'partial stdout',stderr=b'partial stderr')
        with patch.object(m.subprocess,'run',side_effect=error),patch.object(obj,'save') as save:
            with self.assertRaises(subprocess.TimeoutExpired):obj.command(['native'])
            save.assert_called_once()
            self.assertEqual(obj.state['commands'][-1]['stderr'],'partial stderr')
            self.assertIsNone(obj.state['commands'][-1]['returncode'])



if __name__=='__main__':unittest.main()
