# FLYIST Uçuş Bilgisayarı – BOM Türkiye Stok Kontrolü (2026-12-09)

## Özet
- **Robotistan Pro (robotistanpro.com), LCSC parça numaralarıyla satış yapıyor.** Şemada kullandığım LCSC numaralarının çoğu orada birebir aynı kodla satılıyor. Fiyatlara gümrük, yurt dışı kargo ve KDV dahil.
- **Önemli:** Robotistan Pro'daki "stok", tedarikçinin (LCSC) stoğu. Ürün sayfasında **"Tahmini Teslimat: 2-4 Hafta"** yazıyor, yani parçalar Türkiye'de rafta değil, sipariş üzerine geliyor.
- **Direnc.net** (yerel raf stoğu): STM32F405RGT6, USBLC6, AP2112, TPS563201, TPS3828 ve SMF5.0A için sonuç yok. SS34 (SS34-HT) ve XT30 bulunuyor. Özel entegreler için pratik kaynak Robotistan Pro.
- Fiyat ve stok değerlerini 2026-12-09'da sitenin arama sonuçlarından otomatik olarak okudum. Sipariş öncesi sepette yeniden kontrol edin.
- **Sonuç: 43 kalemin 35'i birebir aynı kodla stokta. Kalan 8 kalem için Robotistan Pro'da stokta olan muadil buldum.** Muadillerden 2'si (L1 ve L2) şemada footprint değişikliği gerektiriyor.

## Elle dizim değerlendirmesi
- Projede **QFN veya 0402 yok.** En küçük pasifler 0603, elle lehimlenebilir.
- **Zor olanlar:**
  - **J2 USB-C:** 16 pin, 0.5 mm aralıklı SMD pinler. Bol flux, ince uç ve gerekirse sıcak hava gerekir. Gövde bacakları THT olduğu için kolay hizalanır.
  - **U1 LQFP-64:** 0.5 mm aralıklı. Flux ve "drag soldering" ile yapılır, köprüler lehim fitiliyle temizlenir.
  - **Y1 3225 kristal:** Pedler gövdenin altında, havya ile lehimlenemez. **Sıcak hava veya hotplate şart.**
  - **L1 ortak mod bobini (2012, 4 ped):** Pedler kısmen altta. Sıcak hava önerilir.
- Diğerleri (SOT-23, SMA, SOD-123, 0805, 1206, XT30, pin header) kolay.

## Parça tablosu

Açıklama: ✅ birebir aynı kod stokta · 🔁 muadil önerildi · Fiyatlar adet başı TL (KDV ve gümrük dahil).

| Ref | Mevcut parça (LCSC) | Robotistan Pro durumu | Fiyat | Öneri / Not |
|---|---|---|---|---|
| U1 | STM32F405RGT6 (C15742) | ✅ stok 39 | 573.78 | [link](https://robotistanpro.com/st-stm32f405rgt6). En az 2 adet alın (yedek). |
| C1–C5, C9, C15, C16, C18, C23, C24, C34 | 100nF 0603 Samsung CL10B104KB8NNNC (C1591) | ✅ stok 400 | 0.55 | Alternatif: Yageo CC0603KRX7R9BB104 (C14663), stok 739.800, 0.44 TL, aynı kılıf. |
| C6, C17, C22, C28, C29, C31, C32 | 10µF 25V 0805 (C15850) | ✅ | 1.88 | |
| C7, C10 | 100pF C0G 0603 (C14858) | ✅ | 0.60 | |
| FB1 | GZ1608D601TF 600Ω 0603 (C1002) | ❌ yok | – | 🔁 **Murata BLM18KG601SN1D (C85833)**, 600Ω@100MHz, 0603, stok 280.000, 1.34 TL. Aynı footprint, daha kaliteli marka. |
| C8 | 1µF 0603 (C15849) | ✅ | 0.74 | |
| C11, C12 | 2.2µF 0603 (C23630) | ✅ | 0.70 | |
| Y1 | 8MHz 3225 CJ13-080001210B20 (C2875274) | ✅ stok 56.000 | 17.82 | [link](https://robotistanpro.com/jscj-cj13-080001210b20) |
| C13, C14 | 15pF C0G (C1644) | ✅ | 0.94 | |
| R1 | 0Ω (C21189) | ✅ | 0.17 | |
| U2 | TPS3828-33DBVR (C20032) | ✅ stok 30.000 | 32.79 | [link](https://robotistanpro.com/ti-tps3828-33dbvr) |
| R2, R3, R5, R14 | 10k (C25804) | ✅ | 0.14 | |
| R4, R19 | 1k (C21190) | ✅ | 0.12 | |
| SW1, SW2 | TS-1187A-B-A-B (C318884) | ✅ | 1.66 | |
| J1 | 1×6 header (C124380) | ✅ | 4.98 | Direnc.net'te de standart 2.54 mm header var. |
| J2 | USB-C HRO TYPE-C-31-M-12 (C165948) | ✅ stok 209.995 | 14.59 | [link](https://robotistanpro.com/korean-hroparts-elec-type-c-31-m-12) |
| R10, R11 | 5.1k (C23186) | ✅ | 0.12 | |
| R12 | 1M (C22935) | ✅ | 0.14 | |
| C19 | 4.7nF 100V (C327158) | ✅ | 0.93 | |
| U3, U4 | USBLC6-2SC6 ST (C7519) | ✅ stok 6.100 | 14.70 | [link](https://robotistanpro.com/st-usblc6-2sc6). Orijinal ST'yi tercih ettim; daha ucuz klonlar da var, önermiyorum. |
| F1 | SMD1206P050TF (C146251) | ❌ bu kod yok | – | 🔁 **PTTC SMD1206P050TF (C2836286)**: aynı parça numarası, başka üretici, stok 3.400, 6.23 TL. Aynı 1206 footprint. |
| FB2, FB3 | Murata BLM21PG221SN1D (C85840) | ✅ | 2.27 | |
| D1 | SMF5.0A (C132591) | ❌ bu kod yok | – | 🔁 **Littelfuse SMF5.0A (C151296)**, stok 56.980, 9.67 TL. Aynı SOD-123FL, bilinen marka. |
| D2 | B5819W SL (C8598) | ✅ | 2.01 | |
| R8 | 22k (C31850) | ✅ | 0.22 | |
| R9 | 39k (C23153) | ✅ | 0.15 | |
| L1 | TDK ACM2012-900-2P-T002 (C19972) | ⚠️ stok 0 | 9.96 | 🔁 **Murata DLW21SN900SQ2L (C97856)**, 90Ω@100MHz, stok 38.000, 8.09 TL. Aynı 2012 boyutu ama **footprint ve pin eşleşmesi şemada değişmeli**. |
| R6, R7 | 22Ω (C23345) | ✅ | 0.12 | |
| J3 | XT30PW-M Amass (C431092) | ✅ stok 92.000 | 31.58 | [link](https://robotistanpro.com/changzhou-amass-elec-xt30pw-m30). XT30 kablo tarafı Direnc.net ve Robotistan'da rafta var. |
| D3, D4 | SS34 (C8678) | ❌ bu kod yok | – | 🔁 **Diodes Inc. B340A-13-F (C85098)**: 3A 40V, SMA, stok 92.000, 6.72 TL. Aynı footprint, bilinen marka. (Direnc.net'te yerel stokta "SS34-HT" de var.) |
| C20, C21 | 470µF 16V Panasonic FK (C79121) | ✅ stok 975 | 39.73 | [link](https://robotistanpro.com/panasonic-eeefk1c471p) |
| U5 | TPS563201DDCR (C116592) | ✅ stok 110.000 | 5.37 | [link](https://robotistanpro.com/ti-tps563201ddcr). Yedekli alın. |
| R15, R16 | 100k (C25803) | ✅ | 0.17 | |
| L2 | Sunlord SWPA5040S3R3MT (C14656) | ❌ yok | – | 🔁 **Bourns SRP5030T-3R3M (C189931)**: 3.3µH, tam ekranlı, yüksek doyma akımı, stok 1.400, 46.81 TL. Titreşime ve EMI'ye en uygun seçenek. **Footprint farklı (5.4×5.2 mm), şemada değişmeli.** Ucuz alternatif: Bourns SRN5040-3R3M (C2043119), stok 30, 16.53 TL, yarı ekranlı. |
| R13 | 57.6k 0603WAF5762T5E (C23082) | ✅ stok 40.000 | 0.20 | 2026-12-18'de 59k (C23085) yerine. Buck 5.19 V (E22 ≥ 5.0 V istiyor). |
| C25, C26, C27, C33, C35 | 22µF 25V 0805 (C45783) | ✅ | 7.83 | C35 2026-12-18'de eklendi (buck çıkışı 3×22µF). |
| U6, U7 | AP2112K-3.3TRG1 Diodes (C51118) | ✅ stok 16.000 | 14.15 | [link](https://robotistanpro.com/diodes-ap2112k-3). Orijinal Diodes Inc. |
| C30 | 47µF 10V 1206 (C96123) | ✅ | 8.14 | |
| R17 | 33k (C4216) | ✅ | 0.15 | |
| LED1 | Everlight yeşil 0603 (C72043) | ⚠️ stok 0 | 2.02 | 🔁 **KENTO KT-0603G (C12624)** yeşil, stok 480.000, 1.01 TL. Aynı 0603. |
| R18 | 2.2k (C4190) | ✅ | 0.14 | |
| LED2 | KT-0603R kırmızı (C2286) | ✅ | 0.65 | |
| TP1–TP6 | RH-5015 test noktası (C5199798) | ✅ | 7.81 | İstenirse çıplak ped veya pin header ile de yapılabilir. |

## Muadil gerektiren 8 kalem – özet

| Ref | Eski | Önerilen | Şemaya etkisi |
|---|---|---|---|
| FB1 | GZ1608D601TF | Murata BLM18KG601SN1D (C85833) | Yalnızca parça değişimi, footprint aynı |
| F1 | SMD1206P050TF (C146251) | PTTC SMD1206P050TF (C2836286) | Footprint aynı |
| D1 | SMF5.0A (C132591) | Littelfuse SMF5.0A (C151296) | Footprint aynı |
| D3, D4 | SS34 (C8678) | Diodes B340A-13-F (C85098) | Footprint aynı (SMA) |
| LED1 | 19-217 yeşil (C72043) | KT-0603G (C12624) | Footprint aynı |
| L1 | TDK ACM2012 (C19972) | Murata DLW21SN900SQ2L (C97856) | **Footprint/pin eşleşmesi değişir** |
| L2 | SWPA5040S3R3MT (C14656) | Bourns SRP5030T-3R3M (C189931) | **Footprint değişir** |
| C100n (isteğe bağlı) | C1591 (stok 400) | Yageo C14663 | Footprint aynı, stok güvencesi |

## Sipariş önerileri
- Teslimat 2-4 hafta sürüyor. **Erken sipariş verin**, kart üretimiyle paralel gelsin.
- Elle dizimde kayıp olur. Her kalemden **yedek alın**: pasiflerden 10–20 adet fazla, entegrelerden (U1, U2, U5, U6/U7, U3/U4) en az 1–2 yedek, Y1 ve J2'den 2 yedek.
- Robotistan Pro'da "BOM Listesi yükle" özelliği var. LCSC kodlarını Excel olarak yükleyip tek seferde teklif alabilirsiniz. İsterseniz bu listeyi o formatta hazırlarım.
- PCB'yi Robotistan PCB servisi ile de yaptırabilirsiniz (aynı siparişte).

## Yapılmadı (onay bekliyor)
Şemayı **değiştirmedim.** Muadilleri onaylarsanız 8 kalemi şemada değiştiririm. L1 ve L2 için footprint ve pin eşleşmesini de doğrularım.

---

## Güncelleme (2026-12-09): Muadiller şemaya işlendi ✅
Kullanıcı onayladı. 8 kalemin tamamını şemada değiştirdim. Artık şemadaki **bütün parçalar Robotistan Pro'da stokta olan LCSC kodlarıyla eşleşiyor.** Yeni şema görüntüleri: FLYIST_MCU_Sema_v7_P1.png ve FLYIST_Guc_Sema_v7_P2.png.
- L1 (Murata): sargılar 1→2 ve 4→3, şemada buna göre bağlandı.
- D1 (Littelfuse): katot pin 2, VBUS_F tarafında.
- Netlist bağlantıları değişmedi. DRC: 0 hata. Çift isimli tel: 0.

---

## Güncelleme (2026-12-18): LoRa bölümü (P3) ve R13 değişikliği
Fiyat ve stok değerlerini 2026-12-18'de Robotistan Pro arama sonuçlarından okudum. Sipariş öncesi sepette yeniden kontrol edin.

### Yeni kalemler

| Ref | Parça (LCSC) | Robotistan Pro durumu | Fiyat (TL) | Not |
|---|---|---|---|---|
| U8 | EBYTE E22-400T30D (C518906) | ⚠️ **yalnızca 2 adet** | 899.13 | Hemen sipariş verin. Yedek almak için stok yetmeyebilir; gerekirse başka satıcı araştırılmalı. |
| Q1 | AO3401A (C15127) | ✅ stok 390.000 | 5.59 + KDV | |
| Q2 | 2N7002 JSCJ (C8545) | ✅ stok 50.000+ | 1.29 | |
| C37 | Panasonic 10TPE220ML 220µF 10V polimer (C147767) | ✅ stok 955 | 120.56 | Muadil: KEMET T520D227M010ATE025 (C116743), stok 2.000, 130.99 TL. Aynı 7343 kılıf. |

### Mevcut kalemlere eklenen adetler

| Parça (LCSC) | Yeni ref | Ek adet |
|---|---|---|
| 10k (C25804) | R22, R23, R24, R25 | +4 |
| 100k (C25803) | R20 | +1 |
| 22k (C31850) | R21 | +1 |
| 10µF 25V 0805 (C15850) | C38 | +1 |
| 100nF Yageo CC0603KRX7R9BB104 (C14663) | C36, C39 | +2 |

### Artık gerekmeyen
- 59k (C23085): R13 değişti.
- 4.7k (C23162): E22 için bir ara düşünülmüştü, son tasarımda yok.
