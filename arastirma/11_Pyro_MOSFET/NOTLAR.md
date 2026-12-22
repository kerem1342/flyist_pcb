# Pyro (Paraşüt Ateşleme) Kanalları – Tasarım Notları

**Bizim kararlar:** **Tek paraşüt (ana), tek ateşleme kanalı** (sürüklenme paraşütü yok, karar 2026-12-18). Pyro aynı 2S pilden (VBAT) beslenecek, ~10 A, 0.5 s. **Ateşleme devresi kullanıcıyla ayrı bir çalışmada tasarlanacak (2026-12-18).** MCU'da ayrılan pinler: çıkış adayları PA3, PC5, PB0; ADC adayları PC0, PC1, PC2 (bkz. `01_STM32F405_MCU/PIN_ATAMA.md`). Mantık kolu D3 Schottky ve 2×470 µF bankası ile ayrılmış.

## Mimari: alt taraf (low-side) N-MOSFET
- **Altus Metrum** (en olgun hobi uçuş bilgisayarları) **tüm kartlarında alt taraf FET anahtarı** kullanıyor. Süreklilik algılama devresi pyro terminallerinin **anahtar tarafında**. Ateşleyici bir ucuyla VBAT'a, diğer ucuyla MOSFET drain'ine bağlı.
  - https://altusmetrum.org/Documents/SeparatePyroBattery
- Dezavantajı: ateşleyicinin bir ucu sürekli VBAT'ta. Kablo gövdeye kısa devre olursa ateşlenebilir. **Daha güvenli seçenek:** üst taraf P-MOSFET + alt taraf N-MOSFET (çift anahtar). Ateşleme için iki ayrı GPIO'nun aynı anda doğru seviyede olması gerekir. Teknofest güvenlik değerlendirmesinde artı puandır.

## MOSFET seçimi
- **Mantık seviyesinde** sürülebilmeli: VGS = 2.5–3.3 V'ta RDS(on) belirtilmiş olmalı (ör. "VGS = 2.5 V'ta 30 mΩ"). VGS(th) değeri tek başına yeterli değildir.
- ID ≥ 10 A sürekli, darbe ≥ 30 A. VDS ≥ 20 V.
- SOT-23 kılıf 10 A'i kısa süreli taşır ama ısınır. **SOT-23 yerine DPAK / PowerPAK / SO-8** tercih edilmeli. Isıl hesap: P = I² × RDS(on) = 100 × 0.02 = 2 W (0.5 s, kabul edilebilir).
- Kapıya **100 Ω seri direnç** (salınım ve MCU koruması) ve **100 kΩ GND'ye pull-down** konmalı. Açılışta ve resette MOSFET kesinlikle kapalı kalmalı.
- Ateşleme anında ateşleyici kısa devre olursa akım sınırsızdır, bunu pil ve kablo sınırlar. Kanal başına seri **sigorta veya düşük değerli direnç** düşünülebilir (yönetmeliğe göre).

## Süreklilik (continuity) testi
- Ateşleyicinin bağlı ve sağlam olduğunu, MOSFET kapalıyken çok küçük bir akımla (< 1 mA, ateşleyicinin "no-fire" akımının çok altında) ölçmek gerekir.
- Tipik devre: MOSFET drain'i (ateşleyicinin alt ucu) → yüksek değerli bölücü (ör. 100k/33k) → ADC.
  - Ateşleyici bağlıysa drain ≈ VBAT, ADC yüksek okur.
  - Ateşleyici yoksa drain'i bölücü GND'ye çeker, ADC sıfıra yakın okur.
- ADC girişine 100 nF + Schottky clamp konmalı (pyro anındaki geçici gerilimlere karşı).
- **ADC pinleri 5V toleranslı değil** (TTa). Bölücü, 8.4 V'u 3.3 V'un altına indirmeli: 8.4 × 33/133 = 2.08 V ✅.

## Güvenlik ve arm
- **Fiziksel arm anahtarı / jumper** (Teknofest'te genelde zorunlu) pyro VBAT hattına seri konmalı. Rampada kurulana kadar pyro beslemesi fiziksel olarak açık devre olmalı.
- Firmware: USB takılıyken (PA9 = 1) pyro kilitli olmalı. Yazılımsal arm ancak kalkış algılandıktan sonra verilmeli.
- Durum LED'i ve/veya buzzer: süreklilik durumunu rampada duyulur şekilde bildirmeli.

## PCB yerleşimi (yüksek akım)
- 10 A için 1 oz bakırda **≥ 4–5 mm iz** (IPC-2152, 10–20 °C artış) gerekir. Mümkünse üst ve alt katmanda paralel polygon + çok sayıda via kullanılmalı. 0.5 s'lik darbe için ısıl yük düşüktür ama gerilim düşümü ve ani ısınma kontrol edilmeli.
- **Pyro akım döngüsü (XT30+ → ateşleyici → MOSFET → XT30−) kısa ve dar alanlı olmalı.** Mantık devresinin, MCU'nun, BNO055'in (manyetometre!) ve kristalin altından ve yanından geçmemeli.
- **Pyro GND ve mantık GND XT30 yanında tek noktada (yıldız) birleşmeli.** 10 A'lik dönüş akımı mantık GND düzleminden geçerse gerilim sıçraması MCU'yu resetler.
- Ateşleyici konnektörü titreşime dayanıklı olmalı (vidalı terminal veya kilitli JST-XH / Molex).

## Açık kaynak referanslar
- Altus Metrum, ayrı pyro pili belgesi: https://altusmetrum.org/Documents/SeparatePyroBattery
- SparkyVT HPR Rocket Flight Computer (Teensy, süreklilik + pyro): https://github.com/SparkyVT/HPR-Rocket-Flight-Computer
- Rice Eclipse flight computer (KiCad, hiyerarşik pyro sayfası): https://github.com/rice-eclipse/flight-computer
- CygnusX1 (BPS.space tarzı TVC uçuş kartı): https://github.com/AdamMarciniak/CygnusX1
- Peregrine Randall FC (74 mm, 4 A pyro, geniş bakır): https://www.pjrc.com/model-rocket-flight-computer-for-74mm-airframes/
- Rocketry Forum, pyro kanal tasarımı tartışması: https://www.rocketryforum.com/threads/pyro-channel-for-custom-flight-computer-inquiry.166899/
- YouTube: BPS.space (Joe Barnard) uçuş bilgisayarı videoları https://www.youtube.com/results?search_query=bps.space+flight+computer+pyro
