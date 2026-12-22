# STM32F405RGT6 (LQFP64): Pin Özellikleri, Kısıtları ve FLYIST Pin Ataması
Tarih: 2026-12-18. Durum: **öneri, kullanıcı onayı bekliyor.**

## Kaynaklar (bu klasörde)
| Kısaltma | Doküman | Kullanıldığı yer |
|---|---|---|
| DS | `ST_DS8626_STM32F405_datasheet.pdf` (Rev 12). Tablo 6 (gösterim), Tablo 7 (pin tanımları ve dipnotlar), Tablo 9 (AF eşlemesi), Tablo 48 (G/Ç statik özellikleri) | Pin tipi, FT/TTa, AF, pull değerleri, VIH/VIL |
| ES | `ST_ES0182_STM32F405_errata.pdf` (Rev 19) | Silikon hataları |
| BL | `ST_AN2606_sistem_bootloader.pdf` (Rev 71) §34, Tablo 74 ve 76 | Bootloader'ın kullandığı pinler |
| AN | `ST_AN4488_STM32F4_donanim_rehberi.pdf` | Boot ve reset kuralları |
| RM | `ST_RM0090_STM32F4_referans_kilavuzu.pdf` (Rev 23). **Doğrulandı 2026-12-18:** §8.3.1 debug pin reset durumları, Tablo 43/44 DMA eşlemesi. | §8.3.1, Tablo 42/43 |

---

## 1. Genel kısıtlar (her atamada kontrol edildi)

### 1.1 Gerilim toleransı (DS Tablo 7 ve dipnot 5)
- **LQFP64'te yalnızca PA4 ve PA5 TTa yapısında, 5 V toleranslı değil.**
- Geri kalan bütün G/Ç pinleri **FT** (5 V toleranslı). İstisna: analog modda veya osilatör modundayken (PC14, PC15, PH0, PH1) bu tolerans geçerli değil.
- ⚠️ **Eski bilgi düzeltildi:** Önceki notlarda "PA0–PA7, PC0–PC5, PB0–PB1 TTa" yazıyordu. Doğrusu: bunlar ADC'ye bağlı ama FT. Yalnızca **analog moddayken** 5 V'a dayanmazlar. ADC girişlerimiz zaten bölücüyle < 3.3 V tutuluyor.
- DS Tablo 48 dipnot 5: Pin VDD + 0.3 V'un üstünde bir gerilim görecekse **dahili pull-up/pull-down kapalı olmalı.** Örnek: 5 V'lu USB-TTL çevirici bağlanan SİT/SUT pinleri.

### 1.2 Giriş seviyeleri (DS Tablo 48)
- VIH min = 0.7 × VDD = **2.31 V** (üretimde test edilen değer). Tasarım değeri 0.45 VDD + 0.3 = 1.79 V.
- L86 TXD1 çıkışı VOH min 2.4 V > 2.31 V. ✅ Pay az ama yeterli.
- E22 (3.3 V TTL) ✅.

### 1.3 Akım
- Pin başına ±8 mA (VOL/VOH garantili). Mutlak maksimum ±25 mA. Bütün pinlerin toplamı ΣIIO ≤ 240 mA.
- **PC13, PC14, PC15:** Güç anahtarı üzerinden beslenir. En fazla **3 mA** çekebilir, en fazla **2 MHz / 30 pF**. **Akım kaynağı olarak kullanılamaz** (LED süremez). (DS Tablo 7 dipnot 3)
- PC13–PC15 açılıştaki işlevini RTC (backup domain) belirler. Yalnızca backup domain sıfırlanınca GPIO olur. (DS dipnot 4)
- ES 2.2.18: PC13'ün durumu değişirse LSE kristalini bozar. **LSE kullanmıyoruz**, sorun yok.

### 1.4 Dahili pull dirençleri (DS Tablo 48)
- Genelde 30–50 kΩ (tipik 40 kΩ).
- **PA10 ve PB12'de 7–14 kΩ (tipik 10 kΩ).** Bunlar USB ID pinleri. Bu pinlerde dahili pull açılırsa harici 10k'lık direnç ile bölücü oluşur.

### 1.5 Reset sırasında ve hemen sonrasındaki pin durumları
- **NRST düşükken (TPS3828 reset süresi ~200 ms dahil) ve firmware pinleri ayarlayana kadar** bütün G/Ç'ler **yüzer giriştir** (DS Tablo 6 notu). Tek istisna aşağıdaki debug pinleri.

| Pin | Reset sonrası (RM0090 Rev 23 §8.3.1, ✅ doğrulandı) | Sonuç |
|---|---|---|
| PA13 | SWDIO, **dahili pull-up** | Yalnızca SWD |
| PA14 | SWCLK, **dahili pull-down** | Yalnızca SWD |
| PA15 | JTDI, **dahili pull-up** | Varsayılanı "kapalı" olması gereken bir çıkış (pyro, yük anahtarı) için **kullanılmaz** |
| PB3 | JTDO/SWO, pull yok | SWO olarak kullanılıyor |
| PB4 | NJTRST, **dahili pull-up** | Pyro veya varsayılanı düşük olması gereken çıkış için **kullanılmaz** |

- **Kural:** Her çıkışın reset anındaki seviyesi **harici bir dirençle** belirlenir. Firmware'in pinleri ayarlamasına güvenilmez. Ayrıntılı liste: §4.
- ES 2.2.7: PB4 GPIO olarak kullanılırsa tam 4 telli JTAG bağlantısı kopar. **Biz SWD kullanıyoruz**, sorun yok.

### 1.6 Bootloader pinleri (BL §34, Tablo 74 ve 76)
BOOT0 = 1 ile açılışta (USB DFU ile yükleme yaparken) sistem bootloader'ı aşağıdaki pinleri dinler. **Bu pinlerden birinde etkinlik görürse o arayüzü seçer ve USB DFU açılmaz.** Bootloader bazı pinleri ayrıca kendisi sürer veya pull bağlar.

| Arayüz | Pinler | Bootloader'daki ayar |
|---|---|---|
| USART1 | PA9 (TX), PA10 (RX) | Giriş, pull yok |
| USART3 | PB10 (TX), PB11 (RX) | Giriş, **pull-up** |
| USART3 | PC10 (TX), PC11 (RX) | Giriş, **pull-up** |
| CAN2 | PB5 (RX), PB13 (TX) | AF push-pull, pull-up. **PB13'ü sürer** (çekinik = yüksek) |
| USB DFU | PA11, PA12 | AF push-pull |
| I2C1 | PB6 (SCL), PB7 (SDA) | Açık-drain, pull yok |
| I2C3 | PA8 (SCL), PC9 (SDA) | Açık-drain, pull yok |
| SPI1 | PA4 (NSS), PA5 (SCK), PA7 (MOSI) | Giriş, **pull-down** |
| SPI1 | PA6 (MISO) | **Push-pull çıkış** |
| I2C2 / SPI2 | PF0/PF1, PI0–PI3 | LQFP64'te yok |

- DFU için HSE gerekir: 4–26 MHz arası, 1 MHz'in katı. BL "yüksek frekans yerine düşük frekans kristal kullanın, ör. 25 yerine 8 MHz" diyor. **8 MHz ✅**
- **Kurallar:**
  - Sürekli veri basan kaynaklar (GPS, E22, SİT/SUT bilgisayarı) bootloader RX pinlerine bağlanmaz.
  - Bootloader'da sürülen veya pull'lanan pinlere, o seviyede tehlikeli olacak hiçbir şey (pyro) bağlanmaz.

### 1.7 EXTI kısıtı
- EXTI hattı pin **numarasına** bağlıdır. Örneğin PA5, PB5 ve PC5'ten yalnızca biri aynı anda EXTI5'i kullanabilir. Kesme kaynaklarının pin numaraları farklı seçildi.

### 1.8 İlgili errata maddeleri (ES0182) ve sonuçları
| Madde | Sorun | Bizdeki önlem |
|---|---|---|
| 2.2.20 | **POR'da backup domain sıfırlanmayabilir.** VDD/VBAT 100–700 mV aralığında kalıp tekrar yükselirse backup register ve backup SRAM içeriği **rastgele** olabilir. Çözüm: VDD 200 ms boyunca < 100 mV'a düşmeli, **ya da POR sonrası backup domain yazılımla silinmeli.** | Sıcak başlangıç kuralı: `RCC_CSR.PORRSTF` = 1 ise **soğuk başlangıç**, backup SRAM silinir. Yalnızca IWDG, WWDG, PIN (NRST) veya SFT reset bayraklarında ve **CRC doğruysa** sıcak başlangıç yapılır. BORRSTF tek başına geldiğinde CRC'ye güvenilir. |
| 2.11.1 | Verici, alıcıdan hızlı saatliyse UART **IDLE bayrağı kaçabilir.** Çözümü yok. | GPS ve E22 alımı yalnızca IDLE kesmesine dayanmaz. **Dairesel DMA + 1 ms'de bir NDTR yoklaması** (zaman aşımıyla paket sonu). |
| 2.10.4 | I2C Standard mode 88–100 kHz'te repeated-start kurulum süresi ihlal edilebilir. Fast mode'da sorun yok. | I2C **Fast mode** ayarında çalıştırılır. Frekans, yükselme süresi ölçülerek seçilir (modüllerde 10k pull-up ve seviye çevirici var). Standard mode 88–100 kHz kullanılmaz. |
| 2.10.1 / 2.10.3 | I2C'de sahte BERR bayrağı. Hatalı STOP sonrası START üretilemez. | BERR yazılımla temizlenir. Takılmada `SWRST` + 9 SCL darbesiyle bus kurtarma yapılır (06 notlarıyla aynı). |
| 2.2.15 | Dahili gürültü ADC doğruluğunu düşürür. | Flash ART prefetch **kapalı**, I ve D cache **açık**. ADC okumalarında ortalama ve filtre kullanılır (AN4073). |
| 2.2.11 | DMA o APB'ye yazarken APB saati yavaşlatılırsa DMA kilitlenir, yalnızca reset kurtarır. | Çalışma sırasında APB bölücüsü değiştirilmez. |
| 2.2.19 | DMA2'nin GPIO register'larına yazması (bellekten çevre birimine) bozulabilir. | DMA ile GPIO sürülmez. SPI1, USART6 ve ADC1 SRAM'e yazar, bu maddeden etkilenmez. |
| 2.2.13 | RCC saat açma ile çevre biriminin hazır olması arasında gecikme var. | HAL/LL zaten bekliyor. Bare-metal yazılırsa saat açıldıktan sonra register bir kez geri okunur. |

---

## 2. Gereksinimler (atanacak işlevler)
| Modül | Gereken pinler | Kaynak |
|---|---|---|
| SEN0253 (BNO055 + BMP280) | I2C (SCL, SDA), RST (açık-drain), INT (EXTI) | 06 |
| SEN0372 (BMP280) | **Ayrı** I2C (SCL, SDA) | 07 |
| E22-400T30D | UART (3.3 V), M0, M1, AUX (EXTI), yük anahtarı EN | 08 |
| Quectel L86 | UART (2.8 V domain), RESET (açık-drain), 1PPS (timer capture), yük anahtarı EN | 09 |
| W25Q128 | SPI (SCK, MISO, MOSI), /CS (/WP ve /HOLD yalnızca pull-up) | 12 |
| Pyro | **Bu çalışmanın dışında (kullanıcı kararı 2026-12-18).** Ateşleme devresi ayrı bir çalışmada tasarlanacak. Tek paraşüt. Uygun pinler aşağıda "pyro için ayrıldı" diye işaretli, kesin atama o çalışmada. | 11 |
| SİT/SUT | UART (USART6, önceki karar) | Proje özeti |
| Kullanıcı arayüzü | Buzzer (PWM), 2 LED | Eski kod (LED, buzzer, GPS kilidi) |
| Mevcut | USB (PA11/12), VBUS (PA9), SWD (PA13/14, PB3), WDI (PC3), VBAT_SENSE (PB1), BOOT1 (PB2), HSE (PH0/1) | P1/P2 şeması |

### Çevre birimi seçimi ve gerekçesi
| İşlev | Seçim | Neden |
|---|---|---|
| I2C – SEN0253 | **I2C1, PB8/PB9** (AF4) | PB6/PB7 bootloader I2C1 pinleri, PB8/PB9 değil. |
| I2C – SEN0372 | **I2C2, PB10/PB11** (AF4) | LQFP64'te I2C2'nin tek seçeneği. Bootloader USART3 pinleri ama SEN0372 köle cihaz, hat sabit (pull-up'lı) kalır, etkinlik olmaz ✅ |
| UART – E22 | **UART4, PA0/PA1** (AF8) | Bootloader pini değil. DMA1 S2/S4 boşta (aşağıda). |
| UART – L86 | **UART5, PC12 (TX) / PD2 (RX)** (AF8) | Bootloader pini değil. GPS sürekli NMEA bastığı için USART1/USART3 pinlerine **konmamalı** (DFU kilitlenir). |
| UART – SİT/SUT | **USART6, PC6/PC7** (AF8) | Önceki karar. Bootloader pini değil ✅. FT (5 V'lu çevirici bağlanabilir). |
| SPI – W25Q | **SPI1, PA5/PA6/PA7** (AF5), **/CS = PC4** | APB2'de, 42 MHz'e kadar. /CS bilerek bootloader pini PA4'e konmadı: bootloader PA4'e pull-down bağlar, bu 10k pull-up'ı ~2.6 V'a indirirdi. Bootloader PA6'yı sürse de W25Q seçili değilken DO yüksek empedanstadır ✅ |
| Buzzer | **PC8 = TIM3_CH3** (AF2) | PWM ile arka planda melodi çalar (kural D-6). |
| 1PPS | **PA15 = TIM2_CH1** (AF1) | TIM2 32 bit, input capture ile µs zaman damgası. EXTI gerekmez. PA15'in reset pull-up'ı bir giriş için zararsız. |
| ADC | **ADC1**: PB1 (IN9), PC0 (IN10), PC1 (IN11), PC2 (IN12) | Hepsi ADC1'de tek taramada okunur. |

---

## 3. Pin pin tablo (64 pin)
Kısaltmalar: **pu** = pull-up, **pd** = pull-down, **BL** = bootloader rolü, **OD** = açık-drain.

| # | Pin | Yapı | Reset durumu | BL rolü | Önemli diğer işlevler | **FLYIST ataması** | Harici devre / varsayılan |
|---|---|---|---|---|---|---|---|
| 1 | VBAT | S | – | – | Backup domain | +3V3'e bağlı (mevcut) | 100 nF |
| 2 | PC13 | FT, 3 mA | Yüzer | – | RTC_AF1, tamper | **BNO055_INT** (EXTI13, yalnızca giriş) | SEN0253'te 220 Ω seri. Giriş olduğu için 3 mA sınırı sorun değil. |
| 3 | PC14 | FT, 3 mA | Yüzer | – | OSC32_IN | **Boş** (LSE için ayrıldı) | Firmware: analog mod |
| 4 | PC15 | FT, 3 mA | Yüzer | – | OSC32_OUT | **Boş** | Firmware: analog mod |
| 5 | PH0 | FT | OSC_IN | – | – | HSE 8 MHz (mevcut) | |
| 6 | PH1 | FT | OSC_OUT | – | – | HSE (mevcut) | |
| 7 | NRST | RST | Dahili 40k pu | – | – | TPS3828 RESET#, SWD (mevcut) | 100 nF |
| 8 | PC0 | FT | Yüzer | – | ADC123_IN10 | **Pyro için ayrıldı** (ADC adayı) | Şimdilik bağlantısız, firmware: analog mod |
| 9 | PC1 | FT | Yüzer | – | ADC123_IN11 | **Pyro için ayrıldı** (ADC adayı) | Şimdilik bağlantısız, firmware: analog mod |
| 10 | PC2 | FT | Yüzer | – | ADC123_IN12, SPI2_MISO | **Pyro için ayrıldı** (ADC adayı) | Şimdilik bağlantısız, firmware: analog mod |
| 11 | PC3 | FT | Yüzer | – | ADC123_IN13, SPI2_MOSI | **WDI** (mevcut) | **Pull yok** (yüzerse watchdog kapalı) |
| 12 | VSSA | S | | | | GND (mevcut) | |
| 13 | VDDA | S | | | | FB1 + 1 µF + 100 nF + 100 pF (mevcut) | |
| 14 | PA0 | FT | Yüzer | – | UART4_TX, TIM2_CH1/TIM5_CH1, WKUP | **UART4_TX → E22 RXD** | Doğrudan (3.3 V), 10k pu → +3V3 |
| 15 | PA1 | FT | Yüzer | – | UART4_RX, TIM5_CH2 | **UART4_RX ← E22 TXD** | Doğrudan |
| 16 | PA2 | FT | Yüzer | – | USART2_TX, TIM5_CH3, TIM9_CH1 | **Boş – test pedi** (USART2_TX, debug printf) | |
| 17 | PA3 | FT | Yüzer | – | USART2_RX, TIM5_CH4 | **Pyro için ayrıldı** (çıkış adayı: reset pull'u yok, BL rolü yok) | Şimdilik bağlantısız, firmware: analog mod |
| 18 | VSS | S | | | | GND | |
| 19 | VDD | S | | | | +3V3 | 100 nF |
| 20 | PA4 | **TTa** | Yüzer | SPI1_NSS (pd) | DAC_OUT1, ADC12_IN4 | **Boş** | Firmware: analog mod |
| 21 | PA5 | **TTa** | Yüzer | SPI1_SCK (pd) | DAC_OUT2 | **SPI1_SCK → W25Q CLK** | 3.3 V sinyal, TTa sorun değil |
| 22 | PA6 | FT | Yüzer | SPI1_MISO (**sürer**) | TIM3_CH1 | **SPI1_MISO ← W25Q DO** | W25Q /CS yüksekken DO yüksek empedans |
| 23 | PA7 | FT | Yüzer | SPI1_MOSI (pd) | TIM3_CH2 | **SPI1_MOSI → W25Q DI** | |
| 24 | PC4 | FT | Yüzer | – | ADC12_IN14 | **W25Q_CS** | **10k pu → seçili değil** |
| 25 | PC5 | FT | Yüzer | – | ADC12_IN15 | **Pyro için ayrıldı** (çıkış adayı: reset pull'u yok, BL rolü yok) | Şimdilik bağlantısız, firmware: analog mod |
| 26 | PB0 | FT | Yüzer | – | ADC12_IN8, TIM3_CH3 | **Pyro için ayrıldı** (çıkış adayı: reset pull'u yok, BL rolü yok) | Şimdilik bağlantısız, firmware: analog mod |
| 27 | PB1 | FT | Yüzer | – | ADC12_IN9 | **VBAT_SENSE** (mevcut) | 100k/33k + 100 nF |
| 28 | PB2 | FT | Yüzer | BOOT1 | – | **BOOT1** (mevcut, 10k pd). GPIO olarak kullanılmaz. | |
| 29 | PB10 | FT | Yüzer | USART3_TX (pu) | I2C2_SCL, SPI2_SCK | **I2C2_SCL → SEN0372** | Modülde 10k pu. Ek pull-up yok. |
| 30 | PB11 | FT | Yüzer | USART3_RX (pu) | I2C2_SDA | **I2C2_SDA ↔ SEN0372** | Aynı |
| 31 | VCAP_1 | S | | | | 2.2 µF (mevcut) | |
| 32 | VDD | S | | | | +3V3 | 100 nF |
| 33 | PB12 | FT, **10k pull** | Yüzer | – (SPI2 BL pinleri LQFP64'te PI'da) | SPI2_NSS, OTG_HS_ID | **E22_M0** | **10k pd → iletim modu (00)** (bkz. 08/SEMA_TASARIMI.md v2). Firmware dahili pull açmaz. |
| 34 | PB13 | FT | Yüzer | CAN2_TX (**yüksek sürer**) | SPI2_SCK, TIM1_CH1N | **E22_PWR_EN** (yük anahtarı sürücüsü) | **10k pu → E22 AÇIK.** Bootloader yüksek sürer, bu da AÇIK demek. Tutarlı. |
| 35 | PB14 | FT | Yüzer | – | SPI2_MISO, TIM12_CH1 | **E22_M1** | **10k pd → iletim modu** |
| 36 | PB15 | FT | Yüzer | – | SPI2_MOSI, TIM12_CH2 | **E22_AUX** (EXTI15) | E22 çıkışı. Harici direnç yok. **Dahili pull-down YASAK** (EBYTE: açılışta düşük → upgrade modu) |
| 37 | PC6 | FT | Yüzer | – | USART6_TX, TIM8_CH1 | **USART6_TX → SİT/SUT** | Konnektörde ESD + 100 Ω seri önerilir |
| 38 | PC7 | FT | Yüzer | – | USART6_RX, TIM8_CH2 | **USART6_RX ← SİT/SUT** | Aynı. 5 V'lu çeviricide dahili pull açılmaz. |
| 39 | PC8 | FT | Yüzer | – | TIM3_CH3, TIM8_CH3 | **BUZZER** (TIM3_CH3 PWM) | N-MOSFET gate'i + **100k pd → sessiz** |
| 40 | PC9 | FT | Yüzer | I2C3_SDA (OD) | MCO2, TIM8_CH4 | **LED_DURUM** | Seri direnç, ~2 mA, bootloader'da sönük |
| 41 | PA8 | FT | Yüzer | I2C3_SCL (OD) | MCO1, TIM1_CH1 | **LED_GPS** (GPS kilidi / hata) | Aynı |
| 42 | PA9 | FT | Yüzer | USART1_TX (giriş) | OTG_FS_VBUS | **USB_VBUS_SENSE** (mevcut) | 22k/39k |
| 43 | PA10 | FT, **10k pull** | Yüzer | USART1_RX | OTG_FS_ID | **Boş** | Bağlantısız. Firmware: analog mod. |
| 44 | PA11 | FT | Yüzer | USB DM | | **USB_DM** (mevcut) | |
| 45 | PA12 | FT | Yüzer | USB DP | | **USB_DP** (mevcut) | |
| 46 | PA13 | FT | **pu** (SWDIO) | – | | **SWDIO** (mevcut) | |
| 47 | VCAP_2 | S | | | | 2.2 µF (mevcut) | |
| 48 | VDD | S | | | | +3V3 | 100 nF |
| 49 | PA14 | FT | **pd** (SWCLK) | – | | **SWCLK** (mevcut) | |
| 50 | PA15 | FT | **pu** (JTDI) | – | TIM2_CH1/ETR, SPI3_NSS | **GPS_1PPS** (TIM2_CH1 input capture) | L86 çıkışı (2.8 V). Firmware pull'u kapatır. |
| 51 | PC10 | FT | Yüzer | USART3_TX (pu) | UART4_TX, SPI3_SCK | **Boş – test pedi** (USART3_TX) | USB bozulursa USART3 bootloader ile yükleme yolu |
| 52 | PC11 | FT | Yüzer | USART3_RX (pu) | UART4_RX, SPI3_MISO | **Boş – test pedi** (USART3_RX) | Aynı |
| 53 | PC12 | FT | Yüzer | – | UART5_TX, SPI3_MOSI | **UART5_TX → L86 RXD1** | **1k seri + 5.6k GND'ye** (2.8 V domain) |
| 54 | PD2 | FT | Yüzer | – | UART5_RX, TIM3_ETR | **UART5_RX ← L86 TXD1** | 1k seri |
| 55 | PB3 | FT | AF, pull yok | – | SWO, SPI1/3_SCK | **SWO** (mevcut) | |
| 56 | PB4 | FT | **pu** (NJTRST) | – | TIM3_CH1, SPI1/3_MISO | **Boş** | Reset pull-up'ı yüzünden çıkış olarak kullanılmadı |
| 57 | PB5 | FT | Yüzer | CAN2_RX (pu) | TIM3_CH2, SPI1/3_MOSI | **GPS_PWR_EN** (P-MOSFET gate) | **10k pd → GPS AÇIK.** Yüksek = kapalı. Bootloader'daki pu (40k) gate'i ~0.66 V'a çeker, GPS açık kalır. |
| 58 | PB6 | FT | Yüzer | I2C1_SCL (OD) | USART1_TX, TIM4_CH1 | **GPS_RST** (OD çıkış, aktif düşük) | L86 RESET **dahili pull-up'lı** (Quectel Reference Design V1.2, not 2). VIL maks 0.7 V, VIH 2.1–3.1 V, düşük tutma > 10 ms (Hardware Design V1.3 §3.6). MCU yalnızca düşük çeker, push-pull yasak. |
| 59 | PB7 | FT | Yüzer | I2C1_SDA (OD) | USART1_RX, TIM4_CH2 | **BNO055_RST** (OD çıkış, aktif düşük) | Modülde 10k pu + 220 Ω seri |
| 60 | BOOT0 | B | | | | **BOOT0** (mevcut, 10k pd + düğme) | |
| 61 | PB8 | FT | Yüzer | – | I2C1_SCL, TIM4_CH3 | **I2C1_SCL → SEN0253** (tel pedi) | Modülde 10k pu |
| 62 | PB9 | FT | Yüzer | – | I2C1_SDA, TIM4_CH4 | **I2C1_SDA ↔ SEN0253** (tel pedi) | Aynı |
| 63 | VSS | S | | | | GND | |
| 64 | VDD | S | | | | +3V3 | 100 nF |

**Özet:** 51 G/Ç pininin (PH0/PH1 dahil) 11'i mevcut şemada kullanılıyor, 26'sı yeni atandı, 6'sı pyro çalışması için ayrıldı (PA3, PC5, PB0, PC0, PC1, PC2), 8'i boş: PA2 ve PC10/PC11 test pedi, PA4, PA10, PB4, PC14, PC15.

### 3.1 E22 bağlantı ayrıntıları
**Güncel kaynak: `08_LoRa_E22-400T30D/SEMA_TASARIMI.md` (v2, EBYTE resmi E22-T kılavuzu ©2026).** Özet:
- M0/M1: "Very Weak Pull-Up", yüzer bırakılamaz → 10k pd.
- RXD: 10k pu (MCU resetinde yüzmesin).
- AUX: direnç yok, pull-down yasak.
- E22 beslemesi 5V_BUCK'tan (D4'ten önce), çünkü 30 dBm için ≥ 5 V gerekiyor.
- Eski 4.7k önerisi (xreef/E32) geri alındı.
- ✅ **Şemaya işlendi (2026-12-18):** E22 devresi P3'te (U8, Q1/Q2, R20–R25, C36–C39). P1'de PA0, PA1, PB12–PB15 pinlerine isimli tel uçları eklendi.

---

## 4. Açılış ve reset durumu analizi
Kontrol edilen anlar: **(a)** güç ilk geldiğinde, **(b)** TPS3828 reset'i veya watchdog reset'i sırasında (~200 ms boyunca pinler yüzer), **(c)** BOOT0 = 1 ile bootloader'dayken.

| Sinyal | Harici direnç | (a)/(b) reset | (c) bootloader | Uçuşta reset (sıcak başlangıç) için anlamı |
|---|---|---|---|---|
| Pyro | – | Ayrı çalışmada. Kural: ateşleme çıkışları yalnızca reset pull'u ve BL rolü olmayan pinlere (PA3, PC5, PB0 adayları), harici pull-down ile. | | |
| E22_PWR_EN (PB13) | 10k pu | AÇIK | AÇIK (BL yüksek sürer) | Telemetri kesilmez ✅ |
| E22_M0/M1 (PB12, PB14) | 10k pd | Normal mod | Normal mod | ✅ |
| GPS_PWR_EN (PB5) | 10k pd | AÇIK | AÇIK | GPS kilidi korunur ✅ |
| GPS_RST (PB6) | L86 iç pu | Reset değil | Reset değil (OD, pull yok) | GPS kilidi korunur ✅ |
| BNO055_RST (PB7) | Modül 10k pu | Reset değil | Reset değil | Kalibrasyon korunur ✅ |
| W25Q_CS (PC4) | 10k pu | Seçili değil | Seçili değil | Yarım kalan yazma yok ✅ |
| BUZZER (PC8) | 100k pd | Sessiz | Sessiz | ✅ |
| WDI (PC3) | Yok | Yüzer → watchdog kapalı | Yüzer → kapalı | Bootloader'da reset atmaz ✅ |
| UART TX hatları | – | Yüzer | – | L86 RXD 5.6k ile düşük görür: zararsız birkaç hatalı bayt |

**Kural:** Firmware başlangıçta pin seviyelerini **ilk önce yazar, sonra pini çıkış yapar** (ODR → MODER sırası). Böylece pin bir an bile ters seviyeye geçmez.

---

## 5. Kaynak çakışma kontrolleri

### 5.1 EXTI ve timer
| Hat | Pin | Çakışma |
|---|---|---|
| EXTI13 | PC13 BNO055_INT | Yok |
| EXTI15 | PB15 E22_AUX | Yok (PA15 timer capture kullanıyor, EXTI değil) |
| EXTI9 (isteğe bağlı) | PA9 VBUS | Yok |
| TIM2_CH1 | PA15 GPS_1PPS | TIM2 yalnızca 1PPS için |
| TIM3_CH3 | PC8 BUZZER | TIM3 yalnızca buzzer için |

### 5.2 DMA (RM0090 Rev 23 Tablo 43/44, ✅ her satır tabloyla karşılaştırıldı)
| DMA | Stream | Kanal | Kullanıcı |
|---|---|---|---|
| DMA1 | S0 | Ch4 | UART5_RX (GPS) |
| DMA1 | S2 | Ch4 | UART4_RX (E22) |
| DMA1 | S3 | Ch7 | I2C2_RX (SEN0372) |
| DMA1 | S4 | Ch4 | UART4_TX (E22) |
| DMA1 | S5 | Ch1 | I2C1_RX (SEN0253) |
| DMA1 | S6 | Ch1 | I2C1_TX |
| DMA1 | S7 | Ch7 | I2C2_TX |
| – | – | – | **UART5_TX kesmeyle** (GPS'e yalnızca birkaç ayar komutu gider). S7'yi I2C2_TX ile paylaşamıyor. |
| DMA2 | S1 | Ch5 | USART6_RX (SİT/SUT) |
| DMA2 | S6 | Ch5 | USART6_TX |
| DMA2 | S2 | Ch3 | SPI1_RX (W25Q) |
| DMA2 | S3 | Ch3 | SPI1_TX |
| DMA2 | S4 | Ch0 | ADC1 |

Çakışma yok. DMA2 S0, S5 ve S7 yedekte.

### 5.3 Kart yerleşimine etkisi (LQFP64 kenarları)
- **Sol kenar (1–16):** pyro ADC adayları (ayrıldı), WDI, E22 UART
- **Alt kenar (17–32):** pyro çıkış adayları (ayrıldı), W25Q SPI, I2C2
- **Sağ kenar (33–48):** E22 kontrol, SİT/SUT, buzzer, LED, USB
- **Üst kenar (49–64):** SWD, GPS (UART5, RST, EN, 1PPS), BNO055 (I2C1, RST)

Yerleşim önerisi:
- E22'yi alt-sağ tarafa koymak: UART ve kontrol pinleri o köşede.
- GPS'i üst tarafa koymak: E22'den uzak.
- SEN0253'ü üst-sol köşeye koymak: I2C1 ve INT orada.

Kesin yerleşim PCB aşamasında yapılacak. Gerekirse UART'lar yer değiştirebilir, ama yukarıdaki bootloader ve reset kurallarına uymak şartıyla.

---

## 6. Doğrulanmayanlar / açık konular
1. ~~RM0090~~ **Doğrulandı:** RM0090 Rev 23 §8.3.1 "PA15: JTDI in pull-up, PA14: JTCK/SWCLK in pull-down, PA13: JTMS/SWDAT in pull-up, PB4: NJTRST in pull-up, PB3: JTDO in floating state". Tablo 43/44 DMA atamalarımızla birebir uyuşuyor (UART5_TX yalnızca DMA1 S7 Ch4'te, I2C2_TX de S7 Ch7'de, bu yüzden UART5_TX kesmeyle).
2. ~~L86 RESET pull-up'ı~~ **Doğrulandı:** Quectel Reference Design V1.2 "The pin has been pulled up internally". Harici pull-up gerekmez.
3. **E22 M0/M1 dahili pull-up değeri:** Kılavuz yalnızca "Input weak pull-up" diyor, değer vermiyor (E22-400T30D User Manual, pin tablosu). İlk modülde ölçülmeli. Değer ≥ 47k ise 10k pd ile seviye ≤ 0.6 V ✅.
4. **Pyro:** Bu çalışmadan çıkarıldı, kullanıcıyla ayrı çalışılacak. PA3, PC5, PB0 (çıkış) ve PC0, PC1, PC2 (ADC) ayrıldı, başka işe verilmeyecek.
5. Yedek pinler (PA2, PC10, PC11) test pedine çıkarılmalı mı, kullanıcı kararı.
