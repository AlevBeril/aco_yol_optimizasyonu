# Senaryo 6 — gerçek veriyle alternatif çalışma sonucu

Alev Beril Çetin — 2412721006

## Veri kaynağı ve ödevden sapma

15 mekânın ad, adres, koordinat ve Place ID bilgileri kullanıcının Google Places API yanıtlarından alınmıştır. Google computeRoutes çağrıları 109/210 yolda HTTP 429 kota hatasıyla durmuştur. Bu nedenle **tam mesafe matrisi ve çizilen yollar OSRM/OpenStreetMap'ten yeniden alınmıştır**. Google ve OSRM mesafeleri tek matriste karıştırılmamıştır.

Ödevde yol mesafelerinin de Google Maps'ten alınması istenir. Bu alternatif o şartı tam karşılamaz; kabul edilip edilmeyeceğini öğretim elemanı belirler. Bu durum saklanmamalıdır. Özgün ACO, 15 mekân, ayarlanabilir arayüz, gerçek yol haritası, yakınsama grafiği ve notebook sağlanır. Google sürümü kaynaklarda korunmuştur.

## Gerçek OSRM çalıştırması

- Veri zamanı (UTC): 2026-12-04T07:40:06.868468+00:00
- Kapalı tur başlangıcı: Ayasofya
- ACO mesafesi: **17.370 km**
- Yakın komşu referansı: **19.145 km**
- Referansa göre iyileşme: **%9.27**
- Haritada çizilen 15 yolun toplamı: **17.370 km**
- Trafiksiz tahmini sürüş: **38.4 dakika**
- 15×20 dakika ziyaret ve 60 dakika molayla tahmin: **6.64 saat**
- Parametreler: 40 karınca, 150 iterasyon, α=1, β=3, buharlaşma=0.4, Q=100, seed=6.

OSRM tablosu en hızlı sürüş yollarının uzunluklarını verir. ACO bu sabit matrisin mesafe toplamını küçültür; her kenarın ağdaki mutlak en kısa mesafeli yol olduğu veya ACO'nun küresel optimuma ulaştığı iddia edilmez. Yaya alanları, araçtan sonraki yürüyüş, açılış saatleri, park ve sıralar modele dahil değildir. 20 dakika hızlı tanıtım varsayımıdır.

## Ziyaret sırası

Ayasofya-i Kebir Cami-i Şerifi → Aya İrini → Topkapı Sarayı Müzesi → Küçük Ayasofya Camii ve Kültür Merkezi → Sokullu Mehmet Paşa Camii → Theodosius Dikilitaşı → Türk ve İslam Eserleri Müzesi → Sultanahmet Camii → Kapalı Çarşı → Bayezid Camii → Süleymaniye Camii → Yeni Camii → Çemberlitaş Sütunu → Yerebatan Sarnıcı → İstanbul Arkeoloji Müzeleri → Ayasofya-i Kebir Cami-i Şerifi

## Hemen açma

Uygulamada **Hazır OSRM sonucunu aç** düğmesine basın. Kaydedilmiş gerçek veri, sonuç, grafik ve harita anahtar veya yeni rota isteği olmadan yüklenir. Harita altlıklarını yüklemek internet gerektirir. ACO parametreleri değiştirilebilir; yeni rota sırasının geometrisini çizmek OSRM servisine yeni istekler yapar.

## Teslimden önce

Notebook'u açın, kaynak ayrımını okuyun, kendi yorumlarınızı ekleyin ve kodu açıklayabildiğinizden emin olun. GitHub'da `AlevBeril/aco_yol_optimizasyonu` deposunu oluşturup kaynakları yükleyin. Gerçek anahtarları, `.venv/` ve `.cache_google/` klasörlerini yüklemeyin. Notebook'un ilk hücresindeki repo adresini doğrulayın. GitHub yüklemesi henüz yapılmamıştır.

## Kaynaklar

- OSRM API: https://project-osrm.org/docs/v26.6.1/http
- Google Demo Key: https://developers.google.com/maps/documentation/javascript/demo-key
- Harita verisi: https://www.openstreetmap.org/copyright
