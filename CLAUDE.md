# FLYIST Ucus Bilgisayari PCB (Teknofest 2027) - Claude icin kurallar

## Hitap ve dil
- Turkce yaz, kullaniciya "efendim" de.
- Net, parca ve degisken adlari ASCII. Semaya yazilan metinlerde Turkce karakter kullanma (s, c, g, i, o, u).

## Calisma ilkeleri
- **Belgesiz is yok:** her sayi (deger, esik, pin, akim) bir kaynak belgeye dayanmali. Belge yoksa sor veya linkini iste.
- **Parcalar Turkiye'de bulunabilir olmali.** Robotistan Pro LCSC koduyla satiyor (2-4 hafta). Her parcanin LCSC kodu semada `Supplier Part` alaninda.
- Kart **elle dizilecek**: tek kart, 2 katman, 1 oz bakir.
- Guc: 2S Li-ion, XT30 girisi. Ters polarite korumasi YOK (bilincli karar).
- **Pyro / atesleme bolumu ayri calismada kullaniciyla birlikte tasarlanacak; kendiliginden ekleme.** Tek parasut var, surukleme parasutu yok.
- Her bolumden once `arastirma/` altindaki ilgili modul notunu oku.

## Klasorler
- `hardware/kicad/` : asil KiCad 10 projesi (`FLYIST.kicad_pro`, tek sayfa A1 sema).
  - `lib/FLYIST.kicad_sym`, `lib/FLYIST.pretty` : proje kutuphanesi (takma ad `FLYIST`).
- `hardware/easyeda_arsiv/FLYIST.epro` : KiCad'e gecmeden onceki EasyEDA Pro projesi (arsiv, duzenlenmez).
- `docs/` : proje ozeti, MCU dokumantasyonu, Turkiye BOM.
- `arastirma/` : modul arastirma notlari (datasheet PDF'leri depoya girmez, yerelde durur).
- `sim/` : devre simulasyonlari (`flysim.py` ve grafikler).
- `images/` : guncel sema PDF/PNG.
- `tools/` : yardimci betikler.

## KiCad ile calisma
- KiCad 10.0.9, `B:\KiCad\10.0\bin\kicad-cli.exe` (yalnizca bu bilgisayarda).
- **Dosyalari elle/betikle duzenlerken KiCad'deki sema ve PCB pencereleri KAPALI olmali.** Acik pencere kaydedince degisiklikler ezilir.
- Her sema degisikliginden sonra:
  1. `kicad-cli sch export netlist --format kicadsexpr` ile netlist al, onceki netlistle **baglanti kumesi bazinda** karsilastir (beklenmeyen fark olmamali).
  2. `kicad-cli sch erc --severity-all` calistir; yeni hata tipi cikmamali.
  3. `kicad-cli sch export pdf` + `tools/pdf_goruntu.py` ile goruntu alip gozle kontrol et.
- Yeni modul: ayni A1 sayfada, mevcut kutu izgarasina hizali yeni baslikli kesikli kutu; sag alttaki baslik blogunun ustune tasma.
- Yeni parca footprint'i: once `easyeda2kicad --footprint --lcsc_id Cxxxx` (EasyEDA API hiz sinirli: istekler arasinda bekle). Pad numaralari sembol pinleriyle ve tipi (smd/thru_hole) datasheet ile kontrol edilmeli.
- KiCad guncellemesi oncesi KiCad MCP sunucusunun python surecleri DLL'leri kilitler; once onlar kapatilmali (yoksa karisik surum kurulur).

## Bilinen durum (2026-12-22)
- EasyEDA'dan aktarim dogrulandi: 96 net, 99 parca, baglantilar birebir ayni.
- ERC'de kalanlar aktarim kaynakli: `endpoint_off_grid` (EasyEDA izgarasi), `pin_to_pin` (EasyEDA pin tipleri), `pin_not_connected` (henuz kullanilmayan MCU pinleri: GPS/sensor/flash icin ayrildi), `pin_not_driven`/`power_pin_not_driven` (PWR_FLAG eksik).
- KiCad'in EasyEDA Pro ice aktaricisi SMD pad'leri 0.001 mm delikli thru_hole yapiyordu; kutuphanede duzeltildi (EasyEDA katman bilgisiyle dogrulandi).
- PCB henuz yok; PCB asamasinda semadan "Update PCB from Schematic" ile olusturulacak.
