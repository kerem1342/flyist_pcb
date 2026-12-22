# TPS563201 Buck (U5) – Tasarım Notları

Kaynak: `TI_TPS563201_datasheet.pdf` (SLVSD90B, Eylül 2024)

## Pinler (SOT-23-6, DDC, üstten görünüm)
| Pin | Ad | Not |
|---|---|---|
| 1 | GND | Düşük taraf FET'in kaynağı ve kontrolcü toprağı. **VFB bölücüsünün GND'si bu pine tek noktadan (Kelvin) bağlanmalı.** |
| 2 | SW | Anahtarlama düğümü |
| 3 | VIN | Giriş (4.5–17 V) |
| 4 | VFB | Geri besleme |
| 5 | EN | Aktif yüksek, **mutlaka yukarı çekilmeli** (boşta bırakılamaz). R15 100k → VIN ✅ |
| 6 | VBST | VBST–SW arasına **0.1 µF**. C24 ✅ |

## Elektriksel
- VFB eşiği **768 mV** (749–787, sürekli mod). Eco-mode'da (hafif yük) 774 mV.
- Anahtarlama frekansı 580 kHz.
- **Eco-mode:** Hafif yükte frekans düşer, çıkış dalgalanması artar. LDO'lar (U6/U7) bunu süzüyor. LoRa doğrudan 5V_SYS'ten beslendiği için C27 tamponu önemli.

## Önerilen bileşenler (Tablo 7-2) ve bizim değerler
| Vout | R1 | R2 | L (min/tip/maks) | C8+C9 (çıkış) |
|---|---|---|---|---|
| 5 V | 54.9 k | 10 k | 3.3 / 3.3 / 4.7 µH | **20–68 µF** |
| **Bizim (5.30 V)** | 59 k | 10 k | 3.3 µH ✅ | 2×22 µF = 44 µF ✅ |

- Vout = 0.768 × (1 + 59/10) = **5.30 V**. D4 Schottky'den sonra 5V_SYS ≈ 4.9 V olur.
- **Toplam çıkış kapasitesi 68 µF'ı geçmemeli** (D-CAP2 kararlılığı). C27 D4'ün arkasında olduğu için bu sayıma girmiyor. Ama **buck'ın çıkışına (5V_BUCK) ek kondansatör eklenmemeli.**
- Seramik çıkış kondansatörlerinin DC bias kaybı hesaba katılmalı. 25V 0805 22 µF, 5V'ta yaklaşık %40–60 kapasite kaybeder. Kalan efektif kapasite 20 µF'ın altına düşüyor mu, **Samsung/Murata DC bias grafiğinden kontrol edilmeli.** Gerekirse 1206 kılıf veya 3. kondansatör kullanılabilir (toplam yine ≤ 68 µF olmalı).

## Yerleşim kuralları (datasheet §7.4.1, birebir)
1. VIN ve GND izleri olabildiğince geniş olmalı (düşük empedans ve ısı dağılımı için).
2. Giriş ve çıkış kondansatörleri entegreye olabildiğince yakın olmalı.
3. Giriş ve çıkış kondansatörlerine yeterli sayıda via konmalı.
4. **SW izi fiziksel olarak kısa ve geniş olmalı** (yayılan EMI'yi azaltır).
5. **Anahtarlama akımı entegrenin altından geçmemeli.**
6. Üst geri besleme direncine **ayrı bir VOUT izi** gitmeli (bobin çıkışından değil, kondansatör ucundan alınmalı).
7. Geri besleme yolu GND pinine **Kelvin bağlantıyla** dönmeli.
8. Geri besleme döngüsü yüksek gerilimli SW izinden uzak olmalı, tercihen GND ile çevrelenmeli.
9. **VFB düğümü olabildiğince küçük olmalı** (gürültü toplamasın).
10. Çıkış kondansatörü ile GND pini arasındaki GND izi olabildiğince geniş olmalı.

**Bizim için ek kurallar:**
- Sıcak döngü C22/C23 → VIN → GND en küçük alanda kapanmalı. C23 (100 nF) VIN pinine en yakın parça olmalı.
- L2 ve SW düğümü manyetometreden (BNO055) ve LoRa anteninden en az birkaç cm uzakta olmalı.
- C20/C21 (2×470 µF elektrolitik) titreşime karşı tabandan yapıştırılmalı (bkz. `00_Genel` titreşim notu).

## Kaynaklar
- Datasheet HTML: https://www.ti.com/document-viewer/lit/html/SLVSD90B
- TI SLVA922, TPS56x20x ailesi için optimize yerleşim çalışması: https://ti.com/lit/pdf/slva922
- TPS563201 EVM kullanım kılavuzu (SLVUAK7A, referans PCB): https://www.ti.com/document-viewer/lit/html/SLVUAK7A
- YouTube, buck yerleşimi: Phil's Lab "Buck Converter PCB Layout" araması https://www.youtube.com/results?search_query=phil%27s+lab+buck+converter+pcb+layout
