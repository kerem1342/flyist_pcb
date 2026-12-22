# USB-C + ESD – Tasarım Notları

Kaynak: `ST_AN4879_USB_donanim_PCB_rehberi.pdf` (AN4879 Rev 13, Ekim 2026)

## AN4879'dan bizi ilgilendirenler
- **VBUS algılama (§2.6):** Kendi pilinden beslenen (self-powered) cihazda **VBUS algılama zorunlu**. Bizim kart pilden de çalıştığı için self-powered sayılır. PA9 kullanılıyor ✅.
- **PA9'daki gerilim 4 V'un altında tutulmalı.** 5V doğrudan PA9'a verilirse mutlak maksimum aşılır ve çip kalıcı hasar görebilir. Bizim bölücü 22k/39k → 5 V × 39/61 = **3.2 V** ✅.
- **ESD koruması (§2.3, Tablo 11/12):** ST, OTG_FS için USBLC6 ailesini öneriyor (bus-powered tabloda USBLC6-4SC6; tek port FS için USBLC6-2SC6 yaygın). U3 USBLC6-2SC6 ✅. EMI için ST'nin önerisi ECMF02 (ESD + ortak mod filtresi bir arada). Bizde ayrı L1 ortak mod bobini var ✅.
- USB FS için 48 MHz saatin hassas olması gerekiyor. HSE kristali kullanılıyor ✅.

## USB-C özel kuralları (genel bilgi, USB-C spesifikasyonu)
- CC1 ve CC2'nin **her biri ayrı 5.1 kΩ** ile GND'ye bağlanmalı. Tek direnç paylaşılırsa bazı şarj cihazları 5V vermez. R10/R11 ✅
- A6/B6 (D+) ve A7/B7 (D−) konnektörün yakınında birleştirilmeli, oluşan saplama (stub) kısa olmalı.

## PCB yerleşimi
1. Sıra fiziksel olarak da şöyle olmalı: J2 → U3 (ESD, konnektöre < 5 mm) → L1 → R6/R7 22 Ω → MCU. ESD akımı MCU'ya varmadan U3 üzerinden GND'ye boşalmalı.
2. U3'ün GND pini **doğrudan, via ile** GND düzlemine bağlanmalı.
3. D+/D− **diferansiyel çift** olarak çizilmeli: paralel, eşit uzunlukta, mümkünse via'sız. FS (12 Mbit/s) toleranslıdır ama altındaki GND kesintisiz olmalı.
4. 2 katmanlı 1.6 mm kartta 90 Ω diferansiyel empedans pratikte tutturulamaz (çok geniş iz gerekir). **FS için kısa hat (< 5 cm) ve kesintisiz GND yeterli.** Hattı kısa tutmak en önemli kural.
5. Konnektör gövdesi (SHIELD) GND'ye yalnızca R12 (1 MΩ) ∥ C19 (4.7 nF) üzerinden bağlanmalı ✅.

## YouTube / makale
- Phil's Lab #65 (USB-C ve STM32 USB yerleşimi): https://fedevel.com/blog/kicad-6-stm32-pcb-design-full-tutorial-phils-lab-65
- Arama: https://www.youtube.com/results?search_query=usb+c+pcb+layout+esd+stm32
