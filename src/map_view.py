"""Google yol geometrisini Google haritasında gösterir."""
import html
import json
from urllib.parse import urlencode


def map_html(places, route, segments, browser_key):
    # Google verisi JSON script bağlamından çıkamasın.
    def safe(value):
        return json.dumps(value, ensure_ascii=True).replace('<', '\\u003c')
    points = [{'lat': places[i]['lat'], 'lng': places[i]['lng'],
               'name': places[i]['name']} for i in route]
    url = 'https://maps.googleapis.com/maps/api/js?' + urlencode({
        'key': browser_key, 'libraries': 'geometry', 'callback': 'initMap', 'loading': 'async'})
    return '''<!doctype html><html lang="tr"><head><meta charset="utf-8">
    <style>html,body,#map{height:100%;margin:0}</style></head><body>
    <div id="map" aria-label="Optimize edilen Google yol rotası"></div><script>
    const points=POINTS, segments=SEGMENTS;
    window.gm_authFailure=()=>{document.getElementById('map').textContent=
      'Harita anahtarı doğrulanamadı. Maps JavaScript API ve web sitesi kısıtını kontrol edin.'};
    window.initMap=()=>{
      const map=new google.maps.Map(document.getElementById('map'),{zoom:14,center:points[0]});
      const bounds=new google.maps.LatLngBounds();
      points.forEach((p,i)=>{
        bounds.extend(p);
        new google.maps.Marker({map,position:p,label:String(i+1),title:p.name});
      });
      segments.forEach(s=>{
        const path=google.maps.geometry.encoding.decodePath(s.polyline.encodedPolyline);
        path.forEach(p=>bounds.extend(p));
        new google.maps.Polyline({map,path,strokeColor:'#c2410c',strokeWeight:5,strokeOpacity:.85});
      });
      map.fitBounds(bounds);
    };
    </script><script async src="URL"></script></body></html>'''.replace(
        'POINTS', safe(points)).replace('SEGMENTS', safe(segments)).replace('URL', html.escape(url, quote=True))
