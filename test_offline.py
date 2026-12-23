import io
import unittest
from analyze import analyze


class OfflineTests(unittest.TestCase):
    def run_csv(self, data):
        return analyze(io.StringIO('lon,lat,time_s\n' + data))

    def test_distance(self):
        m, count = self.run_csv('0,0,0\n0.001,0,30\n0.001,0,40')
        self.assertAlmostEqual(m.distance_m, 111.195, places=2)
        self.assertEqual((m.elapsed_s, count), (40, 1))

    def test_invalid(self):
        for data in ['', '0,0,1', '0,0,1\n0,0,2', '0,0,2\n1,1,1',
                     '0,0,0\n181,0,2', '0,0,0\n0,91,2', '0,0,0\n1,0,nan']:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.run_csv(data)
