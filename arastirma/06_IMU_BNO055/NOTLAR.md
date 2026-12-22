# BNO055 (IMU) ve DFRobot SEN0253 (BNO055 + BMP280 birleşik modül)

> **KARAR (2026-12-17): SEN0253 kullanılacak.** İkinci, bağımsız barometre olarak DFRobot SEN0372 (BMP280) eklenecek, bkz. `../07_Barometre_BMP280/NOTLAR.md`. Bölüm D bu karara göre yazıldı.

Bu klasörde:
- `Bosch_BNO055_datasheet.pdf`: Bosch BNO055 datasheet
- `Bosch_BNO055_lehim_montaj.pdf`: Bosch lehim ve montaj talimatı
- `DFRobot_SEN0253_sema_V1.0.pdf`: SEN0253'ün **resmi şeması** (2018/9/26, V1.0)
- `adafruit-bno055-absolute-orientation-sensor.pdf`: Adafruit kılavuzu (eski kartta kullanılan)

---

## A) BNO055 – Roket için kritik sınırlamalar

### 1. ⚠️ Füzyon modunda ivmeölçer ±4 g'de kilitli
- Datasheet: Füzyon modlarında (NDOF, IMU, M4G…) ivmeölçer **±4 g aralığına ve 62.5 Hz'e otomatik ayarlanır**, kullanıcı ayarı ezilir ("Auto controlled in fusion").
- Bosch forumu: füzyon modunda 16 g **desteklenmiyor**. Füzyon moduna kısa süre bile girilirse ivmeölçer yeniden 4 g'ye döner. Roket uçuşu kaydeden bir kullanıcının verisi kalkışta 4 g'de kırpılmış (AMG moduna geçmeden önce füzyona girdiği için).
  - https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BNO055-acceleration-range-in-Fusion-mode-limited-to-4G/m-p/10971
  - https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BNO055-Range-in-Fusion-mode/m-p/13441
- **Sonuç:** L/M/N motorlarında kalkış ivmesi ~5–20 g. Füzyon modunda **itki fazının ivme verisi kaybolur.**
  - Ya **AMG (non-fusion) modunda ±16 g** okunur ve yönelim MCU'da hesaplanır,
  - Ya da **ayrı bir yüksek-g ivmeölçer** eklenir (ör. ADXL375 ±200 g, H3LIS331DL ±400 g; TR stoğu kontrol edilmeli).
  - Apogee tespiti ivmeye değil barometreye ve dikey hıza dayanmalı.
- 16 g'de bile N3300 sınıfı motorlarda tepe ivme 16 g'yi aşabilir. **Motor seçimi kesinleşince OpenRocket'ten tepe ivme kontrol edilmeli.**

### 2. I2C saat esnetme (clock stretching)
- BNO055 I2C'de **saati esnetiyor** (ölçülmüş ~180 µs). STM32 HAL ile takılmalar raporlanmış (BUSY bayrağında kilitlenme):
  - https://community.st.com/stm32-mcus-products-25/solved-stm32f4-i2c-master-clock-stretching-fail-82205
  - https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BNO055-Long-I2C-clock-stretching/m-p/58723
- **Donanım önlemi:** BNO055'i mümkünse **ayrı bir I2C hattına** koy (ör. I2C1 = BNO055, I2C2 = diğer sensörler). BNO055 kilitlenirse diğer sensörler etkilenmez.
- **Firmware önlemi:** I2C zaman aşımı ve **bus recovery** (SCL'yi GPIO olarak 9 kez toggle) yazılmalı. 6 Eylül olayından ders: hiçbir sürücü sonsuz döngüde beklememeli. BNO055'in RST pini MCU'ya bağlanmalı, takılırsa donanım reset'i atılabilsin.

### 3. Açılış süresi
- POR'dan konfigürasyon moduna kadar **en fazla 400 ms** (datasheet TPOR). Firmware ilk okumadan önce beklemeli.

### 4. Kristal
- 32.768 kHz harici kristal füzyonun zaman doğruluğunu iyileştirir. SEN0253'te **kristal takılı** (şemada X1 32.768 kHz, 2×10 pF).

### 5. Manyetometre
- Buck bobini (L2), pyro akım yolu, XT30 kabloları ve mıknatıslı parçalar BNO055'ten uzak olmalı. Bobin ekranlı (SRP5030T) ✅. 10 A pyro akımı geçerken manyetometre verisi bozulur, bu beklenen bir durum.

---

## B) DFRobot SEN0253 – Şemadan çıkanlar (resmi PDF)
| Özellik | Değer |
|---|---|
| Boyut | 32 × 27 mm |
| Besleme | 3.3–5 V (VCC), **kart üzerinde LP5907 3.3V LDO** |
| I2C seviye çevirici | **Var**: 2× SI2302 MOSFET (BSS138 tipi), iki tarafta da 10 kΩ pull-up |
| Header pinlerinde | **220 Ω seri dirençler** (koruma) |
| BNO055 adresi | 0x28 (I2C_ADDR pini ile 0x29) |
| BMP280 adresi | **0x76, sabit** (SDO GND'de) |
| BNO055 kristali | 32.768 kHz takılı ✅ |
| Dışarı verilen pinler | VCC, GND, SCL, SDA, nBOOT, RST, INT, I2C_ADDR, PS1, PS2, BL_IND |
| Bağlantı | Gravity 4 pin I2C (PH2.0 JST tipi) + pinler |
| Kütüphaneler | https://github.com/DFRobot/DFRobot_BNO055 · https://github.com/DFRobot/DFRobot_BMP280 |
| Wiki | https://wiki.dfrobot.com/sen0253/ |

---

## C) Karar analizi: SEN0253 mı, ayrı BNO055 + BMP280 modülleri mi?

### Birleşik modülün artıları
1. **Tek I2C bağlantısı, tek montaj, tek konnektör.** Daha az kablo, daha az temas noktası. Titreşimde en sık arıza kablo ve konnektör olduğu için bu önemli bir artı.
2. Kart üstünde LDO (LP5907, düşük gürültülü) var. Sensörler kendi temiz beslemesini alıyor, bizim +3V3_PER gürültüsünden yalıtılıyor.
3. BNO055 kristali takılı, Bosch referansına uygun ve test edilmiş bir tasarım.
4. 220 Ω seri dirençler ve seviye çevirici pinleri ESD/kısa devreye karşı koruyor.
5. Küçük (32×27 mm). IMU ve barometre aynı noktada olduğu için montaj hizalaması tek seferde yapılıyor.

### Eksileri ve riskleri
1. ⚠️ **Stok riski:** Robotistan'da **"Tükendi"** (1.756,59 TL KDV dahil). DFRobot'ta da **"Out of Stock / Back Order"**. Bir İngiliz satıcı (The Pi Hut) ürünü arama sonucunda **"Discontinued"** (üretimi durdu) olarak listeliyor. Kesin değil, ama **tedarik edilemeyebilir.** Karar vermeden önce Robotistan'a stok tarihi sorulmalı. Yedek dahil **2 adet** bulunmazsa bu seçenek riskli.
2. **Sensör sınırları ayrı modüllerle aynı:** BNO055 4 g füzyon sınırı ve BMP280 300 hPa alt sınırı (≈ 9 km irtifa, bkz. `07_Barometre_BMP280`) birleşik kartta da geçerli. Birleşik kart performans kazandırmaz, yalnızca entegrasyonu kolaylaştırır.
3. **İki sensör aynı I2C hattında ve arkasında MOSFET seviye çevirici var.** BNO055 hattı kilitlerse BMP280'e de ulaşılamaz. Barometre apogee ve paraşüt kararı için **en kritik sensör.** Tek noktadan arıza riski var.
4. Gravity PH2.0 konnektör titreşimde gevşeyebilir. **Konnektör kullanılmamalı.** Pin header'a lehimli kablo veya kartımıza doğrudan lehimlenen pin header kullanılmalı, modül vidalanmalı veya yapıştırılmalı.
5. MOSFET seviye çevirici ve 10k pull-up'lar 400 kHz I2C'de kenarları yavaşlatır. **100 kHz** güvenli. 400 kHz için osiloskopla kontrol gerekir.

### Öneri
- **SEN0253 mantıklı bir seçim**, şu şartlarla:
  1. 2 adet (biri yedek) tedarik edilebiliyor olmalı.
  2. Kartımızda **ikinci, bağımsız bir barometre** olmalı. Ör. ana kartta ayrı I2C/SPI hattında bir BMP280/BMP388/MS5611. Böylece paraşüt kararı tek modüle bağlı kalmaz. Teknofest yönetmeliği zaten yedek sistem istiyor, bu konu yönetmelikten ayrıca kontrol edilmeli.
  3. Kalkış ivmesi için AMG modu veya ayrı bir yüksek-g ivmeölçer kullanılmalı.
- **Stok yoksa:** Ayrı BNO055 modülü (Adafruit 4646 / GY-BNO055) ve ayrı BMP280 modülü kullanılır, **farklı I2C hatlarına** bağlanır. Bu, 3. maddedeki tek noktadan arıza sorununu da çözer.
- **Kartta uygulanacak bağlantı (her iki seçenekte):** VCC ← +3V3_PER (veya 5V_SYS; modülde kendi LDO'su var), SDA/SCL ← MCU I2C (harici pull-up koyma, modülde 10k var), **RST ← MCU GPIO**, **INT ← MCU EXTI pini**. PS1/PS2 boş (I2C). nBOOT boş.

---

## D) SEN0253 – Detaylı araştırma ve kart entegrasyonu

### Şemadaki devre (SEN0253_schematics_V1.0, 2018)
- **Güç:** VCC → **LP5907MFX-3.3** (düşük gürültülü, 250 mA LDO) → 3.3V. 10 µF + 100 nF giriş/çıkış. 3.3V hattında 3.6 V koruma diyotu var.
- **BNO055:** VDD ve VDDIO 3.3V, 100 nF + 10 µF dekuplaj. XIN32/XOUT32'de 32.768 kHz kristal, 2×10 pF. COM3 = I2C_ADDR, PS1/PS2 dışarıda (varsayılan 0/0 = I2C). nRESET'te 10k pull-up, nBOOT_LOAD 10k pull-up.
- **BMP280:** CSB = 3.3V (I2C), SDO = GND → **0x76 sabit.**
- **I2C seviye çevirici:** 2× SI2302 N-MOSFET. Sensör tarafında 10k pull-up 3.3V'a, host tarafında 10k pull-up VCC'ye.
- **Header pinleri:** RST, INT, nBOOT, I2C_ADDR, PS1, PS2, BL_IND pinlerinin her birinde **220 Ω seri direnç** var.

### Mekanik ölçüler (kaynak: `../SEN0253-DXF/SEN0253.dxf`, DFRobot resmi DXF, birim mm)
Ölçüler DXF'ten script ile okundu. Orijin **kartın sol alt köşesi**, kart DXF'teki yönüyle duruyor.
| Öğe | Değer |
|---|---|
| Kart dış ölçüsü | **32.0 × 27.0 mm**, dört köşe **R3.5** yuvarlatılmış, kalınlık 1.6 mm |
| Toplam yükseklik | Kart altından en yüksek parçaya **7.2 mm** (yandan görünüş) |
| Montaj delikleri | **2 adet, Ø3.1 mm** (M3), ikisi de **sol kenarda**: (3.5, 3.5) ve (3.5, 23.5). Delikler arası 20.0 mm. Çevresinde Ø5.8 mm vida başı alanı. |
| Pin header (P2) | **9 pin, 2.54 mm aralık, delik Ø0.9 mm**, alt kenara paralel tek sıra. Pinlerin konumu y = 1.82, x = 8.23 … 28.55. |
| Sağ kenar | Montaj deliği yok. Mekanik destek 9 pinli header'dan geliyor. |

**Pin sırası** (şema PDF'indeki netlist'ten çıkarıldı):
- **P2, 9 pin:** 1 VCC, 2 GND, 3 nBOOT, 4 RST, 5 INT, 6 I2C_ADDR, 7 PS2, 8 PS1, 9 BL_IND. 3–9 numaralı pinlerin her birinde 220 Ω seri direnç var.
- **P1, Gravity PH2.0 4 pin:** 1 SDA (D), 2 SCL (C), 3 GND, 4 VCC.
- ⚠️ **P2'nin 1. pini DXF'te işaretli değil**, sol uçta mı sağ uçta mı olduğu belli değil. Footprint çizilmeden önce modülün fotoğrafından veya silkscreen'inden **doğrulanmalı**.

> ⚠️ **ÖNEMLİ: SDA ve SCL, 9 pinli header'da YOK. I2C yalnızca Gravity PH2.0 konnektöründe (P1).** Bu yüzden "sadece header'ı lehimle" yaklaşımı tek başına yetmiyor. Seçenekler:
> - **a) (önerilen)** P2 header ile karta lehimle: besleme, RST, INT ve mekanik tutunma buradan gelir. 2 delikten M3 vida ile sabitle. I2C'yi **kısa (≤ 5 cm) bir PH2.0 kablosuyla** karttaki bir JST PH 4 pin sokete bağla. Konnektörleri **silikon veya epoksi ile sabitle** (staking). PH'nin pozitif kilidi yok, yalnızca sürtünmeyle tutuyor.
> - **b)** PH2.0 konnektörünün pedlerine (veya söküp yerine) 2 ince tel (SDA/SCL) lehimle, karttaki pedlere bağla, sonra staking uygula. Daha sağlam ama modüle müdahale gerektirir.
> - VCC ve GND'yi hem P2'den hem P1'den vermek sorun değil, aynı net. Toprak dönüşü kısalır.
>
> **KARAR (2026-12-17): Seçenek b. SDA/SCL, P1 pedlerine tel lehimlenerek alınacak.** Bkz. aşağıdaki "Tel bağlantısı" bölümü.

### Tel bağlantısı (SDA/SCL), uygulama kuralları
1. **Tel sayısı ve yolu:** 2 tel (SDA, SCL). VCC ve GND P2 header'dan geliyor, P1'e bunlar için tel çekilmez.
2. **Lehim noktası:** PH2.0 konnektörü **sökülmeden**, ayaklarına (pin 1 SDA, pin 2 SCL) lehimlenir. Sökmek sıcak hava gerektirir ve yakındaki parçalara zarar verebilir. Konnektöre kablo takılmaz.
3. **Tel:** AWG 28–30, **silikon izoleli** (lehimde erimez, esnek). Her tel **≤ 5 cm**, mümkün olduğunca kısa. 2 telin uzunluğu yakın olmalı.
4. **Bizim karttaki karşılık:** SEN0253 footprint'inin içine veya hemen yanına **2 adet kaplamalı delik (PTH)**, delik ~0.8 mm, ped ~1.6 mm. Silkscreen'e `SDA` ve `SCL` yazılır. Delikler P1'in modül üzerindeki konumuna en yakın yere konur.
   - ⚠️ **P1'in modül üzerindeki konumu DXF'te yok** (SMD parça olduğu için çizilmemiş). Modülün fotoğrafından veya ölçerek bulunmalı.
5. **Gerilim azaltma ve titreşim:** Lehimden hemen sonra tel, her iki uçta **RTV silikon veya epoksi ile sabitlenir.** Sıcak tutkal kullanılmaz, ısıda yumuşar. Tel serbest sallanmamalı, kart yüzeyine yatırılıp ortadan da yapıştırılır.
6. **Seri direnç (isteğe bağlı):** Karttaki SDA/SCL hattına 0 Ω (veya 33 Ω) yer ayrılabilir. Gerekirse sinyal halkalanması bastırılır, hat ayrılarak hata ayıklanır.
7. **Test:** Montajdan sonra, sallama testi sırasında I2C okumasında hata sayısı izlenmeli (ör. 10 dk, 0 NACK beklenir).

**EasyEDA ipucu:** DXF, EasyEDA Pro'da footprint'e veya mekanik katmana import edilebilir. Delik ve header konumları elle girilmek yerine import ile alınmalı, sonra yukarıdaki tabloyla karşılaştırılmalı.

### Bizim karta bağlantı
| SEN0253 pini | Bağlantı | Neden |
|---|---|---|
| VCC | **+3V3_PER** | Host tarafı pull-up'lar VCC'ye çekili. 3.3V verilirse I2C seviyesi 3.3V olur. LP5907 düşümü bu akımda (~13 mA) birkaç mV, sensörler ~3.29 V ile çalışır. |
| GND | GND | |
| C (SCL), D (SDA) | **MCU I2C1** (yalnızca bu modül). **Ek pull-up yok**, modülde 10k var. | BNO055 hattı kilitlerse SEN0372 etkilenmesin |
| RST | **MCU GPIO** (açık-drain çıkış) | BNO055 takılırsa veya clock stretching'de kalırsa donanım reset'i. 220 Ω modülde var. |
| INT | **MCU EXTI pini** | Veri hazır / hareket kesmesi (isteğe bağlı ama ucuz) |
| I2C_ADDR | Boş (0x28) | |
| PS1, PS2 | Boş (0/0 = I2C) | |
| nBOOT, BL_IND | Boş | nBOOT düşük çekilirse BNO055 bootloader'a girer. **Kesinlikle boşta bırakılmalı.** |

- **Montaj:** Yukarıdaki "Mekanik ölçüler" bölümüne bakın. Montaj P2 header + 2× M3 vida ile yapılacak. SDA/SCL, P1 ayaklarına lehimli 2 tel ile karttaki PTH pedlere gelecek, RTV/epoksi ile sabitlenecek.
- **Yön:** BNO055 eksenleri modül üzerinde işaretli. Roket ekseni (dikey) hangi BNO055 eksenine denk geliyorsa firmware'de `AXIS_MAP_CONFIG` ona göre ayarlanmalı. Montaj yönü kartta silkscreen ile işaretlenmeli.

### Uçuşta reset sonrası (bkz. `../04_Watchdog_TPS3828/NOTLAR.md`)
- MCU reset olunca BNO055 **resetlenmez ve yeniden yapılandırılmaz.** Beslemesi kesilmediği için kalibrasyonu durur. Sıcak başlangıçta yalnızca okumaya devam edilir.
- BNO055 de reset olmuşsa kalibrasyon profili (0x55–0x6A) backup SRAM'den geri yazılır. Uçuşta asla yeniden kalibrasyon beklenmez.

### Bilinen sorunlar ve firmware notları
1. **Kalibrasyon kaydı/geri yükleme güvenilmez:** Forumlarda ofsetlerin geri yüklense de tutmadığı, BNO055'in kendi kalibrasyonunu yazdığı ve magnetometre Z ofsetinin geri yüklenmediği raporlanmış.
   - https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BNO055-Cannot-restore-calibration-only-MZ-is-not-restoring/td-p/6189
   - https://forum.arduino.cc/t/imu-bno055-problem-to-set-offsets-and-radius-for-calibration-after-por/653811
   - Roket için magnetometre ve heading zaten güvenilmez (pyro akımı, motor kasası). **Yönelim için gyro entegrasyonu + ivme yeterli.** Kalibrasyona bağımlı olmayan bir AMG akışı tercih edilmeli.
2. **Yazılımsal reset sonrası cevap vermeme** raporu var (dahili/harici osilatör seçimi ile ilişkili olabilir): https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BNO055-Calibration-Reset/m-p/87433 → **Donanımsal RST pini bu yüzden MCU'ya bağlanmalı.**
3. **Modülün algılanmaması** (ESP32/Due ile) raporları var: https://www.dfrobot.com/forum/topic/16849 · https://dfrobot.com/forum/topic/26176. Muhtemel nedenler: clock stretching ve 400 kHz. **100 kHz ile başlanmalı.**
4. Bosch forumunda BNO055'in **yeni tasarımlar için önerilmediği** (NRND) belirtiliyor. Teknofest 2027 için sorun değil, ama tedarik zorlaşabilir. **Yedek modül şimdiden alınmalı.**
5. Açılışta **≥ 650 ms beklenmeli** (POR maks 400 ms + mod geçişi). Mod değişiminden sonra 7–19 ms beklenmeli (datasheet).

### Stok (tekrar)
- Robotistan'da "Tükendi", DFRobot'ta "Out of stock". **Sipariş/stok tarihi kesinleşmeden şema ve PCB'de bu modüle göre footprint çizilebilir**, ama 2 adet tedarik edilene kadar plan B (ayrı Adafruit/GY BNO055 modülü) not edilmeli. Pin uyumu farklı olduğu için PCB'de geçiş zor olur.

## YouTube / GitHub
- Adafruit BNO055 kütüphanesi: https://github.com/adafruit/Adafruit_BNO055
- Bosch BNO055 sürücüsü: https://github.com/boschsensortec/BNO055_driver
- Arama: https://www.youtube.com/results?search_query=bno055+rocket+flight+computer
