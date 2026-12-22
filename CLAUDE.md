# FLYIST Ucus Bilgisayari PCB (Teknofest 2027) - Claude icin kurallar

Bu depo FLYIST roket takiminin ucus bilgisayari kartidir. Kart 6 Eylul 2025 ucusundaki telemetri kaybindan (SD kart kilitlenmesi, watchdog yoktu) ders alinarak "tank gibi" saglam tasarlaniyor. Bu yuzden hiz yerine dogruluk onceliklidir.

## Hitap ve dil
- Turkce yaz, kullaniciya "efendim" de.
- Net, parca ve degisken adlari ASCII olsun. Semaya yazilan metinlerde de Turkce karakter kullanma (s, c, g, i, o, u yaz); Turkce karakterler araclarda ve netlistte bozulabiliyor.

## Calisma ilkeleri
- **Belgesiz is yok:** her sayi (deger, esik, pin, akim) bir kaynak belgeye dayanmali ve kaynagi notta yazmali. Belge bulunamazsa kullaniciya sor veya indirmesi icin linkini ver. Kullanici yapay zeka kaynakli tasarim hatalarini en aza indirmek istiyor.
- **Parcalar Turkiye'de bulunabilir olmali.** Robotistan Pro LCSC koduyla satiyor (2-4 hafta teslim). Her parcanin LCSC kodu semada `Supplier Part` alaninda durur. Proje standardi 100 nF kondansator: Yageo C14663.
- Kart elle dizilecek: tek kart, 2 katman, 1 oz bakir. Elle lehimlenemeyecek kiliflardan (QFN, 0402) kacin.
- Guc: 2S Li-ion, XT30 girisi. Ters polarite korumasi konmayacak: XT30 kilitli oldugu icin kullanici bunu yeterli buldu. Kartta sarj devresi yok; USB yalnizca yazilim yukleme ve test beslemesi icin.
- Pyro / atesleme bolumunu kullanici ayri bir calismada seninle birlikte tasarlayacak; o zamana kadar pyro devresi ekleme. Pinleri ayrildi (`arastirma/01_STM32F405_MCU/PIN_ATAMA.md`). Tek parasut var, surukleme parasutu yok.
- Bir bolume baslamadan once `arastirma/` altindaki ilgili modul notunu (`NOTLAR.md`) ve `arastirma/00_OKU_BENI_Ana_Kontrol_Listesi.md` icindeki kararlari oku. Modul secimleri ve MCU pin plani orada kayitli.

## Klasorler
- `hardware/kicad/` : asil KiCad 10 projesi (`FLYIST.kicad_pro`, tek sayfa A1 sema).
  - `lib/FLYIST.kicad_sym`, `lib/FLYIST.pretty` : proje kutuphanesi (takma ad `FLYIST`).
- `hardware/easyeda_arsiv/FLYIST.epro` : KiCad'e gecmeden onceki EasyEDA Pro projesi (arsiv, duzenlenmez).
- `docs/` : proje ozeti, MCU dokumantasyonu, Turkiye BOM.
- `arastirma/` : modul arastirma notlari ve pin plani (datasheet PDF'leri depoya girmez, yerelde durur).
- `sim/` : devre simulasyonlari (`flysim.py` ve grafikler).
- `images/` : guncel sema PDF/PNG.
- `tools/` : yardimci betikler.

## KiCad ile calisma
- KiCad 10.0.9; bu bilgisayarda CLI `B:\KiCad\10.0\bin\kicad-cli.exe`. Diger takim bilgisayarlarinda yol farkli olabilir.
- Dosyalari elle veya betikle duzenlemeden once KiCad'deki sema ve PCB pencerelerinin kapali oldugundan emin ol: acik pencere kaydedilince yapilan degisikliklerin ustune yazar.
- Her sema degisikliginden sonra su uc kontrolu yap:
  1. `kicad-cli sch export netlist --format kicadsexpr` ile netlist al, onceki netlistle baglanti kumesi bazinda karsilastir. Yalnizca beklenen farklar cikmali.
  2. `kicad-cli sch erc --severity-all` calistir; yeni bir hata tipi cikmamali.
  3. `kicad-cli sch export pdf` + `tools/pdf_goruntu.py` ile goruntu alip gozle kontrol et.
- Yeni modul ayni A1 sayfaya, mevcut kutu izgarasina hizali, basligi olan yeni bir kesikli kutu olarak eklenir. Sag alttaki baslik bloguna tasmasin.
- Sinyaller bayrak seklinde etiketlerle, besleme hatlari guc sembolleriyle baglanir; uclari bos isimli tel parcasi birakma (kullanici okunurluk icin bunu istedi).
- Yeni parca footprint'i icin once `easyeda2kicad --footprint --lcsc_id Cxxxx` dene. EasyEDA API hizli isteklerde 403 donuyor, istekler arasinda bekle. Pad numaralarini sembol pinleriyle, pad tipini (smd/thru_hole) datasheet ile karsilastir.
- KiCad guncellemesinden once KiCad MCP sunucusunun python sureclerini kapat. Bu surecler DLL'leri kilitliyor ve guncelleme karisik surumle kalabiliyor.

## Durum (2026-12-22)
- Cizili bolumler: MCU (STM32F405RGT6), USB-C girisi ve koruma, SWD ESD + VBUS algilama, reset/watchdog, guc (TPS563201 buck 5.19 V + iki AP2112K LDO, giris ve pyro kolu ayrimi), pil olcumu / LED / test noktalari, LoRa E22-400T30D.
- Siradaki bolumler: L86 GPS, SEN0253 (IMU + baro 1), SEN0372 (baro 2), W25Q128 flash, SIT/SUT seri portu, buzzer. SD kart ucus kaydindan cikarildi (yerine W25Q128).
- EasyEDA'dan aktarim dogrulandi: 96 net, 99 parca, baglantilar birebir ayni.
- ERC'de kalan uyarilar aktarimdan geliyor ve sonra temizlenecek: `endpoint_off_grid` (EasyEDA izgarasi), `pin_to_pin` (EasyEDA pin tipleri), `pin_not_connected` (GPS/sensor/flash icin ayrilmis, henuz kullanilmayan MCU pinleri), `pin_not_driven`/`power_pin_not_driven` (PWR_FLAG eksik).
- KiCad'in EasyEDA Pro ice aktaricisi SMD pad'leri 0.001 mm delikli thru_hole yapiyordu; kutuphanede duzeltildi ve EasyEDA katman bilgisiyle dogrulandi.
- PCB henuz yok; PCB asamasinda semadan "Update PCB from Schematic" ile olusturulacak.
