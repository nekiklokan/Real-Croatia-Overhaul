# Real Croatia Overhaul (RCO) v0.1

**Leonida postaje Hrvatska.** Fan-made VISE paket za GTA VI (1.0.2.1): hrvatska imena mjesta, brendovi, billboardi, izlozi, prometni znakovi, registarske tablice, policija, telefonske aplikacije i pozadine, odjeća te četiri 3D landmarke — instalira se u `Suspect Native` (ili bilo koji VISE launcher) bez diranja ijednog `.rpf`/`.ttpf` filea.

`GTA VI 1.0.2.1` · `VISE 1.2.6` · `Suspect Native 3.0+` · `v0.1` · `Kod: MIT` · `Umjetnost: CC BY-SA 4.0` · `Fan-made, nekomercijalno`

![Real Croatia Overhaul — karta](docs/assets/map.png)

Engleska verzija: **[README.md](README.md)**.

---

## Što je Real Croatia Overhaul?

Real Croatia Overhaul (RCO) je hrvatski pandan [Real Florida Overhaulu](https://github.com/ZBGC/Real-Florida-Overhaul) (RFO). Umjesto Miamija i Južne Floride, karta Leonide pretvara se u prilagođenu Hrvatsku: **Split** zamjenjuje Vice City, **Zagreb** je u unutrašnjosti (Ambrosia), **Velika Gorica** postaje Belville, **Rijeka** je Port Gellhorn, a **Osijek** Millport — uz županije, otoke, rijeke, parkove, autoceste A1–A11, 56 hrvatskih brendova, 1.070 zamjenskih tekstura i četiri ručno izgrađene 3D landmarke.

RCO koristi samo VISE mehanizme: `VISE::_SET_TEXT_LABEL` (uz `vise.gameui.text_override` fallback), `vise-textures` (`.dgtex` `Replace` na istim slotovima kao RFO), `vise-vfs` (`.zdr` + `.ztyp` u `mods\stream\real-croatia\addon`) i `vise-luau`. Nijedan `.rpf`/`.ttpf`, save ni tuđi mod se ne dira; instalater piše manifest, a deinstalater briše točno ono što je stavio.

> **Status v0.1:** imena, 2D teksture i instalater su za upotrebu. Četiri 3D landmarke su **eksperimentalne i opcionalne** — pročitaj [Ograničenja](#ograničenja).

---

## Što sadrži

| Dio | Što radi | Broj | Gdje je |
|---|---|---:|---|
| **Hrvatska imena** | Županije, gradovi, kvartovi, otoci, vode, parkovi, sadržaji, ulice, autoceste A1–A11, mostovi i brand POI-jevi | **392 zapisa / 589 labela** (391 preimenovan, 1 ostavljen) | `scripts\real_croatia.luau`, `scripts\lib\real_croatia_places.luau`, `scripts\lib\user_real_croatia.luau` |
| **Teksture** | Hrvatske zamjene stock/RFO tekstura preko `vise-textures` (`Replace`) | **1.070 `.dgtex`** (~507 MB) u **12 kategorija** | `mods\textures\real-croatia\<kategorija>\` |
| **3D landmarke** (eksperimentalno, opcionalno) | Arena Pula, Zagrebačka katedrala, Dioklecijanova palača, Crkva sv. Marka; **F9** postavlja sljedeću ~15 m ispred igrača (ili VISE event `real_croatia_landmarks:spawn` s `{ model = "arena_pula" }`) | **4 modela** + **4 teksture** | `mods\stream\real-croatia\addon\`, `mods\textures\real-croatia\landmarks\`, `scripts\real_croatia_landmarks.luau` |
| **Instalater** | Kopira u `<target>` (zadano `E:\suspect\native`), odbija rad ako igra radi, piše `real_croatia_install.json`; `-Uninstall` briše samo instalirano | 1 manifest | `Install.cmd`, `Install.ps1` |

### Kategorije tekstura (1.070 `.dgtex`, ~507 MB)

| Kategorija | Datoteka | Veličina | Što pokriva |
|---|---:|---:|---|
| `clothes` | 221 | 179,7 MB | 120 dresova (Hrvatska/HNS, Dinamo, Hajduk, Rijeka, Osijek, Cibona, KK Split, Vatreni), 95 streetwear printova (Croata, Arena, Startas, Borovo, Rimac, INA, Ožujsko, Karlovačko, Kraš, Podravka, Konzum, Jadrolinija, ACI Marina, gradovi…), 6 tenisica (Startas, šahovnica, Borovo) |
| `police-cars` | 197 | 67,5 MB | MUP RH / Policija RH vozila, oznake, svjetla i naljepnice |
| `billboards` | 112 | 98,7 MB | 52 glavna 2048×1024 billboarda (HNS, Croatia Airlines, HTZ foto-oglasi, ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB, INA, Konzum, Lidl, SPAR, Plodine, Studenac, dm, Petrol, Cockta, Karlovačko, Badel 1862, Jamnica, Podravka, Rimac Nevera, Volkswagen, Toyota, Škoda, Hyundai, Porsche, HOO, Dinamo, Hajduk, MUP RH, HZJZ, HRT, Nova TV, RTL, Hrvatski Crveni križ, Končar…) + 40 far LOD-ova |
| `storefronts` | 108 | 54,3 MB | 83 prozirna izreza logotipa + 25 neprozirnih ploča/plakata/kolaža |
| `brands` | 102 | 40,4 MB | Benzinske (INA, Lukoil, Petrol, Tifon, Shell), banke i bankomati (ZABA, PBZ, Erste, OTP, Addiko, Raiffeisen, HPB…), trgovine, hrana i piće, pošta/telekom/energija, prijevoz, veliki brend znakovi |
| `map` | 106 | 6,4 MB | 10 blipova/avatara (Split oružarna, Split policija, Klub Riva, Klub Bačvice, Poljud, KBC Split, Spaladium Arena…) + 96 logo tekstura kvartova (48 imena × base/glow) |
| `plates` | 93 | 8,4 MB | Standardne HR tablice (ZG, ST, RI, OS, ZD, PU, DU, ČK… s EU trakom i grbom) i tematske tablice |
| `phone` | 64 | 11,0 MB | Phone UI, ikone aplikacija, ZABA/PBZ/OTP/HNB banke, HAK, HRT, DHMZ, profili, jadranske pozadine, iPhone 18 pozadine |
| `phone2` | 21 | 1,5 MB | Ostatak Real Apps VI (€ znak, Konzum/Tisak/dm/INA profili…) |
| `police` | 26 | 23,9 MB | MUP RH / Policija RH značke, oznake, brod, helikopter, vozila |
| `roads` | 16 | 10,1 MB | AUTOCESTA logo naplate, brojevi cesta, znakovi Vinkovci / Karlovac / Opatija / Požega / Osijek / Korčula, Plitvice info znak, Jadranska magistrala, Split Parking (+ LOD-ovi) |
| `landmarks` | 4 | 4,9 MB | Teksture za 3D landmarke (Arena Pula 2048², Zagrebačka katedrala, Dioklecijanova palača, sv. Marko) |
| **Ukupno** | **1.070** | **506,8 MB** | sve provjereno: jedinstveni keyevi, `action=Replace`, key/pool/record identični RFO izvoru |

### 3D landmarke (eksperimentalno, opcionalno)

- `arena_pula` (Arena Pula, 18.296 trokuta LOD0), `zagreb_katedrala` (4.864), `dioklecijanova_palaca` (6.564), `sv_marko` (1.147); svaki s LOD-ovima 0–3 i vlastitom teksturom.
- **F9** u igri stavlja sljedeću landmarku u ciklusu ~15 m ispred igrača; event `real_croatia_landmarks:spawn` s `{ model = "sv_marko" }` ili `{ next = true }`.
- Geometrija je 100 % proceduralna (Python), teksture su iz fotografija s Wikimedia Commonsa + proceduralni detalji.
- **Nije potvrđeno u igri.** Kolizija je od kamere-donora (praktički nikakva), nema headinga pri spawnu (orijentacija može biti ukoso), specular/bump slotovi su stock. Tretiraj kao eksperimentalno; ako ne želiš landmarke, obriši `mods\stream\real-croatia` i `mods\textures\real-croatia\landmarks` nakon instalacije (ili ne pritišći F9).

---

## Mapiranje Leonida → Hrvatska

| Leonida (GTA VI) | RCO Hrvatska | Napomena |
|---|---|---|
| Vice City | **Split** | Grad, Varoš, Gripe, Kopilica, Spinut, Bačvice, Kman, Kocunar, Plokite, Brda, Šine, Žnjan, Zenta, Marjan, Riva, Luka Split, Zračna luka Split… |
| Ambrosia | **Zagreb** | Gornji/Donji grad, Maksimir, Medvednica, Ilica, Avenija Dubrovnik… |
| Belville | **Velika Gorica** | Jugoistočno od Zagreba |
| Port Gellhorn | **Rijeka** | Korzo, luka, Kvarnerski zaljev |
| Millport | **Osijek** | Slavonija / Podravina, Osječko-baranjska županija |
| Ostali gradovi | Zadar, Pula, Dubrovnik, Šibenik, Varaždin, Karlovac, Sisak, Slavonski Brod, Bjelovar, Požega, Vukovar, Čakovec, Koprivnica, Krapina, Gospić, Knin, Sinj, Makarska, Trogir, Metković, Ploče, Opatija, Vinkovci, Rovinj, Samobor… | 15 zapisa / 43 hasha |
| Otoci i ključevi | Krk, Cres, Lošinj, Rab, Pag, Brač, Hvar, Korčula, Mljet, Vis, Lastovo, Dugi Otok, Ugljan, Pašman, Šolta, Kornati, Pelješac, Brijuni, Elafiti, Šipan, Lopud… | 11 + 13 zapisa |
| Vode i parkovi | Jadransko more, Brački kanal, Pelješki kanal, Vransko jezero, Plitvička jezera, Krka, Lonjsko polje, Kopački rit, Velebit, Biokovo, Paklenica, Risnjak, Učka, Dinara, Cetina, Zrmanja, Turopolje… | 9 + 20 zapisa |
| Autoceste | **A1–A11** (npr. I-97 → A7, I-297 → A2, I-404 → A6, US-628 → A4, Sunbelt Hwy → A1, Mariner's Hwy → Jadranska magistrala D8), Pelješki/Krčki/Trogirski/Šibenski most, Most Čiovo | 28 + 10 zapisa |
| 56 brand POI-jeva | 216 POI-jeva: Fleeca → ZAGREBAČKA BANKA, Lombank → PBZ, Maze Bank → ERSTE BANKA, ShoreFront → OTP BANKA, Druthers State Bank → ADDIKO BANK; Xero Gas / Globe Oil → INA, LTD Gas → TIFON, RON Gas → Shell, Arrow Gas → PETROL, 247 Gas → KONZUM Benzinska; 247 → KONZUM, Shiners Leonida → PLODINE, Superprecios Market → STUDENAC, One Stop Liquor → TISAK; Burger Shot → TASTY, Marbles → ĆEVAPI, Chacey's → SENDVIČ BAR, Alderney Joe's → BUREK BAR, Taco Bomb → TACO BAR, Pollo Diablo → PILEĆI BAR, Peewees → PEČENO PILE, Chihuahua Hotdogs → KOBASICE, Milk King → LEDO, kafići → FRANCK CAFFE; Callus → ZARA, Ferruccio Tucci → CROATA, Slinger → IVKO, Suburban / Endzone → HNS FAN SHOP, MID → PEPCO, Nola → NEW YORKER, Eris / Alpha Sports / Podium Sports → SPORT VISION / HERVIS, WHS → BOROVO; Passenger Rail / Amloco Railway → HŽ PUTNIČKI PRIJEVOZ, Top Fun Drones → PEVEX, Pawn & Gun → ORUŽARNA, Pay 'n' Spray → AUTO SERVIS, Payday Loans / Quick Buck → FINA | 216 zapisa / 265 hasha |

Valuta je euro (€), kao u Hrvatskoj od 2023. Puni dokument mapiranja u izvornom repozitoriju: `PRIJEDLOG.md`, `mapiranje.csv`.

---

## Preduvjeti

- **GTA VI 1.0.2.1**, offline story mode.
- **VISE 1.2.6** (1.2.2+ u praksi; RCO je građen i testiran na 1.2.6).
- **Suspect Native 3.0+** (testirano na **Suspect Native 3.3.0 + VISE 1.2.6**).
- RCO koristi samo VISE API-je pa bi trebao raditi na svakom launcheru na kojem radi VISE 1.2.6 (VODKA, Tequila, larp, LMB…), ali **testirana je samo kombinacija Suspect Native 3.3.0 + VISE 1.2.6**.
- `vise.ini`: `text_label_max_overrides = 4096` i `text_label_store_kib = 2048` (već je tako u `native\vise.ini`).
- ~520 MB mjesta na disku; Windows PowerShell 5.1 za instalater.

---

## Instalacija

1. **Zatvori igru.**
2. Skini zadnji release zip (`Real-Croatia-Overhaul-v0.1.zip`) i raspakiraj ga bilo gdje.
3. Dvoklikni **`Install.cmd`**.
   - Zadani cilj: `E:\suspect\native`. Za drugi folder: `Install.cmd "D:\putanja\do\native"` ili `powershell -ExecutionPolicy Bypass -File Install.ps1 -Target "D:\putanja\do\native"`.
   - Instalater provjerava postoji li `vise_core.dll` u cilju, odbija rad ako igra radi, pa pita **Install [I] ili Uninstall [U]** (Enter = Install).
4. Pokreni igru kao inače (`Pokreni Suspect.bat` ili svoj launcher).

Instalater kopira u `<target>`: `scripts\` (2 skripte + `lib\` 2 datoteke), `mods\textures\real-croatia\` (12 podmapa, 1.070 `.dgtex`), `mods\stream\real-croatia\addon\` (4 `.zdr` + 4 `.ztyp`, opcionalne 3D landmarke), `README.md` i `CREDITS.md` u `mods\textures\real-croatia\` te `real_croatia_install.json` (manifest za deinstalaciju). Ne dira `.rpf`/`.ttpf`, saveove ni druge modove.

### ⚠ Sukob s Real Florida Overhaul (RFO)

RCO je hrvatski pandan RFO-a i koristi **iste hash-eve labela i iste keyeve tekstura**. Ne uključuj RFO i RCO zajedno:

- **Imena:** oba pišu u VISE `_SET_TEXT_LABEL` store po hash-u — zadnji upisani dobiva, pa RFO imena mogu pregaziti hrvatska (ili obrnuto).
- **Teksture:** oba rade `Replace` istih slotova (RFO u `mods\textures\real-miami`, `real-brands`, `real-apps`, `real-iphone`, `real-south-florida`; RCO u `mods\textures\real-croatia`) — tko se zadnji učita, dobiva teksturu, pa nastane miješani svijet.

**Preporuka:** prije instalacije RCO-a ukloni ili onemogući RFO — barem njegove skripte (`real_south_florida.luau`, `real_brands_vi.luau`, `real_apps_vi.luau`, `the_big_w.luau` i ostale `real_*.luau` / `lib\real_*` / `lib\user_real_*`) i njegove mape tekstura. RCO instalater **ne dira** RFO; to je ručni korak. Ostali modovi koji mijenjaju iste labele/teksture sukobljavaju se na isti način; modovi u zasebnim folderima s vlastitim keyevima (npr. Vice Living) nemaju sukob.

Ako se imena ne vide odmah, pričekaj nekoliko sekundi nakon učitavanja svijeta (VISE učitava skripte nakon svijeta) i provjeri `vise.log` za `[RealCroatia]` linije.

---

## Deinstalacija

Pokreni `Install.cmd` ponovno i odaberi **U** (ili `Install.ps1 -Uninstall -Target "<target>"`). Deinstalater čita `real_croatia_install.json` i briše samo datoteke i prazne mape koje je RCO stvorio. Igra se vraća u stock stanje.

---

## Ograničenja

- **3D landmarke su eksperimentalne i opcionalne.** Nisu potvrđene u igri: kolizija je praktički nikakva (donor kamere), nema headinga pri spawnu (orijentacija može biti ukoso), specular/bump slotovi su stock, a addon `.ztyp` ima patchane boundove (namjerno odstupanje od stock arhetipa). Addoni su još bili u doradi kad je v0.1 pakiran — ako imaš problema, ne koristi ih (ili obriši `mods\stream\real-croatia`).
- **Nije svaka tekstura provjerena u igri.** Svih 1.070 `.dgtex` strukturno je verificirano (key, pool, dimenzije, format, mips, `action=Replace`, bez duplih keyeva) i vizualno kroz dekodirane preglede; brands paket je ranije potvrđen u igri. Pojedini detalji mogu tražiti doradu.
- **RCO pokriva 1.070 slotova, RFO ~2.880.** Slotovi koje RCO ne zamjenjuje ostaju stock GTA VI ako je RFO uklonjen. Ako RFO ostane instaliran, njegove preostale američke teksture (far-signs, 3D znakovi, bedževi auta, dodatni printovi, radio…) mogu se i dalje pojavljivati — onemogući RFO za čist hrvatski svijet.
- **Prilagođena, ne 1:1 geografija.** Leonida je poluotok, Hrvatska nije; mapiranje prati veličinu, ulogu i položaj.
- **Valuta:** € gdje VISE dopušta (telefonske aplikacije, teksture, tekst); engine `$` u native UI-ju koji VISE ne može sigurno zamijeniti ostaje.
- **Labele:** VISE native store je konačan; RCO čuva 306 mjesta za igru, ostatak ide u `vise.gameui.text_override` (512 mjesta). Ako se store napuni, preostale labele ostaju stock.
- **Odjeća:** 221 tekstura zamjenjuje podskup RFO odjeće; ostali streetwear printovi ostaju stock/RFO. Neki dresovi koriste imena i brojeve stvarnih igrača u fan-made dizajnu.
- **Nema radio, modela vozila, oružja ni geometrije karte** u v0.1.
- **Treba VISE** (ne radi s ViceHook-only postavkama).

---

## Zahvale

Pune zahvale i atribucija su u **[CREDITS.md](CREDITS.md)**. Ukratko:

- **[Real Florida Overhaul](https://github.com/ZBGC/Real-Florida-Overhaul)** — **ZBGC** (MIT): hash-evi labela, struktura configa, keyevi/recorci tekstura i uzor instalatera; te moduli Real South Florida, Real Brands VI, Real Apps VI, Real iPhone, Real Miami Signage (ZBGC, MIT).
- **[VISE](https://github.com/letilav0/VISE)** — **letilav0** (MIT): mod loader, `vise-textures`/`vise-vfs`/`vise-luau` te alati `stream_texture.py` i `stream_prop.py`. Nije u paketu.
- **[OpenRAGE](https://github.com/Two-Play/openRAGE)** (GPL-3.0) — samo alat za čitanje vlastitog dumpa igre; nije u paketu, kod nije linkan.
- **Vice Living** — **pictoe**: samo kontekst za kompatibilnost; ništa nije preuzeto.
- **Fotografi s Wikimedia Commonsa** — 24 fotografije u teksturama (Delso, Uhryn, Koreanovsky, Borkovic, TimeTravelRome, Jazzmaster1997, dronepicr, Silverije i drugi); pojedinačno u `CREDITS.md`.
- **OpenStreetMap** — nema OSM podataka u v0.1 (geometrija landmarki je 100 % proceduralna).
- **Svi zaštitni znakovi i logotipi** (Konzum, INA, ZABA, HEP, HNS, Dinamo, Hajduk, Rimac…) pripadaju svojim vlasnicima; korišteni su nominativno, bez povezanosti ili odobrenja.

---

## Licenca

- **Kod** (Luau skripte, instalater, generatori): **MIT** — `Copyright (c) 2027 Real Croatia Overhaul contributors`; tuđe MIT obavijesti: Real Florida Overhaul `Copyright (c) 2026 ZBGC`, VISE `Copyright (c) 2026 letilav0`.
- **Originalna umjetnost** (teksture, geometrija 3D landmarki, dokumentacija): **CC BY-SA 4.0** — jer dio tekstura sadrži fotografije pod CC BY-SA. Navedi „Real Croatia Overhaul contributors“ i autore iz `CREDITS.md`, linkaj licence, naznači izmjene i dijeli izvedbe pod istom licencom.
- **Nije licencirano:** zaštitni znakovi/logotipi/non-free logotipi (vlasništvo njihovih vlasnika) i građa iz igre (prerađene GTA VI teksture/modeli — Rockstar Games / Take-Two Interactive).

Puni tekst i opseg u **[LICENSE](LICENSE)**.

---

## Napomena (disclaimer)

Real Croatia Overhaul je **fan-made, nekomercijalni** projekt za **offline single-player**. **Nije povezan s Rockstar Games, Take-Two Interactive, ZBGC, letilav0, nijednim launcherima ni brendovima, klubovima, agencijama ili osobama koje se spominju**, niti ih oni podržavaju. **Nema datoteka igre u paketu**; trebaš vlastitu kopiju GTA VI. RCO ne mijenja `.rpf`/`.ttpf` ni saveove. Svi zaštitni znakovi i autorska djela pripadaju svojim vlasnicima. Ne prodaj RCO i ne stavljaj ga iza paywalla.

---

## Prijava greške, povratne informacije i uklanjanje

- **Greške / komentari:** otvori GitHub issue s launcherima, verzijom VISE-a, očekivanim i stvarnim ponašanjem te relevantnim `[RealCroatia]` / `[stream:` / `[textures` linijama iz `vise.log`.
- **Zahtjev za uklanjanje / ispravak zahvala:** vlasnici prava (fotografi, brendovi, klubovi, agencije, autori) mogu otvoriti issue ili kontaktirati održavatelja preko GitHuba; sporne datoteke bit će uklonjene ili ispravljene u sljedećem izdanju.

---

*Real Croatia Overhaul v0.1 — siječanj 2027.*
