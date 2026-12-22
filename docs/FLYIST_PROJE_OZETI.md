# FLYIST – Proje Özeti (Teknofest Roket Yarışması 2027)

> Claude Code ile klasörden devam etmek için hazırlanmış bağlam dosyası. Oturum başında Claude'a bu dosyayı okut.
> Hitap: kullanıcıya "efendim" de, Türkçe yaz.

## Genel
- Takım FLYIST, kaptan kullanıcı. Kaynak klasör: `C:\Users\PC\Desktop\flyIST`
- 2027 motor adayları: L1256 / M1850 / N3300 (`2027/motorlar`), motor seçimi henüz yapılmadı. OpenRocket: `2027/rocket-cfd.ork`
- Eski uçuş bilgisayarı: Arduino Mega 2560 (`ana_kod_deneme_1`, PlatformIO; BNO055, BMP280, GPS, LoRa E22, SİT/SUT, paraşüt).
- 6 Eylül 2025 olayı: rampada telemetri kaybı (SD kilitlenmesi, watchdog yoktu, görev yükü paketi gelmedi). Yeni kart bunun için "tank gibi" tasarlanıyor.
- Bilinen tutarsızlıklar: LoRa kanalı (README 19 / ana 59 / görev yükü 18), M0/M1 pinleri (README 22/23, alıcılar 23/22), CFD Xcp değeri hatalı (negatif).

## Uçuş bilgisayarı PCB – kararlar
- **Asıl tasarım KiCad 10'da (2026-12-22'den itibaren):** `hardware/kicad/FLYIST.kicad_pro` (tek sayfa A1 şema). Takım deposu: github.com/kerem1342/flyist_pcb. Çalışma kuralları: depo kökündeki `CLAUDE.md`.
- Eski EasyEDA Pro projesi arşivde: `hardware/easyeda_arsiv/FLYIST.epro` (aşağıdaki EasyEDA CLI notları yalnızca tarihçe içindir).
- MCU: **STM32F405RGT6** (LQFP64, LCSC C15742; sembol 2 parçalı: U1.1 GPIO, U1.2 güç)
- Kart: **tek kart, 2 katman, 1 oz bakır**. Kart elle dizilecek.
- Pil: **2S Li-ion**. Kartta şarj devresi YOK (harici şarj); USB yalnızca yükleme/test beslemesi.
- Güç girişi: XT30; ters polarite koruması YOK, TVS/sigorta YOK, anahtar XT30'un pil tarafında (kartta konnektör yok).
- Pyro aynı 2S'ten ~10 A, 0.5 s çekiyor → mantık kolu Schottky + büyük tampon kondansatörle pyro kolundan ayrılacak.
- Güç zinciri planı: 5.3 V buck → 5V_SYS (LoRa); iki LDO → +3V3 (MCU) ve +3V3_PER (çevre birimleri).
- **Parça kaynağı: yalnızca Türkiye'de stokta olan parçalar** (özellikle Robotistan Pro, LCSC kodlarıyla satıyor, 2-4 hafta). LCSC numaraları referanstır, her parça TR stoğunda doğrulanmalı. BOM raporu: proje klasöründe `FLYIST_BOM_Turkiye.md`.

### Biten bölümler
- **MCU:** dekuplaj, VDDA ferrit + 100 pF, VCAP 2×2.2 µF, 8 MHz kristal (C2875274, CL12, 15 pF), TPS3828-33 (C20032) açık-drain harici watchdog (WDI = PC3), BOOT, SWD. Doküman: `FLYIST_MCU_Dokumantasyon.md` (aynı klasör).
- **USB-C:** J2 C165948, USBLC6 C7519 (USB + SWD koruması), PTC 500 mA, ferrit 2 A, TVS SMF5.0A, B5819W → VUSB_5V, ortak mod bobini ACM2012 C19972, 22 Ω seri, VBUS algılama PA9 (22k/39k).
- PA9 USB'ye geçti → SİT/SUT seri portu USART6 (PC6/PC7).

### Sıradaki iş
- **Güç bölümü** (yukarıdaki kararlarla), ardından sensörler, LoRa, GPS, SD, pyro kanalları.

## EasyEDA Pro CLI ile çizim notları
- PC: DESKTOP-S8CSI41, EasyEDA Pro 4.1.128, exe: `C:\Users\PC\AppData\Local\Programs\easyeda-pro\easyeda-pro.exe`. Git Bash kullan.
- Komutlar: `open --headless true` + `invoke --code-file`.
- **Çizim sırasında EasyEDA penceresi KAPALI olmalı**, yoksa kaydetme/PNG komutları açık pencereye gider ve başarısız olur.
- Tek büyük betik EasyEDA'yı kilitliyor → adımları küçük betiklere böl.
- A4 sayfa ≈ 0..1170 × 0..825 birim.
- Net bayrağı `modify` ile taşınmıyor → sil ve yeniden oluştur.
- Tele hem ad hem net etiketi verme (çift yazı çıkar). Telleri isimsiz çiz, uca tek etiket koy.
- Doğrulamayı projeyi diskten yeniden açarak yap, oturum PNG'sine güvenme.
- Şema stili: kesikli çerçeveli bölümler, büyük başlıklar, okunur yazı (etiket ~1.5 mm, not 1.8-2 mm).
- Yedek: eski KiCad 9 dosyaları (`pcb/flyist_fc`). EasyEDA Pro yalnızca KiCad 10'dan eski dosyaları içe alıyor.
