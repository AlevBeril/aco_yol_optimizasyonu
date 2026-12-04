# Acil teslim alternatifi — OSRM yol verisi

**Önce `TESLIM_NOTU.md` dosyasını okuyun.** Google Places koordinatlarıyla alınan gerçek OSRM matrisi, ACO sonucu ve yol haritası `data/` klasöründe hazırdır. Uygulamadaki **Hazır OSRM sonucunu aç** düğmesi bunları yükler. Bu alternatifte yol mesafeleri Google kaynağından değildir; ödevdeki Google yol mesafesi şartı tam karşılanmaz. Notebook bu kaynak ayrımını ilk hücrelerde açıklar. GitHub yüklemesi hâlâ yapılmalıdır.

Aşağıda aynı projenin korunmuş Google Demo Key akışı ve genel kurulumu anlatılır. Kota yenilendiğinde Google moduna dönülebilir.

# İstanbul tarihi mekânları — Maps Demo Key ile ACO

**Alev Beril Çetin — 2412721006 — Senaryo 6**

Hedef repo: https://github.com/AlevBeril/aco_yol_optimizasyonu
Bu adres planlanan depodur; GitHub yüklemesi henüz yapılmadı.

İstanbul'da 15 tarihi mekânın araçla ziyaret sırası Google Maps yol mesafeleri ve Python ile yazılmış Karınca Kolonisi Algoritması (Ant System) kullanılarak optimize edilir. Streamlit arayüzü, açıklamalı notebook, gerçek yol haritası ve iterasyon grafiği içerir. Hazır ACO çözücüsü kullanılmaz.

## Demo anahtarıyla çalışan yöntem

Bu sürüm **Maps Demo Key** içindir. Google'ın desteklediği Places API (New) Text Search, Routes `computeRoutes` ve Maps JavaScript API kullanılır. Desteklenmeyen `computeRouteMatrix`, eski Distance Matrix ve Geocoding v3 çağrıları yapılmaz.

1. 15 Places sorgusuyla gerçek ad, adres, Place ID, enlem ve boylam alınır.
2. Her farklı sıralı mekân çifti için ayrı `computeRoutes` isteği yapılır. 15 × 14 = **210 yönlü araç rotası** elde edilir. Köşegen sıfırdır. Gidiş ve dönüş eşitlenmez.
3. Her yanıtın mesafesi (metreden kilometreye), süresi ve yol geometrisi birlikte saklanır.
4. ACO bu gerçek matrisi kullanır. Harita da aynı kenar geometrilerini çizer; ek Routes isteği gerektirmez.

İlk tam çalıştırma 15 Places + 210 Routes çağrısı gerektirir. Günlük demo kotalarını Google belirler ve değiştirebilir. Tam veri alımının tek günlük kotaya sığacağı garanti edilmez. Kota dolarsa veri uydurulmaz veya başka anahtarlarla kota aşılmaya çalışılmaz; uygulama hata gösterip durur. Bir süre sonra veya kota yenilendiğinde aynı düğmeyle devam edilebilir. İlerleme dosyasındaki **24 saatten eski girdiler yeniden alınır**; dolayısıyla çok düşük bir günlük kotayla tüm matris tamamlanamayabilir. Böyle bir durumda hocadan uygun Google erişimi istenmelidir.

Demo anahtarı prototipleme/deneme içindir. Ödeme hesabı eklenmemiş Demo Key'in günlük kotası dolduğunda Google ertesi güne kadar kullanımı durdurur. Sonradan ücretli hesaba geçerseniz o hesabın koşulları geçerli olur. Bu uygulama kendi başına ücretli hesap açmaz.

## Mekânlar

Ayasofya, Sultanahmet Camii, Topkapı Sarayı, Yerebatan Sarnıcı, İstanbul Arkeoloji Müzeleri, Aya İrini, Türk ve İslam Eserleri Müzesi (İbrahim Paşa Sarayı), Theodosius Dikilitaşı, Küçük Ayasofya Camii, Sokullu Mehmet Paşa Camii (Kadırga), Çemberlitaş Sütunu, Kapalıçarşı, Beyazıt Camii, Süleymaniye Camii ve Yeni Cami (Eminönü).

Sorgular `src/locations.py` içindedir. Google'ın ilk eşleşmesi kullanıcı tarafından kontrol edilir. Tekrar eden Place ID ve İstanbul dışı sonuçlar reddedilir. Hatalı eşleşmede sorguyu düzeltin; eski sorgunun önbelleği yeni sorgu için kullanılmaz.

## Kurulum ve çalıştırma — Windows

Python 3.11 veya üzerini kurun. ZIP'i açın, `app.py` bulunan klasörde PowerShell terminali açın:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Tarayıcıda genellikle `http://localhost:8501` açılır. **Sol taraftaki gizli anahtar alanına Maps Demo Key'i yapıştırın.** İkinci anahtar veya ödeme ekranına gitmeniz gerekmez. Önceki sürümdeki iki anahtar talimatını uygulamayın. `BASLAT.ps1` aynı kurulumu ve başlatmayı kolaylaştırır; betik çalıştırma engeli varsa yukarıdaki üç komutu kullanın.

Anahtarı uygulama alanına girmeniz onu kaynak dosyasına veya indirilen JSON/CSV'ye yazmaz. Google haritası oluşturulurken anahtar gerekli olduğu için tarayıcıya aktarılır. Anahtarı herkese açık şekilde yayımlamayın.

İsteğe bağlı olarak süreç ortamında `GOOGLE_MAPS_DEMO_KEY` tanımlanabilir; kod `.env` ve Streamlit secrets okumayı da destekler. Ödev uyarısına uygun olarak örnek dosyalar boştur; gerçek anahtar kaynak dosyalara yazılmamalıdır. Gizli giriş ile ortam tanımlamak için:

```powershell
$demoSecret = Read-Host 'Maps Demo Key' -AsSecureString
$env:GOOGLE_MAPS_DEMO_KEY = [System.Net.NetworkCredential]::new('', $demoSecret).Password
.\.venv\Scripts\python.exe -m streamlit run app.py
Remove-Item Env:GOOGLE_MAPS_DEMO_KEY
```

## Uygulama adımları

1. Anahtarı sol alana girin ve **Google’dan mekânları ve mesafe matrisini al** düğmesine basın. İlerleme çubuğu 210 yolu gösterir. İlk veri alımı birkaç dakika sürebilir.
2. Gelen 15 mekânın ad, adres ve koordinatlarını kontrol edip onay kutusunu işaretleyin.
3. Başlangıç, açık/kapalı tur, karınca sayısı, iterasyon sayısı, α, β, buharlaşma, Q ve tohum değerlerini seçin. **ACO algoritmasını başlat** düğmesine basın.
4. Rota sırasını, toplam km'yi, yakın komşu referansını ve iterasyon grafiğini inceleyin. Parametre değişikliği için ACO'yu yeniden çalıştırın; Google verilerini yeniden almanız gerekmez.
5. **Rotayı Google haritasında göster** düğmesine basın. Bu düğme matristeki hazır geometrileri kullanır. Harita yüklemesi Maps JavaScript API kotasına tabidir.
6. Ziyaret ve mola sürelerini ayarlayın; günlük süre sınırını değerlendirin. JSON/CSV'yi yerel olarak indirebilirsiniz. Google verilerini açık depoya koymadan kullanım koşullarını kontrol edin.

Başarılı API yanıtları, anahtar içermeyen `.cache_google/progress.json` dosyasına kaydedilir. Aynı klasörde yeniden açınca 24 saatlik geçerli yanıtlar kullanılabilir. Önbellek dosyasını silmek sonraki veri alımında çağrıların yeniden yapılmasına yol açar. Bu klasör GitHub'a ve teslim ZIP'ine dahil edilmez. Ortak bir bilgisayarda işiniz bitince yerel verileri temizleyin.

## Matematiksel model ve ACO

`d[i][j]`, i'den j'ye Google'ın DRIVE ve TRAFFIC_UNAWARE ayarıyla bulduğu yolun km uzunluğudur. Amaç ziyaret sırasındaki yönlü kenar mesafelerinin toplamını küçültmektir. Kapalı turda dönüş eklenir. Açık turda başlangıç sabit, bitiş serbesttir. Harita ve maliyet aynı seçilen yol geometrilerine dayanır.

Seçilmemiş adayın ağırlığı `tau(i,j)^alpha × (1/d(i,j))^beta`; seçilme olasılığı bu ağırlığın adayların toplam ağırlığına oranıdır. Kod taşmayı önlemek için log uzayını kullanır. Her iterasyonda feromonlar `(1-rho)` ile azaltılır; her karınca geçtiği yönlü kenara `Q/L` ekler. Ters kenara otomatik güncelleme yapılmaz. Feromon alt sınırı `1e-12`'dir.

Başlangıç en iyi çözümü yakın komşudur. Raporlanan en iyi çözüm bu referanstan kötüleşmez; her çalıştırmada iyileşme garantisi yoktur. Aynı matris, tohum ve parametreler aynı sonucu üretir. Varsayılanlar: 40 karınca, 150 iterasyon, α=1, β=3, ρ=0.4, Q=100, seed=6. Karmaşıklık yaklaşık `O(iterasyon × karınca × n²)` ve bellek `O(n²)`'dir.

ACO sezgisel bir yöntemdir; **küresel en kısa rota kanıtı sunmaz**. Trafiksiz sürüş süresi yalnızca raporlamadır; optimize edilen amaç mesafedir. Varsayılan mekân başına 20 dakika, hızlı tanıtım/dışarıdan görme varsayımıdır. Açılış saatleri, sıra, park, yürüme ve güncel trafik dahil değildir. Araçla yol, yaya alanındaki binanın kapısına otobüs erişimini garanti etmez. Tam müze gezisinin bir güne sığdığı iddia edilmez.

## Notebook ve testler

```powershell
.\.venv\Scripts\python.exe -m jupyterlab
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Notebook'u proje kökünden açın. İlk Markdown hücresinde öğrenci bilgileri ve hedef GitHub bağlantısı bulunur. `RUN_GOOGLE = True` yapın; gizli anahtar isteminde Demo Key'i girin. Gerçek mekânları kontrol ettikten sonra `CONFIRMED_PLACES = True` yapıp hücreleri sırayla çalıştırın. Harita için `DRAW_MAP = True` seçilir. Notebook harita HTML çıktısı anahtarı içerebilir; **GitHub'a yüklemeden önce tüm hücre çıktılarını temizleyin**. Notebook ortamı JavaScript haritasını engellerse Streamlit kullanın.

Algoritma testleri küçük sentetik yönlü matriste tam arama ile optimumu karşılaştırır. Demo istemci testleri 210 ayrı yol, yönlü matris, geometri tekrar kullanımı, kota sonrası devam, önbellek süresi ve hatalı yanıtları kontrol eder. Arayüz testleri gerçek ağ çağrısı yapmaz. Ayrıntılar `DEMO_DOGRULAMA.md` içindedir.

## Dosyalar

| Dosya | İşlev |
|---|---|
| app.py | Streamlit arayüzü ve tek Demo Key girişi |
| aco_yol_optimizasyonu.ipynb | Açıklamalı teslim notebook'u |
| src/aco.py | Özgün Ant System |
| src/demo_api.py | Desteklenen Google hizmetleri, matris ve önbellek |
| src/locations.py | 15 mekân sorgusu |
| src/map_view.py | Google haritasında gerçek yol çizgileri |
| tests/ | Algoritma, Demo API ve arayüz testleri |
| SUNUM_NOTLARI.md | Kod anlatımı ve sunum hazırlığı |
| .gitignore | Anahtarların, önbelleğin ve figure/ klasörünün korunması |

## GitHub teslimi

AlevBeril hesabında `aco_yol_optimizasyonu` adlı boş depo oluşturun. ZIP'i tek dosya olarak yüklemek yerine açılmış kaynakları yükleyin. `.gitignore` dosyasının repoda bulunduğunu kontrol edin. Anahtarları, `.env`, `.streamlit/secrets.toml`, `.cache_google/`, `figure/` ve anahtar içeren notebook çıktısını yüklemeyin.

Git kullanıyorsanız, boş depo ve bu proje klasörü için:

```powershell
git init
git add .
git status --short
# Listede gizli dosya veya gerçek anahtar olmadığını kontrol edin.
git commit -m "Senaryo 6 Demo Key destekli İstanbul ACO"
git branch -M main
git remote add origin https://github.com/AlevBeril/aco_yol_optimizasyonu.git
git push -u origin main
```

Gerçek repo adı farklıysa notebook'un ilk hücresindeki bağlantıyı güncelleyin. Gerçek Google sonuçlarıyla çalıştırmadan ödev tamamlanmış sayılmamalıdır. Bu paket kullanıcının anahtarıyla canlı olarak doğrulanmamıştır; hatalar ve günlük kotalar gerçek çalıştırmada görülebilir.

## Kaynaklar

- Demo Key desteklenen hizmetler ve kota: https://developers.google.com/maps/documentation/javascript/demo-key
- Routes desteği (Demo Key, computeRoutes): https://developers.google.com/maps/documentation/routes/quick-reference
- Places Text Search: https://developers.google.com/maps/documentation/places/web-service/text-search
- Routes yol yanıtı: https://developers.google.com/maps/documentation/routes/compute_route_directions
- Google Maps JavaScript: https://developers.google.com/maps/documentation/javascript
- Streamlit: https://docs.streamlit.io/

Proje yapay zekâ desteğiyle hazırlanmıştır. Teslimden önce kodu çalıştırıp anlamak, kendi inceleme ve düzenlemelerini yapmak ve dersin yapay zekâ kullanım kurallarına uymak gerekir.

## Sıfır mesafeli araç erişimi düzeltmesi

Farklı tarihi mekânlar Google tarafından aynı araç girişine bağlanabilir. Böyle bir yolun mesafesi/süresi sıfır olabilir; Proto3 yanıtında sıfır alanlar çıkarılabilir. Bu değerler geçerli kabul edilir. ACO yalnızca log ve bölme işlemlerinde 1e-9 sayısal alt sınırı kullanır; raporlanan gerçek mesafe sıfır olarak korunur. Pozitif mesafeli bir yolun geometrisi eksikse hesaplama durur. Hata mesajı etkilenen mekân çiftini gösterir.
