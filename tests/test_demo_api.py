import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch, Mock
from src.demo_api import GoogleClient, GoogleError


def response(meters=2000):
    return {'routes': [{'distanceMeters': meters, 'duration': '240s',
                        'polyline': {'encodedPolyline': 'test-geometry'}}]}


PLACES = [{'place_id': 'A', 'name': 'A'}, {'place_id': 'B', 'name': 'B'}]


class DemoTests(unittest.TestCase):
    def test_directed_matrix_and_geometry_reuse(self):
        client = GoogleClient('test-only')
        with patch.object(client, 'post', side_effect=[response(2000), response(3000)]) as post:
            matrix = client.matrix(PLACES)
            self.assertEqual(matrix['distance_km'], [[0, 2], [3, 0]])
            self.assertEqual(len(client.geometry(PLACES, [0, 1, 0], matrix)), 2)
            client.matrix(PLACES)
            self.assertEqual(post.call_count, 2)
            for call in post.call_args_list:
                self.assertTrue(call.args[0].endswith(':computeRoutes'))
                self.assertNotIn('computeRouteMatrix', call.args[0])

    def test_15_places_need_210_routes(self):
        places = [{'place_id': str(i), 'name': str(i)} for i in range(15)]
        client = GoogleClient('test-only')
        progress = []
        with patch.object(client, 'post', return_value=response()) as post:
            matrix = client.matrix(places, lambda done, total: progress.append((done, total)))
            self.assertEqual(post.call_count, 210)
            self.assertEqual(progress[-1], (210, 210))
            self.assertEqual(len(matrix['segments']), 210)
            self.assertTrue(all(matrix['distance_km'][i][i] == 0 for i in range(15)))

    def test_quota_failure_keeps_partial_progress_on_disk(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'progress.json'
            client = GoogleClient('test-only', cache_path=path)
            with patch.object(client, 'post', side_effect=[response(), GoogleError('quota')]):
                with self.assertRaises(GoogleError):
                    client.matrix(PLACES)
            self.assertNotIn('test-only', path.read_text(encoding='utf-8'))
            resumed = GoogleClient('another-test-key', cache_path=path)
            with patch.object(resumed, 'post', return_value=response(3000)) as post:
                self.assertEqual(resumed.matrix(PLACES)['distance_km'], [[0, 2], [3, 0]])
                self.assertEqual(post.call_count, 1)

    def test_expired_cache_is_refetched(self):
        client = GoogleClient('test-only')
        with patch.object(client, 'post', return_value=response()) as post:
            client.route(*PLACES)
            for value in client.cache.values():
                value['time'] = 0
            client.route(*PLACES)
            self.assertEqual(post.call_count, 2)

    def test_invalid_or_missing_route_rejected(self):
        for data in ({'routes': []}, response(-1), {'routes': [{}]}, {'routes': [{'distanceMeters': 2}]}):
            client = GoogleClient('test-only')
            with patch.object(client, 'post', return_value=data):
                with self.assertRaises(GoogleError):
                    client.matrix(PLACES)

    def test_zero_and_proto_default_routes_are_valid(self):
        for item in ({'duration': '0s', 'polyline': {'encodedPolyline': 'same-point'}},
                     {'distanceMeters': 0, 'duration': '0s'},
                     {'polyline': {'encodedPolyline': 'same-point'}}):
            client = GoogleClient('test-only')
            with patch.object(client, 'post', return_value={'routes': [item]}):
                route = client.route(*PLACES)
                self.assertEqual(route['distanceMeters'], 0)
                self.assertEqual(float(route['duration'][:-1]), 0)

    def test_429_stops_without_retry(self):
        client = GoogleClient('test-only')
        with patch('src.demo_api.requests.post', return_value=Mock(status_code=429)) as post:
            with self.assertRaisesRegex(GoogleError, '429'):
                client.route(*PLACES)
            self.assertEqual(post.call_count, 1)

    def test_duplicate_places_rejected(self):
        item = {'id': 'same', 'displayName': {'text': 'A'},
                'location': {'latitude': 41.0, 'longitude': 29.0}}
        with patch.object(GoogleClient, 'post', return_value={'places': [item]}):
            with self.assertRaises(GoogleError):
                GoogleClient('test-only').places(['A', 'B'])


if __name__ == '__main__':
    unittest.main()
