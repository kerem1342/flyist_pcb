# FLYIST – Proje Özeti (Teknofest Roket Yarışması 2027)

> Projenin genel bağlam dosyası. Claude Code depo kökündeki `CLAUDE.md`'yi kendiliğinden okur; çalışma kuralları oradadır, bu dosya arka plan bilgisidir.
> Hitap: kullanıcıya "efendim" de, Türkçe yaz.

## Genel
- Takım FLYIST, kaptan kullanıcı. Kaynak klasör: `C:\Users\PC\Desktop\flyIST`
- 2027 motor adayları: L1256 / M1850 / N3300 (`2027/motorlar`), motor seçimi henüz yapılmadı. OpenRocket: `2027/rocket-cfd.ork`
- Eski uçuş bilgisayarı: Arduino Mega 2560 (`ana_kod_deneme_1`, PlatformIO; BNO055, BMP280, GPS, LoRa E22, SİT/SUT, paraşüt).
- 6 Eylül 2025 olayı: rampada telemetri kaybı (SD kilitlenmesi, watchdog yoktu, görev yükü paketi gelmedi). Yeni kart bunun için "tank gibi" tasarlanıyor.
- Bilinen tutarsızlıklar: LoRa kanalı (README 19 / ana 59 / görev yükü 18), M0/M1 pinleri (README 22/23, alıcılar 23/22), CFD Xcp değeri hatalı (negatif).

## Uçuş bilgisayarı PCB – kararlar
- **Asıl tasarım KiCad 10'da (2026-12-22'den itibaren):** `hardware/kicad/FLYIST.kicad_pro` (tek sayfa A1 şema). Takım deposu: github.com/kerem1342/flyist_pcb. Çalışma kuralları: depo kökündeki `CLAUDE.md`.
- Eski EasyEDA Pro projesi arşivde: `hardware/easyeda_arsiv/FLYIST.epro`.
- MCU: **STM32F405RGT6** (LQFP64, LCSC C15742; sembol 2 parçalı: U1.1 GPIO, U1.2 güç)
- Kart: **tek kart, 2 katman, 1 oz bakır**. Kart elle dizilecek.
- Pil: **2S Li-ion**. Kartta şarj devresi yok (pil harici şarj edilir); USB yalnızca yükleme/test beslemesi.
- Güç girişi: XT30. Ters polarite koruması, TVS ve sigorta yok (kullanıcı kararı: XT30 kilitli). Anahtar XT30'un pil tarafında, kartta anahtar konnektörü yok.
- Pyro aynı 2S'ten ~10 A, 0.5 s çekiyor → mantık kolu Schottky + büyük tampon kondansatörle pyro kolundan ayrılacak.
- Güç zinciri: TPS563201 buck → 5V_BUCK (5.19 V, E22'yi doğrudan besler) → D4 → 5V_SYS; iki AP2112K LDO → +3V3 (MCU) ve +3V3_PER (çevre birimleri). Ayrıntı: `docs/FLYIST_MCU_Dokumantasyon.md`.
- **Parça kaynağı: yalnızca Türkiye'de stokta olan parçalar** (özellikle Robotistan Pro, LCSC kodlarıyla satıyor, 2-4 hafta). LCSC numaraları referanstır, her parça TR stoğunda doğrulanmalı. BOM raporu: `docs/FLYIST_BOM_Turkiye.md`.

### Biten bölümler
- **MCU:** dekuplaj, VDDA ferrit + 100 pF, VCAP 2×2.2 µF, 8 MHz kristal (C2875274, CL12, 15 pF), TPS3828-33 (C20032) açık-drain harici watchdog (WDI = PC3), BOOT, SWD. Doküman: `docs/FLYIST_MCU_Dokumantasyon.md`.
- **USB-C:** J2 C165948, USBLC6 C7519 (USB + SWD koruması), PTC 500 mA, ferrit 2 A, TVS SMF5.0A, B5819W → VUSB_5V, ortak mod bobini ACM2012 C19972, 22 Ω seri, VBUS algılama PA9 (22k/39k).
- PA9 USB'ye geçti → SİT/SUT seri portu USART6 (PC6/PC7).
- **Güç:** giriş + pyro kolu ayrımı + tutma kondansatörleri, TPS563201 buck (R13 57.6k → 5.19 V), iki AP2112K LDO.
- **Pil ölçümü / LED / test noktaları.**
- **LoRa:** EBYTE E22-400T30D (433 MHz, 30 dBm), AO3401A + 2N7002 yük anahtarı, 220 µF tampon.

### Sıradaki iş
- Sensörler ve kayıt: L86 GPS (balon modu), SEN0253 (BNO055 + BMP280), SEN0372 (ikinci BMP280), W25Q128 flash. SD kart uçuş kaydından çıkarıldı.
- SİT/SUT seri portu (USART6), buzzer.
- Pyro kanalları kullanıcıyla ayrı bir çalışmada tasarlanacak (pinler ayrıldı).
- ERC temizliği (PWR_FLAG, ızgara, pin tipleri), ardından PCB yerleşimi.
- Modül kararları ve pin planı: `arastirma/00_OKU_BENI_Ana_Kontrol_Listesi.md`, `arastirma/01_STM32F405_MCU/PIN_ATAMA.md`.

## Şema stili
- Tek A1 sayfa; her bölüm başlıklı, kesikli çerçeveli bir kutuda, kutular ortak ızgaraya hizalı.
- Okunur yazı (etiket ~1.5 mm, not 1.8-2 mm). Sinyaller bayrak etiketlerle, beslemeler güç sembolleriyle.
