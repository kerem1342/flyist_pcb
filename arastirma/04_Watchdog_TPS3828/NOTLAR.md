# TPS3828-33 Gerilim Denetleyici + Watchdog (U2) – Tasarım Notları

Kaynak: `TI_TPS382x_datasheet.pdf` (SLVS165O, Mart 2025)

## Pinler (SOT-23-5, DBV) – TPS3820/3823/3823A/3828 için
| Pin | Ad | Not |
|---|---|---|
| 1 | RESET# | Aktif düşük çıkış |
| 2 | GND | |
| 3 | MR# | Elle reset. İçeride **90 kΩ pull-up** var, kullanılmıyorsa boş bırakılabilir. |
| 4 | WDI | Watchdog girişi |
| 5 | VDD | 0.1 µF seramik pinin dibinde (datasheet notu). C15 ✅ |

## Çıkış tipi
- Cihaz karşılaştırma tablosuna göre **TPS3828 açık-drain** çıkışlı. TPS3820/3823/3824/3825 push-pull. Bizim seçim doğru ✅. NRST çift yönlü olduğu için açık-drain şart, pull-up olarak R2 10k + MCU'nun dahili 40k pull-up'ı var.

## Zamanlamalar
- Eşik (−33 varyantı): ~2.93 V
- Reset gecikmesi td: **120 / 200 / 300 ms** (min/tip/maks)
- **Watchdog zaman aşımı: 0.9 / 1.6 / 2.5 s (min/tip/maks)**
  - ⚠️ `FLYIST_MCU_Dokumantasyon.md` içinde "en kötü durumda yaklaşık 1.1 s" yazıyor. **Doğrusu min. 0.9 s.** Doküman düzeltildi. **Ancak "≤ 500 ms toggle" kuralı da yanlış çıktı, aşağıya bakın.**
- WDI **yalnızca düşen kenarda** sayacı sıfırlar. ⚠️ Aşağıdaki "Besleme kuralı" bölümüne bakın.

## WDI boşta bırakılırsa
Datasheet: *"WDI boşta kalırsa cihaz watchdog reset'i önlemek için içeride darbe üretir. Watchdog hatası için WDI düşük veya yüksek sürülmelidir."*
- Bu bizim tasarımı doğruluyor: PC3 açılışta yüksek empedanslı → bootloader ve DFU sırasında watchdog etkisiz. Firmware PC3'ü çıkış yapınca devreye giriyor ✅.
- ⚠️ **Dikkat:** PC3 hattına pull-up/pull-down **konmamalı**, yoksa "boşta" algılanmaz ve bootloader'dayken kart 1.6 s'de bir resetlenir. Firmware'de PC3 bir kez çıkış yapıldıktan sonra toggle durursa reset gelir; istenen davranış bu.

## ⚠️ Besleme (kick) kuralı: DÜZELTME (2026-12-17)
Datasheet §7.3.4: sayaç **yalnızca WDI'nin düşen kenarında** sıfırlanır.
- "≤ 500 ms'de bir toggle" kuralı **yanlış.** Pin 500 ms'de bir ters çevrilirse düşen kenar **1000 ms'de bir** gelir. Bu, minimum zaman aşımından (0.9 s) **uzun.** Zaman aşımı kısa çıkan bir TPS3828 kartı uçuşta rastgele resetler.
- **Doğru kural:** Her beslemede **kısa bir darbe** verilir (PC3 yüksek → birkaç µs → düşük; her beslemede bir düşen kenar). Bu **≤ 300 ms'de bir** yapılır. 0.9 s'ye karşı 3 kat pay kalır.
- Besleme **yalnızca ana döngüde**, tüm görevlerin "canlıyım" bayrakları kontrol edildikten sonra yapılır. Kesme (ISR) veya zamanlayıcıdan **beslenmez**, yoksa ana döngü donsa bile watchdog beslenmeye devam eder.

## İki katmanlı koruma
| | TPS3828 (harici, U2) | IWDG (STM32 dahili) |
|---|---|---|
| Saat | Kendi iç osilatörü | LSI (~32 kHz, MCU saatinden bağımsız) |
| Zaman aşımı | 0.9–2.5 s (sabit) | Yazılımla seçilir (ör. 500 ms) |
| Açılışta | PC3 boşta → kapalı. Firmware PC3'ü sürünce açılır. | Firmware başlatır. **Bir kez başlayınca durdurulamaz.** |
| Ayrıca | VDD < 2.93 V olursa reset (gerilim denetimi). MR# ile elle reset. | Yalnızca zaman aşımı |
| Kapsadığı hata | MCU'nun saat sistemi dahil tamamen kilitlenmesi, düşük gerilim | Yazılım donması. PC3 yapılandırılmadan önceki açılış anı. |
- IWDG açılışın **en başında** başlatılmalı. Firmware PC3'ü yapılandırmadan donarsa TPS3828 kapalı kalır, o aralığı IWDG korur.
- Reset nedeni `RCC_CSR`'dan okunur: `IWDGRSTF` (IWDG), `PINRSTF` (NRST: TPS3828 veya SWD), `BORRSTF`/`PORRSTF` (güç). Okunduktan sonra `RMVF` ile temizlenir. Telemetriye ve kayda yazılır.

## Uçuşta reset sonrası "sıcak başlangıç" (KARAR 2026-12-17)
**Karar: Watchdog kalıyor.** Havada donan MCU paraşütü açamaz. Reset olan MCU ~0.3 s sonra devam eder. Reset'ten sonra rampa işlemleri (kalibrasyon vb.) **tekrarlanmaz.**

### 1. Kalıcı durum (reset'te silinmeyen bellek)
- **Backup SRAM (4 KB, 0x4002 4000)** ve **20 backup register** (RTC_BKP0R–19R). VBAT, VDD'ye bağlı olduğu için watchdog/NRST reset'inde içerik korunur. Güç tamamen giderse silinir.
- Erişim: `PWR` saatini aç → `DBP=1` → `BKPSRAMEN=1`. (BRE yalnızca VBAT'tan beslenirken gerekli.)
- Saklanacak yapı (sihirli sayı + sürüm + **CRC32** ile):
  - Uçuş fazı: RAMPA / ARM / İTKİ / SÜZÜLME / APOGEE / DROGUE / ANA / İNİŞ
  - Pyro durumu (hangi kanal ateşlendi), kalkış zamanı (ms)
  - Rampa referans basıncı (her iki barometre), rampa sıcaklığı
  - Gyro bias (3 eksen), ivme ofseti, **BNO055 kalibrasyon profili (0x55–0x6A, 22 bayt)**
  - Son yönelim (quaternion), son irtifa ve dikey hız, W25Q yazma adresi
- Ana döngüde, her durum değişiminde ve ~10 Hz'de güncellenir.
- **ARM anında** aynı yapı **W25Q'nun ayrılmış bir sayfasına** da yazılır (güç tamamen kesilirse yedek).

### 2. Açılış akışı
> **Errata (ES0182 2.2.20, 2026-12-18):** POR'da backup domain sıfırlanmayabilir. VDD 100–700 mV aralığına inip tekrar yükselirse backup SRAM içeriği rastgele olur. Bu yüzden `PORRSTF` görülünce backup SRAM her zaman silinir. Sıcak başlangıç yalnızca IWDG, PIN, SFT veya BOR resetinde **ve CRC doğruysa** yapılır. Uçuşta tam güç kaybı (POR) olursa W25Q'daki ARM kaydı yolu kullanılır.

```
reset → IWDG başlat → RCC_CSR oku
  ├─ PORRSTF = 1 → backup SRAM'i SİL (ES0182 2.2.20) → SOĞUK BAŞLANGIÇ
  └─ değilse backup SRAM'i doğrula (sihirli sayı + CRC)
  ├─ geçerli ve faz ≥ ARM  → SICAK BAŞLANGIÇ
  ├─ geçersiz ama W25Q'daki ARM kaydı var VE baro irtifası rampadan > 50 m yukarıda
  │                         → SICAK BAŞLANGIÇ (yedek yol)
  └─ diğer                  → SOĞUK BAŞLANGIÇ (normal rampa akışı)
```
**Sıcak başlangıçta YAPILMAYACAKLAR:**
- Kalibrasyon, öz test, uzun bekleme (BNO055 650 ms POR beklemesi dahil)
- **W25Q silme.** Yazma, kayıtlı adresten devam eder.
- BNO055'i resetlemek veya yeniden yapılandırmak. BNO055 beslemesi kesilmediği için kalibrasyonu duruyor. Sadece okumaya devam edilir. BNO055 da reset olmuşsa (`SYS_STATUS` / çalışma modu kontrol edilir) profil geri yazılır.
- Ateşlenmiş pyro'yu tekrar ateşlemek. Ateşlenmemişse ve koşullar sağlanıyorsa normal mantık devam eder.
- GPS'e soğuk başlangıç komutu göndermek. Yalnızca balon modu komutu tekrar gönderilir.

**Sıcak başlangıçta YAPILACAKLAR:**
- Saat ve çevre birimi başlatma → hemen barometre okuma ve apogee takibi
- Telemetri ve kayda "SICAK_BASLANGIC, neden = …" olayı
- Hedef: reset'ten ilk barometre okumasına **< 300 ms** (TPS3828 td 200 ms dahil). Yerde ölçülmeli.

### 3. Tasarım ilkesi
- **Apogee ve paraşüt kararı barometreye dayanır.** IMU yalnızca destekleyici (kalkış algılama, çapraz kontrol). IMU yönelimi reset sonrası bozulsa bile görev riske girmez.
- Uçuşta BNO055 AMG modunda (±16 g) ham veri okunup yönelim MCU'da hesaplanırsa, yalnızca gyro bias'ı geri yüklemek yeterli olur. BNO055 kalibrasyon geri yüklemesinin güvenilmezliği (bkz. 06) devre dışı kalır.

### 4. Donanım kuralları (reset sırasında pinler boşta / Hi-Z)
| Hat | Reset anında olması gereken | Nasıl |
|---|---|---|
| E22 ve GPS yük anahtarları | **AÇIK** (besleme kesilmemeli) | P-MOSFET gate'inde **pull-down** (veya NPN/N-MOSFET sürücüde baz/gate pull-up), MCU yalnızca bilerek kapatır |
| E22 M0/M1 | Normal mod (0,0) | 10k pull-down |
| BNO055 RST | Yüksek (reset'te değil) | Modüldeki 10k pull-up. MCU pini açık-drain. |
| Pyro MOSFET gate'leri | **KAPALI** | Gate–GND 100k pull-down |
| W25Q /CS | Yüksek (seçili değil) | 10k pull-up |
| WDI (PC3) | Boşta → watchdog geçici kapalı | Pull direnci **konmaz** |

### 5. Test
- Yerde uçuş benzetimi (HIL veya kayıtlı veriyle) çalıştırılır. İtki, süzülme ve apogee'den hemen önce **bilerek** reset verilir: IWDG için sonsuz döngü, TPS3828 için PC3'ü durdurmak.
- Kartın doğru fazdan devam ettiği, W25Q verisinin silinmediği, pyro'nun bir kez ateşlendiği doğrulanır.
