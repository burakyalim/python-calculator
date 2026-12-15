<p align="center">
  <img width="68" src="./assets/luma.png" alt="">
</p>

<h1 align="center">Luma</h1>
<p align="center">Bilimsel hesap makinesi ve günlük çalışma araçları</p>
<p align="center">Python 3.11 · PySide6 · Türkçe arayüz · Çevrimdışı</p>

Luma, bir devre hesabı yaparken birim çevirmek, ölçüm süresini takip etmek ve sonuçları not almak için sekiz aracı aynı pencerede toplar. Araçlar arasında geçiş yaptığınızda açık işlemler ve çalışan sayaçlar korunur.

![Bilimsel hesap makinesi, tuş takımı ve işlem geçmişi](assets/calculator.png)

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

<p align="center">
  <img width="49%" src="assets/electronics.png" alt="Ohm yasası ve güç hesabı">
  <img width="49%" src="assets/world.png" alt="Dört şehrin yerel saatleri">
</p>

## Windows'ta çalıştırma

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

Derleme tamamlanınca `dist\Luma.exe` dosyasını çift tıklayın. Bu dosya Python kurulu olmayan bir bilgisayarda da çalıştırılabilir.

## Kullanım ipuçları

- Matematiksel ifadeleri klavyeden girin. Ondalık ayırıcı olarak virgül veya nokta kullanabilirsiniz. `Enter` işlemi kaydeder, `Esc` girişi temizler. Bir geçmiş kaydına tıklayarak ifadeyi tekrar düzenleyin.
- `DEG` modunda `sin(30) + cos(60)` sonucu 1 olur. `RAD` modunda `sin(pi/2)` aynı sonucu verir. `2nd` düğmesi ters trigonometrik işlevleri ve ikinci tuş takımını açar.
- `200 + 10%` sonucu 220, `200 × 10%` sonucu 20 olur. Kalanı bulmak için `17 mod 5` yazın. `Ans` son sonucu, `M` bellek değerini kullanır.
- Elektronik ekranında iki büyüklük ve birimlerini seçin. Örneğin 12 V gerilim ve 1 kΩ direnç için akım 12 mA, güç 144 mW olur. Hesaplar ideal elemanları esas alır.
- Not defterinde `Ctrl+N` yeni not oluşturur, `Ctrl+F` aramayı açar ve `Ctrl+S` değişiklikleri kaydeder.

**Alarmlar ve zamanlayıcı için uygulamayı açık tutun.** Pencereyi küçültebilirsiniz. Uygulama bilgisayarı uykudan uyandırmaz. Üstteki hoparlör düğmesi bildirim sesini açıp kapatır. Sesin duyulması işletim sisteminin ses ayarlarına da bağlıdır.

## Yerel kayıtlar

Windows'ta notlar `%LOCALAPPDATA%\Luma\notes.json` dosyasında tutulur. İşlem geçmişi, bellek, alarm ayarları ve şehirler aynı klasördeki `preferences.json` dosyasına kaydedilir. Dosyalar düz metindir. Luma bu verileri bir sunucuya göndermez.

## Testler

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py --self-test
```

İlk komut matematik, birim dönüşümü, devre hesapları, zaman araçları ve arayüz testlerini çalıştırır. İkinci komut sekiz sayfayı geçici bir veri klasöründe açar ve bir örnek işlemi doğrular.
