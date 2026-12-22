# Quectel L86 GPS – Tasarım Notları (KARAR: L86, balon modu açık)

Bu klasörde:
- `Quectel_L86_Hardware_Design_V1.3.pdf`: donanım tasarım kılavuzu (2020-04-29)
- `Quectel_L80_L86_LC86L_Reference_Design_V1.2.pdf`: **Quectel'in referans şeması** (UART seviye uyumu, güç anahtarı, yedek pil)
- `Quectel_L86_GNSS_Protocol_Specification_V1.4.pdf`: PMTK komutları (balon modu §3.42)
- `Evelta_L86_breakout_kilavuzu.pdf`: hazır L86 breakout kartı örneği
- `_eski_ublox_NEO-M8_HIM.pdf`: önceki u-blox varsayımından kalan belge, artık geçerli değil

## Modül özeti
- MediaTek MT3333, GPS + GLONASS + Galileo + QZSS
- Üstünde **18.4 × 18.4 × 4 mm yama anten** var. EX_ANT pinine harici aktif anten bağlanırsa otomatik geçiş yapar.
- 12 pinli LCC kılıf, 18.4 × 18.4 mm. Kenar pedli olduğu için elle lehimlenebilir.
- Akım: izlemede 22–26 mA, yakalamada 26–30 mA. Besleme kapasitesi **en az 100 mA** olmalı.

## Pinler (Hardware Design Tablo 3)
| Pin | Ad | Not |
|---|---|---|
| 1 | RXD1 | UART girişi (**2.8 V domain, VIH maks 3.1 V**) |
| 2 | TXD1 | UART çıkışı (VOH tipik 2.8 V, min 2.4 V) |
| 3 | GND | |
| 4 | VCC | **2.8–4.3 V**, tipik 3.3 V |
| 5 | V_BCKP | RTC beslemesi, 2.0–4.3 V. **Harici beslenmeli** (aşağıya bakın). |
| 6 | 1PPS | Saniyede bir darbe, 100 ms genişlik |
| 7 | FORCE_ON | Yüksek = yedek moddan uyandır. Kullanılmıyorsa boş bırakılır. |
| 8 | AADET_N | Aktif anten algılama |
| 9 | NC | |
| 10 | RESET | Aktif düşük. Kullanılmıyorsa boş bırakılır. |
| 11 | EX_ANT | Harici aktif anten girişi, 50 Ω |
| 12 | GND | |

## ⚠️ 1. UART seviye uyumu (kritik)
- L86 UART'ı **2.8 V domain'inde.** RXD1'in VIH maksimumu **3.1 V.** STM32'nin TX çıkışı 3.3 V verir ve **bu sınırı aşar.**
- **Quectel referans tasarımındaki çözüm:**
  - **MCU_TX → 1 kΩ seri → L86 RXD1**, RXD1'den **GND'ye 5.6 kΩ.** Bölücü 3.3 × 5.6/6.6 = **2.8 V** verir.
  - **L86 TXD1 → 1 kΩ seri → MCU_RX.** 2.8 V, STM32 için geçerli yüksek seviye. 1k, L86 kapalıyken MCU'dan sızan akımı sınırlar.
- Referans tasarıma göre bu devre aynı zamanda "açık olan cihazdan kapalı olana sızıntı akımını" engelliyor. GPS beslemesini kesebilmek istediğimiz için bu önemli.
- RESET ve FORCE_ON pinleri de 2.8 V domain'inde (VIH maks 3.1 V). RESET'i MCU'dan **açık-drain** (veya NPN/N-MOSFET ile) sürün, yüksek seviyeyi MCU uygulamasın.

## ⚠️ 2. V_BCKP (yedek besleme)
- Kılavuz: *"VCC, L86 içinde RTC domain'ini beslemez. V_BCKP harici olarak beslenmelidir."* Boş bırakılırsa modül çalışmaz.
- Seçenekler:
  - a) **Basit:** V_BCKP'yi VCC'ye bağla. Her açılışta soğuk başlangıç olur (TTFF ~30+ s). Rampada kart saatlerce açık kalacağı için kabul edilebilir.
  - b) **Önerilen:** Referans tasarımdaki gibi VCC'den **RB520S30 Schottky + seri direnç** ile şarj edilen küçük bir şarjlı düğme pil (MS621FE) veya süperkap. Kısa güç kesintisinde sıcak başlangıç olur (~1–2 s). Balon modu ayarı da korunabilir.
  - Kılavuz: V_BCKP şarjlı pil için şarj devresi içermez, seri direnç eklenmeli.

## 3. Besleme
- VCC pininin dibinde **10 µF + 100 nF** (kılavuz §3.3).
- Kılavuz notu: *"Hızlı çıkış deşarj özelliği olmayan bir kaynak seçin. Kapanışta çıkışın 2.7 V'tan 0.5 V'a düşüş süresi 100 ms'den uzun olmalı."* AP2112K'nın EN ile kapatıldığında aktif deşarj özelliği var. Bizde EN sabit yüksek olduğu için devreye girmez, ama GPS'e yük anahtarı konursa anahtarın deşarj özelliği olmamalı.
- **Önerilen:** Referans tasarımdaki gibi **P-MOSFET (SI2333) + NPN (DTC143Z)** yük anahtarı. MCU, GPS takılırsa beslemesini kesip yeniden açabilir (bkz. 6 Eylül dersleri).

## 4. Anten ve yerleşim (kılavuz §4.1.2)
1. Modül kartın kenarından **en az 5 mm içeride** olmalı, ideal olarak ortada.
2. Yama antenin besleme noktasının altında, **her katmanda ≥ 2.5 mm çaplı keep-out** olmalı (bakır olmamalı).
3. Modül çevresinde **30 × 30 mm GND düzlemi** olmalı. Bu alanda **hiç parça (özellikle yüksek parça) ve via olmamalı.**
4. Yüksek metal parçalardan **≥ 10 mm uzakta** olmalı. XT30, E22 modülü, SD yuvası, elektrolitikler bu grupta.
5. **MCU, kristal ve yüksek hızlı arayüzler modülün karşı tarafında**, mümkünse çapraz köşede olmalı.
6. **Anten gökyüzüne bakmalı.**

### Roket özelinde
- Kart roketin içinde **dikey** duruyorsa yama anten yana bakar ve kazanç düşer. Fırlatma rampasında (roket dik) ve inişte (paraşüt altında roket genelde yatay veya eğik) durum farklıdır.
- Gövde **karbon fiber ise yama anten hiç çalışmaz.** Fiberglas veya kartondaysa çalışır.
- **Öneri:** EX_ANT için bir u.FL/SMA konnektör koy. Gerekirse burun konisine **aktif seramik anten** bağlanır, L86 otomatik geçer. Bu sadece bir konnektör maliyeti ve büyük esneklik sağlar.
- **LoRa (869 MHz, 22 dBm) ile birlikte yaşama:** E22 anteni L86'dan olabildiğince uzak olmalı. TX anında GPS fix kaybı yer testinde kontrol edilmeli.

## 5. Balon modu ve dinamik sınırlar (Protocol Spec §3.42)
- Komut **`$PMTK886,3*2B`**, beklenen cevap **`$PMTK001,886,3*36`** (son 3 = başarılı). Diğer modlar: 0 = normal, 1 = fitness, 2 = **aviation** (yüksek ivme), 3 = **balloon** (dikey hareket ağırlıklı, irtifa 80 km'ye kadar).
- **Neden balon modu gerekli:** Quectel'in yeni belgelerinde normal modda irtifa sınırı **10 km**, eski belgede 18 km. Apogee + fırlatma alanı yüksekliği ~9–10 km'ye yaklaşabilir. Balon modu bu sınırı 80 km'ye kaldırıyor.
- **Değişmeyen sınırlar:** Hız **515 m/s**, ivme **4 g.** Quectel personeline göre balon modunda hız sınırı değişmiyor. Bu sınırlar aşılırsa modül "birkaç saniye fix, birkaç saniye kayıp" şeklinde dengesiz çalışıyor. İtki fazında (yüksek g) fix kaybı **beklenir.** Sonrasında birkaç saniyede geri gelmeli.
- ⚠️ **Forumlarda "komut gönderdim ama çalışmıyor gibi" raporları var.** Firmware şunları yapmalı:
  1. Her açılışta (ve GPS reset sonrası) `$PMTK886,3*2B` göndermeli. Ayarın kalıcı olduğuna güvenilmemeli, V_BCKP kesilirse kaybolur.
  2. `$PMTK001,886,3` cevabını beklemeli. Gelmezse tekrar denemeli ve telemetriye "GPS mod hatası" yazmalı.
  3. **Uçuştan önce test:** Yerde cevap doğrulanmalı. Mümkünse bir balon veya drone testinde 10 km'yi geçen irtifa raporu görülmeli. En azından yerdeki NMEA çıkışı kaydedilmeli.
- Önerilen diğer ayarlar: `$PMTK251,115200` (baud), `$PMTK220,200` (5 Hz), `$PMTK314` ile yalnızca RMC + GGA (+GSA) cümleleri. Kılavuz: 9600 baud'da fazla cümle veri kaybına yol açar.

## Kart bağlantısı (önerilen)
| L86 | Bağlantı |
|---|---|
| VCC | +3V3_PER → (isteğe bağlı P-MOSFET yük anahtarı) → 10 µF + 100 nF |
| V_BCKP | VCC'ye doğrudan, **veya** Schottky + direnç + düğme pil/süperkap |
| RXD1 | MCU USARTx_TX → 1k → RXD1, RXD1–GND 5.6k |
| TXD1 | TXD1 → 1k → MCU USARTx_RX (FT pin) |
| RESET | MCU GPIO → N-MOSFET / açık-drain → RESET |
| 1PPS | MCU timer input capture pini (isteğe bağlı, zaman damgası için) |
| EX_ANT | u.FL konnektör (isteğe bağlı harici aktif anten) |
| FORCE_ON, AADET_N | Boş |

## Kaynaklar
- Quectel L86 ürün sayfası: https://www.quectel.com/product/gnss-l86
- Balon modu forum konusu: https://forums.quectel.com/t/l86-baloon-mode/49650
- İrtifa ve hız sınırları (Quectel personeli): https://forums.quectel.com/t/altitude-speed-limits/15467
- LC79D hız ve irtifa davranışı: https://forums.quectel.com/t/quectel-lc79d-speed-alt-limit/22831
- PMTK886 kullanım örneği (Arduino forumu): https://forum.arduino.cc/t/pmtk-command-to-l80-gps/657941
- NuttX L86 sürücüsü (PMTK komut örnekleri): https://nuttx.apache.org/docs/latest/components/drivers/special/sensors/l86xxx.html
