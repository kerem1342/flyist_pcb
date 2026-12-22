# Şema İncelemesi: P1 (MCU + USB) ve P2 (Güç), 2026-12-17

**Yöntem:** `sch/Schematic1/P1.esch2` ve `P2.esch2` diskten okundu (EasyEDA açılmadı, dosyalara dokunulmadı). Netlist, pin konumları ve tel geometrisinden betikle çıkarıldı (`_araclar_netlist_cikar.py`). Ardından datasheet'ler ve araştırma notlarıyla karşılaştırıldı.
- P1: 242 pin, 196'sı bağlı. Bağlı olmayanların hepsi bilerek boş bırakılmış: kullanılmayan GPIO'lar, SBU, NC, düğmelerin ikinci pin çiftleri.
- P2: 103 pin, 99'u bağlı. Boşlar: J3 mekanik pinleri ve LDO NC pinleri.
- 32 isimli net, hepsi dokümanla tutarlı. Kopuk veya yanlış bağlanmış pin bulunmadı.

## Doğrulananlar ✅
| Konu | Sonuç |
|---|---|
| TPS563201 (U5) pinleri | 1 GND, 2 SW, 3 VIN, 4 VFB, 5 EN, 6 VBST. Datasheet ile birebir. C24 VBST–SW, R15 EN→VIN. |
| Geri besleme | R13 59k / R14 10k → 5.30 V |
| AP2112K (U6, U7) | 1 VIN, 2 GND, 3 EN (5V_SYS), 4 NC, 5 VOUT ✓ |
| TPS3828 (U2) | RESET#→NRST, MR#→SW1, WDI→PC3 (**pull direnci yok** ✓), VDD→+3V3 + C15 |
| STM32 besleme | 4×VDD + VBAT → +3V3, C1–C5 100 nF + C6 10 µF, VDDA: FB1 + C8 1 µF + C9 100 nF + C10 100 pF, VCAP C11/C12 2.2 µF X5R (CL10A225KO8NNNC) ✓ |
| VBAT → VDD | Backup SRAM watchdog reset'inde korunur (sıcak başlangıç stratejisi için gerekli) ✓ |
| BOOT0/BOOT1 | R3 10k pull-down, SW2 + R4 1k → +3V3; PB2 R5 10k pull-down ✓ |
| Düğmeler (TS-1187A) | Sembolde A–B ve C–D içeriden kısa, bağlantılar A ve C'de, yani anahtar doğru kullanılmış ✓. İlk kartta süreklilik ölçümüyle teyit edilmeli. |
| HSE | Y1 = JSCJ CJ13-080001210B20, 8 MHz, **CL 12 pF**. C13/C14 15 pF (AN2867: 2×(CL−Cs) ≈ 14–18 pF) ✓. R1 0 Ω (sürüş seviyesi için yer). Kazanç marjı: gm 5 mA/V, ESR 200 Ω'da bile ≈ 7 > 5 ✓ |
| USB | CC 5.1k, USBLC6 (U3), PTC F1 → FB2 → TVS D1 → D2 → 5V_SYS, VBUS algılama 22k/39k → PA9 (3.2 V), CMC L1, 22 Ω seri, kalkan 1 MΩ ‖ 4.7 nF ✓ |
| SWD | J1: 1 3V3, 2 SWCLK, 3 GND, 4 SWDIO, 5 NRST, 6 SWO, U4 USBLC6 korumalı ✓ |
| Diyotlar | D3/D4 = Diodes B340A-13-F (C85098), 3 A 40 V, Vf 0.5 V @ 3 A ✓ |
| L2 | Bourns SRP5030T-3R3M (C189931), 3.3 µH, **Isat 8 A**, 5 A, 38 mΩ. E22'li yükte büyük pay ✓ |
| Ferritler | FB2/FB3 BLM21PG221SN1D 2 A. Buck girişi E22 TX ile ~1.1 A, pay var ✓ |
| VBAT_SENSE | 100k/33k + 100 nF → PB1 (8.4 V → 2.08 V) ✓ |
| U7 yükü | SD çıktığı için: SEN0253 ~15 mA + SEN0372 < 1 mA + L86 ~30 mA (100 mA kapasite ayrılmalı) + W25Q ~25 mA ≈ **< 200 mA** → AP2112K ısıl sınırı (~200 mA @ 4.9 V) içinde, ama sınıra yakın. Bütçe tablosu tutulmalı. |

## Değiştirilmesi önerilenler ⚠️
| # | Konu | Bulgu | Öneri |
|---|---|---|---|
| Ş1 | ~~FB1'in parça bilgisi yok~~ | **Yanlış alarm.** Sayfadaki boş alanlar kütüphane (DEVICE) kaydından devralınır. EasyEDA API'si FB1 = BLM18KG601SN1D, C85833, BOM'da ✓ döndürdü. Betik düzeltilmeli: sayfa değeri null ise DEVICE kaydına bakmalı. | Değişiklik gerekmedi. |
| Ş2 | ✅ **Buck çıkışına 3. kondansatör (2026-12-18 uygulandı)** | C25/C26 0805 22µF, 5.3V'ta DC bias ile etkin ~20–25µF'a iniyordu. | **C35 = CL21A226MAQNNNE (C45783)** eklendi, P2'de (1320, 840), 5V_BUCK–GND. Toplam nominal 66µF (≤ 68µF). Doğrulama: format validate'te yeni sorun yok; netlistte 5V_BUCK 6 pin; EasyEDA API pin konumları tel uçlarıyla aynı. |
| Ş3 | **USB ile beslerken E22** | F1 PTC (500 mA tutma) ve USB portu, E22'nin 610 mA TX darbesini karşılamaz. | Donanım değişikliği gerekmez. Firmware kuralı: pil yokken E22 TX kapalı veya ≤ 21 dBm (08 notlarında). |

## Doküman düzeltmeleri (FLYIST_MCU_Dokumantasyon.md) ✅ 2026-12-18 yapıldı
- Ana parça tablosunda hâlâ eski parçalar yazıyor: D3/D4 SS34 C8678, L2 Sunlord C14656, LED1 Everlight C72043, FB1 GZ1608D601TF C1002. Şemada (ve dokümanın sonundaki değişiklik tablosunda) yerine geçenler kullanılıyor. Ana tablo şemaya eşitlenmeli.
- "PCB yerleşimi için notlar" bölümünde **"4 katman önerilir"** yazıyor. Karar **2 katman.** Metin "2 katman: alt katman kesintisiz GND" olarak düzeltilmeli.
- U7 açıklamasında "SD kart" yazıyor. Yeni yükler: SEN0253, SEN0372, L86, W25Q.

## Temizlik
- Projede kullanılmayan `Schematic1_1` (9 Aralık, boş/eski) ve buna bağlı `Board1` duruyor. `PCB1.epcb2` de 9 Aralık tarihli. Karışıklığı önlemek için silinmeli veya adları "ESKI_" ile başlamalı.

## Sonraki adım
Yeni sayfalar (sensörler, E22, L86, W25Q, pyro) çizilmeden önce **tüm MCU pin ataması tek tabloda** yapılmalı (kural C-4: FT/TTa, akım, alternatif fonksiyon çakışması).
