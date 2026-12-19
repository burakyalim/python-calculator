<p align="center">
  <img width="68" src="./assets/luna.png" alt="">
</p>

<h1 align="center">Luna Calculator</h1>
<p align="center">v1.7.0 · Bilimsel hesap makinesi ve elektronik araçları · 10 dil · Çevrimdışı</p>

<p align="center">
  <a href="https://github.com/burakyalim/python-calculator/releases/latest/download/Luna.Calculator.exe"><img src="assets/indir-windows.svg" width="300" height="52" alt="Luna Calculator’ı Windows x64 için indir (.exe)"></a>
</p>
<p align="center">
  Başlamak için <code>Luna.Calculator.exe</code> dosyasına çift tıklayın. Kurulum veya Python gerekmez.<br>
  <a href="https://github.com/burakyalim/python-calculator/releases/latest">Sürüm notları ve SHA-256</a> · <a href="README.md">English</a>
</p>

## Proje hakkında

Luna Calculator, öğrencilerin ve mühendislerin devre hesapları yaparken, ölçüm alırken ve sonuçları kaydederken kullandığı on üç aracı tek pencerede toplar. İnternet bağlantısı olmadan çalışır, notlarınızı ve işlem geçmişinizi bilgisayarınızda saklar, dil tercihinizi hatırlar.

Elektronik bölümünde devrenizin değerlerini girin ve sonuçları şemayla birlikte inceleyin. Kronometreyi başlatıp ölçümünüzü yapın ve sonucu Not Defteri’ne yazın. Araçlar arasında geçiş yaparken kronometre çalışmaya devam eder. Elektronik bölümüne döndüğünüzde girdiğiniz değerler yerinde kalır.

![Bilimsel hesap makinesi, tuş takımı ve işlem geçmişi](assets/turkish.png)

## v1.7.0 ile gelen yenilik · Bobin renk kodları

`Ctrl+Shift+B` ile **Bobin renkleri** aracını açın. **Renk → Değer** sekmesinde gördüğünüz bant sayısını seçip renkleri soldan sağa girin. Çizimdeki bir banda tıklayarak rengini değiştirebilirsiniz. **Sarı → mor → siyah → gümüş** dizilimi **47 µH ±%10** verir. İlk iki bant 47 sayısını oluşturur. Siyah bant 1 ile çarpmayı, gümüş bant toleransı belirtir. Endüktans aralığı **42,3–51,7 µH** olur.

![Sarı, mor, siyah ve gümüş bantlı bobinin 47 µH değeri ve ±%10 tolerans aralığı](assets/coil-tr.png)

[**Değer → Renk**](assets/coil-reverse-tr.png) sekmesine `4,7 µH` yapıştırın ve **±%5** toleransı seçin. Renk sırası **sarı → mor → altın → altın** olur. İlk altın bant 0,1 çarpanını, ikinci altın bant toleransı gösterir. **Renkleri kopyala** düğmesiyle renk adlarını sırasıyla panoya aktarabilir veya ilk sekmeye dönüp bantları düzenleyebilirsiniz.

| Soldan sağa bantlar | Endüktans | Tolerans |
| --- | --- | --- |
| Sarı · Mor · Gri · Kırmızı | 4,7 nH | ±%2 |
| Sarı · Mor · Altın · Altın | 4,7 µH | ±%5 |
| Sarı · Mor · Siyah · Gümüş | 47 µH | ±%10 |
| Kahverengi · Siyah · Kırmızı | 1 mH | ±%20 |

- Değeri nH, µH, mH veya H cinsinden girin. `uH` ile yazılmış değerleri de yapıştırabilirsiniz. Luna iki anlamlı rakam kullanır ve yuvarlama gerektiren değerlerde uyarı gösterir.
- Hesaplamada [IEC 61605:2016, Tablo 1](https://cdn.standards.iteh.ai/samples/23059/cc6ac4c85f4a4981a4409dbc8529f3ed/IEC-61605-2016.pdf#page=8) esas alınır. Çarpan µH cinsinden uygulanır. Dördüncü bant ±%1 için kahverengi, ±%2 için kırmızı, ±%5 için altın, ±%10 için gümüştür. ±%20 toleransta dördüncü bant yoktur. Beş bantlı askerî tipler gibi farklı işaretleme sistemleri için üreticinin teknik belgesine bakın.

## SMD bobin kodları

`Ctrl+Shift+L` ile **SMD bobin** aracını açın. **Kod → Endüktans** sekmesine `4R7M` girin. R harfi µH cinsinden ondalık ayırıcıyı, M ise ±%20 toleransı belirtir. Luna **4,7 µH** değerini, **3,76–5,64 µH** aralığını ve nH ile mH karşılıklarını gösterir.

![4R7M kodlu SMD bobinin 4,7 µH değerini ve tolerans aralığını gösteren hesaplayıcı](assets/inductor-tr.png)

[**Endüktans → Kod**](assets/inductor-reverse-tr.png) sekmesine `1 mH` yapıştırın veya sayıyı girip nH, µH, mH ya da H birimini seçin. Tolerans alanını boş bıraktığınızda **Otomatik** mod `102` kodunu verir. **Kodu kopyala** düğmesiyle sonucu panoya aktarın. `4,7 uH` biçiminde de değer yapıştırabilirsiniz. Bir biçim değeri tam olarak gösteremiyorsa o seçenekte çizgi görünür.

| Endüktans | IEC 61605 | 3 rakam · nH |
| --- | --- | --- |
| 4,7 nH | `4N7` | — |
| 470 nH | `R47` | `471` |
| 4,7 µH | `4R7` | `472` |
| 10 µH | `100` | `103` |
| 1 mH | `102` | `105` |

**Yalnızca rakamlardan oluşan kodlarda birimi kontrol edin.** Varsayılan olarak [TDK’nin de kullandığı µH gösteriminde](https://product.tdk.com/en/contact/faq/inductors-0032.html) `101` kodu **100 µH** verir. Üretici [Coilcraft XEL5020 serisinde](https://www.coilcraft.com/getmedia/5505eaf5-0c9e-4205-826a-cb85c1c811fe/xel5020.pdf#page=1) olduğu gibi nH kullanıyorsa **Kod birimi** alanında **nH** seçin. Aynı kod bu durumda **100 nH** verir.

[IEC işaretleme tablosunda](https://cdn.standards.iteh.ai/samples/18109/6b4ff1e3639e4337bc73910f4c378e6f/IEC-62674-1-2012.pdf#page=10) N harfi nH, R harfi µH birimini gösterir. İsteğe bağlı dördüncü karakter yüzde toleransı belirtir. Luna F, G, H, J, K, L, M ve N harflerini destekler. Tolerans harfi yoksa uygulama bir tolerans değeri varsaymaz.

## SMD kapasitör kodları

`Ctrl+Shift+C` ile **SMD kapasitör** aracını açın. **Koddan kapasiteye** sekmesine `104K` yazın. `104` kodu **100 nF**, K harfi ise **±%10** tolerans anlamına gelir. Kapasitans aralığı **90–110 nF** olur. Ekranda pF, nF ve µF karşılıklarını birlikte görebilirsiniz. **Sonucu kopyala** düğmesi değeri, varsa toleransı ve aralığı panoya aktarır.

![104K kodlu SMD kapasitörün 100 nF nominal değeri ve 90–110 nF aralığı](assets/capacitor-tr.png)

[**Kapasiteden koda**](assets/capacitor-reverse-tr.png) sekmesine `4,7 nF` yapıştırın veya sayıyı girip birimi seçin. Luna `472` ve kısa MLCC kodu `S3` seçeneklerini gösterir. Çizimde görmek istediğiniz koda tıklayıp **Kodu kopyala** düğmesini kullanın. pF, nF, µF, uF, mF ve F birimleriyle değer yapıştırabilirsiniz. Luna yalnızca değeri tam olarak karşılayan kodları önerir.

| Kapasitans | Sayısal veya R kodu | KEMET MLCC |
| --- | --- | --- |
| 4,7 pF | `4R7` | `S0` |
| 4,7 nF | `472` | `S3` |
| 100 nF | `104` | `A5` |
| 2,2 µF | `225` | `J6` |

- **Sayısal kodlar** [üç haneli pF gösterimini](https://product.tdk.com/system/files/dam/doc/product/capacitor/ceramic/mlcc/catalog/mlcc_automotive_serial_en.pdf#page=4) kullanır. R harfi ondalık ayırıcıdır. Luna [son rakamı 8 ve 9 olan kodlarda](https://www.jameco.com/Jameco/conversion-calculators/capacitance-conversion-calculator.html) sırasıyla ×0,01 ve ×0,1 çarpanlarını kullanır. İsteğe bağlı F, G, J, K ve M harfleri sırasıyla ±%1, ±%2, ±%5, ±%10 ve ±%20 tolerans belirtir.
- **Kısa MLCC kodları** [KEMET işaretleme tablosuna](https://content.kemet.com/datasheets/KEM_C1095_MIL-PRF-32535.pdf#page=11) göre okunur. Büyük ve küçük harfler farklı değerler verir. `A5` ve `KA5` 100 nF, `a5` ise 250 nF demektir. Bu biçim için toleransı **—** olarak bırakın. Luna belirtilmeyen toleransı tahmin etmez ve seçtiğiniz toleransı korur.
- Farklı işaretleme sistemleri için üreticinin teknik belgesine bakın. İşaretsiz bir kapasitörün değerini kartın parça listesinden veya ölçümle belirleyebilirsiniz. Ekrandaki çizim kodu örnek olarak gösterir.

## SMD direnç kodları

`Ctrl+0` ile **SMD direnç** aracını açın. **Koddan değere** sekmesine direncin üzerinde yazan kodu girin. Örneğin `103` kodunda ilk iki rakam 10 sayısını, son rakam ise 10³ çarpanını verir. Sonuç **10 kΩ** olur. Aynı direncin farklı biçimlerde nasıl gösterildiğini görmek için eşdeğer kodlardan birine tıklayın.

![103 kodlu SMD direncin 10 kΩ değeri ve eşdeğer 1002 ve 01C kodları](assets/smd-tr.png)

[**Değerden koda**](assets/smd-reverse-tr.png) sekmesine `47,5 kΩ` yapıştırın veya sayıyı girip birimi seçin. **EIA-96** biçimini seçtiğinizde çizimde `66C` kodu görünür. **Kodu kopyala** düğmesiyle bu kodu panoya alın. **Otomatik** mod sırasıyla 3 haneli, 4 haneli ve EIA-96 biçimlerini dener. Değeri tam olarak gösteremeyen biçimlerde çizgi görünür. Luna girdiğiniz değeri yuvarlamaz.

| Direnç | 3 haneli | 4 haneli | EIA-96 |
| --- | --- | --- | --- |
| 0 Ω | `000` | `0000` | — |
| 4,7 Ω | `4R7` | `4R70` | — |
| 10 kΩ | `103` | `1002` | `01C` |
| 47,5 kΩ | — | `4752` | `66C` |

Ondalık ayırıcı olarak virgül veya nokta kullanabilirsiniz. Sayıları binlik ayırıcı olmadan girin. `4R7` kodunda `R` ondalık ayırıcıdır. İki rakamdan sonra gelen `R`, `S` ve `H` harflerini Luna sırasıyla ×0,01, ×0,1 ve ×10 olarak yorumlar. [Çarpanlar üreticiye göre değişebildiği](https://www.ttelectronics.com/TTElectronics/media/ProductFiles/Application-Note/TN004-Methods-for-Marking-Values-on-Resistors.pdf#page=2) için bu kodlarda uyarı görürsünüz. Sonucu üreticinin teknik belgesinden doğrulayın.

## Direnç renk bantları

### Direnç değerinden renk koduna

`Ctrl+9` ile **Direnç renkleri** aracını açıp **Değerden renge** sekmesini seçin. Direnç değerini girin, birimi ve toleransı seçin. Numaralandırılmış bantları çizimde soldan sağa okuyabilirsiniz. Dilerseniz `47,5 kΩ` gibi bir değeri birimiyle birlikte yapıştırın.

![47,5 kΩ ve ±%1 tolerans için beş renk bandını gösteren Luna Calculator ekranı](assets/reverse-tr.png)

**47,5 kΩ ve ±%1 toleransı deneyin.** Otomatik mod beş bant seçer. Renk sırası **sarı → mor → yeşil → kırmızı → kahverengi** olur. İlk üç bant 475 sayısını verir. Kırmızı bant 100 ile çarpmayı, kahverengi bant ±%1 toleransı gösterir. Hesaplanan aralık **47,025–47,975 kΩ** olur.

- **Otomatik** mod, değeri tam olarak gösterebilen en az sayıda bandı kullanır. Bu örnekte dört bant seçerseniz Luna beş banda geçmeyi önerir. Girdiğiniz değeri yuvarlamaz.
- Bant sayısını 3, 4, 5 veya 6 olarak elle seçebilirsiniz. Üç bantta tolerans ±%20 olarak sabitlenir. Altı bantta sıcaklık katsayısını da seçin.
- **Renkleri kopyala** düğmesi, renk adlarını bant sırasına göre kopyalar. Oluşturulan bantları düzenlemek için **Renkten değere** sekmesine geçin veya çizimdeki bir banda tıklayın.

### Direnç üzerindeki renkleri okuma

**Renkten değere** sekmesinde bant sayısını seçin ve renkleri soldan sağa girin. Çizimdeki bir banda tıklayarak o bandın renk menüsünü açabilirsiniz. Her seçimde direnç çizimi, formül ve sonuçlar birlikte güncellenir.

![Sarı, mor, kırmızı ve altın bantlı direnç ile tolerans aralığı](assets/resistor-tr.png)

**Dört bantlı örneği deneyin.** Sarı ve mor bantlar 4 ve 7 rakamlarını verir. Kırmızı bant 47’yi 100 ile çarpar. Altın bant ±%5 toleransı gösterir. Sonuç **4,7 kΩ ±%5** olur. Direnç değeri **4,465 ile 4,935 kΩ** arasındadır.

- Üç bantlı dirençlerde tolerans ±%20 kabul edilir. Beş ve altı bantlı dirençlerde ilk üç bant anlamlı rakamları verir. Altıncı bant sıcaklık katsayısını ppm/K cinsinden gösterir.
- **Sonucu kopyala** düğmesiyle direnç değerini, toleransı ve aralığı notlarınıza aktarabilirsiniz. Uygulama her bant sayısı için renklerinizi ayrı hatırlar. Sıfırlama oku seçili bant sayısının örneğini geri getirir.
- Renklerin anlamları [IEC 60062:2016, Tablo 1](https://cdn.standards.iteh.ai/samples/20940/b5fb592a1a1749c79f33e4d987f7fefb/IEC-60062-2016.pdf#page=11) esas alınarak belirlenmiştir. Standart dışı işaretler için üreticinin teknik belgesine bakın.

## Dil seçimi

İlk açılışta arayüz İngilizcedir. Üst çubuktaki dünya simgesinden dil seçin. Seçiminiz anında uygulanır ve sonraki açılışlar için kaydedilir. Çalışan sayaçlar ve açık notlar korunur.

İngilizce, Türkçe, Arapça, Mandarin Çincesi (basitleştirilmiş yazı), Japonca, Hintçe, İspanyolca, Fransızca, Brezilya Portekizcesi ve Rusça arasından seçim yapabilirsiniz. [Arapça arayüzde](assets/arabic.png) menüler sağdan sola, matematik ifadeleri soldan sağa okunur.

## Araçlar

| Kısayol | Araç | İşlevler |
| --- | --- | --- |
| `Ctrl+1` | Bilimsel hesap makinesi | Derece ve radyan, trigonometrik işlevler, logaritma, üs, kök, faktöriyel, yüzde, bellek ve son 100 işlem |
| `Ctrl+2` | Birim dönüştürücü | 31 kategoride 247 birim, çift yönlü giriş ve aynı anda birden çok sonuç |
| `Ctrl+3` | Elektronik | Ohm yasası, güç, seri ve paralel dirençler, gerilim bölücü ve RC filtre için şemalı hesaplar |
| `Ctrl+4` | Zamanlayıcı | Saat, dakika ve saniye girişi, hazır süreler, süre ekleme ve hatırlatma metni |
| `Ctrl+5` | Kronometre | Saniyenin yüzde biri hassasiyetinde gösterim, tur süreleri ve tabloyu kopyalama |
| `Ctrl+6` | Alarm | Tek seferlik veya seçili günlerde tekrarlayan alarmlar ve 5 dakika erteleme |
| `Ctrl+7` | Dünya saati | 72 şehir, analog ve dijital saatler, yerel saat farkı ve yaz saati desteği |
| `Ctrl+8` | Not defteri | Otomatik kayıt, arama, birden çok not, metin içe ve dışa aktarma |
| `Ctrl+9` | Direnç renkleri | Değerden renge ve renkten değere dönüşüm, etkileşimli çizim, tolerans aralığı ve sıcaklık katsayısı |
| `Ctrl+0` | SMD direnç | Koddan direnç değerini ve değerden 3 haneli, 4 haneli ve EIA-96 biçimindeki eşdeğer kodları bulma |
| `Ctrl+Shift+C` | SMD kapasitör | Kod ve kapasitans arasında çift yönlü dönüşüm, birim karşılaştırması ve tolerans aralığı |
| `Ctrl+Shift+L` | SMD bobin | Kod ve endüktans arasında çift yönlü dönüşüm, sayısal kod birimi seçimi ve tolerans aralığı |
| `Ctrl+Shift+B` | Bobin renkleri | Bantlardan endüktans ve tolerans hesaplama, değer ve toleranstan renk bantlarını oluşturma |

<p align="center">
  <img width="49%" src="assets/electronics.png" alt="Ohm yasası ve güç hesabı">
  <img width="49%" src="assets/world.png" alt="Dört şehrin yerel saatleri">
</p>

## Windows'ta kaynak koddan çalıştırma

Python 3.11 ile test edildi. Kaynak kodu indirdikten sonra proje klasöründe PowerShell açın ve şu komutları çalıştırın.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### Tek dosyalık Windows uygulaması

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe build.py
```

Derleme tamamlanınca `dist\Luna Calculator.exe` dosyasını çift tıklayın. Bu dosya Python kurulu olmayan bir bilgisayarda da çalıştırılabilir.

## Kullanım ipuçları

- Matematiksel ifadeleri klavyeden girin. Ondalık ayırıcı olarak virgül veya nokta kullanabilirsiniz. `Enter` işlemi kaydeder, `Esc` girişi temizler. Bir geçmiş kaydına tıklayarak ifadeyi tekrar düzenleyin.
- `DEG` modunda `sin(30) + cos(60)` sonucu 1 olur. `RAD` modunda `sin(pi/2)` aynı sonucu verir. `2nd` düğmesi ters trigonometrik işlevleri ve ikinci tuş takımını açar.
- `200 + 10%` sonucu 220, `200 × 10%` sonucu 20 olur. Kalanı bulmak için `17 mod 5` yazın. `Ans` son sonucu, `M` bellek değerini kullanır.
- Elektronik bölümünde bir değeri veya birimi değiştirdiğinizde sonuçlar güncellenir. Hesaplar ideal devre elemanlarını esas alır.
- Not defterinde `Ctrl+N` yeni not oluşturur, `Ctrl+F` aramayı açar ve `Ctrl+S` değişiklikleri kaydeder.

**Alarmlar ve zamanlayıcı için uygulamayı açık tutun.** Pencereyi küçültebilirsiniz. Uygulama bilgisayarı uykudan uyandırmaz. Üstteki hoparlör düğmesi bildirim sesini açıp kapatır. Sesin duyulması işletim sisteminin ses ayarlarına da bağlıdır.

## Yerel kayıtlar

Windows'ta notlar `%LOCALAPPDATA%\Luna Calculator\notes.json` dosyasında tutulur. Dil tercihi, işlem geçmişi, bellek, direnç ve bobin bantları, SMD ayarları, alarm ayarları ve şehirler aynı klasördeki `preferences.json` dosyasına kaydedilir. Dosyalar düz metindir. Luna Calculator bu verileri bir sunucuya göndermez.

Eski Luma sürümünü kullandıysanız, yeni uygulama ilk açılışta eski klasördeki notlarınızı ve ayarlarınızı kopyalar. Özgün dosyalar yerinde kalır.

## Testler

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

İlk komut matematik, birim dönüşümü, devre hesapları, zaman araçları ve arayüz testlerini çalıştırır. İkinci komut geçici bir veri klasörüyle on üç sayfayı on dilde açar. SMD kodları ile direnç ve bobin renk bantları için her iki yöndeki dönüşümleri ve örnek bir hesaplamayı doğrular.
