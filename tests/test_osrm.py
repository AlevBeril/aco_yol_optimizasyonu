import unittest
from unittest.mock import patch
from src.osrm_api import OSRMClient
from src.demo_api import GoogleError


class OsrmTests(unittest.TestCase):
    def test_direction_and_units(self):
        data={'distances': [[0, 2000], [3000, 0]], 'durations': [[0, 60], [90, 0]]}
        with patch.object(OSRMClient, 'get', return_value=data):
            matrix=OSRMClient().matrix([{}, {}])
        self.assertEqual(matrix['distance_km'], [[0, 2], [3, 0]])
        self.assertEqual(matrix['provider'], 'OSRM / OpenStreetMap')

    def test_unreachable_edge_is_not_fabricated(self):
        data={'distances': [[0, None], [3000, 0]], 'durations': [[0, None], [90, 0]]}
        with patch.object(OSRMClient, 'get', return_value=data):
            with self.assertRaises(GoogleError):
                OSRMClient().matrix([{}, {}])
