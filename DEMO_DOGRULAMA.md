# Demo Key sürümü doğrulaması — 4 Aralık 2026

## Geçen 16 test

Python 3.12, Streamlit 1.68.0, requests 2.34.2 ve pandas 3.1.2 ile kontrol edildi.

- **5 ACO testi:** yönlü maliyet, küçük problemde tüm permütasyonlarla optimum karşılaştırması, açık/kapalı tur bütünlüğü, tekrarlanabilirlik, yakınsama ve geçersiz girdiler.
- **8 Demo API testi:** 15 mekân için tam 210 computeRoutes çağrısı, yönlü matris ve geometri tekrar kullanımı, kota hatası sonrası anahtarsız dosyadan devam, 24 saatten eski önbelleğin yenilenmesi, geçersiz yol verisinin reddi, HTTP 429'da durma ve tekrar eden mekânların reddi.
- **3 Streamlit testi:** anahtarsız açılış, test matrisiyle kullanıcı onayı sonrası optimizasyon ve sonuçlar, gizli Demo Key girişiyle veri alma düğmesinin etkinleşmesi.

API testleri taklit yanıt kullanır; gerçek ağ erişimi kanıtı değildir. Google haritasının tarayıcıda canlı yüklenmesi bu testler kapsamında değildir.

## Ek paket kontrolleri

Python ve notebook kod hücrelerinin sözdizimi kontrol edilir. Notebook Google çağrıları kapalı olarak çalıştırılır; biçimi nbformat ile doğrulanır. Teslim ZIP'i açılabilirlik ve dosya listesi bakımından kontrol edilir. Kaynaklar gerçek Google anahtarı içermez; `.cache_google/` ve `__pycache__/` ZIP'e dahil edilmez.

## Google Demo akışı ve mevcut sonuç

1. Aynı Maps Demo Key'i Streamlit'in sol tarafındaki gizli girişe yazmak.
2. 15 mekânın gerçek Google eşleşmelerini kontrol etmek ve 210 yol çağrısını tamamlamak.
3. ACO'yu çalıştırıp mesafe, rota sırası, yakınsama ve günlük süreyi incelemek.
4. Gerçek Google haritasını göstermek; notebook'u kendi anahtarıyla çalıştırmak.
5. Kaynaklar ve notebook: https://github.com/AlevBeril/aco_yol_optimizasyonu

Kullanıcının gerçek anahtarıyla 15 Places eşleşmesi ve 109 yol yanıtı alındı; Google yol çağrıları 429 kota sınırında durdu. Günlük demo kotasının tüm matrise yetmesi garanti değildir. Kota 24 saatlik önbellek süresi içinde tamamlamaya izin vermiyorsa uygun Google erişimi gerekir. Kaydedilmiş tam çalışma OSRM yol matrisiyle üretilmiştir; sonuçlar ALTERNATIF_DOGRULAMA.md dosyasında açıklanır.

Sıfır mesafeli kenarlar, toplamı sıfır olan tur ve sıfır değerleri çıkarılmış Proto3 yol yanıtları için iki ek regresyon testi geçti. Canlı çalıştırmada 15 Places eşleşmesi ve 32 başarılı rota bulunduğu kullanıcı önbelleğinden doğrulandı; Google çağrıları daha sonra 109/210 yol düzeyinde kota sınırına ulaştı.
