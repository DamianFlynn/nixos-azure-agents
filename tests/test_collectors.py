import importlib.util
import pathlib
import sys
import unittest

spec = importlib.util.spec_from_file_location('collector', sys.argv.pop(1))
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.compute = dict(subscriptionId='synthetic', resourceGroupName='synthetic', location='synthetic', resourceId='synthetic')
        self.counters = [dict(displayName='% Processor Time', sink=['mdsd'], interval='60s', configurationId=['dcr-abc123'])]

    def test_cpu_and_loopback(self):
        toml, rsyslog = collector.generate(self.counters, '28330', self.compute)
        self.assertIn('usage_active', toml)
        self.assertIn('dcr-abc123', toml)
        self.assertIn('Target="127.0.0.1"', rsyslog)
        self.assertIn('Port="28330"', rsyslog)

    def test_unsupported_counter_fails(self):
        self.counters[0]['displayName'] = 'unsupported'
        with self.assertRaises(AssertionError):
            collector.generate(self.counters, '28330', self.compute)

    def test_invalid_port(self):
        for port in ['0', '65536', 'not-a-port']:
            with self.assertRaises((AssertionError, ValueError)):
                collector.generate(self.counters, port, self.compute)

    def test_invalid_interval(self):
        self.counters[0]['interval'] = '1s'
        with self.assertRaises(AssertionError):
            collector.generate(self.counters, '28330', self.compute)


if __name__ == '__main__':
    unittest.main()
