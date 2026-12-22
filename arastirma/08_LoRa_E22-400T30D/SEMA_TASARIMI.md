# E22-400T30D Şema Tasarımı (v2, 2026-12-18) – ✅ şemaya çizildi: P3 sayfası, U8

## Kaynaklar (bu klasörde)
| Dosya | Ne |
|---|---|
| `EBYTE_E22-T_serisi_AT_resmi_kilavuz.pdf` | **EBYTE resmi E22-T kılavuzu** (cdebyte.com/pdf-down.aspx?id=4217, ©2012–2026). §2.2 elektriksel, §3.4 T30D pinleri, §4 önerilen bağlantı, §5 modlar. PDF metadatası yanlışlıkla "E01-2G4M27D" diyor, içerik E22-T. |
| `EBYTE_E22-400T30D_resmi_boyut_cizimi.jpg` | **Resmi boyut çizimi** (cdebyte.com ürün sayfası, 24.0 × 43.0 mm, 11 ped) |
| `E22-400T30D_UserManual_EN.pdf` | Eski kılavuz kopyası (manuals.plus). ⚠️ **İçindeki boyut çizimi YANLIŞ:** 21 × 36 mm ve 10 ped, başka modüle (T22D) ait. Mekanik için kullanılmaz. |
| `AOS_AO3401A_datasheet.pdf` | Yük anahtarı MOSFET'i |
| `mischianti_E22_3V3_baglanti_ornegi.jpg` | xreef/mischianti 3.3 V bağlantı örneği. TX, RX ve AUX'ta 4.7k pull-up var, M0/M1 doğrudan GPIO'da. |

## Resmi kılavuzdan gelen ve tasarımı değiştiren bilgiler
1. **Besleme (§2.2):** "2.6–5.5V, **30dBm output module ≥5V** … ensures output power; exceeding 5.5V will permanently damage the module." TX akımı 460–620 mA.
   → E22 VCC pininde TX anında **5.0–5.5 V** aralığı garanti edilmeli.
2. **AUX (§3.4, §4 not 4):** "may be left floating". "Continuous external pull-down during power-on will cause malfunction", modül upgrade moduna girebilir.
   → AUX'a pull-down **asla** bağlanmaz (MCU dahili pull-down dahil). Harici pull-up da gerekli değil.
3. **Güç anahtarı (§4 not 3):** "If adding an external switch to the module's VCC, account for leakage current from the external microcontroller's serial port. Failure to do so may prevent module shutdown."
   → Modül kapalıyken MCU pinleri ve pull-up'lar modülü beslememeli.
4. **M0/M1 (§3.4):** "Input (Very Weak Pull-Up) … cannot be left floating". Mod tablosu (§5.1): **00 = iletim (transparent)**, 01 WOR, **10 = konfigürasyon**, 11 derin uyku.
5. **RESET (§4 not 2):** "Strongly recommend connecting the RESET pin". **T30D'de RESET pini yok** (yalnızca SMD "S" modellerde NRST var).
   → Takılan modülü donanımsal sıfırlamanın tek yolu VCC'yi kesmek. **Yük anahtarının asıl gerekçesi bu.**
6. **Önerilen bağlantı (§4 şekli):** TXD, RXD, M0, M1 ve AUX doğrudan MCU'ya, dirençsiz. VCC'de 2 kondansatör.
7. **Yeni nesil:** Güncel modüller "E22-T" serisi, **AT komutlu** (AT+MODE vb.). Pin dizilimi aynı ama firmware komut seti eski C0/C1 register komutlarından farklı olabilir. Gelen modülün sürümü etiketten kontrol edilecek (firmware konusu).

## 1. Blok (v2)
```
5V_BUCK (D4'ten ÖNCE) ──► Q1 AO3401A ──► 5V_E22 ──► C220µ + C10µ + C100n ──► E22 VCC (pin 6)
                              ▲ gate
                        Q2 2N7002 ◄── E22_PWR_EN (PB13, 10k pull-up → varsayılan AÇIK)

PA0 UART4_TX ──────► E22 RXD (pin 3)   10k → +3V3 (MCU resetinde hat yüzmesin)
PA1 UART4_RX ◄────── E22 TXD (pin 4)
PB12 E22_M0 ───────► M0 (pin 1)        10k → GND  (reset anında iletim modu)
PB14 E22_M1 ───────► M1 (pin 2)        10k → GND
PB15 E22_AUX ◄────── AUX (pin 5)       harici direnç YOK, MCU'da pull-down YASAK
```

### Neden 5V_BUCK (D4'ten önce)?
- **5V_SYS'ten beslenirse:** 5V_SYS = 5V_BUCK − D4 düşümü (B340A'da 0.8 A'de ~0.4 V) ≈ 4.9 V. Üstüne Q1 düşümü eklenince E22'ye **~4.85 V** kalır, 5 V'un altında ❌.
- **5V_BUCK'tan beslenirse:** Yalnızca Q1 düşümü (~50 mV) ve iz kaybı kalır.
- Yan etkileri:
  - **Yalnızca USB ile çalışırken E22 beslenmez.** USB zaten 610 mA veremiyor, bu yüzden donanım kendiliğinden doğru davranır.
  - Masada E22'yi yapılandırmak veya denemek için pil takılı olmalı.

### Buck çıkış gerilimi
- **Eski ayar (2026-12-18'e kadar):** R13 = 59k, R14 = 10k → 0.768 × (1 + 5.9) = **5.30 V**.
- VFB doğruluğu ±%2 (25 °C, TPS563201 datasheet) → çıkış **5.19–5.41 V**.
- **Sorun:** 5.41 V ile TX sonunda yük kalkarken oluşan aşım (tahminen ~0.1 V) **5.5 V mutlak sınırına çok yakın.**
- **Öneri: R13 = 57.6k (E96)** → nominal 5.19 V, ±%2 ile 5.09–5.30 V.

| Durum | Hesap | E22 VCC |
|---|---|---|
| TX, en kötü düşük | 5.09 − 0.05 (Q1) − ~0.02 (iz) | **≈ 5.02 V ≥ 5.0 ✅** |
| Boşta, en kötü yüksek | 5.30 + ~0.1 aşım | **≈ 5.40 V < 5.5 ✅** |

- 5V_SYS = 5.19 − ~0.3…0.4 ≈ 4.8 V olur. AP2112K LDO'lar (3.3 V + 0.25 V düşüm) için yeterli ✅.
- ✅ **Yapıldı (2026-12-18):** P2'de R13 = 57.6k 0603WAF5762T5E (C23082), Robotistan Pro stok 40.000. P2'deki notlar da 5.19 V olarak güncellendi.

## 2. Yük anahtarı (Q1, Q2): kalıyor
**Gerekçe:** T30D'de RESET pini yok ve EBYTE "RESET pinini bağlayın" diyor. Takılan bir modülü kartın geri kalanını sıfırlamadan kurtarmanın tek yolu güç çevrimi. Varsayılan AÇIK olduğu için MCU arızalansa bile telemetri kesilmez.

| Ref | Parça | Görev |
|---|---|---|
| Q1 | AO3401A (C15127) | P-FET, source = 5V_BUCK, drain = 5V_E22 |
| Q2 | 2N7002 JSCJ (C8545) | Q1 gate'ini çeker |
| R_GS | 100k (C25803) | Q1 gate → source |
| R_G | 22k (C31850) | Q1 gate → Q2 drain |
| C_GD | 100 nF (C1591) | Q1 gate → drain, yumuşak açılış |
| R_EN | 10k (C25804) | Q2 gate → +3V3, varsayılan AÇIK |

**"−4.1 V" nedir:**
- Bu değer E22'ye giden gerilim değil, **MOSFET'in gate-source sürüş gerilimi** (Vgs).
- AO3401A datasheet'i RDS(on) değerini Vgs = −4.5 V'ta ≤ 60 mΩ, −2.5 V'ta ≤ 85 mΩ olarak veriyor. −4.1 V'ta MOSFET tamamen iletimde, RDS(on) ≈ 60–65 mΩ.
- Gate'i tam −5 V'a sürmenin kazancı RDS(on)'da ~10 mΩ, yani 0.8 A'de **~8 mV**. Pratikte fark yok.
- İstenirse R_GS = 470k ile Vgs ≈ −4.8 V yapılabilir. Bu yeni bir BOM kalemi ekler, kapanma süresi 47 ms olur.

**Diğer hesaplar:**
- Açıkken düşüm ≈ 50 mV, kayıp ≈ 40 mW.
- Yumuşak açılış: ani akım ≈ 0.3–0.4 A, rampa 3–4 ms (plato tahmini, kartta ölçülecek).

## 3. Dekuplaj (E22 VCC pininin dibinde)
| Ref | Parça | Not |
|---|---|---|
| C_BULK | 220 µF 10 V polimer tantal 7343-D: Panasonic 10TPE220ML (C147767) veya KEMET T520D227M010ATE025 (C116743), ESR 25 mΩ | Titreşime dayanıklı SMD. 5 V / 10 V = %50 derating ✅ |
| C_10u | 10 µF 25 V 0805 (C15850) | Mevcut BOM parçası |
| C_100n | 100 nF 0603 (C1591) | Mevcut BOM parçası |

## 4. Sinyal hatları (v2)
| E22 | Net | MCU | Harici | Gerekçe |
|---|---|---|---|---|
| 1 M0 | E22_M0 | PB12 | **10k → GND** | Yüzer bırakılamaz. Modülde "çok zayıf" pull-up var, 10k pull-down yeterli. Reset anında **00 = iletim modu**: modül kayıtlı ayarlarıyla çalışmaya devam eder, konfigürasyon (10) veya uyku (11) moduna kendiliğinden geçemez. Pull-up olsaydı reset anında uykuya girerdi ve sıcak başlangıçta uyandırma ile öz test gecikmesi eklenirdi. |
| 2 M1 | E22_M1 | PB14 | **10k → GND** | Aynı |
| 3 RXD | E22_RXD | PA0 | **10k → +3V3** | MCU resetinde (~200 ms) PA0 yüzer. Pull-up olmazsa modül gürültüyü veri sanıp yayınlayabilir. |
| 4 TXD | E22_TXD | PA1 | Yok | Modül çıkışı |
| 5 AUX | E22_AUX | PB15 | **Yok** | Resmi kılavuz: boş bırakılabilir, pull-down tehlikeli. xreef'in 4.7k önerisi eski E32 içindi. MCU'da girişte **pull yok**; dahili pull-up yalnızca modül açıkken açılabilir. |
| 6 VCC | 5V_E22 | – | Q1 + dekuplaj | |
| 7 GND | GND | – | | |
| 8–11 | Sabitleme | – | GND bakırına lehimli | Mekanik |

**Yeni BOM kalemi yok.** Bütün dirençler 10k (C25804). 4.7k artık gerekmiyor.

## 5. Mekanik (resmi çizimden, tolerans X.X ±0.2, X.XX ±0.05 mm)
- **Kart:** 24.0 × 43.0 mm. Yükseklik 12.8 mm (PCB + kalkan 4.20).
- **Pin 1–7:** 2.54 mm aralıklı, sıra üst kenardan 1.50 mm içeride. Alt görünüşte pin 1 sol kenardan 4.38 mm (simetrik: 4.38 + 6 × 2.54 + 4.38 = 24.0).
- **Ped 8–11:** 2.54 mm aralıklı, sıra alt kenardan 3.00 mm içeride. Alt görünüşte ped 11 sol kenardan 4.20 mm, sıra 11-10-9-8.
- **Ped boyutu:** oval 1.50 × 2.00 mm, delik Ø0.90. Biri kare ped.
- **SMA:** Alt görünüşte merkezi sol kenardan 19.0 mm (üst görünüşte sağ kenardan 19.0 = sol kenardan 5.0), gövdeden 12.5 mm taşar, genişliği 6.20.
- ⚠️ **Footprint'e dikkat:** Bizim kartın üstünden bakınca modülün **üst görünüşü** görülür.
  - Pin sırası soldan sağa 7…1, pin 1 sağda.
  - Pedler soldan 8, 9, 10, 11; ped 11 sağ kenardan 4.20 mm.
  - Footprint çiziminde çizimle karşılaştırılarak kontrol edilecek.

## 6. Firmware kuralları
- **Açılışta:** AUX yükselen kenarı beklenir. Mod değişikliğinden sonra AUX yüksek kaldıktan ≥ 2 ms sonra yeni mod geçerli olur.
- **PB15 (AUX) hiçbir zaman pull-down veya düşük çıkış yapılmaz** (modül upgrade moduna girer).
- **E22'yi kapatmadan önce (PB13 = 0):**
  - PA0 düşük çıkış yapılır: RXD pull-up akımı MCU'ya gider, modüle gitmez.
  - PB12 ve PB14 düşük tutulur.
  - PB15'in dahili pull-up'ı kapatılır.
- **E22'yi açarken (PB13 = 1):** Önce PB15 pull'suz girişe, PA0 UART'a alınır, sonra güç verilir.
- Pil yokken (VBAT_SENSE ≈ 0) E22 zaten beslenmez. Firmware E22'den yanıt beklememeli.

## 7. Açık konular
1. ~~**R13 → 57.6k:** P2 değişikliği.~~ ✅ Yapıldı (2026-12-18).
2. **İsteğe bağlı bakım arayüzü (§4 not 6):** E22 RXD ve TXD hatlarına iki test pedi konursa modül, USB-TTL çevirici ile PC aracından yapılandırılabilir veya güncellenebilir. Bu sırada MCU'nun UART4 pinleri yüksek empedansa alınır.
3. **Modül sürümü:** AT komutlu yeni nesil mi, eski register'lı mı? Etiketten kontrol edilecek (firmware).
4. Kartta ölçülecekler: TX anında 5V_BUCK ve 5V_E22 dalgalanması, yumuşak açılış ani akımı.
5. **Şema referansları (P3):** Q1, Q2, R20 (R_GS 100k), R21 (R_G 22k), C36 (C_GD 100 nF), R22 (PWR_EN pull-up), C37/C38/C39 (220 µF / 10 µF / 100 nF), R23 (RXD pull-up), R24/R25 (M0/M1 pull-down), U8. Ayrıntı: proje klasöründe `FLYIST_MCU_Dokumantasyon.md`, "LoRa Telemetri Bölümü".
