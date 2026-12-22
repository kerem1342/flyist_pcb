# AP2112K-3.3 LDO (U6 = +3V3 MCU, U7 = +3V3_PER) – Tasarım Notları

Kaynak: `Diodes_AP2112_datasheet.pdf`

## Pinler (SOT-23-5 / SOT25)
| Pin | Ad |
|---|---|
| 1 | VIN |
| 2 | GND |
| 3 | EN (yüksek = çalışır). VIN'e bağlanabilir. |
| 4 | NC |
| 5 | VOUT |

## Sınırlar
- VIN çalışma aralığı **2.5–6.0 V**, mutlak maksimum **6.5 V**. 5V_SYS ≈ 4.9 V ✅
- Düşüm gerilimi 250 mV (tipik, 600 mA'de)
- 1 µF seramik (X5R/X7R) ile kararlı. Bizde 10 µF giriş ve çıkış ✅, PSRR 1 kHz'de −65 dB.
- **Isıl direnç θJA = 184 °C/W (SOT25, soğutucusuz).**

## ⚠️ Isı hesabı (önemli)
LDO'da harcanan güç P = (VIN − 3.3) × I. VIN ≈ 4.9 V için ΔV ≈ 1.6 V:
| Akım | P | Sıcaklık artışı (184 °C/W) |
|---|---|---|
| 100 mA | 0.16 W | +29 °C |
| 200 mA | 0.32 W | +59 °C |
| 300 mA | 0.48 W | +88 °C ❌ |

**Sonuç:** "600 mA" değeri bu kılıfta pratikte geçerli değil. Kart içi sıcaklık 40 °C ise ~**200 mA sürekli** güvenli sınır.
- **U7 (+3V3_PER)** bütçesi: GPS ~25–70 mA (anten dahil), SD kart yazma tepesi 50–100 mA, sensör modülü ~10 mA. Toplam tepe ~150–200 mA, sınırda.
- Öneriler:
  1. GND pinine ve VOUT/VIN pinlerine **geniş bakır alan** bağlanmalı, alt katmana termal via konmalı. θJA bakırla 120–150 °C/W'a iner.
  2. SD kart ayrı beslenebilir. Ya da U7 yerine SOT-89 / SOT-223 kılıflı bir LDO kullanılabilir (θJA ~120 °C/W altı). Bu durumda TR stoğu kontrol edilmeli.
  3. Güç bütçesi tablosu ilk tam şema bitince çıkarılmalı.

## Yerleşim
- Giriş ve çıkış kondansatörleri pinlerin dibinde olmalı.
- U6 MCU tarafında, U7 çevre birimleri tarafında olmalı. Aralarında ortak ince iz olmamalı, ikisi de 5V_SYS'e ayrı kollardan bağlanmalı.
