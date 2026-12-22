# Genel PCB Tasarım İlkeleri – FLYIST (2 katman, 1 oz, elle dizim)

Bu klasörde: `TI_SZZA009_EMI_icin_PCB_tasarimi.pdf` (TI, "PCB Design Guidelines for Reduced EMI". 1999 tarihli ama 2 katmanlı MCU kartları için hâlâ temel kaynak. §2.1.2–2.2.3 bizim için.)

---

## 1. Akım her zaman döngüdür (en önemli kavram)
- Her sinyal kaynaktan alıcıya gider ve **GND üzerinden kaynağa geri döner.** Yüksek frekansta (> ~100 kHz) dönüş akımı **sinyal izinin tam altından**, en düşük endüktanslı yoldan döner (Rick Hartley, Henry Ott).
- **Gürültü ve EMI'nin asıl kaynağı döngü alanıdır.** Sinyal izi ile dönüş yolu arasındaki alan büyüdükçe döngü anten gibi davranır ve gürültü toplar ya da yayar (TI SZZA009 §2.1.4).
- Sonuç: **Sinyal izinin altındaki GND'yi kesme.** Alt katmanda bir iz GND'yi ikiye bölüyorsa, üstteki her sinyalin dönüşü o yarığın etrafından dolaşmak zorunda kalır, döngü büyür.
- Kaynaklar:
  - Rick Hartley, IPC "Grounding to Control Noise and EMI" sunumu: https://www.ipc.org/system/files/technical_resource/E14%26S03-02.pdf
  - Hartley konuşma özeti ("How to achieve proper grounding"): https://startingelectronics.org/articles/proper-grounding
  - Analog Devices, "En düşük empedans yolunu izleyin": https://www.analog.com/en/resources/technical-articles/successful-pcb-grounding-with-mixedsignal-chips--follow-the-path-of-least-impedance.html
  - **YouTube (izlenmesi şiddetle önerilir):** Rick Hartley, "How to Achieve Proper Grounding" (AltiumLive 2017). Arama: https://www.youtube.com/results?search_query=rick+hartley+how+to+achieve+proper+grounding
  - YouTube: Robert Feranec ile Rick Hartley/Eric Bogatin röportajları: https://www.youtube.com/results?search_query=fedevel+rick+hartley+return+current

## 2. Bizim 2 katmanlı kart için kurallar
1. **Alt katman = GND düzlemi.** Olabildiğince kesintisiz olmalı (Altium, "2 katmanda bile GND düzlemi varsayılan olmalı": https://resources.altium.com/p/understanding-ground-planes-your-two-layer-pcb).
2. Bütün sinyaller ve güç **üst katmanda.** Alttan geçmek zorunlu olursa **kısa ve dikine** atla. Uzun, paralel alt katman izi çekme.
3. Üst katmandaki boşluklar da **GND pour** ile doldurulmalı ve alt GND'ye **sık via** ile bağlanmalı (stitching via). Kenarlar boyunca ve kritik bölgelerde ~5–10 mm aralıkla via konmalı. Boşta ada (bağlantısız bakır) bırakılmamalı.
4. **GND'yi analog/dijital diye bölme.** Tek, kesintisiz GND kullan. Gürültülü bölümler (buck, pyro, LoRa) yerleşimle ayrılır, kesikle değil (ADI: https://www.analog.com/en/resources/analog-dialogue/articles/what-are-the-basic-guidelines-for-layout-design-of-mixed-signal-pcbs.html).
   - **İstisna:** Pyro'nun 10 A dönüş akımı. Bunun için düzlemi bölmek yerine pyro döngüsünü **kartın kenarında, XT30'a çok yakın ve kısa** tut. GND'ler XT30'da yıldız noktada birleşmeli.
5. Bir sinyal katman değiştirdiğinde (via), dönüşü de katman değiştirmek ister. 2 katmanda tek düzlem olduğu için sorun yoktur, ama **via'nın yakınında GND via'sı** olması iyidir (TI SPRACP4A: sinyal via'sına ~5 mm içinde GND via'sı).
6. Kartın **bölge planı** (soldan sağa, gürültülü → hassas):
   `XT30 + pyro + buck` → `LDO'lar` → `MCU + kristal + SD` → `sensör modülü` …  `E22 + anten` (diğer uçta, buck'tan uzak)
   USB-C kenarda, MCU'ya kısa mesafede olmalı.

## 3. Dekuplaj
- Kondansatör **pine en yakın** olmalı. Sıra **pin → kondansatör → via → GND** olmalı, via kondansatör ile pin arasına girmemeli.
- Küçük değer (100 nF, 100 pF) pine en yakın, büyük değer (10 µF) biraz daha uzakta olabilir.
- Güç girişi önce kondansatör padinden geçip sonra pine gitmeli (ST AN4488 Şekil 23).
- **Seramik DC bias kaybı:** 0805 25V 22 µF, 5 V'ta kapasitesinin yarısını kaybedebilir. Kritik yerlerde (buck çıkışı, VCAP) üretici grafiği kontrol edilmeli.

## 4. İz genişliği (1 oz bakır, dış katman, ~10 °C artış, IPC-2221 yaklaşık)
| Akım | Min. iz |
|---|---|
| 0.5 A | 0.3 mm |
| 1 A | 0.5 mm |
| 2 A | 1.2 mm |
| 3 A | 2 mm |
| 10 A | ~6–7 mm (0.5 s darbe için 4–5 mm + alt katman paraleli yeterli) |
- Sinyal izleri: 0.2–0.25 mm. Güç dalları (3V3, 5V_SYS): ≥ 0.5 mm. VBAT ve buck: ≥ 1 mm.
- Hesaplayıcı: Saturn PCB Toolkit (ücretsiz) veya https://www.digikey.com/en/resources/conversion-calculators/conversion-calculator-pcb-trace-width

## 5. Kristal ve saat
- TI SZZA009 §2: Kristal ve tank devresi diğer parçalardan **yalıtılmalı**, döngü alanı küçük tutulmalı. **Kristalin yanına bobin veya hızlı sinyal konmamalı**, harmonikleri onlara geçer.
- AN2867 kuralları için bkz. `01_STM32F405_MCU`.

## 6. Titreşim ve şok (roket)
- Ağır parçalar (470 µF elektrolitikler, XT30, E22 modülü, SD yuvası, sensör modülü) **montaj deliklerine yakın** olmalı. Kartın ortası en çok salınan yerdir.
- **4 köşede montaj deliği** olmalı. Kart ortası uzunsa 5. delik eklenmeli. Kartı yalnızca kenarlarından tutmak onu yay gibi salındırır (Hackaday).
- Büyük ve yüksek parçalar **silikon/epoksi ile tabandan yapıştırılmalı** (staking). Elektrolitikler, bobin L2 ve modül header'ları bu gruptadır.
- **Konnektörler kilitli olmalı:** JST-GH/PH, kilitli Molex, vidalı terminal. Dupont jumper ve kilitsiz header **asla** kullanılmamalı.
- Kablolar karta yakın yerden gövdeye bağlanmalı (gerilim azaltıcı / strain relief). Lehim noktasına kablo ağırlığı binmemeli.
- İsteğe bağlı: uçuş sonrası konformal kaplama (sensör havalandırma delikleri, konnektörler ve butonlar maskelenerek).
- Kaynaklar:
  - https://resources.altium.com/p/shock-management-for-avionics
  - https://www.protoexpress.com/blog/vibrations-space-vehicles-affect-pcba/
  - https://hackaday.com/2018/11/26/designing-space-rated-pcbs
  - Roket aviyonik PCB örneği: https://www.rs-online.com/designspark/designing-a-simple-avionics-pcb-for-model-rocketry

## 7. Sık yapılan hatalar (üretime göndermeden kontrol listesi)
1. **Footprint pin 1 ve pin numaralandırması** datasheet ile sembol arasında doğrulanmalı. **En sık ve en ölümcül hata budur** (Cadence). Özellikle: diyot katot yönü, SOT-23 pin sırası (üreticiye göre değişir!), USB-C, ortak mod bobini, LED polaritesi.
2. Footprint'ler **üreticinin önerdiği land pattern'den** alınmalı, gözle tahmin edilmemeli.
3. **1:1 çıktı al**, parçaları kâğıdın üzerine koyup kontrol et (Purdue ECE477 kontrol listesi: https://engineering.purdue.edu/ece477/Course/Process/PCBVerificationChecklist.pdf).
4. Polarite işaretleri silkscreen'de **parçanın altında kalmamalı.** Diyotta bant, kondansatörde "+", entegrede nokta olmalı.
5. Her güç hattı için iz genişliği ayrı belirlenmeli, tek genişlik kullanılmamalı (Altium).
6. Test noktası: her güç hattında ve kritik sinyallerde (UART TX/RX, I2C, SWD) olmalı. 6 Eylül sonrası hata ayıklama için bu çok önemli.
7. ERC ve DRC hatasız olmalı, ama **DRC geçmesi kartın çalışacağı anlamına gelmez** (JLCPCB). Mutlaka elle gözden geçirme yapılmalı.
8. Montaj delikleri çevresinde bakır ve parça bırakılmamalı (vida başı ve rondela için keep-out).
9. Elle dizim için ped boyları biraz uzatılmalı ("hand-solder" footprint varyantları).
10. Fiducial ve referans tanımlayıcılar (R1, C3…) okunur olmalı. Elle dizimde hangi parçanın nereye gittiği silkscreen'den okunur.
- Kontrol listeleri:
  - Altium (Mark Harris), PCB tasarım ve inceleme listesi: https://resources.altium.com/p/pcb-design-and-review-checklist
  - JAK Services kural listesi: https://jak-services.github.io/en/pcb-design-rules.html
  - JLCPCB doğrulama rehberi: https://jlcpcb.com/blog/pcb-design-verification-guide
  - JLCPCB polarite ve yön rehberi: https://jlcpcb.com/help/article/component-polarity-and-orientation-identification-guide

## 8. Önerilen video listesi (öncelik sırasıyla)
1. Rick Hartley – "How to Achieve Proper Grounding" (topraklama ve dönüş akımı, ~1.5 saat). **Bir kez baştan sona izlenmeli.**
2. Phil's Lab #15 – STM32 donanım tasarımına 20 dakikada genel bakış (2 katman STM32 kartı).
3. Phil's Lab #65 – STM32 PCB tasarımı tam eğitim (USB dahil).
4. Phil's Lab – "PCB Layout Tips" / "Buck converter layout" videoları.
5. Robert Feranec (FEDEVEL) – "Grounding" ve "Return current" röportajları.
6. Eric Bogatin – "Signal Integrity" kısa videoları.
- Kanallar: Phil's Lab https://www.youtube.com/@PhilsLab · Robert Feranec https://www.youtube.com/@RobertFeranec
