<p align="center">
  <img width="68" src="./assets/luna.png" alt="">
</p>

<h1 align="center">Luna Calculator</h1>
<p align="center">v1.3.0 · Bilimsel hesap makinesi ve elektronik araçları · 10 dil · Çevrimdışı</p>

<p align="center">
  <a href="https://github.com/burakyalim/python-calculator/releases/latest/download/Luna.Calculator.exe"><img src="assets/indir-windows.svg" width="300" height="52" alt="Luna Calculator’ı Windows x64 için indir (.exe)"></a>
</p>
<p align="center">
  Başlamak için <code>Luna.Calculator.exe</code> dosyasına çift tıklayın. Kurulum veya Python gerekmez.<br>
  <a href="https://github.com/burakyalim/python-calculator/releases/latest">Sürüm notları ve SHA-256</a> · <a href="README.md">English</a>
</p>

## Proje hakkında

Luna Calculator, öğrencilerin ve mühendislerin devre hesapları yaparken, ölçüm alırken ve sonuçları kaydederken kullandığı dokuz aracı tek pencerede toplar. İnternet bağlantısı olmadan çalışır, notlarınızı ve işlem geçmişinizi bilgisayarınızda saklar, dil tercihinizi hatırlar.

Elektronik bölümünde devrenizin değerlerini girin ve sonuçları şemayla birlikte inceleyin. Kronometreyi başlatıp ölçümünüzü yapın ve sonucu Not Defteri’ne yazın. Araçlar arasında geçiş yaparken kronometre çalışmaya devam eder. Elektronik bölümüne döndüğünüzde girdiğiniz değerler yerinde kalır.

![Bilimsel hesap makinesi, tuş takımı ve işlem geçmişi](assets/turkish.png)

## v1.3.0 ile gelen yenilik · Direnç değerinden renk koduna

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

Windows'ta notlar `%LOCALAPPDATA%\Luna Calculator\notes.json` dosyasında tutulur. Dil tercihi, işlem geçmişi, bellek, direnç renkleri ve değerleri, alarm ayarları ve şehirler aynı klasördeki `preferences.json` dosyasına kaydedilir. Dosyalar düz metindir. Luna Calculator bu verileri bir sunucuya göndermez.

Eski Luma sürümünü kullandıysanız, yeni uygulama ilk açılışta eski klasördeki notlarınızı ve ayarlarınızı kopyalar. Özgün dosyalar yerinde kalır.

## Testler

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

İlk komut matematik, birim dönüşümü, devre hesapları, zaman araçları ve arayüz testlerini çalıştırır. İkinci komut geçici bir veri klasörüyle dokuz sayfayı on dilde açar, iki yönlü direnç dönüşümünü ve örnek bir işlemi doğrular.
