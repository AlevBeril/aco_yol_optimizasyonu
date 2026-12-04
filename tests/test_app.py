"""Ağ çağrısı yapmadan Streamlit arayüz akışını doğrular."""
from pathlib import Path
import os
import unittest
from unittest.mock import patch
from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_no_key_startup(self):
        with patch.dict(os.environ, {'GOOGLE_MAPS_API_KEY': '', 'GOOGLE_MAPS_DEMO_KEY': ''}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertTrue(next(b for b in app.button if 'mesafe matrisini al' in b.label).disabled)
        self.assertIn('İstanbul', app.title[0].value)

    def test_optimize_with_injected_test_matrix(self):
        # Bu koordinatlar/mesafeler yalnızca UI test fikstürüdür; API verisi değildir.
        places = [{'name': f'Test {i}', 'query': f'Test {i}', 'address': 'Test',
                   'place_id': str(i), 'lat': 41.0, 'lng': 29.0} for i in range(15)]
        matrix = [[0 if i == j else 1 + abs(i - j) for j in range(15)] for i in range(15)]
        with patch.dict(os.environ, {'GOOGLE_MAPS_API_KEY': '', 'GOOGLE_MAPS_DEMO_KEY': ''}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py'))
            app.session_state['places'] = places
            app.session_state['matrix'] = {'distance_km': matrix,
                'duration_seconds': matrix, 'fetched_at': 'TEST ONLY'}
            app.run(timeout=30)
            self.assertFalse(app.exception)
            next(c for c in app.checkbox if 'eşleşmelerini' in c.label).check().run()
            next(b for b in app.button if 'ACO algoritmasını' in b.label).click().run(timeout=45)
            self.assertFalse(app.exception)
            self.assertEqual(len(app.metric), 3)
            self.assertEqual(len(app.session_state['result']['route']), 16)

    def test_demo_key_input_enables_fetch(self):
        with patch.dict(os.environ, {'GOOGLE_MAPS_API_KEY': '', 'GOOGLE_MAPS_DEMO_KEY': ''}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
            app.text_input[0].set_value('test-only-not-a-real-key').run()
            self.assertFalse(app.exception)
            self.assertFalse(next(b for b in app.button if 'mesafe matrisini al' in b.label).disabled)

    def test_saved_osrm_result_opens_without_key_or_api_call(self):
        with patch.dict(os.environ, {'GOOGLE_MAPS_API_KEY': '', 'GOOGLE_MAPS_DEMO_KEY': ''}):
            with patch('requests.get', side_effect=AssertionError('Ağ çağrısı yapılmamalı')):
                app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
                next(b for b in app.button if b.label == 'Hazır OSRM sonucunu aç').click().run(timeout=30)
                self.assertFalse(app.exception)
                self.assertEqual(len(app.metric), 3)
                self.assertEqual(app.session_state['matrix']['provider'], 'OSRM / OpenStreetMap')
                self.assertEqual(len(app.session_state['result']['route']), 16)
                self.assertTrue(app.warning)


if __name__ == '__main__':
    unittest.main()
