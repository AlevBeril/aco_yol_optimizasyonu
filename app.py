"""Çalıştırma: python -m streamlit run app.py"""
from dataclasses import asdict
import json
import os
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from src.aco import Parameters, solve, length
from src.demo_api import GoogleClient, GoogleError
from src.locations import LOCATIONS
from src.map_view import map_html
from src.osrm_api import OSRMClient, load_snapshot
from src.osrm_map import osrm_map_html

load_dotenv()
st.set_page_config(page_title='İstanbul Tarih Rotası', page_icon='🕌', layout='wide')


def secret(name):
    value = os.getenv(name, '')
    if value:
        return value
    try:
        return str(st.secrets.get(name, ''))
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        return ''


st.title('İstanbul Tarih Rotası')
st.caption('Senaryo 6 • Alev Beril Çetin • 2412721006')
st.write('15 tarihi mekânı gerçek araçla yol mesafeleri ve Karınca Kolonisi Algoritmasıyla sıralayın.')

with st.sidebar:
    st.header('Algoritma ayarları')
    ants = st.number_input('Karınca sayısı', 1, 200, 40)
    iterations = st.number_input('İterasyon sayısı', 1, 1000, 150)
    alpha = st.slider('α — feromon etkisi', 0.0, 5.0, 1.0, 0.1)
    beta = st.slider('β — yakınlık etkisi', 0.0, 10.0, 3.0, 0.1)
    rho = st.slider('Buharlaşma oranı', 0.05, 0.95, 0.4, 0.05)
    q = st.number_input('Q — feromon sabiti', 1.0, 10000.0, 100.0)
    seed = st.number_input('Rastgelelik tohumu', 0, 999999, 6)
    start = st.selectbox('Başlangıç mekânı', range(15), format_func=lambda i: LOCATIONS[i])
    closed = st.checkbox('Başlangıca dön (kapalı tur)', True)
    st.header('Bir günlük plan')
    visit = st.number_input('Mekân başına ziyaret (dk)', 0, 240, 20)
    breaks = st.number_input('Toplam mola (dk)', 0, 240, 60)
    budget = st.number_input('Günlük süre sınırı (saat)', 1, 24, 10)

with st.sidebar:
    st.header('Google Maps Demo Key')
    entered_key = st.text_input('Deneme anahtarını yapıştır', type='password',
                               help='Anahtar dosyaya veya indirilen sonuçlara yazılmaz.')
key = entered_key or secret('GOOGLE_MAPS_DEMO_KEY') or secret('GOOGLE_MAPS_API_KEY')
browser_key = key
st.session_state.setdefault('google_cache', {})


def client():
    return GoogleClient(key, cache=st.session_state.google_cache,
                        cache_path='.cache_google/progress.json')

st.subheader('Kota nedeniyle alternatif sonuç')
st.write('Google’dan alınmış koordinatlar ve adresler korunur. Hazır alternatifin bütün yol mesafeleri OSRM/OpenStreetMap kaynağındandır.')
if st.button('Hazır OSRM sonucunu aç', type='primary'):
    try:
        snapshot = load_snapshot()
        st.session_state.update({k: snapshot[k] for k in ('places', 'matrix', 'result', 'segments', 'run_parameters')})
    except (OSError, ValueError, KeyError):
        st.error('Kaydedilmiş OSRM sonucu bulunamadı; data klasörünü kontrol edin.')

if st.session_state.get('matrix', {}).get('provider') == 'OSRM / OpenStreetMap':
    st.warning('Alternatif kaynak: koordinatlar/adresler Google Places, bütün yol mesafeleri ve geometriler OSRM/OpenStreetMap. Ödevdeki Google yol mesafesi şartı bu modda tam karşılanmaz.')

st.subheader('1. Mekânları doğrulayın')
st.write('Sorgular 15 farklı tarihî mekân içindir. Google eşleşmeleri geldikten sonra ad ve adresleri kontrol edin.')
st.dataframe(pd.DataFrame({'Mekân sorgusu': LOCATIONS}), hide_index=True, width='stretch')
st.caption('Demo Key: ilk tam veri alımı en fazla 15 Places + 210 computeRoutes çağrısıdır. Harita ve ACO tekrarları bu verileri kullanır. Demo kotası Google tarafından belirlenir; günlük sınır dolarsa beklemek gerekir.')
if st.button('Google’dan mekânları ve mesafe matrisini al', disabled=not bool(key)):
    for name in ('places', 'matrix', 'result', 'segments', 'run_parameters'):
        st.session_state.pop(name, None)
    try:
        with st.spinner('Gerçek koordinatlar ve araçla yol mesafeleri alınıyor…'):
            api = client()
            places = api.places(LOCATIONS)
            bar = st.progress(0, text='Yol matrisi hazırlanıyor…')
            matrix = api.matrix(places, progress=lambda done, total: bar.progress(done/total, text=f'Yol matrisi: {done}/{total}'))
            st.session_state.update(places=places, matrix=matrix)
    except GoogleError as exc:
        st.error(str(exc))
if not key:
    st.info('Soldaki alana Maps Demo Key anahtarını yapıştırın. Kart veya ikinci anahtar gerekmez. Örnek mesafeler gerçek sonuç gibi gösterilmez.')

if 'places' in st.session_state:
    places, matrix = st.session_state.places, st.session_state.matrix
    st.dataframe(pd.DataFrame(places).drop(columns=['query']), hide_index=True, width='stretch')
    st.caption('Yol kaynağı: ' + matrix.get('provider', 'Google Maps Platform computeRoutes') + '. Veri zamanı (UTC): ' + matrix['fetched_at'])
    st.caption('Yönler ayrı değerlendirilir. Hazır OSRM sonucu, dosyadaki veri zamanına aittir; canlı trafik değildir.')
    with st.expander('Yönlü yol mesafesi matrisi (km)'):
        st.dataframe(pd.DataFrame(matrix['distance_km'], index=[p['name'] for p in places],
                                  columns=[p['name'] for p in places]))
    confirmed = st.checkbox('Google eşleşmelerini kontrol ettim; 15 ayrı ve doğru mekân var.')
    st.subheader('2. Rotayı hesaplayın')
    if st.button('ACO algoritmasını başlat', disabled=not confirmed, type='primary'):
        parameters = Parameters(int(ants), int(iterations), alpha, beta, rho, q, int(seed))
        with st.spinner('Karıncalar rotaları araştırıyor…'):
            st.session_state.result = solve(matrix['distance_km'], parameters, start, closed)
        st.session_state.run_parameters = {**asdict(parameters), 'start': start, 'closed': closed}
        st.session_state.pop('segments', None)

if 'result' in st.session_state:
    result, places, matrix = st.session_state.result, st.session_state.places, st.session_state.matrix
    route = result['route']
    st.subheader('Bulunan en iyi rota')
    st.caption('ACO sezgisel bir yöntemdir; küresel en kısa rota garantisi vermez. Son çalıştırma ayarları aşağıdadır.')
    st.json(st.session_state.run_parameters, expanded=False)
    travel_min = length(route, matrix['duration_seconds']) / 60
    total_min = travel_min + visit * len(places) + breaks
    a, b, c = st.columns(3)
    a.metric('ACO mesafesi', f'{result["distance_km"]:.2f} km')
    b.metric('Yakın komşu başlangıç rotası', f'{result["baseline_km"]:.2f} km')
    c.metric('Sürüş + ziyaret + mola', f'{total_min / 60:.1f} saat')
    if total_min <= budget * 60:
        st.success(f'Tahmini plan {budget} saatlik süreye sığıyor.')
    else:
        st.warning(f'Tahmini plan {budget} saatlik sınırı {(total_min-budget*60):.0f} dakika aşıyor.')
    st.caption(f'Sürüş: {travel_min:.0f} dk; ziyaret: {visit*15} dk; mola: {breaks} dk. '
               'Trafik, otopark, araçtan iniş sonrası yürüme, sıra ve açılış saatleri hesaba katılmaz. '
               'Yaya alanlarına araç girişi ve ziyaret edilebilirlik ayrıca kontrol edilmelidir.')
    rows = []
    for order, idx in enumerate(route):
        previous = route[order - 1] if order else None
        rows.append({'Sıra': order + 1, 'Mekân': places[idx]['name'],
                     'Önceki duraktan km': matrix['distance_km'][previous][idx] if order else 0})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')
    st.subheader('İterasyonlara göre mesafe')
    chart = pd.DataFrame(result['history']).set_index('iteration')
    st.line_chart(chart.rename(columns={'best_km': 'Şimdiye kadarki en iyi (km)',
                                       'iteration_best_km': 'İterasyonun en iyisi (km)'}))
    st.subheader('3. Gerçek yol rotasını haritada gösterin')
    is_osrm = matrix.get('provider') == 'OSRM / OpenStreetMap'
    if st.button('Rotayı haritada göster', disabled=not (is_osrm or bool(browser_key))):
        try:
            with st.spinner('Hazır yol geometrileri çiziliyor…'):
                st.session_state.segments = OSRMClient().geometry(places, route) if is_osrm else client().geometry(places, route, matrix)
        except GoogleError as exc:
            st.error(str(exc))
    if not browser_key and not is_osrm:
        st.info('Harita için aynı Maps Demo Key anahtarını soldaki alana girin. Harita çizimi ayrı bir Google hizmet kotası kullanabilir.')
    if 'segments' in st.session_state and (is_osrm or browser_key):
        rendered = osrm_map_html(places, route, st.session_state.segments) if is_osrm else map_html(places, route, st.session_state.segments, browser_key)
        components.html(rendered, height=560)
        rendered_km = sum(s['distanceMeters'] for s in st.session_state.segments) / 1000
        st.caption(f'Çizilen yolların toplamı: {rendered_km:.2f} km. Harita ve matris kaynakları aynı sağlayıcıya aittir.')
    report = {'student': {'name': 'Alev Beril Çetin', 'number': '2412721006'},
              'parameters': st.session_state.run_parameters, 'coordinate_source': 'Google Places API (New)',
              'road_source': matrix.get('provider', 'Google Maps Platform computeRoutes'),
              'fetched_at': matrix['fetched_at'], 'places': places, 'matrix': matrix, 'result': result,
              'schedule': {'drive_minutes': travel_min, 'visit_minutes_each': visit,
                           'break_minutes': breaks, 'total_minutes': total_min}}
    st.download_button('Çalıştırma sonuçlarını indir (JSON)',
        json.dumps(report, ensure_ascii=False, indent=2), 'sonuclar.json', 'application/json')
    st.download_button('Rota sırasını indir (CSV)', pd.DataFrame(rows).to_csv(index=False).encode('utf-8-sig'),
                       'rota.csv', 'text/csv')

