from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review_delta import compare


class Delta(unittest.TestCase):
    def test_forward(self):
        text = ('0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded.\n'
                'Inst netdata (2.13.0 Netdata [arm64])\nConf netdata (2.13.0 Netdata [arm64])\n')
        expected = ['netdata_2.13.0_arm64.deb']
        self.assertEqual(compare(text, expected), text.splitlines()[1:])
        for drift in (text.replace('Conf netdata', 'Conf other'), text.replace('arm64', 'amd64'),
                      text + 'Remv other [1]\n', text + 'W: stale metadata\n'):
            with self.assertRaises(ValueError):
                compare(drift, expected)

    def test_reverse(self):
        text = '0 upgraded, 0 newly installed, 1 to remove and 0 not upgraded.\nRemv netdata [2.13.0]\n'
        expected = ['netdata_2.13.0_arm64.deb']
        self.assertEqual(compare(text, expected, True), ['Remv netdata [2.13.0]'])
        for drift in (text.replace('Remv', 'Purg'), text.replace('2.13.0', '2.13.1'),
                      text + 'Remv unrelated [1]\n'):
            with self.assertRaises(ValueError):
                compare(drift, expected, True)
