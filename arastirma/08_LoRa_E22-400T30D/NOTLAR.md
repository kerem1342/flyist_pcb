# EBYTE E22-400T30D (LoRa 433 MHz, 1 W, UART): Tasarım Notları

> **KARAR (2026-12-17): Telemetri modülü E22-400T30D.** Eski E22-900T22D'nin yerini alıyor. Eski notlar `_eski_E22-900T22D_NOTLAR.md` dosyasında. Pin dizilimi ve mod mantığı (M0/M1/AUX) aynı. **Güç ve RF tarafı tamamen farklı.**

Kaynak: `E22-400T30D_UserManual_EN.pdf` (Ebyte kullanıcı kılavuzu, manuals.plus kopyası). Ebyte'nin resmi sitesindeki güncel sürümle karşılaştırılması önerilir.

## Elektriksel (Kılavuz Bölüm 2)
| Parametre | E22-400T30D | (eski 900T22D) |
|---|---|---|
| RF çipi | SX1268 | SX1262 |
| Frekans | **410.125–493.125 MHz**, kanal = 410.125 + CH MHz (CH 23 → **433.125 MHz**) | 850.125 + CH |
| TX gücü | **30 dBm (1 W)**, 29.5–30.5 | 22 dBm |
| Besleme | **3.3–5.5 V**, tipik 5.0 V. "5.0 V çıkış gücünü garanti eder." **5.5 V üstü kalıcı hasar verir.** | 2.3–5.5 V |
| **TX akımı (anlık)** | **610 mA** | ~140 mA |
| RX akımı | 17 mA | 11 mA |
| Uyku | 2 µA | 2 µA |
| Haberleşme seviyesi | **3.3 V TTL** (5 V için seviye çevirici önerilir) | aynı |
| Hassasiyet | −147 dBm @ 2.4 kbps | |
| Tampon / paket | 1000 B / 240 B (32/64/128/240 seçilebilir) | aynı |
| Boyut | **24 × 43 mm**, DIP, 1×7 2.54 mm + 4 adet sabitleme deliği (pin 8–11) | 21 × 36 mm |
| Anten | SMA-K, 50 Ω | aynı |
| Sıcaklık | −40…+85 °C | |

## Pinler (Kılavuz §3)
| No | Ad | Not |
|---|---|---|
| 1 | M0 | Giriş, zayıf pull-up. **Boş bırakılmamalı** (kullanılmıyorsa GND). |
| 2 | M1 | Giriş, zayıf pull-up. Boş bırakılmamalı. |
| 3 | RXD | → MCU TX |
| 4 | TXD | → MCU RX |
| 5 | AUX | Durum çıkışı. Açılış ve öz testte düşük, hazırken yüksek. |
| 6 | VCC | 3.3–5.5 V |
| 7 | GND | |
| 8–11 | Sabitleme delikleri | Mekanik. Karta lehimlenmeli, titreşim için önemli. |

✅ **Mekanik çizim (2026-12-18):** Resmi EBYTE çizimi `EBYTE_E22-400T30D_resmi_boyut_cizimi.jpg` dosyasında, ölçüler `SEMA_TASARIMI.md` §5'te. ⚠️ `E22-400T30D_UserManual_EN.pdf` içindeki çizim **yanlış** (21×36 mm, başka modül). **Şema tasarımı ve güncel kararlar: `SEMA_TASARIMI.md`** (VCC 5V_BUCK'tan, ≥ 5 V).

## ⚠️ 1. Güç: en büyük değişiklik
- TX anında **610 mA.** Kılavuz eski modülde %30 pay istiyordu: 610 × 1.3 ≈ **800 mA** tepe varsayılmalı.
- **5V_SYS (TPS563201, 3 A)** bunu karşılar. Toplam 5 V bütçesi yeniden hesaplanmalı: E22 0.8 A + LDO'lar + diğerleri < 3 A ✅.
- **E22 asla AP2112K (3.3 V, 600 mA) hattından beslenmemeli.** Doğrudan 5V_SYS'ten beslenmeli.
- **Toplu kondansatör:** E22 VCC pininin dibinde **≥ 220 µF düşük ESR'li** (polimer veya tantal, ≥ 10 V) + 10 µF seramik + 100 nF. 610 mA'lik darbe 5V_SYS'i çökertip MCU/LDO'ları etkilememeli.
  - İsteğe bağlı: 5V_SYS ile E22 arasına ferrit veya küçük bir π filtre konarak darbe akımı diğer yüklerden ayrılabilir. Ferritin DC direnci ve akım sınırı ≥ 1 A olmalı.
- **Yük anahtarı (madde 9):** P-MOSFET'in **≥ 2 A sürekli akım ve düşük RDS(on)** (ör. AO3401A, ~50 mΩ) özellikleri olmalı. 0.8 A × 50 mΩ = 40 mV düşüm. Yumuşak açılış için gate'e RC konmalı (220 µF'ın şarj akımı sınırlanır).
- **İz genişliği:** 5V_SYS → E22 VCC ve GND dönüşü **≥ 0.8 mm** (1 oz, 1 A, ~10 °C artış). GND dönüşü kesintisiz alt GND düzleminden olmalı.
- **Batarya:** 2S Li-ion'dan TX anında ~0.5 A ek çekilir (5 V × 0.8 A / 7.4 V / 0.9 verim). Batarya ömrü hesabı güncellenmeli.
- **Yalnızca USB ile besleme:** USB 2.0 portu ~500 mA verir, 610 mA'lik TX darbesi aşar. Pil yokken (VBAT_SENSE ile anlaşılır) firmware gönderimi kapatmalı veya gücü düşürmeli (ör. 21 dBm).
- **Pyro anında:** Tutma bankasının (2×470 µF) süresi TX sırasında ~8 ms'den ~3 ms'ye iner. Firmware pyro ateşlemesinde LoRa gönderimini ~0.5 s ertelemeli.
- **D4 (SS34) düşümü:** 0.8 A'de ~0.45–0.5 V, 5V_SYS TX anında ~4.8 V olur (sorun değil).

## ⚠️ 2. Isı
- TX anında modül ~5 V × 0.61 A − 1 W ≈ **2 W ısı** üretir. 2.4 kbps hava hızında paket süresi uzun olduğu için görev döngüsü yüksek olabilir.
- Modülün altında ve çevresinde hava boşluğu bırakılmalı. Sıcaklığa duyarlı sensörlerden (BMP280'ler, BNO055) uzak olmalı. Barometre okumaları sıcaklık gradyanından etkilenir.
- Uzun yer testinde (rampada saatlerce bekleme) modül sıcaklığı ölçülmeli. Gerekirse rampada TX gücü düşürülür (ayar: 30/27/24/21 dBm) veya gönderim hızı azaltılır.

## ⚠️ 3. RF ve diğer bileşenlerle yaşama
- **1 W, kartın en güçlü gürültü kaynağı.** Antenin ve SMA kablonun yakın alanı I2C, SPI ve ADC hatlarına sızabilir.
- **L86 GPS ile:** 433 MHz'in harmonikleri L1'e (1575.42 MHz) denk gelmiyor (3× = 1299, 4× = 1732 MHz). Ama 1 W yakın alan GPS LNA'sını doyurabilir. **E22 anteni ve L86 olabildiğince uzak olmalı** (farklı gövde bölümleri, en az birkaç on cm). Yer testinde TX sırasında GPS C/N0 düşüşü izlenmeli.
- **Pyro ateşleme hattı:** Yüksek RF alanı uzun pyro kablolarında akım indükleyebilir. Pyro MOSFET gate'lerinde pull-down + RC filtre olmalı (11_Pyro notları). Arm anahtarı mutlaka bulunmalı.
- **Ölçüm hattı (ADC: VBAT_SENSE, süreklilik):** ADC girişlerine 100 nF filtre kondansatörü konmalı. Okumalar TX dışındaki anlarda yapılabilir (AUX ile senkronize).
- Kılavuz §10: modülün altından yüksek frekanslı dijital, analog veya güç hattı geçmemeli. Modül altında üst katman GND bakır olmalı. Mecbursa hat alt katmandan ve modülün dijital (pin) tarafına yakın geçmeli.
- USB 3.0 gibi 2.4 GHz gürültü kaynaklarından uzak durulmalı (bizde yok).

## ⚠️ 4. Mevzuat ve yer istasyonu
- **Yer istasyonu da 400 serisi olmalı** (E22-400T30D veya 400Txx). 900 serisi yer istasyonu ile haberleşemez.
- Eski koddaki kanal (19 → 869.125 MHz) **geçersiz.** Yeni kanal örneği CH 23 → 433.125 MHz. Firmware'de `config.h`'e tek bir sabit olarak yazılmalı.
- **Doğrulanmadı / kontrol edilmeli:** Türkiye'de 433 MHz kısa mesafe cihazları için izinli güç (BTK, CEPT ERC/REC 70-03'e göre genelde 10 mW e.r.p.) 1 W'ın altında. **Teknofest yönetmeliğinin** izin verdiği frekans ve güç kontrol edilmeli. Gerekirse TX gücü yazılımla düşürülür.

## Uygulama (bizim kart)
| Konu | Uygulama |
|---|---|
| VCC | 5V_SYS → P-MOSFET yük anahtarı (≥ 2 A) → 220 µF + 10 µF + 100 nF → VCC |
| RXD/TXD | STM32 USART'a doğrudan (3.3 V) |
| M0/M1 | GPIO. Açılışta durum belirsiz kalmasın diye 10k pull-down (normal mod) |
| AUX | EXTI'li GPIO |
| Konum | Kart kenarında, SMA dışarıya bakacak şekilde. Buck (L2/SW), kristal, sensörler ve L86'dan uzak. |
| Montaj | 7 pin + 4 sabitleme deliği lehimli. Gerekirse kenarlarına staking. SMA kablosu gövdeye sabitlenmeli, ağırlığı konnektöre binmemeli. |
| Anten | Gövde dışında veya fiberglas bölümde, dik. **Karbon fiber/metal gövde içinde çalışmaz.** |

## Kaynaklar
- Kılavuz (PDF kopyası): https://manuals.plus/ebyte/e22-400t30d-lora-wireless-module-manual.pdf
- ManualsHive kopyası: https://manualshive.com/en/manual/ebyte/e22-400t30d/3937097
- Renzo Mischianti E22 kütüphanesi (400 serisi de destekleniyor): https://github.com/xreef/EByte_LoRa_E22_Series_Library
- Mischianti E22 makale serisi: https://www.mischianti.org/category/my-libraries/ebyte-lora-e22-devices/
