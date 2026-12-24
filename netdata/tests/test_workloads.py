import importlib.util
import json
from pathlib import Path
import runpy
import socket
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / 'workloads'
spec = importlib.util.spec_from_file_location('collect', ROOT / 'collect.py')
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class WorkloadTests(unittest.TestCase):
    def test_missing(self):
        with patch.object(collector, 'native', return_value='[]'):
            data = collector.containers(['expected'])
        self.assertEqual(data['inventory']['missing'], 1)
        self.assertEqual(data['expected'], {'present': 0})

    def test_old_store(self):
        row = dict(Names=['known'], State='running', Status='Up (healthy)', Id='id',
                   ExitCode=0, Exited=False)
        with patch.object(collector, 'native', side_effect=[json.dumps([row]), '4', '0']):
            result = collector.containers(['known'])
        self.assertEqual(result['known']['restarts'], 4)
        self.assertEqual(result['known']['healthy'], 1)

    def test_proxy(self):
        result = collector.caddy('''caddy_http_requests_total 3
caddy_reverse_proxy_upstreams_healthy{upstream="private"} 0
caddy_http_request_duration_seconds_count{code="403",host="private"} 2
caddy_http_request_duration_seconds_sum 0.125
caddy_config_last_reload_successful 1''')
        self.assertEqual(result['responses']['4xx'], 2)
        self.assertEqual(result['duration']['microseconds'], 125000)
        self.assertEqual(result['upstreams']['unhealthy'], 1)
        self.assertNotIn('private', str(result))

    def test_latency(self):
        latency = runpy.run_path(str(ROOT / 'fleet.plugin'))['latency']
        first = {'responses': {'2xx': 10}, 'duration': {'microseconds': 15}}
        second = {'responses': {'2xx': 12}, 'duration': {'microseconds': 41}}
        latency(second, first)
        self.assertEqual(second['latency']['mean'], 13)
        latency(first, second)
        self.assertNotIn('latency', first)

    def test_reader(self):
        read = runpy.run_path(str(ROOT / 'fleet.plugin'))['read']
        with tempfile.TemporaryDirectory() as base:
            p = Path(base) / 'metrics'
            read.__globals__['PATH'] = p
            for age, key in [(0, 'ready'), (100, 'ready'), (0, 'x\nEND')]:
                p.write_text(json.dumps(dict(host=socket.gethostname().split('.')[0].lower(),
                                             epoch=time.time()-age, charts={key: {'count': 1}})))
                p.chmod(0o640)
                if age or key != 'ready':
                    with self.assertRaises(ValueError):
                        read()
                else:
                    self.assertEqual(read()['ready']['count'], 1)


if __name__ == '__main__':
    unittest.main()
