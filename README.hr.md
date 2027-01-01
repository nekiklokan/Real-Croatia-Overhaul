# Real Croatia Overhaul

**Leonida govori hrvatski.** RCO je fan-made VISE paket koji GTA VI (build 1.0.2.1) daje prilagođenu Hrvatsku: 392 hrvatska naziva mjesta, 1.070 zamjenskih tekstura u 12 kategorija i četiri opcionalne 3D znamenitosti — instalira se jednom skriptom, bez diranja ijedne `.rpf` ili `.ttpf` datoteke.

`v0.1` · `GTA VI 1.0.2.1` · `VISE 1.2.6` · `Suspect Native 3.3.0 (testirano)` · `Kod: MIT` · `Umjetnost: CC BY-SA 4.0` · `Fan-made · nekomercijalno · offline`

**[English →](README.md)** · **[Web stranica →](docs/hr.html)** · **[Preuzmi v0.1 →](https://github.com/nekiklokan/Real-Croatia-Overhaul/releases/latest)**

## Sadržaj

- [Brzi početak](#brzi-početak)
- [Što se mijenja](#što-se-mijenja)
- [Karta](#karta)
- [Galerija](#galerija)
- [Kako instalirati](#kako-instalirati)
- [Preduvjeti](#preduvjeti)
- [Ograničenja](#ograničenja)
- [Krediti](#krediti)
- [Licenca](#licenca)
- [Odricanje](#odricanje)
- [Linkovi](#linkovi)
- [Za developere](#za-developere)

## Brzi početak

1. **Zatvori igru.**
2. Skini [`Real-Croatia-Overhaul-v0.1.zip`](https://github.com/nekiklokan/Real-Croatia-Overhaul/releases/latest) i raspakiraj ga bilo gdje.
3. Dvoklikni **`Install.cmd`** (zadana VISE mapa: `E:\suspect\native`; drugu mapu upiši kao prvi argument).
4. Odaberi **Install [I]** (Enter = Install). Ako je instaliran Real Florida Overhaul (RFO), instalater isključuje njegove datoteke koje se sukobljavaju, a deinstalacija ih vraća.
5. Pokreni igru. **F9** u igri postavlja sljedeću opcionalnu 3D znamenitost.

**Deinstalacija:** pokreni `Install.cmd` ponovno i odaberi **Uninstall [U]** — briše se samo ono što je RCO instalirao, a isključene RFO datoteke se vraćaju.

## Što se mijenja

| Dio | Broj | Što dobiješ |
|---|---:|---|
| **Imena mjesta** | 392 zapisa · 589 labela | Županije, gradove, kvartove, otoke, vode, parkove, sadržaje, ulice, autoceste A1–A11, mostove i 216 brand POI-jeva — 391 zapis je preimenovan, hrvatski i s dijakriticima |
| **Teksture** | 1.070 `.dgtex` · ~507 MB · 12 kategorija | Hrvatske brendove, billboarde, izloge, odjeću, tablice, kartu, telefon i prometne znakove |
| **3D znamenitosti** *(eksperimentalno, opcionalno)* | 4 modela + 4 teksture | Arena Pula, Zagrebačka katedrala, Dioklecijanova palača, crkva sv. Marka — pritisni **F9** |
| **Instalater** | 1 manifest · 0 diranih arhiva | Kopira u VISE mapu, provjerava `vise_core.dll`, ne dopušta rad dok igra radi, rješava sukob s RFO-om i briše točno ono što je stavio |

Svaka tekstura zadržava isti ključ, pool, veličinu i format kao stock/RFO (BC1/BC3/BC7, isti broj mipova), pa UV rasporedi i materijali rade bez promjena. Ništa se ne upisuje u `.rpf`/`.ttpf` arhive, saveove ni druge modove.

### Kategorije tekstura

Sve u `mods\textures\real-croatia\` — 1.070 `.dgtex`, 506,8 MB.

| Kategorija | Datoteka | Veličina | Što sadrži |
|---|---:|---:|---|
| `clothes` | 221 | 179,7 MB | 120 dresova (Hrvatska/HNS, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split), 95 streetwear printova (Croata, Arena, Startas, Borovo, Rimac, INA, Ožujsko, Karlovačko, Kraš, Podravka, Konzum, Jadrolinija, ACI Marina…), 6 tenisica |
| `police-cars` | 197 | 67,5 MB | Vozila, oznake, svjetla i naljepnice MUP-a RH / Policije RH |
| `billboards` | 112 | 98,7 MB | 52 glavna oglasa 2048×1024 (HNS, Croatia Airlines, HTZ, ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, INA, Konzum, Lidl, SPAR, Plodine, Studenac, dm, Petrol, Cockta, Karlovačko, Badel 1862, Jamnica, Podravka, Rimac Nevera, Toyota, Škoda, Hyundai, Porsche, HOO, Dinamo, Hajduk, MUP RH, HZJZ, HRT, Nova TV, RTL, Hrvatski Crveni križ, Končar…), 40 udaljenih LOD-ova i 20 plakata po mjeri |
| `storefronts` | 108 | 54,3 MB | 83 prozirne izreze logotipa + 25 neprozirnih ploča, panoa i kolaža |
| `brands` | 102 | 40,4 MB | Benzinske postaje (INA, Lukoil, Petrol, Tifon, Shell), banke i bankomati (ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, Agram, Imex), trgovine, hrana i piće, pošta, telekom, energija, prijevoz |
| `map` | 106 | 6,4 MB | 10 blipova i avatara (Split oružarna, značka Split PD, Klub Riva, Klub Bačvice, Poljud, KBC Split, Spaladium Arena…) + 96 logotipa kvartova (48 imena × base/glow) |
| `plates` | 93 | 8,4 MB | HR tablice (ZG, ST, RI, OS, ZD, PU, DU, ČK… s EU trakom i grbom) i tematske tablice |
| `phone` | 64 | 11,0 MB | Sučelje telefona, ikone aplikacija, ZABA/PBZ/OTP/HNB banke, HAK, HRT, DHMZ, profili, jadranske pozadine, pozadine za iPhone 18 |
| `phone2` | 21 | 1,5 MB | Ostatak ikona i ekrana iz Real Apps VI (znak €, Konzum/Tisak/dm/INA profili…) |
| `police` | 26 | 23,9 MB | Značke, oznake, brod, helikopter i oznake vozila MUP-a RH / Policije RH |
| `roads` | 16 | 10,1 MB | AUTOCESTA logo naplate, brojevi cesta, znakovi Vinkovci / Karlovac / Opatija / Požega / Osijek / Korčula, info znak Plitvice, Jadranska magistrala, Split Parking (+ LOD-ovi) |
| `landmarks` | 4 | 4,9 MB | Teksture za četiri 3D znamenitosti |
| **Ukupno** | **1.070** | **506,8 MB** | |

### 3D znamenitosti (eksperimentalno, opcionalno)

| Model | Znamenitost | Trokuti LOD0 | Veličina u igri |
|---|---|---:|---|
| `arena_pula` | Arena Pula — amfiteatar, 72 luka × 2 reda | 18.296 | ~132 × 105 × 30 m |
| `zagreb_katedrala` | Zagrebačka katedrala — dva zvonika, ruža, apsida | 4.864 | ~52 × 84 × 113 m |
| `dioklecijanova_palaca` | Dioklecijanova palača (Split) — zidine, četvera vrata, peristil | 6.564 | ~132 × 112 × 24 m |
| `sv_marko` | Crkva sv. Marka (Zagreb) — krov s grbovima | 1.147 | ~36 × 43 × 41 m |

Četiri addon modela s proceduralnom geometrijom, LOD-ovima 0–3 i teksturama iz fotografija. **Testirani u igri:** sva četiri se učitavaju, registriraju i postavljaju na Suspect Native 3.3.0 + VISE 1.2.6. I dalje su eksperimentalni: kolizija je praktički nikakva, pri postavljanju nema smjera (orijentacija može biti ukrivo), a specular/bump slotovi su stock. **F9** redom postavlja modele ~15 m ispred igrača na visini igrača; skripte mogu poslati event `real_croatia_landmarks:spawn` s `{ model = "sv_marko" }`. Ako ih ne želiš, ne pritišći F9 ili nakon instalacije obriši `mods\stream\real-croatia` i `mods\textures\real-croatia\landmarks`.

## Karta

<p align="center"><img src="docs/assets/map.png" width="330" alt="Koncept karta Leonide preimenovane u Hrvatsku: županijske ploče Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska i Dubrovačko-neretvanska, gradovi od Zagreba do Dubrovnika, otoci i autoceste A1–A11"><br><sub>Koncept karta: županijske ploče nose stvarne hrvatske županije (Varaždinska, Zadarska, Primorsko-goranska, Splitsko-dalmatinska, Dubrovačko-neretvanska). Svih 16 županijskih oznaka u modu nosi stvarne županije — vidi dolje.</sub></p>

RCO prilagođava, ne preslikava: Leonida ostaje poluotok, a hrvatska imena dobivaju se prema veličini, ulozi i položaju. Svih 16 županijskih oznaka nosi imena **stvarnih hrvatskih županija** — 13 županija i Grad Zagreb: Istarska, Primorsko-goranska, Ličko-senjska, Zadarska, Šibensko-kninska, Splitsko-dalmatinska, Dubrovačko-neretvanska, Karlovačka, Sisačko-moslavačka, Zagrebačka, Grad Zagreb, Krapinsko-zagorska, Varaždinska i Osječko-baranjska. Valuta je euro (€), kao u Hrvatskoj od 2023.

| Leonida (GTA VI) | RCO Hrvatska | Napomena |
|---|---|---|
| **Vice City** | **Split** | Grad, Varoš, Gripe, Kopilica, Spinut, Bačvice, Kman, Kocunar, Plokite, Brda, Šine, Žnjan, Zenta, Marjan, Riva, Luka Split, Zračna luka Split… |
| **Ambrosia** | **Zagreb** | Unutrašnji glavni grad; Gornji i Donji grad, Maksimir, Medvednica, Ilica, Avenija Dubrovnik… |
| **Belville** | **Velika Gorica** | Jugoistočno od Zagreba, kao u Hrvatskoj |
| **Port Gellhorn** | **Rijeka** | Korzo, luka, Kvarnerski zaljev, Rječina… |
| **Millport** | **Osijek** | Slavonija i Podravina; Osječko-baranjska županija |
| Ostali gradovi | Zadar, Pula, Dubrovnik, Šibenik, Varaždin, Karlovac, Sisak, Slavonski Brod, Bjelovar, Požega, Vukovar, Čakovec, Koprivnica, Krapina, Gospić, Knin, Sinj, Makarska, Trogir, Metković, Ploče, Opatija, Vinkovci, Rovinj, Samobor… | 15 zapisa / 43 hasha |
| Otoci | Krk, Cres, Lošinj, Rab, Pag, Brač, Hvar, Korčula, Mljet, Vis, Lastovo, Dugi Otok, Ugljan, Pašman, Šolta, Kornati, Pelješac, Brijuni, Elafiti… | 11 + 13 zapisa |
| Vode i parkovi | Jadransko more, Brački kanal, Pelješki kanal, Vransko jezero, Plitvička jezera, Krka, Lonjsko polje, Kopački rit, Velebit, Biokovo, Paklenica, Risnjak, Učka, Dinara, Cetina, Zrmanja, Turopolje… | 9 + 20 zapisa |
| Autoceste i ulice | **A1–A11** (I-97 → A7, I-297 → A2, I-404 → A6, US-628 → A4, Sunbelt Hwy → A1, Mariner's Hwy → Jadranska magistrala D8), Pelješki, Krčki, Trogirski i Šibenski most, Most Čiovo | 28 + 10 zapisa |
| Brand POI-jevi | 56 izmišljenih brendova → 216 POI-jeva: Fleeca → ZAGREBAČKA BANKA, Lombank → PBZ, Maze Bank → ERSTE BANKA, ShoreFront → OTP BANKA, Druthers State Bank → ADDIKO BANK; Xero Gas / Globe Oil → INA, LTD Gas → TIFON, RON Gas → Shell, Arrow Gas → PETROL, 247 Gas → KONZUM Benzinska; 247 → KONZUM, Shiners Leonida → PLODINE, Superprecios Market → STUDENAC, One Stop Liquor → TISAK; Burger Shot → TASTY, Marbles → ĆEVAPI, Chacey's → SENDVIČ BAR, Alderney Joe's → BUREK BAR, Taco Bomb → TACO BAR, Pollo Diablo → PILEĆI BAR, Peewees → PEČENO PILE, Chihuahua Hotdogs → KOBASICE, Milk King → LEDO, kafići → FRANCK CAFFE; Callus → ZARA, Ferruccio Tucci → CROATA, Slinger → IVKO, Suburban / Endzone → HNS FAN SHOP, MID → PEPCO, Nola → NEW YORKER, Eris / Alpha Sports / Podium Sports → SPORT VISION / HERVIS, WHS → BOROVO; Passenger Rail / Amloco Railway → HŽ PUTNIČKI PRIJEVOZ, Top Fun Drones → PEVEX, Pawn & Gun → ORUŽARNA, Pay 'n' Spray → AUTO SERVIS, Payday Loans / Quick Buck → FINA | 216 zapisa / 265 hasha |

Potpuni dokument mapiranja (na hrvatskom) je `PRIJEDLOG.md` / `mapiranje.csv` u autorovoj radnoj arhivi; nije dio izdanja.

## Galerija

Svi pregledi generirani su iz RCO tekstura i modela — nema snimki iz igre. Klik na sliku otvara je u punoj veličini. Listovi `roads_audit_*` uspoređuju izvornike Real Florida Overhaula s RCO zamjenama (RFO © ZBGC, MIT). **Cijela galerija — svih 39 pregleda u masonry rasporedu** — je u [docs/hr.html](docs/hr.html).

<table>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/billboards_1.png"><img src="docs/assets/billboards_1.png" alt="Billboardi 1: HNS, Croatia Airlines, PBZ, Volkswagen, OTP banka, Addiko Bank, Raiffeisen, Jadrolinija, Cockta, Karlovačko, Badel 1862, Nova TV, Konzum i Petrol." width="100%"></a>
<br><b>Glavni billboardi 1</b> — HNS, Croatia Airlines (Zagreb i Dubrovnik), PBZ, Volkswagen, OTP banka, Addiko Bank, Raiffeisen, Jadrolinija, Cockta, Karlovačko, Badel 1862, Nova TV, Konzum, Petrol.
</td>
<td width="50%" valign="top">
<a href="docs/assets/billboards_3.png"><img src="docs/assets/billboards_3.png" alt="Billboardi 3: MUP RH, Hrvatska pošta, HTZ Zlatni rat i Dubrovnik, Dinamo, HOO, Podravka, Zvijezda, Vindija, Dukat, Porsche, Studenac, Lidl, Jamnica i Franck." width="100%"></a>
<br><b>Glavni billboardi 3</b> — MUP RH “Postanite policajac”, Hrvatska pošta, HTZ Zlatni rat i Dubrovnik, Dinamo, HOO, Podravka, Zvijezda, Vindija, Dukat, Porsche, Studenac, Lidl, Jamnica, Franck.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/billboards_custom_1.png"><img src="docs/assets/billboards_custom_1.png" alt="Plakati po mjeri: Ljekarna, Kraš, HNS, Ledo, Croatia osiguranje, HŽPP, Gavrilović, Cedevita, Autodrom Grobnik, Ožujsko, INA i HTZ Hvar." width="100%"></a>
<br><b>Plakati i autobusna stajališta</b> — Ljekarna, Kraš, HNS, Ledo, Croatia osiguranje (×2), HŽPP, Gavrilović, Cedevita, Autodrom Grobnik, Ožujsko, INA, HTZ Hvar i ploče s partnerima.
</td>
<td width="50%" valign="top">
<a href="docs/assets/storefronts_1.png"><img src="docs/assets/storefronts_1.png" alt="Izlozi 1: kolaži logotipa Konzum, dm, Tisak, H&M, Müller, nama, pepco i SPAR, plus Hervis, Sport Vision, HNS Navijaj za Hrvatsku te hrvatska zastava s pleterom." width="100%"></a>
<br><b>Izlozi 1</b> — kolaži logotipa (Konzum, dm, Tisak, H&amp;M, Müller, nama, pepco, SPAR, Plodine, Kaufland, Studenac, Zara…), Hervis, Sport Vision, HNS “Navijaj za Hrvatsku”, zastava i pleter.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/storefronts_6.png"><img src="docs/assets/storefronts_6.png" alt="Izlozi 6: Kraš, hrvatska zastava s pleterom, dm, Plodine, H&M, logotipi banaka ZABA, PBZ, OTP, Raiffeisen, HPB i Addiko, Konzumov uzorak, nama, Tommy, Hervis i Studenac." width="100%"></a>
<br><b>Izlozi 6</b> — Kraš, zastava i pleter, dm, Plodine, H&amp;M, logotipi banaka (ZABA, PBZ, OTP, Raiffeisen, HPB, Addiko), Konzumov uzorak, nama, Tommy, Hervis, Studenac.
</td>
<td width="50%" valign="top">
<a href="docs/assets/brands_3.png"><img src="docs/assets/brands_3.png" alt="Brendovi 3: Agram Banka, Konzum, Lidl, Plodine, Kaufland, SPAR, Tommy, dm, nama, emmezeta, Lesnina, Cockta, Jamnica, Cedevita, Ožujsko i Karlovačko." width="100%"></a>
<br><b>Brendovi 3</b> — Agram Banka, Konzum, Lidl, Plodine, Kaufland, SPAR, Tommy, dm, nama, emmezeta, Lesnina, Cockta, Jamnica, Cedevita, Ožujsko, Karlovačko.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/brands_1.png"><img src="docs/assets/brands_1.png" alt="Brendovi 1: INA nadstrešnice, znakovi i pumpe, Petrol, Tifon, Lukoil Hrvatska, Tisak, Studenac i Zagrebačka banka." width="100%"></a>
<br><b>Brendovi 1</b> — INA (nadstrešnica, znakovi, pumpa, cjenik), Petrol, Tifon, Lukoil Hrvatska, Tisak, Studenac, Zagrebačka banka (ZABA).
</td>
<td width="50%" valign="top">
<a href="docs/assets/brands_4.png"><img src="docs/assets/brands_4.png" alt="Brendovi 4: Vindija, Badel 1862, Podravka, Vegeta, Zvijezda, Kraš, Hrvatska pošta, HEP, Hrvatski Telekom, A1, Croatia Airlines, HŽ Putnički prijevoz, ZET i Luka Rijeka." width="100%"></a>
<br><b>Brendovi 4</b> — Vindija, Badel 1862, Podravka, Vegeta, Zvijezda, Kraš, Hrvatska pošta, HEP, Hrvatski Telekom, A1, Croatia Airlines, HŽPP, ZET, Luka Rijeka.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/clothes_jerseys_1.png"><img src="docs/assets/clothes_jerseys_1.png" alt="Teksture dresova: Hrvatska/HNS, Dinamo Zagreb, Hajduk Split, HNK Rijeka, NK Osijek, KK Split, Cibona, sponzorski logotipi i šahovnica." width="100%"></a>
<br><b>Dresovi 1</b> — Hrvatska/HNS (Petriković 9, Modrić 10, Rakitić 7…), Dinamo Zagreb, Hajduk Split, HNK Rijeka, NK Osijek, KK Split, Cibona, sponzori i šahovnica.
</td>
<td width="50%" valign="top">
<a href="docs/assets/clothes_streetwear_1.png"><img src="docs/assets/clothes_streetwear_1.png" alt="Streetwear printovi: Arena Centar, Croata, Ožujsko, INA, Karlovačko, Osijek, Vatreni, Rimac Nevera, Cockta, KK Split, Cibona, HR, ACI Marina, Jadrolinija, GNK Dinamo, Startas i Podravka." width="100%"></a>
<br><b>Streetwear 1</b> — Arena Centar, Croata, Ožujsko, INA, Karlovačko, Osijek, Vatreni, Rimac Nevera, Cockta, KK Split, Cibona, HR, ACI Marina, Jadrolinija, GNK Dinamo, Startas, Podravka, Zagreb.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/roads_audit_1.png"><img src="docs/assets/roads_audit_1.png" alt="Ceste — usporedba 1: RFO atlas autocesta naspram hrvatskog obrisa, SunPass naspram AUTOCESTA logo naplate, brojevi cesta i Clewiston naspram Vinkovaca." width="100%"></a>
<br><b>Ceste — usporedba 1</b> — RFO izvornik → RCO: atlas autocesta → hrvatski obris, SunPass → AUTOCESTA logo naplate, brojevi cesta, Clewiston → “Dobro došli u Vinkovce”.
</td>
<td width="50%" valign="top">
<a href="docs/assets/roads_audit_3.png"><img src="docs/assets/roads_audit_3.png" alt="Ceste — usporedba 3: RFO znakovi Pahokee, Ocala i Key Largo naspram RCO murala Požega, pečata GRAD OSIJEK, pokrovitelja Korčule i info znaka Plitvička jezera." width="100%"></a>
<br><b>Ceste — usporedba 3</b> — RFO Pahokee, Ocala i Key Largo → RCO mural Požega, pečat GRAD OSIJEK, pokrovitelji Korčule, info znak Plitvička jezera.
</td>
</tr>
<tr>
<td width="25%" valign="top">
<a href="docs/assets/roads_vinkovci.png"><img src="docs/assets/roads_vinkovci.png" alt="Znak dobrodošlice: Dobro došli u Vinkovce — Najslađi grad Hrvatske." width="100%"></a>
<br><b>Vinkovci</b> — “Najslađi grad Hrvatske”.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_karlovac.png"><img src="docs/assets/roads_karlovac.png" alt="Zidna ploča: GRAD KARLOVAC 1579 s grbom i fotografijom Karlovca." width="100%"></a>
<br><b>GRAD KARLOVAC</b> — ploča iz 1579.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_osijek.png"><img src="docs/assets/roads_osijek.png" alt="Zlatni pečat Grada Osijeka, Osječko-baranjska županija." width="100%"></a>
<br><b>GRAD OSIJEK</b> — zlatni pečat.
</td>
<td width="25%" valign="top">
<a href="docs/assets/roads_opatija.png"><img src="docs/assets/roads_opatija.png" alt="Opatijski mural dobrodošlice s gradskim grbom i palmom." width="100%"></a>
<br><b>Opatija</b> — mural dobrodošlice.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="docs/assets/landmarks.png"><img src="docs/assets/landmarks.png" alt="Softverski prikazi četiriju 3D modela: Arena Pula, Zagrebačka katedrala, Dioklecijanova palača i crkva sv. Marka." width="100%"></a>
<br><b>3D znamenitosti (eksperimentalno)</b> — Arena Pula, Zagrebačka katedrala, Dioklecijanova palača, crkva sv. Marka. Softverski prikazi, ne snimke iz igre; sve četiri su testirane u igri.
</td>
<td width="50%" valign="top">
<a href="docs/assets/phone_wallpapers.png"><img src="docs/assets/phone_wallpapers.png" alt="Dvanaest pozadina za telefon: Jadransko more, Zlatni rat, Hvar, Krčki most, Zadar Pozdrav Suncu, Splitska Riva, Dubrovnik, Rijeka Korzo, Korčula, Hvar, Vis i Mljet." width="100%"></a>
<br><b>Pozadine za telefon</b> — 8 Real Apps pozadina + 4 pozadine za iPhone 18: Jadran, Zlatni rat, Krčki most, Zadar, Splitska Riva, Dubrovnik, Rijeka, Korčula, Hvar, Vis, Mljet.
</td>
</tr>
</table>

## Kako instalirati

1. **Zatvori igru.** Instalater staje ako je pokrenut bilo koji podržani proces igre.
2. **Raspakiraj** release zip (`Real-Croatia-Overhaul-v0.1.zip`) bilo gdje.
3. **Pokreni `Install.cmd`** — dvoklikom ili iz terminala (ako ne želiš pokretati skriptu, vidi [Ručna instalacija](#ručna-instalacija)):
   - zadana mapa `E:\suspect\native`: `Install.cmd`
   - druga VISE mapa: `Install.cmd "D:\putanja\do\native"` ili `powershell -ExecutionPolicy Bypass -File Install.ps1 -Target "D:\putanja\do\native"`

   Instalater provjeri je li `vise_core.dll` u odabranoj mapi, ne dopušta rad dok je igra otvorena, a zatim pita **Install [I] ili Uninstall [U]** (Enter = Install).
4. **Odaberi I.** Ako je instaliran Real Florida Overhaul (RFO), instalater isključuje RFO datoteke koje se sukobljavaju s RCO-om i bilježi ih u manifest.
5. **Pokreni igru** kao inače (VODKA, Suspect Native ili svoj launcher). **F9** postavlja sljedeću opcionalnu 3D znamenitost.

Instalater kopira u `<target>`:

- `scripts\real_croatia.luau`, `scripts\real_croatia_landmarks.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau`
- `mods\textures\real-croatia\` — 12 mapa s 1.070 `.dgtex`
- `mods\stream\real-croatia\addon\` — 4 × `.zdr` + 4 × `.ztyp` (opcionalne 3D znamenitosti)
- `mods\textures\real-croatia\README.md` i `CREDITS.md` (za referencu)
- `real_croatia_install.json` — manifest prema kojem deinstalater briše i vraća isključene RFO datoteke

Ne dira `.rpf`/`.ttpf` arhive, saveove ni druge modove.

**RFO i ostali overhaulovi.** RCO koristi iste hash-eve labela i ključeve tekstura kao [Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul). Ne drži oba moda uključena: imena i teksture dobiva onaj koji se zadnji učita, pa nastane mješavina američkog i hrvatskog svijeta. RCO instalater sam isključuje RFO datoteke koje se sukobljavaju i vraća ih kad deinstaliraš RCO. Ostali modovi koji mijenjaju iste labele ili teksture sukobljavaju se na isti način; modovi u zasebnim mapama s vlastitim ključevima (npr. Vice Living) nemaju problema.

Ako se imena ne promijene odmah, pričekaj nekoliko sekundi nakon učitavanja svijeta (VISE učitava skripte kad svijet bude spreman) i provjeri `vise.log` (`[RealCroatia]`).

### Ručna instalacija

Bez instalatera, bez PowerShell-a, bez manifesta. U zipu su `scripts\` i `mods\`:

1. Zatvori igru.
2. Kopiraj četiri skripte u svoju VISE mapu (`<target>`, npr. `E:\suspect\native`):
   - `scripts\real_croatia.luau` i `scripts\real_croatia_landmarks.luau` → `<target>\scripts\`
   - `scripts\lib\real_croatia_places.luau` i `scripts\lib\user_real_croatia.luau` → `<target>\scripts\lib\`
3. Kopiraj `mods\textures\real-croatia\` → `<target>\mods\textures\real-croatia\` (12 mapa, 1.070 `.dgtex`).
4. Kopiraj `mods\stream\real-croatia\` → `<target>\mods\stream\real-croatia\` (četiri addona za znamenitosti, `.zdr` + `.ztyp`).
5. Pokreni igru. VISE čita te mape direktno; manifest ni registry zapis nisu potrebni.

Ako je instaliran Real Florida Overhaul, prvo ukloni ili premjesti RFO `.dgtex` datoteke koje dijele key s RCO-om i `<target>\scripts\real_south_florida.luau` (vidi „RFO i ostali overhaulovi“ gore). Automatski instalater to radi umjesto tebe.

**Ručna deinstalacija:** obriši `scripts\real_croatia.luau`, `scripts\real_croatia_landmarks.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau`, `mods\textures\real-croatia\` i `mods\stream\real-croatia\`. RFO datoteke koje si premjestio vrati na staro mjesto.

### Deinstalacija

Pokreni `Install.cmd` ponovno i odaberi **U** (ili `Install.ps1 -Uninstall -Target "<mapa>"`). Deinstalater pročita `real_croatia_install.json`, obriše samo datoteke i prazne mape koje je RCO stvorio i vrati RFO datoteke koje je instalater isključio. Stock GTA VI je odmah natrag.

## Preduvjeti

- **GTA VI 1.0.2.1**, samo offline story mode.
- **VISE 1.2.6** (u praksi radi od 1.2.2; RCO je građen i testiran na 1.2.6).
- **Suspect Native 3.0+** — testirano na **Suspect Native 3.3.0 + VISE 1.2.6**.
- RCO koristi samo VISE API-je pa bi trebao raditi na svakom launcheru na kojem radi VISE 1.2.6 (VODKA, Tequila, larp, LMB…), ali testirana je samo kombinacija Suspect Native 3.3.0 + VISE 1.2.6.
- `vise.ini`: rade tvorničke postavke VISE-a 1.2.6 (`text_label_max_overrides = 1024`, `text_label_store_kib = 256`). Čista instalacija s tim postavkama učitala je svih 589 labela, 0 neuspjelih. Veće vrijednosti (`4096`, `2048`) ne smetaju.
- ~520 MB slobodnog prostora na disku i Windows PowerShell 5.1 (dio Windowsa).

## Ograničenja

- **3D znamenitosti su eksperimentalne i opcionalne.** Sve četiri su testirane u igri (učitavanje, registracija, F9 postavljanje, vidljivost), ali kolizija je praktički nikakva (donor je kamerin objekt), pri postavljanju nema smjera (orijentacija može biti ukrivo), modeli se postavljaju na visini igrača, specular/bump slotovi su stock, a `.ztyp` addona ima ručno prilagođene granice. Ako zapneš, nemoj ih koristiti ili obriši `mods\stream\real-croatia`.
- **Nije svaka tekstura provjerena u igri.** Svih 1.070 `.dgtex` provjereno je strukturno (ključ, pool, dimenzije, format, mipovi, `action=Replace`, bez duplikata) i vizualno kroz dekodirane preglede; brands paket ranije je potvrđen u igri. Pojedini detalji mogu tražiti doradu.
- **RCO pokriva 1.070 slotova; RFO ~2.880.** Slotovi koje RCO ne zamjenjuje ostaju stock GTA VI.
- **Prilagođena geografija, ne 1:1.** Leonida je poluotok, Hrvatska nije; imena prate veličinu, ulogu i položaj.
- **Valuta:** € gdje VISE to dopušta (telefon, teksture, tekst); `$` u ugrađenom native UI-ju, koji VISE ne može sigurno zamijeniti, ostaje kakav je.
- **Labele:** VISE native store je konačan; RCO čuva 306 mjesta za igru, ostatak ide u `vise.gameui.text_override` (512 mjesta). Ako se store napuni, preostale labele ostaju stock.
- **Odjeća:** 221 tekstura pokriva dio ponude; ostali printovi ostaju stock. Neki dresovi koriste imena i brojeve stvarnih igrača u fan-made dizajnu.
- **Nema radio, modela vozila, oružja ni geometrije karte** u v0.1. **Treba VISE** — RCO ne radi s ViceHook-only postavkama.

## Krediti

Puna atribucija, popis fotografija i licence: **[CREDITS.md](CREDITS.md)**. Hvala!

- **[Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul)** — **ZBGC** (MIT): hash-evi labela, struktura configa, ključevi i recordi tekstura, uzorak instalatera; te moduli Real South Florida, Real Brands VI, Real Apps VI, Real iPhone i Real Miami Signage (sve ZBGC, MIT).
- **[VISE](https://github.com/letilav0/VISE)** — **letilav0** (MIT): mod loader, Luau, `vise-textures`, `vise-vfs` te alati `stream_texture.py` i `stream_prop.py` korišteni pri izradi RCO-a. Nije u paketu.
- **[OpenRAGE](https://github.com/Two-Play/openRAGE)** (GPL-3.0) — samo alat za čitanje vlastitog dumpa igre; nije u paketu, kod nije linkan.
- **Vice Living** — **pictoe**: samo kontekst za kompatibilnost; ništa nije preuzeto ni u paketu.
- **Fotografi s Wikimedia Commonsa** — 24 fotografije u teksturama (Diego Delso, Larisa Uhryn, Koreanovsky, Paula Borkovic, TimeTravelRome, Jazzmaster1997, dronepicr, Silverije i drugi); popis po fotografiji i licencama je u [CREDITS.md](CREDITS.md).
- **OpenStreetMap** — nema OSM podataka u v0.1; geometrija znamenitosti je 100 % proceduralna.
- **Svi zaštitni znakovi i logotipi** (Konzum, INA, ZABA, HEP, HNS, Dinamo, Hajduk, Rimac…) pripadaju svojim vlasnicima i korišteni su nominativno, bez povezanosti ili odobrenja.

## Licenca

- **Kod** (Luau skripte, instalater, generatori): **MIT** — `Copyright (c) 2027 Real Croatia Overhaul contributors`; tuđe MIT obavijesti: Real Florida Overhaul `Copyright (c) 2026 ZBGC`, VISE `Copyright (c) 2026 letilav0`.
- **Originalna umjetnost** (teksture, geometrija 3D znamenitosti, dokumentacija): **CC BY-SA 4.0** — jer dio tekstura sadrži fotografije pod CC BY-SA. Navedi „Real Croatia Overhaul contributors“ i autore iz `CREDITS.md`, linkaj licence, naznači izmjene i dijeli izvedbe pod istom licencom.
- **Nije licencirano:** zaštitni znakovi, logotipi i non-free znakovi (vlasništvo njihovih vlasnika) te građa iz igre (prerađene GTA VI teksture i modeli — Rockstar Games / Take-Two Interactive).

Puni tekst i opseg: **[LICENSE](LICENSE)**.

## Odricanje

Real Croatia Overhaul je **fan-made, nekomercijalni** projekt za **offline single-player**. **Nije povezan s Rockstar Games, Take-Two Interactive, ZBGC-om, letilav0, nijednim launcherima ni brendovima, klubovima, agencijama ili osobama koje se spominju**, niti ih oni podržavaju. **U paketu nema datoteka igre**; trebaš vlastitu kopiju GTA VI (1.0.2.1). RCO ne mijenja `.rpf`/`.ttpf` arhive ni saveove. Svi zaštitni znakovi i autorska djela pripadaju svojim vlasnicima. Ne prodaj RCO i ne stavljaj ga iza paywalla. Puni tekst: **[DISCLAIMER.md](DISCLAIMER.md)**.

Zahtjevi za uklanjanje i ispravke zahvala: otvori issue na [GitHubu](https://github.com/nekiklokan/Real-Croatia-Overhaul/issues) — sporne datoteke bit će uklonjene ili ispravljene u sljedećem izdanju.

## Linkovi

| | |
|---|---|
| Repozitorij | <https://github.com/nekiklokan/Real-Croatia-Overhaul> |
| Izdanja / preuzimanje | <https://github.com/nekiklokan/Real-Croatia-Overhaul/releases> |
| Prijave i povratne informacije | <https://github.com/nekiklokan/Real-Croatia-Overhaul/issues> |
| Web stranica | [docs/hr.html](docs/hr.html) — hrvatska inačica; engleska: [docs/index.html](docs/index.html) (statična GitHub Pages stranica) |
| Engleski README | [README.md](README.md) |
| Krediti | [CREDITS.md](CREDITS.md) · [LICENSE](LICENSE) · [DISCLAIMER.md](DISCLAIMER.md) |
| Promjene i audit | [CHANGELOG.md](CHANGELOG.md) · [AUDIT.md](AUDIT.md) |

## Za developere

- `docs/index.html` (engleski) i `docs/hr.html` (hrvatski) dvije su statične stranice s istim inline CSS-om, slikama i sidrima, povezane preklopnikom jezika: bez JavaScripta, bez vanjskih fontova i CDN-ova. Rade iz `file://` i na GitHub Pagesu (`/docs` na `main`, uključen `.nojekyll`). [docs/README-dev.md](docs/README-dev.md) navodi odakle dolazi svaki pregled u `docs/assets/`.
- `Install.ps1` prima `-Target <mapa>`, `-Uninstall` i `-NoPause`.
- Kategorije se uključuju i isključuju u `scripts\lib\user_real_croatia.luau` (ostaje preko nadogradnji). Event za znamenitosti: `vise.events.emit("real_croatia_landmarks:spawn", { model = "arena_pula" })`; modeli: `arena_pula`, `zagreb_katedrala`, `dioklecijanova_palaca`, `sv_marko`.
- **Izvorni kod (MIT):** sve s čime RCO radi ili je građen je u ovom repozitoriju: četiri Luau skripte, `Install.cmd` / `Install.ps1`, stranica u `docs/` i Python generatori u `tools/` (`build/`, `hr/`, `3d/landmarks/`). U repozitoriju nisu: tuđe datoteke (igra, logotipi brendova, fotografije, fontovi) ni generirani pregledi. Same teksture i modeli su u `mods/`. Vidi [tools/README.md](tools/README.md) i [AUDIT.md](AUDIT.md).

*Real Croatia Overhaul v0.1 — siječanj 2027.*
