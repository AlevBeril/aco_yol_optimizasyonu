"""Maps Demo Key: Places + computeRoutes. Matris API'si kullanılmaz."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
import requests


class GoogleError(RuntimeError):
    pass


class GoogleClient:
    def __init__(self, key, cache=None, cache_path=None):
        if not key or key.startswith('BURAYA'):
            raise GoogleError('Google Maps Demo Key tanımlı değil.')
        self.key = key
        self.cache = cache if cache is not None else {}
        self.cache_path = Path(cache_path) if cache_path else None
        if self.cache_path and self.cache_path.exists():
            try:
                saved = json.loads(self.cache_path.read_text(encoding='utf-8'))
                if isinstance(saved, dict):
                    self.cache.update(saved)
            except (OSError, ValueError):
                pass

    def cached(self, identity, fetch):
        cache_id = hashlib.sha256(identity.encode()).hexdigest()
        entry = self.cache.get(cache_id)
        if isinstance(entry, dict) and 0 <= time.time() - entry.get('time', 0) < 86400:
            return entry['value']
        value = fetch()
        self.cache[cache_id] = {'time': time.time(), 'value': value}
        if self.cache_path:
            try:
                self.cache_path.parent.mkdir(parents=True, exist_ok=True)
                payload = {k: v for k, v in self.cache.items()
                           if isinstance(v, dict) and 0 <= time.time()-v.get('time', 0) < 86400}
                temp = self.cache_path.with_suffix('.tmp')
                temp.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
                temp.replace(self.cache_path)
            except OSError:
                raise GoogleError('İlerleme kaydedilemedi. Klasör yazma iznini kontrol edin.') from None
        return value

    def post(self, url, body, fields):
        try:
            response = requests.post(url, json=body, headers={
                'X-Goog-Api-Key': self.key, 'X-Goog-FieldMask': fields}, timeout=45)
        except requests.RequestException:
            raise GoogleError('Google bağlantısı kurulamadı. İlerleme korundu; yeniden deneyebilirsiniz.') from None
        if response.status_code == 429:
            raise GoogleError('Google kota/hız sınırı (429). İlerleme korundu. Bir süre sonra veya '
                              'günlük kota yenilendiğinde aynı düğmeyle devam edin. '
                              '24 saatten eski önbellek yenilenir. Uygulama kotayı yükseltemez.')
        if not response.ok:
            raise GoogleError(f'Google HTTP {response.status_code}: Demo Key geçerliliğini ve '
                              'desteklenen hizmetleri kontrol edin. İlerleme korundu.')
        try:
            return response.json()
        except ValueError:
            raise GoogleError('Google yanıtı geçerli JSON değil.') from None

    def places(self, queries):
        output = []
        for query in queries:
            def fetch(query=query):
                data = self.post('https://places.googleapis.com/v1/places:searchText',
                    {'textQuery': query, 'languageCode': 'tr', 'regionCode': 'TR', 'pageSize': 1},
                    'places.id,places.displayName,places.formattedAddress,places.location')
                if not data.get('places'):
                    raise GoogleError(f'Mekân bulunamadı: {query}')
                try:
                    item = data['places'][0]
                    lat, lng = item['location']['latitude'], item['location']['longitude']
                    if not (40.8 < lat < 41.3 and 28.5 < lng < 29.5):
                        raise GoogleError(f'İstanbul dışında eşleşme: {query}')
                    return {'query': query, 'name': item['displayName']['text'],
                        'address': item.get('formattedAddress', ''), 'place_id': item['id'],
                        'lat': lat, 'lng': lng}
                except (KeyError, TypeError):
                    raise GoogleError(f'Eksik Google mekân verisi: {query}') from None
            output.append(self.cached('places:tr:' + query, fetch))
        if len({x['place_id'] for x in output}) != len(output):
            raise GoogleError('İki sorgu aynı mekânla eşleşti; sorguları düzeltin.')
        return output

    @staticmethod
    def waypoint(place):
        return {'placeId': place['place_id']}

    def route(self, origin, destination):
        def fetch():
            data = self.post('https://routes.googleapis.com/directions/v2:computeRoutes',
                {'origin': self.waypoint(origin), 'destination': self.waypoint(destination),
                 'travelMode': 'DRIVE', 'routingPreference': 'TRAFFIC_UNAWARE',
                 'computeAlternativeRoutes': False},
                'routes.polyline.encodedPolyline,routes.distanceMeters,routes.duration')
            if not data.get('routes'):
                raise GoogleError(f'Araçla yol bulunamadı: {origin["name"]} → {destination["name"]}')
            try:
                item = dict(data['routes'][0])
                # Proto3 sıfır değerli alanları JSON'dan çıkarabilir. Yakın
                # mekânlar aynı araç girişine bağlandığında 0 m geçerlidir.
                if not any(k in item for k in ('distanceMeters', 'duration', 'polyline')):
                    raise ValueError('boş rota nesnesi')
                meters = item.get('distanceMeters', 0)
                seconds = float(item.get('duration', '0s').removesuffix('s'))
                if not all(math.isfinite(x) and x >= 0 for x in (meters, seconds)):
                    raise ValueError('negatif veya sonlu olmayan mesafe/süre')
                encoded = item.get('polyline', {}).get('encodedPolyline', '')
                if meters > 0 and not encoded:
                    raise ValueError('pozitif mesafeli yolun geometrisi yok')
                item['distanceMeters'] = meters
                item['duration'] = f'{seconds}s'
                item['polyline'] = {'encodedPolyline': encoded}
                return item
            except (KeyError, TypeError, ValueError, AttributeError) as exc:
                raise GoogleError(f'Yol verisi geçersiz: {origin["name"]} → {destination["name"]}. '
                                  f'Neden: {type(exc).__name__}: {exc}') from None
        identity = 'route:DRIVE:TRAFFIC_UNAWARE:' + origin['place_id'] + ':' + destination['place_id']
        return self.cached(identity, fetch)

    def matrix(self, places, progress=None):
        n = len(places)
        if n < 2 or len({x['place_id'] for x in places}) != n:
            raise GoogleError('En az iki farklı mekân gerekli.')
        distances = [[0.0] * n for _ in range(n)]
        seconds = [[0.0] * n for _ in range(n)]
        segments = {}
        complete, total = 0, n * (n - 1)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                item = self.route(places[i], places[j])
                distances[i][j] = item['distanceMeters'] / 1000.0
                seconds[i][j] = float(item['duration'].removesuffix('s'))
                segments[f'{i}:{j}'] = item
                complete += 1
                if progress:
                    progress(complete, total)
        return {'distance_km': distances, 'duration_seconds': seconds,
                'segments': segments, 'fetched_at': datetime.now(timezone.utc).isoformat(),
                'mode': 'DRIVE', 'traffic': 'TRAFFIC_UNAWARE',
                'method': 'computeRoutes, each ordered pair', 'cache_max_age_hours': 24}

    def geometry(self, places, route, matrix=None):
        if matrix is not None:
            try:
                return [matrix['segments'][f'{a}:{b}'] for a, b in zip(route, route[1:])]
            except KeyError:
                raise GoogleError('Matris geometrileri eksik; verileri yeniden alın.') from None
        return [self.route(places[a], places[b]) for a, b in zip(route, route[1:])]
