# STM32F405RGT6 (LQFP64) – Tasarım Notları

Kaynaklar bu klasörde:
- `ST_AN4488_STM32F4_donanim_rehberi.pdf`: AN4488 Rev 7, "Getting started with STM32F4xxxx MCU hardware development"
- `ST_DS8626_STM32F405_datasheet.pdf`: STM32F405/407 datasheet
- `ST_AN2867_osilator_tasarim_rehberi.pdf`: AN2867 Rev 25, kristal/osilatör tasarımı

## 1. Güç (AN4488 §2.2, DS8626 Tablo 16)
| Konu | Kural | Bizim şema |
|---|---|---|
| VDD dekuplaj | Her VDD pinine **100 nF seramik**, ayrıca paket için **bir adet min. 4.7 µF (tipik 10 µF)** | C1–C4 100 nF + C6 10 µF ✅ |
| VBAT | Pil yoksa **VDD'ye bağla, 100 nF** ile | C5 ✅ |
| VDDA | **100 nF + 1 µF**; VDD'ye **ferrit** üzerinden bağlanabilir | FB1 + C8/C9 (+C10 100 pF) ✅ |
| VREF+ | LQFP64'te ayrı pin yok, VDDA'ya bağlı | – |
| VCAP_1 / VCAP_2 | **2 × 2.2 µF, ESR < 2 Ω**, seramik. Yanlış bağlanırsa (ör. 3.3V'a) çip yanar | C11/C12 ✅ |
| BYPASS_REG / PDR_ON | **LQFP64'te bu pinler yok**, regülatör ve dahili POR/PDR hep açık | – |

## 2. Reset (DS8626 §6.3.x NRST)
- NRST'nin içinde **30–50 kΩ (tipik 40 kΩ)** pull-up var.
- **100 nF NRST→GND önerilir** (AN4488 Tablo 11). C16 ✅
- NRST çift yönlüdür, MCU kendisi de çeker. Dışarıdan süren devre **açık-drain** olmalı. TPS3828 açık-drain ✅ (bkz. `04_Watchdog_TPS3828`).

## 3. Boot
- AN4488 Tablo 11: **"BOOT0 ve BOOT1 boşta kalırsa MCU düzgün çalışmayabilir."** R3 (BOOT0 10k pull-down) ✅, R5 (PB2/BOOT1 10k pull-down) ✅.

## 4. Saat (AN2867)
- Kazanç marjı **gm/gmcrit > 5** olmalı. gmcrit = 4·ESR·(2πF)²·(C0+CL)². **Y1'in ESR ve C0 değeri datasheet'ten alınıp hesap yapılmalı** (açık iş).
- Yük kondansatörü: CL1 = CL2 = 2·(CL − Cstray). Cstray tipik 2–5 pF. C13/C14 = 15 pF ✅.
- Sürüş seviyesi (DL) kristal sınırını aşarsa Rext (R1) gerekir. Şu an 0 Ω.
- **PCB yerleşimi (AN2867 §7.1):**
  - Kristal ve iki kondansatör OSC_IN/OSC_OUT pinlerinin dibine konur, izler olabildiğince kısa olur.
  - Altında ve çevresinde kesintisiz GND bulunur, etrafına **GND guard ring** çekilir.
  - Altından ve yanından **hiçbir sinyal hattı geçmez**, özellikle saat, SW düğümü ve LoRa UART.
  - Yük kondansatörlerinin GND uçları birlikte MCU'nun VSS'ine kısa yoldan döner.

## 5. G/Ç sınırları (DS8626 §6.3.16, mutlak maksimum tablosu)
- Her pin **±8 mA** sürekli (gevşek VOL/VOH ile ±20 mA). **PC13, PC14, PC15 yalnızca 3 mA çekebilir**, en fazla 2 MHz ve 30 pF yük. LED, MOSFET kapısı veya hızlı sinyal için kullanılmamalı.
- Bütün G/Ç'lerin toplam akımı **240 mA'i** geçmemeli (ΣIIO).
- **Düzeltme (2026-12-18, DS8626 Tablo 7):** LQFP64'te **yalnızca PA4 ve PA5 TTa** (5 V toleranslı değil). Diğer bütün G/Ç'ler FT. ADC kanalı olan pinler (PA0–PA3, PA6–PA7, PC0–PC5, PB0–PB1) FT'dir, ama **analog moddayken** 5 V'a dayanmaz. VDD + 0.3 V üstü görecek pinde dahili pull kapalı olmalı (dipnot 5).
- PA10 ve PB12'nin dahili pull'u **10 kΩ** (diğerleri 40 kΩ).
- **Pin pin tablo, bootloader pinleri, reset durumları, errata ve FLYIST ataması: `PIN_ATAMA.md`.**

## 6. PCB (AN4488 §8)
- ST yüksek hızlı arayüzler için **en az 4 katman** öneriyor (L2 GND düzlemi). **Bizim kararımız 2 katman.** Bu yüzden:
  - Alt katman mümkün olduğunca **kesintisiz GND** kalmalı. Sinyaller üstte, alttaki kısa atlamalar dikine ve kısa olmalı.
  - SD kart (SDIO) kullanılırsa düşük saat hızında (≤ 12 MHz) çalıştırılmalı veya SPI tercih edilmeli (bkz. `10_SD_Kart`).
- Her VDD/VSS çiftinin 100 nF kondansatörü **pinin dibinde, MCU ile aynı tarafta** olmalı. GND'ye via ile kısa bağlanmalı (AN4488 Şekil 23).
- Güç izleri kalın olmalı, via sayısı bol tutulmalı.

## 7. "MCU çalışmıyor" kontrol listesi (AN4488 Tablo 11)
VDD/GND stabil mi → OSC_OUT osiloskopta salınıyor mu → NRST'de 100 nF var mı, doğru sürülüyor mu → BOOT pinleri boşta değil mi → VCAP 2×2.2 µF mı → PVD/BOR option byte'ları.

## Açık kaynak örnekler (GitHub)
- **FeroFlyF405**: F405 + INAV, KiCad dosyaları, CERN-OHL-P. Haber: https://circuitdigest.com/news/feroflyf405-an-open-source-drone-flight-controller-designed-from-scratch-on-the-stm32f405-with-inav-ported
- **HADES FCS** (pms67, KiCad, F4 tabanlı uçuş kontrol): https://github.com/pms67/HadesFCS
- **chickadee-tech f4fc** (F4 uçuş kontrol kartı): https://github.com/chickadee-tech/f4fc
- **Betaflight "Flight Controller Design"** sayfası (F405 tasarım kuralları ve açık tasarımlar): https://betaflight.com/docs/development/Flight-Controller-Design

## YouTube
- Phil's Lab #15, "KiCad STM32 Hardware Design – An Overview in 20 Minutes" (2 katman STM32 kartı). Özet: https://fedevel.com/blog/kicad-stm32-hardware-design-an-overview-in-20-minutes-phils-lab-15
- Phil's Lab #65, "KiCad 6 STM32 PCB Design Full Tutorial" (şema, yerleşim, USB). Özet: https://fedevel.com/blog/kicad-6-stm32-pcb-design-full-tutorial-phils-lab-65
- Phil's Lab #11, "STM32 + USB + Buck Converter PCB Design": https://fedevel.com/blog/kicad-stm32-usb-buck-converter-pcb-design-and-jlcpcb-assembly-update-phils-lab-11
- Arama: https://www.youtube.com/results?search_query=phil%27s+lab+stm32+hardware+design
