# EBYTE E22-900T22D (LoRa, UART) – Tasarım Notları

Kaynak: `E22-900T22D_UserManual_EN_v1.3.pdf` (kendi Datasheetler klasörünüzden kopyalandı)
Not: Eski kodda kanal 19 → 850.125 + 19 = **869.125 MHz**. Bu bir 900 serisi modül (SX1262).

## Elektriksel (Bölüm 2)
| Parametre | Değer |
|---|---|
| Besleme | 2.3–5.5 V, tipik 5.0 V. **5.5 V üstü kalıcı hasar verir.** "5 V üstü en iyi performansı verir" |
| **Haberleşme seviyesi** | **3.3 V TTL.** "5V TTL için seviye çevirici önerilir" |
| TX akımı (anlık) | **~140 mA** (22 dBm). Dokümanımızdaki 110–130 mA değeri düşük kalıyor. |
| RX akımı | ~11 mA |
| Uyku | ~2 µA |
| Konnektör | 1×7 2.54 mm, anten SMA-K, 50 Ω |
| Boyut | 21 × 36 mm |

**Bizim tasarım:** 5V_SYS ≈ 4.9 V ✅ (5.5 V sınırının altında). UART'ı STM32'ye **doğrudan** bağlanabilir, seviye çevirici gerekmiyor ✅.

## Pinler
| No | Ad | Not |
|---|---|---|
| 1 | M0 | Giriş, **zayıf pull-up**. M1 ile çalışma modunu seçer. |
| 2 | M1 | Giriş, zayıf pull-up |
| 3 | RXD | MCU TX'e bağlanır |
| 4 | TXD | MCU RX'e bağlanır |
| 5 | **AUX** | Çıkış. Açılışta ve öz test sırasında düşük, hazır olunca yüksek. TX tamponu doluyken düşük. |
| 6 | VCC | |
| 7 | GND | |

### Modlar (M1, M0)
- 0,0 = normal (iletim)
- 1,0 = **konfigürasyon** (yalnızca 9600 8N1)
- 1,1 = uyku

M0 ve M1'de zayıf pull-up var. MCU pinleri boşta kalırsa (reset anında) modül **uyku moduna** geçer. Açılışta MCU bu pinleri sürene kadar telemetri gitmez; bu beklenen ve kabul edilebilir bir durum. İstenirse M0/M1'e 10k pull-down konup açılışta normal mod garanti edilebilir.

## ⚠️ AUX pini MCU'ya bağlanmalı
- Eski Arduino kodunda **AUX kullanılmıyordu (-1).** Kılavuz şunu söylüyor:
  - Mod değişimi ancak AUX yüksekken geçerlidir. AUX'un yükselen kenarından **2 ms sonra** mod değiştirilmeli.
  - AUX = 1 iken 1000 baytlık tampon boştur ve taşmadan yazılabilir.
- AUX'u bir **EXTI destekli** GPIO'ya bağlayın. Firmware tampon dolarken yazmayı durdurabilir ve modülün takılıp takılmadığını (AUX hep düşük) anlayabilir.
- **Modül donarsa:** E22'yi yeniden başlatmanın tek yolu beslemesini kesmek. Kartta **E22 VCC'sini MCU kontrollü bir yük anahtarıyla (P-MOSFET veya load switch) kesebilmek** 6 Eylül olayına karşı güçlü bir önlem olur. Bir sonraki tasarım kararı olarak önerilir.

## Donanım tasarımı (Kılavuz Bölüm 10, özet)
1. Besleme **regüleli ve dalgalanması düşük** olmalı. Modül sağlam şekilde topraklanmalı.
2. Besleme tasarımında **%30'dan fazla pay** bırakılmalı (140 mA × 1.3 ≈ 180 mA tepe).
3. Modül güç kaynağından, transformatörden ve yüksek frekanslı hatlardan **olabildiğince uzak** olmalı.
4. **Modülün altından yüksek frekanslı dijital, analog veya güç hattı geçmemeli.** Mecbursa üst katmanda modül altı tamamen GND bakır olmalı, hat alt katmandan ve modülün dijital tarafına yakın geçmeli.
5. 5V lojik kullanılacaksa 1k–5.1k seri direnç gerekir. Bizde 3.3V, gerek yok.
6. **Anten dışarıda ve dik olmalı. Metal veya karbon fiber gövde içine konmamalı**, iyi bir uzatma kablosuyla dışarı alınmalı.

## Bizim kart için uygulanacaklar
- E22'nin VCC pininin dibinde **≥ 22 µF + 100 nF** olmalı (TX darbesinde 5V_SYS çökmesin).
- E22, kartın bir ucunda, buck (L2/SW) ve kristalden uzakta olmalı.
- DIP modül vidalı tutturulmalı veya yapıştırılmalı. Pin header'lar titreşimde yorulur.
- SMA konnektöre kablo ağırlığı binmemeli, kablo gövdeye sabitlenmeli.
- Kanal tutarsızlığı (README 19 / ana 59 / görev yükü 18) firmware'de tek bir `config.h` dosyasında çözülmeli.

## GitHub / video
- Renzo Mischianti E22 kütüphanesi (eski kodda kullanılan): https://github.com/xreef/EByte_LoRa_E22_Series_Library
- Mischianti E22 makale serisi (bağlantı şemaları, AUX kullanımı): https://www.mischianti.org/category/my-libraries/ebyte-lora-e22-devices/
- Arama: https://www.youtube.com/results?search_query=ebyte+e22+lora+aux+m0+m1+stm32
