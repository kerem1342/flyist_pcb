# BMP280 Barometre – Tasarım Notları

## KARAR: İkinci (bağımsız) barometre = DFRobot SEN0372 "Fermion: BMP280"
- Satıcı: Direnc.net, https://www.direnc.net/bmp280-dijital-basinc-sensoru-modulu, 677,82 TL KDV dahil. Stok sayfada yazmıyor, "Sepete ekle" aktif.
- Wiki: https://wiki.dfrobot.com/BMP280_Digital_Pressure_Sensor_Module_SKU_SEN0372
- Şema bu klasörde: `DFRobot_SEN0372_BMP280_modul_sema.pdf` (V1.0, 2020/9/14)

### Şemadan çıkanlar
| Özellik | Değer |
|---|---|
| Besleme (VCC) | 3.3–5.5 V. Kart üzerinde **ME6206A30 LDO → 3.0 V** |
| Seviye çevirici | **Var**: 2× 2N7002 MOSFET. Her iki tarafta 10 kΩ pull-up (host tarafı **VCC'ye** çekili) |
| Arayüz | Yalnızca I2C (CSB yüksekte sabit) |
| Adres | ADDR pini (SDO) **10 kΩ ile GND'ye** → **0x76 varsayılan.** ADDR pini veya lehim jumper'ı ile 3V3'e çekilirse **0x77** |
| Pinler | VCC, GND, SCL, SDA (+ ADDR pedi) |
| Boyut | Wiki 16.5 × 12.5 mm (Direnc.net 18 × 11.5 mm diyor), **2 montaj deliği** (Ø2 mm iç, 13 mm aralık) |

### ⚠️ Dikkat edilecekler
1. **Adres çakışması:** SEN0253'teki BMP280 da **0x76 (sabit).** Aynı I2C hattına bağlanırlarsa çakışırlar. Zaten tek noktadan arızayı önlemek için **SEN0372 ayrı bir I2C hattına** bağlanacak (ör. SEN0253 → I2C1, SEN0372 → I2C2). Ek önlem olarak SEN0372'nin ADDR'ı 0x77'ye alınabilir; ileride aynı hatta bağlanması gerekirse sorun çıkmaz.
2. **VCC = +3V3 (veya +3V3_PER) verilmeli, 5V verilmemeli.** Host tarafı pull-up'lar VCC'ye bağlı. 5V verilirse SDA/SCL 5V'a çekilir. STM32'nin I2C pinleri (PB6–PB11) FT olduğu için zarar görmez, ama gereksiz risk.
3. Modülde zaten 10k pull-up var, **kartımıza ayrıca I2C pull-up konmamalı.** (Sadece modül takılı değilken hat boşta kalmasın diye 47k gibi zayıf bir pull-up düşünülebilir.)
4. 3.3 V VCC ile ME6206A30'un çıkışı ~3.0 V olur (düşüm birkaç mV, akım < 1 mA). BMP280 için uygun.
5. **Montaj:** 2 delikten M2 vidayla sabitlenmeli. Pin header'lar karta lehimli olmalı, kablo kullanılacaksa kilitli konnektörlü olmalı.
6. **İki barometrenin konumu:** İkisi de aynı statik port bölmesinde olmalı ama birbirinin ısısından ve hava akışından etkilenmeyecek şekilde. Uçuşta iki okuma karşılaştırılır, biri saparsa (ör. > 5 hPa) diğerine güvenilir. Paraşüt kararı **en az bir sensörün** apogee onayıyla verilir. Bu oylama mantığı firmware'de tanımlanmalı.

### Neden iki BMP280 iyi bir seçim (ve sınırı)
- ✅ Bağımsız hat, bağımsız modül, bağımsız LDO. Biri kilitlenir veya kopar ise diğeri çalışır.
- ⚠️ **Aynı sensör modeli.** Ortak tasarım zayıflıkları iki sensörde birden görülür: 300 hPa alt sınırı (~9 km), ışık hassasiyeti, Mach etkisi. Bu durumda yedeklilik işe yaramaz. Apogee ~8 km'nin altında kalıyorsa sorun yok. Motor seçimi kesinleşince tekrar değerlendirilmeli.

Bu klasörde:
- `Bosch_BMP280_datasheet.pdf` (rev 1.26)
- `Bosch_BMP280_lehim_montaj.pdf` (Handling, soldering & mounting instructions)

## ⚠️ Ölçüm aralığı: 300–1100 hPa
- 300 hPa standart atmosferde **≈ 9.16 km deniz seviyesinden yükseklik** demek. Bunun üstünde sensör aralık dışına çıkar.
- Fırlatma alanı (Aksaray / Tuz Gölü civarı) ≈ 900–1000 m. Yani **yerden ~8 km'nin üstündeki apogee'ler ölçülemez.** N3300 sınıfı motorla hedef irtifa bu sınıra yaklaşabilir. **Motor seçimi kesinleşince OpenRocket'ten apogee kontrol edilmeli.** Gerekirse daha geniş aralıklı bir barometre seçilir (ör. MS5611 10–1200 hPa, BMP388/390 300–1250 hPa da 300'de sınırlı; TR stoğu kontrol edilmeli).
- Mutlak doğruluk ±1 hPa (≈ ±8 m), göreli doğruluk ±0.12 hPa (≈ ±1 m).

## Arayüz
- **CSB VDDIO'ya bağlıysa I2C**, düşükse SPI. Açılışta CSB yüksek olmalı.
- Adres: SDO = GND → 0x76, SDO = VDDIO → 0x77.
- ⚠️ Datasheet uyarısı: **VDDIO kapalıyken hiçbir arayüz pinini (SDI, SDO, SCK, CSB) yüksekte tutmayın.** Çip arayüz pinlerinden beslenir (back-powering) ve kilitlenebilir. Sensör beslemesi MCU'dan ayrı kesilecekse I2C pull-up'ları da sensörün beslemesinden alınmalı.

## Montaj ve lehim (Bosch HSMI)
- Kılıf 8 pinli LGA, metal kapakta **havalandırma deliği** var. Delik kapatılmamalı, içine lehim pastası, flux, konformal kaplama veya reçine girmemeli.
- **Buhar fazlı (vapor-phase) lehimleme kullanılmamalı.** Sıvı sensöre zarar verir.
- Elle rework sınırı yaklaşık 260 °C / 40 s (BME280 belgesi). Aşılırsa ofset kayar.
- Lehimden sonra **ultrasonik temizleme yapılmamalı.**

## Uçuşta doğru ölçüm için (genel bilgi)
- **Işık:** MEMS basınç sensörleri doğrudan güneş ışığından etkilenebilir. Sensör opak bir köpükle kapatılmalı.
- **Hava akışı:** Gövde içindeki türbülans ve dinamik basınç ölçümü bozar. Aviyonik bölmesinde 3–4 eşit aralıklı **statik port deliği** olmalı. Sensör üstüne hava akışını yavaşlatan açık hücreli bir sünger konabilir.
- **Isı:** Sensör, LDO ve buck gibi ısınan parçalardan uzak olmalı. BMP280 sıcaklık kompanzasyonu yapıyor ama ani sıcaklık değişimleri hata üretir.
- **Mach etkisi:** Ses hızına yaklaşırken basınç okumaları sapar. Firmware'de apogee tespiti için Mach kilidi (ivme veya zaman bazlı) gerekir.

## Kaynaklar
- Bosch BMP serisi tasarım rehberi: https://community.bosch-sensortec.com/knowledge-base-pg631enp/post/bmp-series-pressure-sensor-design-guide-i2NcbbGUmE05i9D
- Würth MEMS sensör PCB tasarım ve lehim rehberi (ANM001): https://www.we-online.com/components/media/o158575v410%20ANM001_MEMS_Sensor_PCB_Design_and_Soldering_Guideline_V1_3.pdf
- Adafruit BMP280 kütüphanesi: https://github.com/adafruit/Adafruit_BMP280_Library
