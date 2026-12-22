# W25Q128 (Winbond SPI NOR Flash): KARAR, SD kart yerine kullanılacak

> **KARAR (2026-12-17): Uçuş kaydı karta doğrudan lehimli W25Q128JV (SOIC-8 208 mil) ile yapılacak.** SD kart uçuş kaydı için kullanılmayacak. Aşağıdaki karşılaştırma bu kararın gerekçesidir.

Kaynak: `Winbond_W25Q128FV_datasheet.pdf`. Güncel üretim kodu **W25Q128JV**. Zamanlama ve pinler aynı aile değerlerinde. LCSC referansı W25Q128JVSIQ, SOIC-8 208 mil. **Robotistan Pro stoğu doğrulanmalı.**

## Teknik özet (W25Q128FV datasheet)
| Parametre | Değer |
|---|---|
| Kapasite | 128 Mbit = **16 MB** |
| Besleme | **2.7–3.6 V** (+3V3_PER'e uygun) |
| Arayüz | SPI, 104 MHz'e kadar (Dual/Quad SPI de var) |
| Kılıf | SOIC-8 208 mil (1.27 mm aralık, **elle kolay lehimlenir**), WSON 6×5 |
| Sayfa yazma (256 B) | tipik **0.7 ms**, maks **3 ms** |
| Sektör silme (4 KB) | tipik 45 ms, maks **400 ms** |
| Blok silme (64 KB) | tipik 150 ms, maks **2000 ms** |
| **Tüm çip silme** | tipik 40 s, maks **200 s** |
| Ömür | 100.000 silme/yazma döngüsü, 20 yıl veri saklama |
| Akım | Okuma ~4 mA, yazma ~15–25 mA, uyku < 1 µA |
| Açılış | VCC'den sonra ilk komuta kadar ≥ 20 µs (tVSL), ilk yazma komutuna kadar ≥ 5 ms (tPUW) |

## SD kart ile karşılaştırma
| Kriter | microSD | W25Q128 (karta lehimli) |
|---|---|---|
| **Titreşim ve şok** | Yaylı kontak ve yuva. Kart kayabilir veya fırlayabilir. | **Lehimli. Mekanik arıza yolu yok.** |
| **Kilitlenme** (6 Eylül sorunu) | Kartın kendi kontrolcüsü var. Takılabilir, uzun ve öngörülemez gecikmeler (100 ms–1 s) yapabilir. | Kontrolcüsü yok. Süreler datasheet'te **garanti** (sayfa maks 3 ms). Takılma durumu yok. |
| Dosya sistemi | FAT gerekir, güç kesilince FAT bozulabilir | Gerekmez. Ham ve sıralı yazma. Güç kesilince yalnızca son sayfa kaybolur. |
| Kapasite | GB'lar | 16 MB (bkz. hesap) |
| Veri alma | Kart çıkarılıp PC'ye takılır | USB üzerinden döküm (firmware gerekir) |
| Güç tepesi | 50–200 mA | ~25 mA |
| Kart alanı | Yuva ~15×15 mm | 5×5 mm (SOIC-8) |
| Elle dizim | Yuva pinleri ince | Kolay |

### Kapasite hesabı
- Örnek kayıt paketi ~64 bayt (zaman, ivme, jiroskop, basınç ×2, sıcaklık, GPS, durum):
  - **100 Hz → 6.4 KB/s → 16 MB ≈ 43 dakika**
  - 200 Hz → 12.8 KB/s → ≈ 21 dakika
- Uçuş (kalkıştan inişe) Teknofest'te tipik 2–5 dakika. Yeterli.
- ⚠️ **Rampada bekleme saatler sürebilir.** Tam hızda kayıt rampada belleği doldurur. Çözüm:
  - Rampada **düşük hızda** (1–5 Hz) kayıt + RAM'de **dairesel ön-tetik tamponu** (son 2–5 s, yüksek hızda).
  - Kalkış algılanınca tampon flash'a boşaltılır, tam hızda kayda geçilir.
  - Daha fazla pay istenirse aynı SOIC-8 kılıfta **W25Q256 (32 MB)** veya **W25Q512 (64 MB)** var. Bunlar 4 bayt adresleme gerektirir, stok kontrol edilmeli.

## ⚠️ Kritik firmware kuralları
1. **Uçuş sırasında asla silme yapılmamalı.** Sektör silme 400 ms'ye kadar sürebilir. Çip **rampaya çıkmadan önce yerde tamamen silinmeli** (maks 200 s). Uçuşta yalnızca önceden silinmiş alana sayfa yazılır.
2. Yazma **DMA + kuyruk** ile yapılmalı. Telemetri ve kontrol döngüsü flash'ı asla beklememeli (6 Eylül dersi).
3. Her kaydın başında **senkron işareti + sıra numarası + CRC** olmalı. Bozuk sayfa atlanarak okunabilir, güç kesintisinden sonra kalınan yer bulunabilir.
4. Açılışta, bellekte ilk boş (0xFF) sayfa aranarak **devam yeri bulunmalı.** Uçuşta reset olursa önceki veri ezilmemeli.
5. **Kalkış sonrası "sil" komutu kilitlenmeli.** Yanlışlıkla gelen bir USB veya LoRa komutu veriyi silememeli.

## Donanım bağlantısı
| W25Q pini | Bağlantı |
|---|---|
| 1 /CS | MCU GPIO + **10 kΩ pull-up** (açılışta ve resette çip seçili olmasın) |
| 2 DO (IO1) | MCU SPI MISO |
| 3 /WP (IO2) | **10 kΩ ile VCC'ye** (Quad kullanılmayacaksa) |
| 4 GND | GND |
| 5 DI (IO0) | MCU SPI MOSI |
| 6 CLK | MCU SPI SCK. 2 katmanda ≤ 21 MHz önerilir. Kısa iz, kaynağa yakın 22–33 Ω seri direnç. |
| 7 /HOLD veya /RESET | **10 kΩ ile VCC'ye** |
| 8 VCC | +3V3_PER, pinin dibinde **100 nF** (+ 1 µF) |

- Flash kendi SPI hattında olmalı (ör. SPI2), sensörlerle paylaşılmamalı.
- **"W25Q modülü" (breakout) yerine çipi doğrudan karta lehimleyin.** Modül, header pinleri ve kablolar yüzünden SD'nin mekanik sorununu geri getirir. Asıl avantaj lehimli olması.

## Tavsiye
**Evet, uçuş içi ana kayıt için SD kart yerine W25Q128 (doğrudan karta lehimli SOIC-8) kullanılmalı.** Gerekçeler:
1. 6 Eylül olayının kök nedenlerinden biri SD kilitlenmesiydi. W25Q'nun zamanlamaları garantili, kilitlenecek bir kontrolcüsü yok.
2. Titreşim ve şokta mekanik arıza yolu yok.
3. Daha az pin, daha az akım, daha az kart alanı. Elle lehimlemesi kolay.
4. 16 MB, ön-tetik tamponuyla bir uçuş için fazlasıyla yeterli.

**Bedeli:**
- Firmware'de basit bir kayıt katmanı ve **USB'den döküm** özelliği yazılmalı. CDC üzerinden ham döküm + PC'de Python ile CSV'ye çevirme yeterli.
- Teknofest'in "veriyi SD karttan teslim et" gibi bir şartı varsa uçuş sonrası flash'tan SD'ye veya PC'ye kopyalanır. **Yönetmelik kontrol edilmeli.**

**İsteğe bağlı:** Kartta boş bir microSD footprint'i bırakılabilir (dizilmez). Gerekirse yer testlerinde uzun kayıt için takılır. Uçuşta W25Q tek başına yeterli. Ya da ikinci bir W25Q ile **yedekli kayıt** yapılabilir (aynı SPI hattı, farklı CS; maliyeti çok düşük).

## Kaynaklar
- CU Rocket Engineering, flash'a uçuş verisi kaydetme (kapasite hesabı örneği): https://curocketengineering.github.io/Avionics/md_docs_2FlashDataSaving.html
- Waterloo canard firmware, flash bellek modülü tasarımı: https://csclub.uwaterloo.ca/~j9xu/canards-fw-design-doc/controls/canards-firmware/modules/flash_memory.html
- Adafruit SPI flash breakout rehberi: https://learn.adafruit.com/adafruit-spi-flash-breakouts
- Arduino forumu, SD ve lehimli flash'ın titreşim karşılaştırması: https://forum.arduino.cc/t/arduino-solid-state-storage/1227634
- r/rocketry, uçuş kaydı tartışması: https://www.reddit.com/r/rocketry/comments/1k704ym/building_a_flight_computer_need_flight_logging/
