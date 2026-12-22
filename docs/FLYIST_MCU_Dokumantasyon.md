# FLYIST 2027 Uçuş Bilgisayarı – İşlemci (MCU) Bölümü

Proje: `FLYIST_Ucus_Bilgisayari` (EasyEDA Pro, .eprj3, A3 sayfa, Schematic1 / P1)
Şema görüntüsü: `FLYIST_MCU_Sema_v2.png`
Kaynaklar: ST AN4488 (STM32F4 donanım başlangıç rehberi), STM32F405xx datasheet (DS8626), ST AN2867 (osilatör tasarımı)

## Tasarım hedefi
Roket içinde, yüksek titreşim / şok ve yanında LoRa vericisi (yüksek RF gürültüsü) varken
işlemcinin **asla kilitlenmemesi ve kapanmaması**. Bunun için üç katman var:
1. **Temiz güç:** her VDD pinine ayrı dekuplaj, bulk kondansatör, RF için 100pF C0G, ADC beslemesi (VDDA) ferrit + LC filtreyle ayrılmış.
2. **Dış denetim:** TPS3828 gerilim denetleyici + bağımsız (harici) watchdog. MCU donarsa ya da gerilim düşerse temiz bir reset gelir.
3. **Güvenli varsayılanlar:** BOOT0 pull-down (uçuşta yanlışlıkla bootloader'a girmez), NRST'de EMI filtresi, saat arızasında CSS ile dahili osilatöre geçiş.

## Parça listesi ve görevleri

| Ref | Değer / Parça | LCSC | Kılıf | Görevi / neden |
|---|---|---|---|---|
| U1 | STM32F405RGT6 | C15742 | LQFP-64 | Ana işlemci. 168 MHz Cortex-M4F, 1 MB flash. U1.1 = GPIO pinleri, U1.2 = güç pinleri (iki parçalı sembol). |
| C1–C4 | 100nF X7R 50V (CL10B104KB8NNNC) | C1591 | 0603 | Her VDD pinine (19, 32, 48, 64) bir tane. Yüksek frekanslı akım darbelerini pinin dibinde karşılar (AN4488). |
| C5 | 100nF X7R | C1591 | 0603 | VBAT dekuplajı. Pil yok, VBAT → +3V3 (AN4488 önerisi). |
| C6 | 10uF X5R 25V (CL21A106KAYNNNE) | C15850 | 0805 | +3V3 bulk kondansatörü. AN4488: en az 4.7uF, tipik 10uF. Ani akım çekişlerinde gerilim çökmesini önler. |
| C7 | 100pF C0G (CL10C101JB8NNNC) | C14858 | 0603 | +3V3'te LoRa (433/868 MHz) bandındaki RF gürültüsünü kısa devre eder. 100nF bu frekansta etkisiz kalır. |
| FB1 | Ferrit 600Ω@100MHz (Murata BLM18KG601SN1D) | C85833 | 0603 | +3V3 → VDDA filtresi. Analog besleme (ADC referansı) dijital ve RF gürültüsünden ayrılır. VDDA akımı küçük; parçanın 1.3A anması fazlasıyla yeterli. |
| C8 | 1uF X5R (CL10A105KB8NNNC) | C15849 | 0603 | VDDA dekuplajı (AN4488: 1uF + 100nF). |
| C9 | 100nF X7R | C1591 | 0603 | VDDA dekuplajı. |
| C10 | 100pF C0G | C14858 | 0603 | VDDA'da RF gürültü bastırma. |
| C11, C12 | 2.2uF X5R 16V (CL10A225KO8NNNC) | C23630 | 0603 | VCAP_1 / VCAP_2. Dahili 1.2V çekirdek regülatörünün kararlılığı için **zorunlu**: 2×2.2uF, ESR < 2Ω (datasheet C_EXT). |
| Y1 | 8 MHz kristal, CL=12pF, ±10ppm (CJ13-080001210B20) | C2875274 | SMD3225-4P | HSE saat kaynağı. PLL ile 168 MHz, USB için 48 MHz üretilir. |
| C13, C14 | 15pF C0G (CL10C150JB8NNNC) | C1644 | 0603 | Kristal yük kondansatörleri. Hesap: C = 2×(CL − Cstray) = 2×(12 − 4) = 16pF → 15pF (AN2867). |
| R1 | 0Ω (0603WAF0000T5E) | C21189 | 0603 | OSC_OUT seri direnci (Rext). Şimdilik 0Ω. Gerekirse kristalin sürücü seviyesini düşürmek için değeri değiştirilebilir (AN2867). |
| U2 | TPS3828-33DBVR | C20032 | SOT-23-5 | Gerilim denetleyici + harici watchdog. **Açık-drain** çıkış (NRST çift yönlü olduğu için push-pull değil). Eşik 2.93V, reset süresi 200ms. |
| C15 | 100nF X7R | C1591 | 0603 | U2 besleme dekuplajı. |
| R2 | 10kΩ (0603WAF1002T5E) | C25804 | 0603 | NRST pull-up. Açık-drain U2 çıkışı için. MCU'nun dahili ~40k pull-up'ını destekler, gürültüye karşı daha sağlam yapar. |
| C16 | 100nF X7R | C1591 | 0603 | NRST EMI filtresi. Gürültü kaynaklı yanlış reseti önler (AN4488). |
| SW1 | Tactile buton (TS-1187A-B-A-B) | C318884 | SMD 5.1×5.1 | Elle reset (U2 MR#). Basınca U2 temiz bir 200ms reset üretir. |
| R3 | 10kΩ | C25804 | 0603 | BOOT0 pull-down. Normalde flash'tan açılış, uçuşta bootloader riski yok. |
| SW2 | Tactile buton | C318884 | SMD 5.1×5.1 | BOOT butonu. Basılı tutup reset → sistem bootloader'ı (USB DFU / UART). |
| R4 | 1kΩ (0603WAF1001T5E) | C21190 | 0603 | SW2 ile seri. BOOT0 pinini +3V3'e doğrudan kısa devre etmez, akımı sınırlar. |
| R5 | 10kΩ | C25804 | 0603 | BOOT1 (PB2) pull-down → BOOT1 = 0. |
| J1 | 1×6 2.54mm pin header (B-2100S06P-A110) | C124380 | THT | SWD programlama/hata ayıklama: 1=3V3, 2=SWCLK, 3=GND, 4=SWDIO, 5=NRST, 6=SWO. ST-Link ile bağlanır. |

## Net (bağlantı) özeti
- **+3V3:** VDD (19, 32, 48, 64), VBAT (1), C1–C7, FB1 girişi, U2 VDD, R2, SW2, J1-1
- **VDDA:** U1-13, FB1 çıkışı, C8–C10
- **GND:** VSS (18, 63), VSSA (12) ve tüm dekuplajların dönüşü
- **NRST:** U1-7, U2 RESET#, R2, C16, J1-5
- **WDI:** U1-11 (PC3) → U2 WDI
- **OSC_IN / OSC_OUT / HSE_DRV:** PH0 ↔ Y1-1 / PH1 ↔ R1 ↔ Y1-3
- **SWDIO / SWCLK / SWO:** PA13 / PA14 / PB3 → J1
- **BOOT0 / BOOT1:** U1-60 / U1-28 (PB2)
- **VCAP1 / VCAP2:** U1-31 / U1-47 → C11 / C12

## DRC sonucu
**Hata yok.** Yalnızca uyarılar var:
- `CHECKFLOATPIN`: Kullanılmayan GPIO pinleri boşta. Bu beklenen bir durum, çünkü bu pinler sensör, LoRa ve flash bölümlerinde kullanılacak.
- `ONENETNAME`: Güç bayrağına ya da etikete bağlanan kısa tel parçalarının otomatik isimleri. Netlist doğru çıktı, bağlantıları etkilemiyor.

## Firmware'de yapılması gerekenler (donanım bunlara göre tasarlandı)
1. **WDI (PC3)'e ≤ 300 ms'de bir kısa darbe verin** (yüksek → birkaç µs → düşük). TPS3828 sayacı **yalnızca düşen kenarda** sıfırlar. *(2026-12-17 düzeltmesi: önceki "≤ 500 ms'de bir toggle" kuralı düşen kenarı 1 s'de bir üretir. Bu, minimum 0.9 s zaman aşımını aşar.)* Besleme yalnızca ana döngüde, tüm görevler sağlıklıysa yapılır, ISR'den yapılmaz. TPS3828 zaman aşımı (datasheet): **minimum 0.9 s**, tipik 1.6 s, maksimum 2.5 s. Tasarımda minimum değer (0.9 s) esas alınır. 300 ms'de bir düşen kenar 3 kat pay bırakır. *(2026-12-17 düzeltmesi: önceki sürümde "en kötü ~1.1 s" yazıyordu, yanlıştı.)* PC3 açılışta yüksek empedanslı (boşta) olduğu için watchdog bootloader sırasında kapalı kalır, firmware sürmeye başlayınca devreye girer.
2. **IWDG'yi de açın** (dahili bağımsız watchdog). U2 ile birlikte iki kat koruma sağlar.
3. **BOR seviyesini 3 yapın** (option byte, 2.83V). Pil düştüğünde MCU bozuk çalışmak yerine temiz şekilde reset'te bekler.
4. **HSE + CSS (Clock Security System) açık olsun.** Titreşimle kristal durursa MCU otomatik olarak HSI'ya geçer ve NMI kesmesi gelir; burada güvenli moda geçilebilir.
5. Kullanılmayan pinleri **analog giriş** moduna alın (gürültü toplamaz, akım azalır).

## PCB yerleşimi için notlar (LoRa gürültüsü ve titreşim)
- **2 katman (karar):** alt katman mümkün olduğunca kesintisiz GND düzlemi; üst katmanda boş alanlar GND dökümü + bol via dikişi. Alt katmanda sinyal yolu kısa tutulmalı, GND düzlemi bölünmemeli. LoRa modülü ve anteni MCU'dan olabildiğince uzakta, kartın bir ucunda olmalı.
- C1–C4 her VDD pinine en fazla 2–3 mm mesafede olmalı, GND'ye via ile kısa bağlanmalı. 100pF'ler pine en yakın yerde.
- Y1, C13, C14 MCU'nun PH0/PH1 pinlerine çok yakın olmalı. Kristalin altı ve çevresi GND ile doldurulmalı (guard ring). Altından sinyal hattı geçmemeli.
- Kristal titreşime en dayanıklı olsun diye kartın ortasına yakın, kart vidalarının yakınına konmalı. Kart sabitlemesinde sönümleyici (örn. silikon ara parça) kullanılabilir.
- NRST hattı kısa tutulmalı, C16 MCU pinine yakın olmalı.
- Uçuşta J1'e kablo takılı kalmamalı.

## Açık konular / kontrol edilecekler
- **Y1 ESR değeri** LCSC kaydında yok. Kristalin datasheet'inden ESR'nin ≤ 100Ω olduğu ve kazanç marjının > 5 olduğu doğrulanmalı (AN2867).
- **Alternatif (daha dayanıklı):** Titreşime en dayanıklı seçenek bir MEMS osilatör, örneğin SiT2001BI 3.3V, LCSC'de 12 MHz C22398658 var. HSE "bypass" modunda OSC_IN'e bağlanır, kristal ve yük kondansatörleri kalkar. İsterseniz bu varyantı da çizebilirim.
- **SW1/SW2 pin eşleşmesi:** Sembolde 1–2 ve 3–4 pinleri kendi aralarında bağlı kabul edildi; anahtarlama 1 ile 3 arasında. Butonun datasheet'inden doğrulanmalı.
- +3V3 hattı güç bölümünden (2S Li-ion → regülatör) gelecek. O bölüm henüz çizilmedi.
- Projede boş bir "Schematic1_1 / Board1" kaldı (ilk denemeden). Silinebilir.

---

# USB-C Girişi ve ESD Koruma Bölümü (2026-12-09 eklendi)

## Amaç
USB-C sadece yerde kullanılır: firmware yükleme (DFU), test, Serial ve yerde besleme. Uçuşta kablo takılı olmaz. Bu yüzden asıl hedef şunlar:
- Konnektörden gelen ESD darbesi, hatalı kablo ya da aşırı akım karta zarar vermesin.
- USB hattı, uçuşta yanındaki LoRa'dan parazit toplayıp MCU'ya taşımasın.

Koruma sırası (konnektörden MCU'ya): **J2 → U3 ESD → F1 PTC sigorta → FB2 ferrit → D1 TVS → C17/C18 → D2 Schottky → VUSB_5V**. Veri hattı: **J2 → U3 → L1 ortak mod bobini → R6/R7 22Ω → PA12/PA11**.

## Parça listesi ve görevleri

| Ref | Parça / Değer | LCSC | Kılıf | Görevi ve neden seçildi |
|---|---|---|---|---|
| J2 | USB-C 16 pin dişi (HRO TYPE-C-31-M-12) | C165948 | SMD + THT gövde bacakları | USB 2.0 girişi. Gövde bacakları delikten lehimlendiği için titreşim ve kablo çekmesine dayanıklı. A6/B6 ve A7/B7 birleştirildi, kablo iki yönlü takılabilir. SBU1/SBU2 kullanılmıyor. |
| R10, R11 | 5.1kΩ %1 | C23186 | 0603 | CC1 ve CC2'den GND'ye, **ayrı ayrı**. Şarj cihazına "ben 5V isteyen cihazım" der. Bunlar olmazsa USB-C şarj cihazları 5V vermez. Tek direnci paylaştırmak standarda aykırı. |
| R12 | 1MΩ | C22935 | 0603 | Konnektör gövdesini (SHIELD) GND'ye yüksek dirençle bağlar. Gövdede biriken statik elektrik yavaşça boşalır, toprak döngüsü oluşmaz. |
| C19 | 4.7nF 100V X7R | C327158 | 0603 | R12'ye paralel. Gövdeye gelen hızlı ESD/RF darbesini GND'ye kısa yoldan aktarır. 100V seçildi, çünkü darbe anında gerilim yüksek olur. |
| U3 | USBLC6-2SC6 (ST) | C7519 | SOT-23-6 | USB D+/D− hatları ve VBUS için ESD koruma dizisi. IEC 61000-4-2 ±8kV (temas) dayanımı. Düşük kapasitansı (~3.5pF) USB sinyal kalitesini bozmaz. **Konnektöre en yakın parça olmalı.** |
| F1 | PTC sigorta 500mA tutma / 1A atma, 6V (SMD1206P050TF) | C146251 | 1206 | Kısa devre veya aşırı akımda kendiliğinden açılır, soğuyunca tekrar kapanır. USB portunu ve kart hatlarını korur. |
| FB2 | Ferrit boncuk 220Ω@100MHz, 2A, 45mΩ (Murata BLM21PG221SN1D) | C85840 | 0805 | Ferromanyetik SMD filtre. VBUS hattındaki yüksek frekanslı parazitin (USB kablosundan ya da LoRa'dan) karta girip çıkmasını engeller. 2A kapasitesi ve düşük direnci sayesinde gerilim düşümü ihmal edilebilir. |
| D1 | TVS diyot 5V tek yönlü (SMF5.0A) | C132591 | SOD-123FL | VBUS'taki aşırı gerilim darbelerini (hot-plug, kötü şarj cihazı) 9.2V'ta keser. 200W darbe kapasitesi var. Katot VBUS_F'te. F1'den sonra konduğu için sürekli aşırı gerilimde TVS akım çekince F1 açılır ve TVS yanmaz. |
| C17 | 10µF 25V X5R | C15850 | 0805 | VBUS toplu (bulk) kondansatörü. USB standardının izin verdiği 10µF sınırında. 25V seçildi, çünkü DC bias altında kapasitans kaybı azalır. |
| C18 | 100nF 50V X7R | C1591 | 0603 | VBUS yüksek frekans dekuplajı. |
| D2 | Schottky 1A 40V (B5819W) | C8598 (JLC Basic) | SOD-123 | USB 5V'u güç bölümüne (VUSB_5V) aktarır. **Pil hattıyla diyotla birleşecek, böylece USB pile ya da pil USB portuna geri besleme yapamaz.** Schottky olduğu için düşüm yalnızca ~0.3–0.45V. |
| R8 | 22kΩ %1 | C31850 (Basic) | 0603 | VBUS algılama bölücüsü, üst direnç. |
| R9 | 39kΩ %1 | C23153 (Basic) | 0603 | Bölücünün alt direnci. 5V → 3.2V, PA9'a gider (USB_VBUS_SENSE). Firmware USB takılı mı bilir, örneğin "USB takılıyken pyro kanallarını kilitle" kuralı yazılabilir. |
| L1 | Ortak mod bobini 90Ω@100MHz, 400mA (TDK ACM2012-900-2P-T002) | C19972 | 2012 (0805) | USB D+/D− çiftinde ortak mod parazitini (iki hatta aynı anda binen gürültü) bastırır, faydalı diferansiyel USB sinyalini geçirir. LoRa gibi RF kaynaklarına karşı ve kablonun anten gibi davranmasına karşı ana önlem. Sargılar: 1→4 = D+, 2→3 = D−. |
| R6, R7 | 22Ω | C23345 (Basic) | 0603 | D+/D− seri dirençleri. Sinyal kenarlarını yumuşatır, yansımayı ve EMI'yi azaltır, kısa devrede MCU pinini korur. |
| U4 | USBLC6-2SC6 | C7519 | SOT-23-6 | **SWD hattı ESD koruması.** SWDIO ve SWCLK'yi korur, referansı +3V3. Kart elle tutulurken ya da ST-Link takılırken J1'den gelen statik elektrik MCU'ya ulaşmaz. **J1'e en yakın yere konmalı.** |

## MCU bağlantıları
- **PA12 = USB_DP**, **PA11 = USB_DM**: STM32F405'in dahili USB OTG FS birimi. Harici PHY gerekmez. DP pull-up'ı çip içinde.
- **PA9 = USB_VBUS_SENSE**: VBUS algılama. PA9 5V toleranslı (FT); bölücü yine de 3.2V'ta tutar.
- USB 48 MHz saati PLL'den üretilir: 8 MHz HSE × PLL → 168 MHz sistem, 48 MHz USB. Kristal seçimi buna uygun.

## Netler
- **VBUS_C:** J2 VBUS (A4B9, B4A9), U3-5, F1-1
- **VBUS_F:** FB2 çıkışı, D1 katot, C17, C18, D2 anot, R8
- **5V_SYS (eski adı VUSB_5V):** D2 katot. Güç bölümündeki (P2) 5V_SYS hattına bağlandı.
- **USB_DP_C / USB_DM_C:** J2 ↔ U3 ↔ L1
- **USB_DP / USB_DM:** R6 / R7 → PA12 / PA11
- **CC1 / CC2:** J2 → R10 / R11
- **SHIELD:** J2 gövde bacakları (4 adet) → R12 || C19
- **SWDIO / SWCLK:** U4 eklendi (J1 ve MCU ile aynı net)

## Doğrulama (2026-12-09)
Projeyi kaydedip EasyEDA'yı tamamen kapattım, diskten yeniden açtım:
- **Birden fazla ad taşıyan tel: 0.** Kontrolü hem dosya içeriğinde hem editörde yaptım.
- **Netlist:** Yukarıdaki USB netleri doğru. Eski MCU netleri değişmedi; yalnızca +3V3'e U4, GND'ye yeni 12 parça, SWDIO/SWCLK'ye U4 eklendi.
- **DRC: 0 hata.** Uyarılar: VUSB_5V'un tek uçlu olması (güç bölümü çizilince kalkacak) ve kullanılmayan SBU pinleri.

## PCB yerleşimi için USB notları
- Sıra fiziksel olarak da aynı olmalı: J2 → U3 (konnektör pinlerine <5 mm) → L1 → R6/R7 → MCU. ESD akımı MCU'ya ulaşmadan U3 ve GND'de bitmeli.
- U3'ün GND pini via ile doğrudan GND düzlemine bağlanmalı, araya uzun iz girmemeli.
- D+/D− diferansiyel çift olarak, ~90Ω empedansla, eşit uzunlukta ve paralel çizilmeli. Altında kesintisiz GND olmalı, LoRa hattına paralel gitmemeli.
- J2 gövde bacakları SHIELD bakırına lehimlenmeli. SHIELD GND'ye yalnızca R12/C19 üzerinden bağlanmalı.
- J2 kartın kenarında olmalı. Kablo çekmesi gövde bacaklarına binsin diye pad'ler geniş tutulmalı.

## Açık konular (USB)
- VUSB_5V'un pil hattıyla birleşmesi ve 3.3V regülatörü güç bölümünde çizilecek. 2S Li-ion için USB'den şarj istenirse ayrı bir şarj entegresi gerekir; ayrıca konuşalım.
- SBU1/SBU2 boşta. İstenirse "no connect" işareti konabilir.
- D2 sembolünde pin 1 ("−") katot kabul edildi; SOD-123'te pin 1 katot bandıdır. Footprint'te doğrulanmalı.

---

# Güç Bölümü – Sayfa P2 (2026-12-09 eklendi)

## Kararlar (kullanıcı)
- Pil 2S Li-ion (6.0–8.4V), kartın dışında şarj edilir. Kartta şarj entegresi yok.
- Bağlantı XT30. Açma/kapama anahtarı XT30'un pil tarafındaki kabloda, kartta anahtar konnektörü yok.
- **Ters polarite koruması, TVS ve sigorta yok.** Paraşüt pyro'su aynı pilden ~10A / 0.5 s çeker. Pyro yolunda gerilim düşümü ve ısınma istenmiyor.

## Topoloji
```
XT30 (J3) ─┬─ VBAT ──────────────► PYRO (kalın iz, pyro bölümü sonra çizilecek)
           │    └─ R16/R17 → PB1 (VBAT_SENSE, gerçek pil gerilimi)
           └─ D3 SS34 → VBAT_LOGIC → FB3 ferrit → VIN_BUCK (C20+C21 2×470µF, C22 10µF, C23 100nF)
                 → U5 TPS563201 buck → 5V_BUCK (5.19V) ─┬─ D4 SS34 → 5V_SYS ◄── D2 ◄── USB (P1)
                                                        └─ Q1 AO3401A yük anahtarı → 5V_E22 → U8 E22-400T30D (P3)
                                                                      ├─ U6 AP2112K → +3V3 (yalnızca MCU)
                                                                      ├─ U7 AP2112K → +3V3_PER (sensör/GPS/SD)
                                                                      (E22 artık 5V_SYS'ten DEĞİL, D4 öncesi 5V_BUCK'tan beslenir; bkz. P3 bölümü)
```

## Pyro anında kapanmama mantığı
Pyro 10A çektiğinde pilin iç direnci ve kablo yüzünden VBAT birkaç volt düşebilir. Bu anda:
1. D3 ters kutuplanır. VIN_BUCK'taki 2×470µF bankası pyro tarafına boşalamaz.
2. Bu bankayı yalnızca elektronik çeker (~0.3–0.5A). Buck 4.5V'a kadar çalışır, yani 8V'tan 4.5V'a inene kadar yaklaşık 0.94 mF × 3.5V / 0.4A ≈ 8 ms hiç pil yokmuş gibi besleme sağlanır. **E22-400T30D o anda gönderim yapıyorsa** banka akımı ~1.15 A'ya çıkar (5.2 V × 0.8 A / 0.9 verim / ~6 V), süre **~3 ms'ye** iner. Firmware pyro ateşlemesi anında LoRa gönderimini 0.5 s ertelerse 8 ms korunur.
3. 2S pil 10A altında genelde 6V'un altına inmez, buck zaten çalışmaya devam eder. Banka, kontak sıçraması veya kısa kesilmeler için ek güvencedir.
4. Ayrıca MCU hattında C30 47µF + mevcut dekuplaj, BOR (2.83V) ve harici watchdog var.

## Parça listesi ve görevleri

| Ref | Parça / Değer | LCSC | Kılıf | Görevi |
|---|---|---|---|---|
| J3 | XT30PW-M (Amass, PCB tipi erkek, 15A) | C431092 | THT | Pil girişi. Kart tipi olduğu için kablo gerilmesi lehime binmez; montajda vidalı tutucu önerilir. |
| D3 | Schottky 3A 40V (Diodes B340A-13-F) | C85098 | SMA | Mantık kolunu pyro kolundan ayırır. Pyro çökmesinde ters kutuplanır, tutma kondansatörlerini korur. ~0.4–0.5V düşüm, yalnızca elektronik akımı geçer. |
| FB3 | Ferrit 220Ω@100MHz, 2A (BLM21PG221SN1D) | C85840 | 0805 | Buck'ın anahtarlama gürültüsünün pile ve pyro hattına, pyro gürültüsünün de buck'a geçmesini engeller. |
| C20, C21 | 470µF 16V düşük ESR elektrolitik (Panasonic FK) | C79121 | 8×10.2 mm SMD | **Tutma (hold-up) bankası.** Pyro anında elektroniği ayakta tutar. Titreşime karşı tabanından silikon/epoksi ile yapıştırılmalı. |
| C22 | 10µF 25V X5R | C15850 | 0805 | Buck girişi seramik kondansatörü (anahtarlama akımı). |
| C23 | 100nF | C1591 | 0603 | Buck girişi yüksek frekans dekuplajı, VIN pinine en yakın. |
| U5 | TPS563201 (TI) senkron buck, 4.5–17V, 3A | C116592 | SOT-23-6 | 2S pilden 5.19V üretir (R13 57.6k ile; 2026-12-18'e kadar 59k ile 5.30V idi). Verimli olduğu için ısınmaz. 17V giriş sınırı 8.4V pile göre geniş pay bırakır. |
| R15 | 100kΩ | C25803 (Basic) | 0603 | EN pull-up: VIN gelince buck açılır. |
| C24 | 100nF | C1591 | 0603 | Bootstrap kondansatörü (VBST–SW), üst MOSFET sürücüsü için. |
| L2 | 3.3µH ekranlı güç bobini (Bourns SRP5030T-3R3M, Isat 8A, 38mΩ) | C189931 | 5.7×5.2 mm | Buck bobini. Ekranlı olduğu için manyetik alanı dışarı sızdırmaz (LoRa ve manyetometre için önemli). |
| R13 | 57.6kΩ %1 (0603WAF5762T5E) | C23082 | 0603 | Geri besleme üst direnci. **2026-12-18'de 59k (C23085) yerine.** E22 30 dBm için ≥ 5.0 V istediğinden buck çıkışı E22'yi doğrudan besliyor; 5.19 V nominal, ±%2 VFB ve %1 dirençlerle 5.09–5.30 V. E22 mutlak sınırı 5.5 V. |
| R14 | 10kΩ %1 | C25804 (Basic) | 0603 | Geri besleme alt direnci. Vout = 0.768 × (1 + 57.6/10) = 5.19V. |
| C25, C26, C35 | 22µF 25V X5R | C45783 (Basic) | 0805 | Buck çıkış kondansatörleri (3×22µF = 66µF nominal; TPS563201 sınırı 20–68µF). 0805 X5R 5.2V'ta DC bias ile ~%40–50 kapasite kaybeder; 2 adetle etkin değer 20µF alt sınırına iniyordu. C35, E22-400T30D'nin 610mA TX darbeleri için 2026-12-18'de eklendi. |
| D4 | Schottky 3A 40V (Diodes B340A-13-F) | C85098 | SMA | Buck çıkışını ve USB'yi (D2) 5V_SYS'te diyotla birleştirir. Biri diğerine akım basamaz. 5V_SYS ≈ 4.8V. E22 artık D4'ün önünden (5V_BUCK) beslendiği için TX akımı D4'ten geçmez. |
| C27 | 22µF 25V | C45783 | 0805 | 5V_SYS toplu kondansatörü. E22 artık bu hattan beslenmiyor. E22'nin kendi dekuplajı P3'te: C37 220 µF polimer tantal + C38 10 µF + C39 100 nF. |
| U6 | AP2112K-3.3 LDO, 600mA | C51118 | SOT-23-5 | **+3V3: yalnızca MCU.** Buck gürültüsünü süzer. Çevre birimlerinden gelen akım darbeleri MCU beslemesini etkilemez. |
| U7 | AP2112K-3.3 LDO, 600mA | C51118 | SOT-23-5 | **+3V3_PER:** SEN0253, SEN0372, L86 GPS, W25Q128 (SD kart uçuşta yok). Toplam yük < 200mA; AP2112K'nın ısıl sınırına yakın, akım bütçesi takip edilmeli. Bir çevre birimi kısa devre yapsa bile MCU hattı ayakta kalır. |
| C28, C31 | 10µF 25V | C15850 | 0805 | LDO giriş kondansatörleri. |
| C29, C32 | 10µF 25V | C15850 | 0805 | LDO çıkış kondansatörleri (kararlılık için ≥1µF gerekiyor). |
| C30 | 47µF 10V X5R | C96123 (Basic) | 1206 | +3V3 ek tampon kondansatörü. Ani gerilim çökmesine karşı. |
| C33 | 22µF 25V | C45783 | 0805 | +3V3_PER çıkış tamponu (GPS ve W25Q yazma darbeleri için). |
| R16 | 100kΩ %1 | C25803 | 0603 | Pil ölçüm bölücüsü, üst. |
| R17 | 33kΩ %1 | C4216 (Basic) | 0603 | Pil ölçüm bölücüsü, alt. 8.4V → 2.08V. Pili sürekli ~63µA çeker (önemsiz). |
| C34 | 100nF | C1591 | 0603 | ADC girişi filtresi. Pyro ve LoRa gürültüsünü süzer, ADC örnekleme kondansatörünü doldurur. |
| LED1 + R18 | Yeşil LED (KENTO KT-0603G) + 2.2kΩ | C12624 + C4190 | 0603 | 5V_SYS var göstergesi (~0.7mA). |
| LED2 + R19 | Kırmızı LED + 1kΩ | C2286 + C21190 | 0603 | +3V3 (MCU) var göstergesi (~1.3mA). |
| TP1–TP6 | SMD test noktası (RH-5015) | C5199798 | SMD | VBAT, VBAT_LOGIC, 5V_SYS, +3V3, +3V3_PER, GND ölçüm noktaları. Montaj sonrası ilk açılışta gerilimler buradan kontrol edilir. |

## MCU bağlantısı
- **PB1 (U1-27) = VBAT_SENSE:** Pil gerilimi = ADC × 3.3 / 4095 × (133/33). Firmware pil düşükse uyarır ve telemetriye yazar. Fırlatma öncesi "pil yeterli mi" kontrolü yapılabilir.
- USB tarafındaki VUSB_5V etiketi **5V_SYS** olarak değiştirildi, P2 ile bağlantılı.

## Doğrulama (2026-12-09)
Kaydettim, EasyEDA'yı kapatıp diskten yeniden açtım:
- **P1 ve P2'de birden fazla görünür adı olan tel: 0** (editörde ve dosyada).
- **Netlist:** VBAT, VBAT_LOGIC, VIN_BUCK, SW, FB, EN, BST, 5V_BUCK, 5V_SYS, +3V3 (U6 çıkışı + MCU), +3V3_PER, VBAT_SENSE (PB1) doğru. GND 61 bağlantı, J3 dahil.
- **DRC: 0 hata.** Uyarılar: LDO'ların NC pinleri ve USB-C SBU pinleri (bilerek boş).

## PCB yerleşimi için güç notları
- **Pyro akım yolu:** XT30 → pyro MOSFET → ateşleyici → XT30 GND. Kalın iz veya polygon kullanılmalı (10A için ≥3–4 mm, 2 oz bakır tercih). Bu yol mantık devresinin altından ve yanından geçmemeli. Pyro GND'si mantık GND'sine yalnızca XT30 yanında tek noktadan (yıldız) bağlanmalı.
- Buck döngüsü (C22/C23 – U5 VIN/GND – L2 – C25/C26) olabildiğince küçük olmalı. SW düğümü küçük tutulmalı, altında GND olmalı. LoRa anteninden ve manyetometreden uzak durmalı.
- FB izi (R13/R14) SW düğümünden uzak ve kısa tutulmalı.
- C20/C21 U5'e yakın olmalı ve titreşime karşı yapıştırılmalı.
- U6 ve C29/C30 MCU tarafında, U7 çevre birimleri tarafında konumlanmalı.

## Açık konular (güç)
- Pyro bölümü (MOSFET sürücü, süreklilik testi, arm/kilit) ayrı çizilecek. VBAT netinden beslenecek.
- **LoRa E22-400T30D** (2026-12-17'de E22-900T22D yerine seçildi): TX anında **460–620 mA**, %30 payla **~800 mA**. U5'in 3 A kapasitesi yeterli. 5 V bütçesi: E22 0.8 A + U6 + U7 + LED'ler.
  - ~~5V_SYS'ten beslenir, ~4.8 V~~ **Düzeltildi (2026-12-18):** EBYTE resmi kılavuzu 30 dBm için VCC ≥ 5.0 V istiyor. 5V_SYS D4 yüzünden 5 V'un altında kalıyordu. E22 artık D4 öncesi 5V_BUCK'tan, Q1 yük anahtarı üzerinden besleniyor (P3 bölümü).
  - E22 asla U6/U7 (AP2112K, 3.3 V) hattından beslenmez.
  - Ayrıntılar (yük anahtarı, ısı, RF, iz genişliği): `arastirma/08_LoRa_E22-400T30D/NOTLAR.md`.
- **Yalnızca USB ile besleme:** E22 5V_BUCK'tan beslendiği için USB'de (pil yokken) **E22 hiç beslenmez**; D4 USB'nin 5V_BUCK'a geçmesini engeller. USB portunun 500 mA sınırı bu yüzden sorun olmaz. Firmware pil yokken (VBAT_SENSE ile anlaşılır) E22'yi kapalı sayar ve PA0, PB12, PB14'ü düşük tutar (beslemesiz modüle pinlerden kaçak akım gitmesin). Telemetriyi yerde denemek için pil takılmalı.
- Toplam 3V3_PER yükü 600 mA'yı geçerse U7 değiştirilmeli.
- Kart 2S pil yerine yalnızca USB'den beslenirken pyro hattında gerilim olmaz (beklenen durum; yerde güvenli).

---

# Revizyon – Türkiye stoğuna göre parça değişimi (2026-12-09)
Kullanıcının onayıyla, Robotistan Pro'da stokta olmayan 8 kalemi muadilleriyle değiştirdim. Ayrıntılar FLYIST_BOM_Turkiye.md dosyasında. **Yukarıdaki tablolarda eski parça adları geçiyorsa, geçerli olanlar şunlar:**

| Ref | Eski | Yeni (LCSC) | Not |
|---|---|---|---|
| FB1 | GZ1608D601TF | Murata BLM18KG601SN1D (C85833) | 600Ω@100MHz, 0603, aynı footprint |
| F1 | SMD1206P050TF (C146251) | PTTC SMD1206P050TF (C2836286) | Aynı parça numarası, 1206 |
| D1 | SMF5.0A (C132591) | Littelfuse SMF5.0A (C151296) | Yeni sembolde **katot = pin 2** (VBUS_F'te, bar üstte). PCB'de polarite işaretini kontrol edin. |
| D3, D4 | SS34 (C8678) | Diodes B340A-13-F (C85098) | 3A 40V, SMA |
| LED1 | Everlight yeşil (C72043) | KENTO KT-0603G (C12624) | 0603 |
| L1 | TDK ACM2012-900-2P-T002 | Murata DLW21SN900SQ2L (C97856) | Sargılar **1→2 (D+) ve 4→3 (D−)**. Şema buna göre yeniden bağlandı. |
| L2 | Sunlord SWPA5040S3R3MT | Bourns SRP5030T-3R3M (C189931) | Tam ekranlı, 5.7×5.2 mm footprint |
| 100nF'ler (C1–C5, C9, C15, C16, C18, C23, C24, C34) | Samsung CL10B104KB8NNNC (C1591) | Yageo CC0603KRX7R9BB104 (C14663) | Stoğu bol, 0603 |

Doğrulama: Projeyi diskten yeniden açıp kontrol ettim.
- Netlist 43 net. Bağlantılar değişmedi; yalnızca D1 ve L1'de, yeni sembollerin pin numaralandırması nedeniyle beklenen pin numarası farkı var.
- Çift isimli tel: 0.
- DRC: 0 hata.

---

# LoRa Telemetri Bölümü – Sayfa P3 (2026-12-18 eklendi)

Tasarımın gerekçesi ve kaynakları: `arastirma/08_LoRa_E22-400T30D/SEMA_TASARIMI.md` (v2). Ana kaynak EBYTE E22-T serisi resmi kılavuzu (2026), arşivde.

## Resmi belgeden gelen temel kurallar
- 30 dBm için **VCC ≥ 5.0 V**, mutlak üst sınır 5.5 V. TX akımı 460–620 mA.
- M0/M1 "çok zayıf pull-up" içerir, boşta bırakılamaz. M1 M0 = 00 → iletim modu.
- AUX açılışta düşük çekilirse modül **güncelleme (upgrade) moduna** girer. Bu yüzden AUX'a direnç yok, MCU tarafında pull-down yasak.
- E22-400T30D'de **RESET pini yok**. Modül takılırsa kurtarmanın tek yolu güç çevrimi, bu yüzden yük anahtarı var.

## Parça listesi ve görevleri

| Ref | Parça / Değer | LCSC | Kılıf | Görevi |
|---|---|---|---|---|
| U8 | EBYTE E22-400T30D (433 MHz, 1 W, UART) | C518906 | DIP, 24×43 mm | LoRa telemetri modülü. Pin 8–11 sabitleme pedleri, GND'ye bağlı. |
| Q1 | AO3401A P-MOSFET, −30 V, −4 A | C15127 | SOT-23 | 5V_BUCK → 5V_E22 yük anahtarı. Vgs ≈ −4.1 V'ta RDS(on) < 65 mΩ, 0.6 A'de ~25 mV düşüm. |
| Q2 | 2N7002 N-MOSFET | C8545 | SOT-23 | Q1 kapısını çeker. PB13 yüksek → Q2 iletimde → Q1 iletimde. |
| R20 | 100 kΩ | C25803 | 0603 | Q1 Gate–Source pull-up. Q2 kapalıyken Q1'i kesin kapatır. |
| R21 | 22 kΩ | C31850 | 0603 | Q1 kapı direnci. R20 ile bölücü: Vgs = −V(5V_BUCK) × 100/122 ≈ −4.1…−4.3 V (AO3401A sınırı ±12 V). |
| C36 | 100 nF | C14663 | 0603 | Q1 Gate–Drain (Miller) kondansatörü. Açılışı 3–4 ms'ye yayar, ani akım ~0.3–0.4 A. Böylece 220 µF şarj olurken 5V_BUCK çökmez. |
| R22 | 10 kΩ | C25804 | 0603 | E22_PWR_EN pull-up (+3V3). MCU resetteyken modül **açık** kalır, telemetri kesilmez. |
| C37 | 220 µF 10 V polimer tantal (Panasonic 10TPE220ML) | C147767 | 7343 (D) | TX darbe tamponu. **Kutuplu: + pin 1, 5V_E22 tarafı.** Muadil: KEMET T520D227M010ATE025 (C116743). |
| C38 | 10 µF 25 V | C15850 | 0805 | Orta frekans dekuplajı. |
| C39 | 100 nF | C14663 | 0603 | Yüksek frekans dekuplajı. C37–C39 U8 VCC pininin dibine. |
| R23 | 10 kΩ | C25804 | 0603 | E22_RXD pull-up (+3V3). MCU resetinde PA0 yüzerken modül gürültüyü veri sanmasın. |
| R24, R25 | 10 kΩ | C25804 | 0603 | E22_M0 ve E22_M1 pull-down. MCU resetinde modül iletim modunda (00) kalır. |

## MCU bağlantıları (P1'de isimli tel uçlarıyla)

| MCU pini | Net | E22 pini | Not |
|---|---|---|---|
| PA0 (UART4_TX) | E22_RXD | 3 RXD | R23 10k pull-up |
| PA1 (UART4_RX) | E22_TXD | 4 TXD | |
| PB12 | E22_M0 | 1 M0 | R24 10k pull-down |
| PB13 | E22_PWR_EN | – (Q2 kapısı) | R22 10k pull-up |
| PB14 | E22_M1 | 2 M1 | R25 10k pull-down |
| PB15 | E22_AUX | 5 AUX | Direnç yok. MCU'da pull-down **yasak**. |

## Firmware kuralları (donanım bunlara göre tasarlandı)
- Açılışta önce PB15'i giriş yap, sonra AUX'un yükselmesini bekle, ardından 2 ms bekle ve modülle konuş.
- Modülü kapatmadan önce PA0, PB12 ve PB14'ü düşük çıkış yap, PB15'teki pull-up'ı kapat. Sonra PB13'ü düşük yap. Pil yokken (yalnızca USB) de aynısı geçerli, çünkü E22 o durumda beslemesizdir.
- Modül takılırsa: PB13 düşük, bekle, PB13 yüksek. Bekleme süresi belgede yok; Q1 ~10 ms'de (R20 × C36) kapanır, sonra C37 modülün kendi akımıyla boşalır. Süre ilk kartta 5V_E22 ölçülerek belirlenecek.

## Doğrulama (2026-12-18)
EasyEDA'yı kapattım, projeyi diskten yeniden açtım:
- **Netlist:** 5V_BUCK = C25, C26, C35, D4.A, L2, R13, R20, Q1.S. 5V_E22 = Q1.D, C36, C37+, C38, C39, U8.VCC. E22_RXD/TXD/M0/M1/AUX/PWR_EN beklenen pinlerde. Q1 kapı düğümü = Q1.G, R20, R21, C36. Q2.D = R21. Q2.S ve U8 pin 7–11 GND'de.
- P1 ve P2'deki diğer netler değişmedi (önceki netlistle karşılaştırıldı).
- Dosya biçim denetimi: P3 temiz. P1 ve P2'deki uyarılar değişiklik öncesi yedekle birebir aynı.
- P3'te bileşen çakışması: 0. Sayfa görüntüsü elle incelendi.
- Değişiklik öncesi yedek: `Documents/EasyEDA-Pro/projects/_YEDEK_FLYIST_2026-12-18_E22oncesi`.

## PCB yerleşimi için notlar
- C37–C39, U8 VCC pininin dibine. 5V_BUCK → Q1 → U8 yolu ≥ 0.5 mm iz (0.8 A darbe).
- **Footprint uyarısı:** EBYTE çizimi alttan görünüştür. Kartın üstünden bakınca pin sırası 7…1. Kütüphanedeki `COMM-TH_E22-400T30D` footprint'i PCB aşamasında resmi çizimle (24.0×43.0 mm, 2.54 mm aralık) karşılaştırılacak.
- SMA anten konnektörü kart kenarına baksın. Modülün altında GND dökümü olsun, buck SW düğümünden ve manyetometreden uzak dursun.

## Açık konular (LoRa)
- İsteğe bağlı: E22 RXD/TXD hatlarına PC'den yapılandırma için test pedleri.
- Gelen modülün sürümü (yeni nesil AT komutlu mu) kontrol edilecek.
- İlk açılışta 5V_E22 dalgalanması ve ani akım osiloskopla ölçülecek.
- **Stok:** Robotistan Pro'da E22-400T30D yalnızca 2 adet (899.13 TL). Erken sipariş verilmeli.

---

# Şema düzeni: bayraklar ve net açıklamaları (2026-12-18)
- İsimli açık tel uçları bayrağa çevrildi: sinyaller altıgen port (BI), dikey güç uçları güç sembolü, GND toprak sembolü (10 birim aralıklı pinlerde "GND" portu). Netlist değişmedi (96 net, yedekle birebir).
- Her sayfanın A3 çerçevesinin **solunda** (x < 0) o sayfadaki bütün bayrakların en fazla 2 satırlık açıklaması var (P1: 34, P2: 13, P3: 10 net). Net adı solda kalın mavi, açıklama yanındaki sütunda (düz metin). Kaynak: bu belge ve `arastirma/01_STM32F405_MCU/PIN_ATAMA.md`.
- Not: Açıklamalar çerçevenin dışında olduğu için A3 sayfa PDF çıktısına girmez; ekranda ve tüm-sayfa görüntüsünde görünür.
- Görüntüler: `FLYIST_Sema_v3_P1_aciklamali.png`, `FLYIST_Sema_v3_P2_aciklamali.png`, `FLYIST_Sema_v3_P3_aciklamali.png`. Önceki yedek: `projects/_YEDEK_FLYIST_2026-12-18_aciklamaoncesi`.

---

# Tek sayfa düzeni (2026-12-20)
- P2 (güç) ve P3 (LoRa) sayfaları P1'e taşındı; şematikte artık tek sayfa var: **P1, A1 (3304×2338)**. P2/P3 sayfaları silindi.
- Yerleşim (başlıklı kutular):
  - Üst sol: MCU, Dekuplaj, Clock, Reset/Watchdog, Boot, SWD, SWD ESD + VBUS, USB-C (P1'in eski kutuları).
  - Üst sağ: Giris + Tutma Kondansatorleri, Buck 5.19V, LDO, Pil Olcumu/LED/Test Noktalari, Guc Notlari.
  - Alt sol: E22-400T30D LoRa Telemetri, Varsayilan Seviye Direncleri.
  - Alt sağ: tek "NET / BAYRAK ACIKLAMALARI" kutusu, 3 sütun, 44 net. Sayfalarda tekrar eden netlerin (+3V3, GND, 5V_SYS, 5V_BUCK, VBAT_SENSE, E22_*) açıklamaları birleştirildi.
- Açıklamalar artık çerçevenin içinde, PDF çıktısına girer. Notlardaki "P1/P2" sayfa atıfları bölüm adlarıyla değiştirildi.
- Doğrulama: netlist 96 net, bağlantı kümeleri ve adlar birleştirme öncesiyle birebir aynı; 100 parça.
- Görüntü: `FLYIST_Sema_v4_TekSayfa_A1.png`. Önceki yedek: `projects/_YEDEK_FLYIST_2026-12-20_teksayfaoncesi`.
- **Hizalama (2026-12-20):** Kutular, içerikleriyle birlikte ortak ızgaraya oturtuldu. Kenar boşluğu ve kutu aralıkları 20 birim. Bütün başlıklar 26 punto.
  - Üst sol blok (x 20–1640): MCU, Dekuplaj, Clock/Reset, Boot/SWD/SWD ESD, USB-C.
  - Üst sağ blok (x 1660–3284): Giris/Buck, LDO, Pil-LED-TP, Guc Notlari.
  - Alt sol: açıklamalar, 2 sütun.
  - Alt sağ: LoRa ve Varsayılan Direnç kutuları, antet alanının (sağ alt, y<410) üstünde.
  - VIN_BUCK kablosu Giris ve Buck kutuları arasındaki boşluktan geçiyor.
  - Netlist 96 net, birebir aynı. Görüntü: `FLYIST_Sema_v5_TekSayfa_Hizali.png`. Önceki yedek: `projects/_YEDEK_FLYIST_2026-12-20_hizaoncesi`.
