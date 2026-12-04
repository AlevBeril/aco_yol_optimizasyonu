# Senaryo 6 sunum ve kod çalışma notları

Alev Beril Çetin — 2412721006

## Beş dakikalık anlatım

1. **Problem:** İstanbul'daki 15 tarihi mekânı bir günde en kısa araçla yol mesafesiyle sıralamak. Varsayılan başlangıç Ayasofya; kapalı turda aynı yere dönülür.
2. **Veri:** Places API ad, adres, Place ID ve koordinatları verir. Demo Key ile desteklenen computeRoutes her farklı yönlü çift için çağrılır. 210 yol mesafesiyle 15×15 matris kurulur; köşegen sıfırdır. Kuş uçuşu uzaklık kullanılmaz. Tek yönler korunur.
3. **ACO:** Her karınca bütün mekânlara birer kez uğrar. Seçimde feromon ve mesafenin tersi birlikte kullanılır. Feromon buharlaşır; kısa turlar kenarlara daha çok feromon bırakır.
4. **Sonuç:** Geçerli ziyaret sırası, km toplamı, iterasyon grafiği ve gerçek yol geometrisi gösterilir. ACO sonucunu yakın komşu referansıyla karşılaştırın. Sonuç alınmadan sayı söylemeyin.
5. **Sınırlar:** Küresel optimum garantisi yoktur. Trafik ve açılış saatleri modellenmez. Bir günlük uygunluk ziyaret sürelerine bağlıdır.

## Kodda göstereceğiniz yerler

- `src/locations.py`: Neden 15 yer ve neden tarihî yarımada?
- `GoogleClient.places`: API'den gerçek koordinat alma ve tekrarlayan eşleşme kontrolü.
- `GoogleClient.matrix`: 210 ayrı computeRoutes yanıtını yönlü matrise yerleştirme; metreyi kilometreye çevirme; geometriyi aynı yanıttan alma.
- `solve`: Karınca döngüsü, ziyaret edilmemiş adaylar, olasılıklı seçim, buharlaşma ve feromon güncellemesi.
- `length`: Mesafe toplamına kapalı tur dönüş kenarının dahil edilmesi.
- `app.py`: Parametre girişleri, oturumda sonuç saklama, çizgi grafik ve harita.

## Sık sorular

**Neden tüm permütasyonlar denenmiyor?** 15 nokta için olası sıralamalar hızla büyür. ACO iyi çözümler arayan sezgisel bir yöntemdir; yalnızca küçük test matrisinde tüm permütasyonlarla doğrulama yapılır.

**α ve β ne yapar?** α arttıkça geçmiş feromona, β arttıkça yakın düğümlere yönelim artar. Aşırı değerler aramayı daraltabilir.

**Buharlaşma neden var?** Eski kararların etkisini azaltıp başka rotaların araştırılmasına alan açar.

**Grafik neden yükselmiyor?** `best_km`, şimdiye kadar bulunan en iyi çözümdür. İterasyonun kendi en iyisi farklı bir seridir ve dalgalanabilir.

**Gidiş ve dönüş neden farklı?** Tek yönler ve araç erişimi yol mesafesini yönlü yapar. Feromon güncellemesi de bu nedenle ters kenara kopyalanmaz.

**Aynı tohum her zaman aynı sonucu verir mi?** Yalnızca matris ve bütün parametreler aynıysa. Google yol verisi zaman içinde değişebilir.

**Neden bazı mekânlar çok yakın olsa da sürüş mesafesi uzun?** Araç yol ağı, yaya bölgeleri ve tek yön düzeni nedeniyle. Model, servis aracı için yol maliyetini kullanır; yürüme turu değildir.

## Sunumdan önce

Kendi anahtarlarınızla uygulamayı açın, her Google eşleşmesini kontrol edin, testleri çalıştırın, iki farklı β ve buharlaşma değeriyle sonuçları karşılaştırın. Notebook'u baştan sona çalıştırın. Açık ve kapalı turun dönüş farkını gösterin. GitHub bağlantısının açıldığını, `.gitignore` dosyasını ve anahtarların depoda olmadığını kontrol edin.

## Demo anahtarı neden kullanılıyor?

Demo anahtarı computeRouteMatrix desteklemediği için mesafeler computeRoutes ile tek tek alınır. Google modu 15 ayrı mekân için Google yol verisi kullanır. Kaydedilmiş sonuç ise kota nedeniyle tam OSRM yol matrisiyle hesaplanmıştır. Kota aşılmaz; eksik matrisle sonuç üretilmez. Tamamlanan yanıtlar 24 saatlik önbellekle yeniden kullanılabilir. Harita aynı geometrileri kullanır; ek Routes isteği gerektirmez.
