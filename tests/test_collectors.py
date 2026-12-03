import importlib.util
import pathlib
import sys
import unittest

spec = importlib.util.spec_from_file_location('collector', sys.argv.pop(1))
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.compute = dict(subscriptionId='synthetic', resourceGroupName='synthetic', location='synthetic', name='synthetic', resourceId='/subscriptions/synthetic/resourceGroups/synthetic/providers/Microsoft.Compute/virtualMachines/synthetic')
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

    def test_memory_disk_percentage_gauges_use_real_root(self):
        counters = [dict(displayName=n, sink=['mdsd'], interval='60s', configurationId=['dcr-abc123'])
                    for n in ['% Available Memory', '% Used Memory', '% Used Space']]
        toml, _ = collector.generate(counters, None, self.compute, ['memory', 'disk'])
        self.assertIn('[[inputs.mem]]', toml)
        self.assertIn('available_percent', toml)
        self.assertIn('[[inputs.disk]]', toml)
        self.assertIn('mount_points=["/"]', toml)
        self.assertNotIn('/host', toml)

    def test_source_and_facility_selection_are_distinct(self):
        toml, rsyslog = collector.generate([], '28330', self.compute, ['journal'], ['authpriv'])
        self.assertNotIn('[[inputs.cpu]]', toml)
        self.assertIn('$syslogfacility-text == "authpriv"', rsyslog)
        _, disabled = collector.generate(self.counters, None, self.compute, ['cpu'])
        self.assertIn('disabled', disabled)

    def test_reject_inconsistent_imds_and_mixed_interval(self):
        self.compute['name'] = 'different'
        with self.assertRaises(AssertionError):
            collector.generate(self.counters, '28330', self.compute)
        self.compute['name'] = 'synthetic'
        self.counters.append(dict(self.counters[0], interval='30s'))
        with self.assertRaises(AssertionError):
            collector.generate(self.counters, '28330', self.compute)

    def test_invalid_interval(self):
        self.counters[0]['interval'] = '1s'
        with self.assertRaises(AssertionError):
            collector.generate(self.counters, '28330', self.compute)


if __name__ == '__main__':
    unittest.main()
