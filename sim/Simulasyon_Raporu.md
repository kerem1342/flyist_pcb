# FLYIST – Şematik Bileşen Simülasyonu (2026-12-10)

**Yöntem:** Şemadaki gerçek parça değerleriyle Python'da devre denklemlerini zaman ve frekans alanında çözdüm. Bunlar davranışsal modeller, üretici SPICE modelleri değil. Ferrit, TVS ve kristal parametreleri datasheet'lerin tipik değerlerine göre yaklaşık alındı. Betik: `flysim.py`. Yeniden çalıştırmak için: `python flysim.py <çıktı klasörü>`.

**Yük varsayımları:**
- +3V3 (MCU): 80 mA
- +3V3_PER: 100 mA
- LoRa: 110 mA (5V_SYS)
- Buck verimi: %90

| # | Grafik | Ne test edildi | Sonuç |
|---|---|---|---|
| 1 | 01_pyro_darbesi.png | Pyro 10 A / 0.5 s sırasında VBAT, VIN_BUCK, 5V_SYS, +3V3 | Pil 7.4 V'ta, toplam direnç ≤ 0.20 Ω ise +3V3 hiç düşmüyor. 0.20 Ω'da 5V_SYS 4.0 V'a iniyor (buck dropout) ama 3V3 sabit. Yarı boş pil 7.0 V ve 0.30 Ω'da MCU resetleniyor, üstüne 200 ms reset süresi ekleniyor. |
| 2 | 02_pyro_guvenli_bolge.png | Pil gerilimi × toplam direnç haritası | Kural: pil + kablo + XT30 + anahtar toplamı < 0.15–0.20 Ω olmalı. |
| 3 | 03_buck_anahtarlama.png | TPS563201 açılışı, bobin akımı, dalgalanma, LoRa TX yük basamağı | Çıkış 5.31 V, 5V_SYS 5.04 V. Dalgalanma ~3 mV. TX başlangıcında ~50 mV çökme. L2 akımı en fazla ~0.8 A, doyma sınırı 5.4 A (büyük pay). Açılış 1 ms'de, aşmasız. |
| 4 | 04_tolerans_ldo.png | 20 000 kartlık Monte Carlo, LDO dropout | Tüm toleranslarla 5V_SYS 4.70–5.25 V, LDO'lar için yeterli. **Pil ölçüm hatası ±0.21 V** çıkıyor (ADC referansı = LDO ±%2). Firmware VREFINT ile kalibre ederse hata ±0.10 V'a iniyor. |
| 5 | 05_olcum_devreleri.png | R16/R17/C34 pil bölücüsü, R8/R9 VBUS algılama | 8.4 V → 2.08 V (ADC sınırının çok altında). τ = 2.5 ms, pyro düşüşü ADC'de net görünüyor. VBUS 5.25 V → 3.36 V. PA9 5 V toleranslı, sorun yok. |
| 6 | 06_usb_takma_ani.png | USB kablosu takıldığı an (kablo 0.7 µH) | Gerilim aşması yok (F1'in direnci sönümlüyor). Mikrosaniyelik ~6.6 A ani akım var (D2 üzerinden 5V_SYS kondansatörleri doluyor). PPTC bu sürede atmaz, normal. |
| 7 | 07_esd_8kV.png | USB D+ hattına IEC 8 kV ESD | U3 üzerinde ~1 ns süren 47 V tepe var, sonra ~11 V'a iniyor. **MCU pinine giden akım 0.48 A.** L1 ve R6 olmasaydı 9 A olurdu. MCU'ya ulaşan yük 13 kat az. |
| 8 | 08_filtreler.png | FB1/FB2/FB3 ferrit filtrelerinin frekans cevabı | 580 kHz buck gürültüsü VDDA'da −22 dB, VIN tarafında −33 dB bastırılıyor. 433 MHz'te ~−50 dB. **Bulgu:** FB1 + C8 (1 µF) ~150 kHz'te +15 dB rezonans yapıyor (aşağıya bakın). |
| 9 | 09_kristal_reset.png | HSE kazanç marjı, açılışta reset zamanlaması | Kristal ESR ≤ 60 Ω ise marj 6.9 (iyi). ESR 80 Ω'da marj 5.1 (sınırda). ESR 100 Ω'da 4.1 (yetersiz). Reset, 3V3 oturduktan 200 ms sonra bırakılıyor (doğru). |

## Dikkat edilecekler
1. **Pil iç direnci:** En kritik konu. Uçuş pilini ölçün. Zemin testinde 0.8 Ω yükle 0.5 s darbe verip 5V_SYS ve 3V3'ü osiloskopla izleyin.
2. **Kristal ESR:** CJ13-080001210B20'nin datasheet'teki maksimum ESR değeri kontrol edilmeli. 60 Ω'dan büyükse daha düşük ESR'li bir 8 MHz kristal seçelim.
3. **VDDA ferrit rezonansı:** Yaygın bir durum. ST'nin referans tasarımı da aynı yapıyı kullanıyor ve 3V3 bir LDO çıkışı olduğu için 150 kHz'te kaynak gürültüsü düşük. Risk düşük. Daha temiz ADC isterseniz C8'in yanına 1 Ω + 4.7 µF seri RC ekleyerek bu rezonansı sönümleyebiliriz (grafikte kesikli çizgi). **Şemayı değiştirmedim, onayınızı bekliyorum.**
4. **Firmware:** Pil ölçümünü VREFINT ile kalibre edin. Pyro anındaki gerilim düşüşünü "pil bitti" olarak yorumlamayın (≥ 0.5 s ortalama kullanın).
