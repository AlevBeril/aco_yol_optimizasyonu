# Alternatif OSRM çalışmasının doğrulaması

4 Aralık 2026 tarihinde:

- Kullanıcının kayıtlı Google Places yanıtlarından 15 gerçek mekânın adresleri ve koordinatları sıralı olarak yüklendi.
- OSRM table servisi canlı çağrıyla 15×15 araçla yol mesafesi ve süre matrisi verdi. Hiçbir hücre kuş uçuşu veya tahmini sabit değerle doldurulmadı.
- ACO gerçek matriste 40 karınca, 150 iterasyon, seed=6 ile çalıştırıldı.
- Gerçek sonuç: 17.370 km kapalı tur. Yakın komşu referansı 19.145 km.
- Seçilen 15 kenarın gerçek OSRM geometrileri canlı olarak alındı. Toplam 17.370 km; matris maliyetiyle karşılaştırıldı ve fark 0.02 km altında doğrulandı.
- 19 test geçti: 5 ACO, 8 Google Demo istemci, 2 OSRM istemci ve 4 Streamlit arayüz testi.
- Hazır OSRM sonucunu açma testi ağ çağrısını engelleyerek çalıştırıldı; kayıtlı veriyle metrikler, rota, uyarı ve harita HTML'si üretildi.
- Notebook gerçek snapshot ile çalıştırıldı; stdout, yakınsama grafiği ve harita HTML çıktıları kaydedildi. Notebook biçimi nbformat ile doğrulandı.

Google yol mesafeleri şartı bu alternatifte karşılanmaz. Koordinatlar Google Places, mesafeler ve geometriler OSRM/OpenStreetMap kaynağıdır. Aynı matriste sağlayıcılar karıştırılmamıştır. Google modunun 109/210'da kota hatası verdiği gözlendi; bu alternatif o kalan yolları Google'dan almış gibi sunmaz.

Harita kullanıcı tarayıcısında görüntülenmiştir. Proje kaynakları ve notebook [GitHub deposuna](https://github.com/AlevBeril/aco_yol_optimizasyonu) yüklenmiştir. Harita altlıkları internet bağlantısı gerektirir.
