# FLYIST Uçuş Bilgisayarı – Araştırma Özeti ve Ana Kontrol Listesi
Tarih: 2026-12-17. Her alt klasörde `NOTLAR.md` ve resmi PDF'ler var.

| Klasör | İçerik |
|---|---|
| 00_Genel_PCB_Tasarimi | Topraklama, dönüş akımı, 2 katman kuralları, titreşim, hata listesi, video listesi, TI SZZA009 |
| 01_STM32F405_MCU | AN4488, DS8626, AN2867 (PDF) |
| 02_Guc_Buck_TPS563201 | TI datasheet |
| 03_Guc_LDO_AP2112K | Diodes datasheet + ısı hesabı |
| 04_Watchdog_TPS3828 | TI datasheet |
| 05_USB-C_ESD | ST AN4879 |
| 06_IMU_BNO055 | Bosch datasheet + montaj, **SEN0253 resmi şeması**, birleşik modül kararı |
| 07_Barometre_BMP280 | Bosch datasheet + montaj, **SEN0372 şeması (2. barometre)** |
| 08_LoRa_E22-400T30D | **E22-400T30D (433 MHz, 1 W)** kılavuzu, güç/ısı/RF notları (eski 900T22D arşivde) |
| 10_SD_Kart | (Uçuşta kullanılmayacak) pull-up, güç anahtarı, kilitlenme önlemleri |
| 11_Pyro_MOSFET | Alt taraf FET, süreklilik, yüksek akım yerleşimi |
| 09_GPS_L86 | **Quectel L86**: donanım kılavuzu, referans şema, PMTK protokolü |
| 12_Flash_W25Q | W25Q128 datasheet, SD ile karşılaştırma ve tavsiye |

---

## 0) Alınan kararlar (2026-12-17)
| Konu | Karar | Not dosyası |
|---|---|---|
| IMU + barometre | **DFRobot SEN0253** (BNO055 + BMP280), I2C1'de tek başına | 06 |
| İkinci barometre | **DFRobot SEN0372** (Fermion BMP280, Direnc.net), **ayrı I2C2 hattı** | 07 |
| GPS | **Quectel L86**, **balon modu** (`$PMTK886,3`) | 09 |
| Telemetri | **EBYTE E22-400T30D** (433 MHz, 30 dBm), 5V_BUCK'tan Q1 yük anahtarıyla (P3), yer istasyonu da 400 serisi | 08 |
| Kayıt | **W25Q128JV (SOIC-8, karta lehimli)**, SD kart uçuş kaydında kullanılmayacak | 12 |

### Bu kararlardan doğan yeni kurallar
- **İki BMP280 de 0x76.** Mutlaka ayrı I2C hatlarında olmalı (SEN0372'nin ADDR'ı ayrıca 0x77 yapılabilir).
- SEN0253 ve SEN0372 **VCC = 3.3 V** ile beslenmeli. Modüllerde host tarafı pull-up'lar VCC'ye bağlı. Kartta ek I2C pull-up konmamalı.
- **L86 UART 2.8 V domain'inde** (RXD VIH maks 3.1 V). MCU_TX → 1k → RXD1 ve 5.6k → GND kullanılmalı. TXD1 → 1k → MCU_RX. RESET açık-drain sürülmeli.
- **L86 V_BCKP boş bırakılamaz.** VCC'ye veya yedek pile bağlanmalı.
- L86 yama anteni: 30×30 mm boş GND alanı, kenardan ≥ 5 mm, yüksek metalden ≥ 10 mm, MCU ve kristale çapraz. EX_ANT için u.FL konnektör önerilir.
- Balon modu her açılışta gönderilmeli ve `$PMTK001,886,3` cevabı doğrulanmalı. Hız sınırı 515 m/s ve ivme sınırı 4 g balon modunda da geçerli.
- **SEN0253: SDA/SCL 9 pinli header'da yok**, yalnızca PH2.0 konnektöründe (P1). Header (P2: VCC, GND, nBOOT, RST, INT, I2C_ADDR, PS2, PS1, BL_IND) + 2× M3 ile montaj. **SDA/SCL: P1 (PH2.0) ayaklarına 2 silikon tel (AWG 28–30, ≤ 5 cm) lehimlenecek**, karttaki 2 PTH pede (SDA, SCL) gelecek, RTV/epoksi ile sabitlenecek. P1'in modüldeki konumu fotoğraftan bulunmalı. P2 pin-1 yönü fotoğraftan doğrulanmalı. Ölçüler: `SEN0253-DXF/SEN0253.dxf`, bkz. 06.
- **Reset'te sıcak başlangıç (watchdog kalıyor):** Uçuş durumu, kalibrasyon ve rampa referansı backup SRAM'de (CRC'li) + ARM anında W25Q'da tutulur. Uçuşta reset olursa kalibrasyon, öz test, W25Q silme, BNO055 reset ve tekrar pyro **yapılmaz.** Apogee kararı barometreye dayanır. Ayrıntılar: 04_Watchdog_TPS3828.
- **Reset anında pin durumları (tasarım kuralı):** E22 ve GPS yük anahtarları **varsayılan AÇIK** (E22: PB13 10k pull-up → Q2 açık → Q1 açık), pyro gate'leri **varsayılan KAPALI** (100k pull-down), M0/M1 pull-down, W25Q /CS pull-up, WDI (PC3) pull'suz.
- **W25Q128:** /CS, /WP, /HOLD 10k pull-up. Ayrı SPI hattı. Uçuşta silme yok.
- **MCU pin ataması (2026-12-18, öneri):** `01_STM32F405_MCU/PIN_ATAMA.md`.
  - Sürekli veri basan modüller (GPS, E22, SİT/SUT) **bootloader RX pinlerine bağlanmaz**: PA10, PB11, PC11, PB5, PB6/PB7, PA8/PC9, PA4–PA7. Aksi halde USB DFU açılmaz (AN2606).
  - Pyro ve varsayılanı "kapalı" olması gereken çıkışlar **PA13, PA15, PB4'e** (reset pull-up'ı) ve bootloader'ın sürdüğü pinlere konmaz.
  - Her çıkışın reset seviyesi harici dirençle belirlenir.
  - UART alımı yalnızca IDLE kesmesine dayanmaz (ES0182 2.11.1).
  - I2C Standard mode 88–100 kHz kullanılmaz (2.10.4).
  - POR'da backup SRAM silinir (2.2.20).
- **E22-400T30D (1 W):** TX 610 mA, ~2 W ısı. Sensörlerden, L86'dan ve antenden uzak olmalı. Modül altından hat geçmemeli. 433 MHz için Türkiye/Teknofest güç sınırı kontrol edilmeli. Pyro gate ve ADC girişleri RF'e karşı filtreli olmalı.

## A) Mevcut şemayı doğrulayan bulgular ✅
- VDD 4×100 nF + 10 µF, VBAT→VDD + 100 nF, VDDA ferrit + 1 µF + 100 nF, **VCAP 2×2.2 µF ESR<2 Ω**, NRST 100 nF, BOOT0/BOOT1 pull-down. Hepsi AN4488 ile birebir uyumlu.
- TPS3828 gerçekten **açık-drain**. WDI boşta kalırsa watchdog devre dışı (bootloader güvenli).
- TPS563201: 3.3 µH bobin ve 2×22 µF çıkış (izin verilen 20–68 µF) doğru. EN pull-up, 0.1 µF BST doğru. 59k/10k → 5.30 V.
- PA9 VBUS algılama 3.2 V (ST: < 4 V zorunlu) ✅. USBLC6 ST'nin önerdiği aile ✅.
- E22 UART 3.3 V lojik → STM32'ye doğrudan bağlanabilir ✅. ~~5V_SYS ≈ 4.9 V~~ E22 30 dBm için ≥ 5.0 V istiyor; artık 5V_BUCK'tan (5.09–5.30 V) besleniyor, 5.5 V sınırının altında ✅ (2026-12-18).

## B) Düzeltilmesi veya karar verilmesi gerekenler ⚠️
| # | Konu | Bulgu | Öneri |
|---|---|---|---|
| 1 | **BNO055 4 g sınırı** | Füzyon modunda ivmeölçer ±4 g'ye kilitlenir. Kalkış verisi kırpılır. | AMG modu (±16 g) + yönelimi MCU'da hesapla, **veya** ayrı yüksek-g ivmeölçer ekle. Motor seçilince tepe ivme kontrol edilmeli. |
| 2 | **BMP280 irtifa sınırı** | 300 hPa ≈ 9.16 km deniz seviyesi (fırlatma alanından ~8 km). | Motor seçilince apogee kontrol edilmeli. Gerekirse geniş aralıklı barometre. |
| 3 | **SEN0253 stoğu** | Robotistan "Tükendi", DFRobot "Out of stock". Bir satıcıda "Discontinued". | Robotistan'a stok tarihi sorulmalı. 2 adet bulunamazsa ayrı modüller. |
| 4 | **Tek barometreye bağımlılık** | BNO055 + BMP280 aynı I2C hattında, aynı seviye çeviricinin arkasında. | Kartta **bağımsız ikinci barometre** ve BNO055 için ayrı I2C hattı. |
| 5 | **AP2112K ısısı** | θJA 184 °C/W. 4.9 V girişte ~200 mA'den sonra aşırı ısınır (300 mA'de +88 °C). | U7 bütçesi hesaplanmalı. Geniş bakır + termal via. Gerekirse SD için ayrı LDO veya daha büyük kılıf. |
| 6 | ~~TPS3828 zaman aşımı~~ | **Düzeltildi (2026-12-17):** FLYIST_MCU_Dokumantasyon.md artık min 0.9 / tip 1.6 / maks 2.5 s yazıyor. | ≤ 500 ms toggle güvenli. |
| 19 | **WDI besleme kuralı** | TPS3828 yalnızca **düşen kenarda** sıfırlanır. \"500 ms toggle\" → 1 s'de bir düşen kenar > 0.9 s min. | **Düzeltildi:** ≤ 300 ms'de bir darbe (yüksek→düşük), yalnızca ana döngüden. Doküman güncellendi. |
| 7 | **E22 TX akımı** | **E22-400T30D: 610 mA** (1 W). %30 pay → ~800 mA. | ~~Yalnızca 5V_SYS'ten beslenmeli.~~ **D4 öncesi 5V_BUCK'tan, Q1 yük anahtarıyla (P3, 2026-12-18).** VCC dibinde ≥ 220 µF düşük ESR + 10 µF + 100 nF. Yük anahtarı ≥ 2 A. İz ≥ 0.8 mm. 5 V bütçesi yeniden hesaplanmalı. |
| 8 | **E22 AUX** | Eski kodda AUX bağlı değildi. Mod geçişi ve tampon durumu AUX'a bağlı. | AUX → EXTI pini. M0/M1 → GPIO. |
| 9 | **Takılan çevre birimini yeniden başlatma** | 6 Eylül: SD kilitlendi, toparlanma yolu yoktu. | **E22 ve GPS beslemesi MCU kontrollü yük anahtarıyla kesilebilmeli** (SD artık yok; W25Q kilitlenmez, gerekirse /CS ile reset komutu 66h+99h). BNO055 RST pini MCU'ya bağlanmalı. |
| 10 | **2 katman** | ST yüksek hızlı sinyaller için ≥ 4 katman öneriyor. | Karar 2 katman olarak kalıyor. Alt katman kesintisiz GND, SDIO ≤ 12 MHz, kısa izler. |
| 11 | **Buck çıkış kondansatörü DC bias** | 0805 22 µF 25V, 5 V'ta kapasitesinin yarısını kaybedebilir (efektif 20 µF minimumun altına inebilir). | Üretici grafiğine bakılmalı. Gerekirse 1206 kılıf veya 3. kondansatör (toplam ≤ 68 µF). |
| 12 | ~~Y1 kristal ESR~~ | **Kapandı (2026-12-17):** Y1 = JSCJ CJ13-080001210B20, CL 12 pF. 15 pF yük kondansatörleri AN2867'ye uygun (2×(12−Cs), Cs 3–5 pF). STM32 gm = 5 mA/V (DS8626). ESR 200 Ω ve C0 7 pF ile bile kazanç marjı ≈ 7 (> 5). | Kristal datasheet'inden ESR değeri yine de not edilmeli. |
| 13 | ~~GPS modeli belirsiz~~ | **Çözüldü: Quectel L86.** | bkz. 09_GPS_L86 |
| 16 | ~~SD kart mı W25Q mu?~~ | SD, 6 Eylül'deki kilitlenmenin kaynağıydı. W25Q lehimli ve zamanlamaları garantili. | **Karar: W25Q128.** Yönetmelikte SD şartı olup olmadığına bakılmalı. USB üzerinden veri döküm özelliği firmware işi. |
| 17 | **GPS beslemesini kesebilme** | Quectel referans tasarımında P-MOSFET yük anahtarı var. | 9. maddeye eklendi: GPS de yük anahtarlı olmalı. |
| 18 | **Mevzuat (433 MHz, 1 W)** | Türkiye SRD sınırı genelde 10 mW e.r.p. (doğrulanmadı). | Teknofest yönetmeliğinde izinli frekans ve güç kontrol edilmeli. Gerekirse TX gücü yazılımla düşürülür. |
| 14 | ~~ADC pinleri 5V toleranslı değil~~ | **Düzeltildi (2026-12-18):** LQFP64'te yalnızca **PA4/PA5 TTa**. Diğer ADC pinleri FT, ama analog modda 5 V'a dayanmaz. | bkz. `01_STM32F405_MCU/PIN_ATAMA.md` |
| 15 | **PC13–PC15** | Yalnızca 3 mA, 2 MHz. | LED, MOSFET kapısı veya hızlı sinyal için kullanılmamalı. |

---

## C) Benim (Claude) her bölümde uyacağım kurallar
1. Her yeni parça için **datasheet'ten pinout tablosu** alınıp şemadaki sembolün pin numaralarıyla tek tek karşılaştırılacak. Sonuç dokümana yazılacak.
2. Her pasif değer bir kaynağa (datasheet tablosu veya hesap) dayanacak. Hesap dokümanda gösterilecek.
3. Her güç hattı için akım bütçesi ve ısıl hesap tutulacak.
4. Her MCU pin atamasında FT/TTa, akım sınırı ve alternatif fonksiyon çakışması kontrol edilecek (pin tablosu tutulacak).
5. Şema adımı bitince: projeyi kapatıp diskten yeniden açarak netlist ve DRC kontrolü yapılacak. Çift isimli tel kontrolü yapılacak.
6. Emin olmadığım her konu "doğrulanmadı" olarak işaretlenecek, tahmin "bilgi" gibi yazılmayacak.

---

## D) Firmware açılış ve çalışma kuralları (2026-12-17)
Eski Mega Pro kartı ~10 s'de hazır oluyordu. Sebep işlemci hızı değil, sırayla yapılan beklemelerdi: `delay(1000)`, bloklayan melodi, BNO055'in iki kez resetlenmesi, 1 s "kristal beklemesi", 3 s "sabit kal" beklemesi, AUX olmadan her E22 adımında sabit 100 ms, SD'de LOG000–999 araması. STM32'de aşağıdaki kurallar uygulanacak:

1. **Bloklayan `delay()` yok.** Tüm başlatma ve kalibrasyon adımları durum makinesi olarak yazılır. Ana döngü hiçbir zaman beklemede kalmaz (watchdog beslemesi ana döngüden yapıldığı için de şart).
2. **Paralel başlatma.** Tüm çevre birimleri aynı anda başlatılır. Bekleme süreleri toplanmaz, en uzunu kadar sürer (BNO055 POR ~650 ms).
3. **Telemetri hemen başlar** (hedef < 1 s). Durum alanında `KALIBRASYON`, `HAZIR`, `ARM` vb. yazar.
4. **Paraşüt algoritması hemen başlar, ama SAFE durumunda.** Kalibrasyon bitmeden ve arm edilmeden pyro ateşleyemez.
5. **E22 her açılışta yeniden yazılmaz.** Ayar okunur, beklenen ayarla karşılaştırılır, yalnızca farklıysa yazılır (modül kalıcı kaydediyor). Mod geçişlerinde sabit gecikme yerine **AUX** beklenir.
6. **Melodi ve bip arka planda çalar** (zamanlayıcı/PWM), hiçbir işi durdurmaz.
7. **BNO055 bir kez resetlenir.** Kütüphanenin `begin()` fonksiyonu içeride ayrıca resetliyorsa elle reset yapılmaz (Adafruit `begin()` içeride `SYS_TRIGGER=0x20` ile resetliyor).
8. **Kalibrasyon fiziksel süreyle sınırlı tutulur:** gyro bias için 1–2 s sarsıntısız ortalama. Rampada bias **sürekli kayan ortalama** ile güncellenir ve **ARM anında dondurulur** (sıcaklık kaymasına karşı). Rampa referans basıncı da aynı şekilde.
9. **W25Q'da devam adresi** açılışta ikili arama ile bulunur (ms mertebesinde). Dosya araması yok.
10. **Hedef süreler** yerde ölçülüp kayda geçirilmeli:
    - Soğuk başlangıç: telemetri < 1 s, tam hazır ~2–3 s
    - Sıcak başlangıç (uçuşta reset): < 300 ms (ayrıntılar 04_Watchdog_TPS3828)
11. **Ağır veri trafiği DMA ile yapılır** (UART RX/TX, SPI/W25Q, mümkünse I2C). CPU yalnızca veriyi işler. Kesme öncelikleri planlanır: zaman kritik (pyro/kalkış algılama) en yüksek.
