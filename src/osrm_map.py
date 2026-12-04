"""OSRM yolları ve OSM altlığı; Google harita kotası veya anahtarı gerekmez."""
import json


def osrm_map_html(places, route, segments):
    def safe(value):
        return json.dumps(value, ensure_ascii=True).replace('<', '\\u003c')
    points = [{'lat': places[i]['lat'], 'lng': places[i]['lng'],
               'name': places[i]['query']} for i in route]
    return '''<!doctype html><html lang="tr"><head><meta charset="utf-8">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
    <style>html,body,#map{height:100%;margin:0}</style></head><body><div id="map"></div>
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><script>
    const points=POINTS, segments=SEGMENTS;
    const map=L.map('map').setView([points[0].lat,points[0].lng],14);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{
      maxZoom:19, attribution:'&copy; OpenStreetMap contributors; yollar: OSRM'
    }).addTo(map);
    const bounds=[];
    points.forEach((p,i)=>{
      const pos=[p.lat,p.lng]; bounds.push(pos);
      const text=document.createElement('span');text.textContent=(i+1)+'. '+p.name;
      L.marker(pos).addTo(map).bindPopup(text);
    });
    segments.forEach(s=>{L.polyline(s.path,{color:'#c2410c',weight:5}).addTo(map);
      s.path.forEach(p=>bounds.push(p));});
    map.fitBounds(bounds,{padding:[25,25]});
    </script></body></html>'''.replace('POINTS', safe(points)).replace('SEGMENTS', safe(segments))
