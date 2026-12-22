# microSD Kart – Tasarım Notları

> **KARAR (2026-12-17):** Uçuş kaydı **W25Q128 lehimli NOR flash** ile yapılacak (bkz. `../12_Flash_W25Q/NOTLAR.md`). SD kart yalnızca isteğe bağlı yer testi kaydı için düşünülüyorsa aşağıdaki notlar geçerlidir.

**Bağlam:** 6 Eylül 2025'te rampada telemetri kaybının bir nedeni **SD kilitlenmesiydi.** Bu bölüm o yüzden kritik.

## Arayüz seçimi: SDIO mu, SPI mı?
| | SDIO (4-bit) | SPI |
|---|---|---|
| Hız | Yüksek (STM32F405'te 24 MHz'e kadar) | Düşük–orta |
| Pin | CLK, CMD, D0–D3 (PC8–PC12, PD2) | SCK, MISO, MOSI, CS |
| 2 katmanlı kart | AN4488: 50 Ω, eşit uzunluk, < 120 mm, temiz GND referansı istiyor | Daha toleranslı |
| Kilitlenme | DMA + timeout ile yönetilir | Kart SPI modunda takılırsa CS ve besleme ile reset gerekir |

**Öneri:** STM32F405'in SDIO'su FatFs ile iyi destekleniyor. İzler < 3 cm tutulursa ve alt katman GND ise 2 katmanda sorunsuz çalışır. Saat **12 MHz ile sınırlanırsa** (SDIO_CK bölücü) sinyal bütünlüğü riski kalmaz. Kayıt hızı (~100–200 Hz log) için yeterli.

## Pull-up dirençleri
- SD standardı CMD ve DAT0–DAT3 için **10–100 kΩ pull-up** istiyor. STM32'nin dahili pull-up'ları (30–50 kΩ) açılışta henüz devrede değil, hatlar boşta kalır. **Harici 47 kΩ pull-up** konmalı.
- **CLK'ya pull-up konmaz** (sinyal bütünlüğünü bozar). Gerekirse kaynağa yakın 22–33 Ω seri direnç konabilir.
- SPI modunda: CS'ye 10–47 kΩ pull-up konmalı (açılışta kart seçili olmasın). MISO'ya da pull-up konmalı.
- Kaynak: https://community.st.com/stm32-mcus-products-25/using-internal-pullups-for-sdio-interface-64433

## ⚠️ Güç: kilitlenmeye karşı en önemli önlem
1. **SD kartın beslemesi MCU kontrollü bir yük anahtarıyla kesilebilmeli** (P-MOSFET veya TPS22918 gibi bir load switch). Kart takılırsa (yazma sırasında kilitlenme, CMD'ye cevap vermeme) firmware beslemeyi ~100 ms keser ve yeniden başlatır. 6 Eylül olayının **donanımsal çaresi bu.**
   - Besleme kesilmeden önce **tüm SD pinleri düşük veya giriş yapılmalı**, yoksa kart G/Ç pinlerinden beslenmeye devam eder (back-powering).
2. Kart takılınca veya besleme açılınca **ani akım** (inrush) +3V3_PER'i çökertebilir. Yük anahtarında yumuşak başlatma (soft start) olmalı. Kart yanına **10–47 µF + 100 nF** konmalı (Altium: yakın tampon kapasitesi).
3. Kart yazma tepesi **50–100 mA (bazı kartlarda 200 mA'e kadar)**. U7 bütçesine dahil edilmeli.

## Kart algılama (CD) ve mekanik
- Yuvanın CD pini MCU'ya bağlanmalı, pull-up ile (kart yoksa yazmaya çalışılmaz).
- **Titreşim:** Push-push yuvalar şokta kartı fırlatabilir. **Push-pull (menteşeli değil, düz) yuva** tercih edilmeli. Kart uçuşta **kapton bantla** sabitlenmeli.
- Endüstriyel/yüksek dayanımlı kart (SLC/pSLC) daha güvenilir. En azından tanınmış marka bir kart kullanılmalı.

## Firmware (veri kaybını önlemek için)
- Dosyayı açık tutup periyodik **`f_sync()`** yapılmalı (ör. her 1 s'de bir). Güç kesilirse en fazla 1 s veri kaybolur.
- Kayıt **önceden ayrılmış** (pre-allocated) dosyaya yapılmalı. FAT tablosu güncellemesi uçuş sırasında olmaz.
- **SD işlemi asla telemetriyi bloklamamalı:** DMA + zaman aşımı + ayrı görev kullanılmalı. 6 Eylül'de SD kilitlenmesi telemetriyi de durdurdu.
- Yedek: SD'ye ek olarak kartta küçük bir **SPI NOR flash** (ör. W25Q128) düşünülebilir. Lehimli olduğu için titreşimden etkilenmez, ikincil kayıt olarak kullanılır.

## Kaynaklar
- Altium, microSD güç devresi tasarımı: https://resources.altium.com/p/how-to-design-microsd-power-circuits-without-destabilizing-on-board-voltage-supply
- ST forumu, SD kart bağlantısı: https://community.st.com/stm32-mcus-boards-and-hardware-tools-26/wiring-micro-sd-card-slot-to-mcu-47744
- AN4488 §8.4.1 SDMMC yerleşim kuralları: `../01_STM32F405_MCU/ST_AN4488_STM32F4_donanim_rehberi.pdf`
