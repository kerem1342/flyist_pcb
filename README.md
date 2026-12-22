# FLYIST Uçuş Bilgisayarı PCB — Teknofest 2027

FLYIST roket takımının uçuş bilgisayarı kartı. Tasarım **KiCad 10** ile yapılıyor.

![Şema](images/FLYIST_Sema_KiCad.png)

## Özet
- **MCU:** STM32F405RGT6 (LQFP64), harici watchdog TPS3828-33
- **Güç:** 2S Li-ion (XT30) → TPS563201 buck (5.19 V) → AP2112K LDO'lar (+3V3 MCU, +3V3_PER çevre birimleri)
- **USB-C:** yükleme/test beslemesi, ESD koruması (USBLC6)
- **Telemetri:** EBYTE E22-400T30D LoRa (433 MHz, 1 W), yük anahtarlı besleme
- Tek kart, 2 katman, 1 oz bakır, elle montaj. Parçalar Türkiye'de bulunabilir (LCSC kodları şemada).

## Klasörler
| Klasör | İçerik |
|---|---|
| `hardware/kicad/` | KiCad projesi (`FLYIST.kicad_pro`) ve proje kütüphanesi (`lib/`) |
| `hardware/easyeda_arsiv/` | KiCad'e geçmeden önceki EasyEDA Pro projesi (arşiv) |
| `docs/` | Proje özeti, MCU dokümantasyonu, Türkiye BOM |
| `arastirma/` | Modül araştırma notları (datasheet PDF'leri depoda yok) |
| `sim/` | Devre simülasyonları |
| `images/` | Güncel şema (PDF/PNG) |
| `tools/` | Yardımcı betikler |

## Açmak için
KiCad 10 ile `hardware/kicad/FLYIST.kicad_pro` dosyasını açın. Kütüphaneler projeye göre (`${KIPRJMOD}/lib`) tanımlı, ek ayar gerekmez.

## Durum
- [x] MCU, saat, reset/watchdog, BOOT, SWD
- [x] USB-C girişi ve koruma
- [x] Güç: giriş, buck, LDO'lar, pil ölçümü
- [x] LoRa telemetri (E22)
- [ ] GPS (L86), IMU/barometre, flash (W25Q128), SİT/SUT, buzzer/LED
- [ ] Pyro / ateşleme
- [ ] PCB yerleşimi ve yönlendirme
