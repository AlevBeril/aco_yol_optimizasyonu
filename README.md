# İstanbul Tarihi Mekânlar İçin ACO Rota Optimizasyonu

**Alev Beril Çetin — 2412721006 — Senaryo 6**

[GitHub deposu](https://github.com/AlevBeril/aco_yol_optimizasyonu)

İstanbul'daki 15 tarihi mekânın araçla ziyaret sırasını Karınca Kolonisi Algoritması (ACO) ile belirleyen Python projesidir. Streamlit arayüzü üzerinden algoritma parametreleri değiştirilebilir; ziyaret sırası, toplam mesafe, iterasyon grafiği ve gerçek yol haritası görüntülenebilir.

## Sonuçlar

| Ölçüt | Değer |
|---|---:|
| Tarihi mekân sayısı | 15 |
| ACO kapalı tur mesafesi | 17,370 km |
| Yakın komşu referansı | 19,145 km |
| Referansa göre iyileşme | %9,27 |
| Tahmini sürüş süresi | 38,4 dakika |
| Karınca ve iterasyon sayısı | 40 ve 150 |

Sonuçlar kaydedilmiş OSRM yol matrisi üzerinde α=1, β=3, buharlaşma=0,4, Q=100 ve seed=6 ile elde edilmiştir. ACO sezgisel bir yöntemdir; küresel optimum garantisi vermez.

## Veri kaynakları

- **Mekân adları, adresler ve koordinatlar:** Google Places API (New).
- **Tam araçla yol mesafesi matrisi ve yol geometrileri:** OSRM / OpenStreetMap.
- **Harita:** Leaflet ve OpenStreetMap altlığı.

Google Routes çağrıları 109/210 yolda HTTP 429 kota sınırına ulaştığı için sonuçlar tam bir OSRM matrisiyle hesaplanmıştır. Google ve OSRM mesafeleri aynı matriste karıştırılmamıştır. Ödevdeki Google kaynaklı yol mesafesi koşulu açısından bu kaynak değişikliği dikkate alınmalıdır. Google Demo Key ile veri alma akışı da kaynak kodunda korunmaktadır.

## Mekânlar

Ayasofya, Sultanahmet Camii, Topkapı Sarayı, Yerebatan Sarnıcı, İstanbul Arkeoloji Müzeleri, Aya İrini, Türk ve İslam Eserleri Müzesi, Theodosius Dikilitaşı, Küçük Ayasofya Camii, Sokullu Mehmet Paşa Camii, Çemberlitaş Sütunu, Kapalıçarşı, Beyazıt Camii, Süleymaniye Camii ve Yeni Cami.

## Kurulum

Python 3.11 veya üzeriyle, proje klasöründe:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Uygulamada **Hazır OSRM sonucunu aç** düğmesine basıldığında kaydedilmiş gerçek sonuçlar, grafik ve harita yüklenir. Bu akış API anahtarı gerektirmez. Harita altlığı internet bağlantısıyla yüklenir.

Yeni ACO denemeleri için sol panelde başlangıç, açık/kapalı tur, karınca sayısı, iterasyon sayısı, α, β, buharlaşma, Q ve tohum değerlerini değiştirip algoritmayı başlatın. Yeni sıranın haritası **Rotayı haritada göster** düğmesiyle oluşturulabilir.

## ACO yöntemi

Her karınca ziyaret edilmemiş mekânlar arasında `tau^alpha × (1/d)^beta` ağırlıklarıyla seçim yapar. Her iterasyonda feromonlar `(1-rho)` ile buharlaşır; karıncalar geçtikleri yönlü kenarlara `Q/L` feromon ekler. Başlangıç referansı yakın komşu turudur. Tek yönlü yollar nedeniyle gidiş ve dönüş mesafeleri ayrı değerlendirilir. Sıfır mesafeli araç erişimleri korunur; yalnızca log ve bölmede sayısal alt sınır kullanılır.

OSRM matrisindeki değerler en hızlı sürüş yollarının uzunluklarıdır. Algoritma bu sabit matrisin mesafe toplamını küçültür. Canlı trafik, açılış saatleri, park, sıra ve araçtan sonraki yürüyüş modele dahil değildir. Mekân başına 20 dakika hızlı tanıtım varsayımıdır.

## Notebook ve testler

`aco_yol_optimizasyonu.ipynb`, öğrenci bilgileri, veri kaynakları, ACO kodu, gerçek çalıştırma çıktıları, yakınsama grafiği ve harita içerir. Proje kökünden açılarak kaydedilmiş veriyle yeniden çalıştırılabilir.

```powershell
.\.venv\Scripts\python.exe -m jupyterlab
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

19 test; ACO tur bütünlüğünü, yönlü ve sıfır maliyetli kenarları, API yanıtlarını, OSRM matrisini ve Streamlit akışlarını doğrular. Ayrıntılar `ALTERNATIF_DOGRULAMA.md` içindedir.

## Dosya düzeni

| Konum | İçerik |
|---|---|
| app.py | Streamlit arayüzü |
| src/aco.py | Ant System uygulaması |
| src/demo_api.py | Google Demo Key veri akışı |
| src/osrm_api.py | OSRM yol matrisi ve geometrileri |
| data/ | Kaydedilmiş gerçek veri ve bağımsız HTML harita |
| tests/ | Algoritma, istemci ve arayüz testleri |
| aco_yol_optimizasyonu.ipynb | Açıklamalı ve çıktıları kaydedilmiş notebook |

## Anahtar yönetimi

Google akışında Demo Key gizli arayüz alanından veya `GOOGLE_MAPS_DEMO_KEY` ortam değişkeninden alınır. Gerçek anahtarlar kaynak koduna eklenmez. `.env`, `.streamlit/secrets.toml`, `.venv/`, `.cache_google/` ve `figure/` dosya/klasörleri `.gitignore` ile korunur.

## Kaynaklar

- [Google Maps Demo Key](https://developers.google.com/maps/documentation/javascript/demo-key)
- [OSRM HTTP API](https://project-osrm.org/docs/v26.6.1/http)
- [OpenStreetMap atıf bilgisi](https://www.openstreetmap.org/copyright)
- [Streamlit belgeleri](https://docs.streamlit.io/)

Proje yapay zekâ desteğiyle hazırlanmıştır. Kodun öğrenci tarafından incelenmesi ve dersin yapay zekâ kullanım kurallarına uyulması gerekir.
