"""Kota durumunda açıkça seçilen OSRM/OpenStreetMap yol verisi alternatifi."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import requests
from src.demo_api import GoogleError


class OSRMClient:
    base = 'https://router.project-osrm.org'

    def get(self, service, places, **params):
        coords = ';'.join(f'{p["lng"]},{p["lat"]}' for p in places)
        try:
            response = requests.get(f'{self.base}/{service}/v1/driving/{coords}',
                                    params=params, timeout=60)
            response.raise_for_status()
            data = response.json()
        except (requests.RequestException, ValueError):
            raise GoogleError('OSRM yol servisine ulaşılamadı. Kaydedilmiş sonuçlar kullanılabilir.') from None
        if data.get('code') != 'Ok':
            raise GoogleError(f'OSRM yol hesabı başarısız: {data.get("code", "bilinmiyor")}')
        return data

    def matrix(self, places):
        data = self.get('table', places, annotations='distance,duration')
        n = len(places)
        for field in ('distances', 'durations'):
            rows = data.get(field, [])
            if len(rows) != n or any(len(row) != n for row in rows):
                raise GoogleError('OSRM matrisi eksik.')
            if any(x is None or not math.isfinite(x) or x < 0 for row in rows for x in row):
                raise GoogleError('OSRM: en az bir yol ulaşılamıyor veya geçersiz.')
        return {'distance_km': [[x/1000 for x in row] for row in data['distances']],
                'duration_seconds': data['durations'],
                'fetched_at': datetime.now(timezone.utc).isoformat(),
                'mode': 'DRIVE', 'traffic': 'NO_LIVE_TRAFFIC',
                'provider': 'OSRM / OpenStreetMap',
                'method': 'OSRM table: distance along fastest driving routes',
                'snapped_sources': data.get('sources', [])}

    def geometry(self, places, route):
        # Her matris kenarı bağımsız çizilir; duraklarda devam-yönü kısıtı
        # farklı bir yol seçmesin. Her iki düğümdeki tek-yönler korunur.
        segments = []
        for a, b in zip(route, route[1:]):
            data = self.get('route', [places[a], places[b]], geometries='geojson',
                            overview='full', steps='false', alternatives='false')
            if not data.get('routes'):
                raise GoogleError('OSRM yol geometrisi yok.')
            item = data['routes'][0]
            segments.append({'distanceMeters': item['distance'], 'duration': f'{item["duration"]}s',
                             'path': [[lat, lng] for lng, lat in item['geometry']['coordinates']]})
        return segments


def load_google_places(path):
    """Anahtar okumaz; kullanıcının daha önce aldığı Google yanıtlarını sıralar."""
    from src.locations import LOCATIONS
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    by_query = {x['value']['query']: x['value'] for x in data.values()
                if isinstance(x, dict) and isinstance(x.get('value'), dict)
                and 'query' in x['value'] and 'place_id' in x['value']}
    if any(query not in by_query for query in LOCATIONS):
        raise GoogleError('15 Google mekânı önbellekte yok; önce mekân verileri alınmalı.')
    return [by_query[query] for query in LOCATIONS]


def load_snapshot(path='data/osrm_snapshot.json'):
    return json.loads(Path(path).read_text(encoding='utf-8'))
