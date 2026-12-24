# 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10)

## 06. Proizvodnja i sastavnice (BOM) — Pregled procesa u G5
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) | Obuhvat: `ALL,G5`*
Modul Proizvodnja u Apollo G5 sistemu pokriva kompletan životni ciklus izrade proizvoda — od definisanja tehnologija (LIT008M001) i proizvodnih sastavnica / Bill of Materials (LIT006M001), preko naloga za proizvodnju (PR02) i radnog naloga (PR03) sa razvijanjem sklopova (CDC008M001), do utroška sirovina po radnom nalogu (PR07 / proces PR05), prijema gotovih proizvoda iz proizvodnje (PR10), evidencije škarta i praćenja realizacije (CDC008D001 / PR12).

Slika 1. Tok dokumenata u procesu proizvodnje (PR02 → PR03 → PR07 → PR10 / Škart)

### Mapa koraka, formi i dokumenata u Apollo G5

Korak
 Naziv
 Dokument / proces
 G5 forma
 Uticaj na zalihe
 
 
 0a
 Artikli (gotovi, poluproizvodi, sirovine)
 —
 LIT002M001
 Šifarnik artikala
 
 
 0b
 Tehnologije i parametar razvijanja
 —
 LIT008M001
 Definiše default razvijanje (npr. POLUPROIZVODI)
 
 
 0c
 Proizvodna sastavnica (BOM)
 —
 LIT006M001
 Veza proizvod → poluproizvodi → sirovine
 
 
 1
 Nalog za proizvodnju
 PR02 (proces PR01/PR02)
 CDC006M004
 Ne menja zalihe — definiše plan šta se proizvodi
 
 
 2
 Radni nalog + Sklopovi (razvijanje BOM)
 PR03 (proces PR01/PR03)
 CDC007D002 → CDC006M004 + CDC008M001
 Razvija sastavnicu u potrebne sirovine; ne skida zalihe
 
 
 3
 Utrošak materijala po radnom nalogu
 PR07 / PR051 (proces PR05)
 CDC007D002 → CDC006M004
 Skida utrošene sirovine sa priručnog magacina proizvodnje
 
 
 4
 Prijem gotove robe iz proizvodnje
 PR10 (proces PR01)
 CDC007D002 → CDC006M004
 Uvećava zalihe gotovog proizvoda u magacinu
 
 
 5
 Škart (otpis u proizvodnji)
 Škart / otpis
 CDC007D002 → CDC006M004
 Evidentira škart / otpis proizvodnje
 
 
 6
 Praćenje realizacije i obračun RN
 PR12 (Obračun radnog naloga)
 CDC008D001
 Prikaz Planirano / Utrošeno / Proizvedeno / Zalihe

### Raspored dokumenata u G5 meniju

U glavnom stablu menija modula PROIZVODNJA dokumenta su poređana istim redosledom kojim teče poslovni proces:

Slika 2. Stablo menija modula Proizvodnja u Apollo G5

---

## 0.1 Tehnologije i parametri razvijanja (LIT008M001)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 0.1 Tehnologije i parametri razvijanja (LIT008M001) | Obuhvat: `ALL,G5`*
Pre kreiranja proizvodne sastavnice (LIT006M001), u sistemu se na formi LIT008M001 (Tehnologije) definišu šifre tehnologija proizvodnje i podrazumevani način razvijanja sastavnice. Jedan proizvod može imati više različitih tehnologija (npr. Tehnologija 1 — standardna proizvodnja, Tehnologija 2 — alternativna receptura).

### Putanja u meniju i osnovna polja (blok wx_lit008m001p1)

Putanja: PROIZVODNJA -> TEHNOLOGIJE (forma LIT008M001).

Polje (slc001)
 Naziv u G5
 LOV
 Namena
 
 
 TECH
 Šifra
 —
 Jedinstvena šifra tehnologije (npr. 1)
 
 
 DSC
 Opis
 —
 Naziv tehnologije proizvodnje
 
 
 STAT1
 Parametar razvijanja
 fcm016_003
 Podrazumevani parametar razvijanja sastavnice (npr. POLUPROIZVODI — određuje do kog nivoa BOM-a sistem spušta utrošak sirovina).

### Veza sa ostatkom procesa

- Sastavnice (LIT006M001) — Svaka sastavnica se vezuje za par (Artikal, Tehnologija).
- Sklopovi dokumenta (CDC008M001) — Prilikom otvaranja radnog naloga PR03, polja Tehn. (TECH) i Razvijanje (STMNT) preuzimaju se iz tehnologije i kontrolišu dubinu razvijanja sastavnice.

---

## 0.2 Proizvodna sastavnica — Bill of Materials (LIT006M001)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 0.2 Proizvodna sastavnica — Bill of Materials (LIT006M001) | Obuhvat: `ALL,G5`*
Proizvodna sastavnica (Bill of Materials — BOM) definiše tačan sastav gotovog proizvoda ili poluproizvoda: koje komponente (sirovine, ambalaža, poluproizvodi) i u kojoj količini ulaze u proizvodnju određene količine nadređenog artikla. Održava se na formi LIT006M001 (PROIZVODNJA -> PROIZVODNA SASTAVNICA).

### Kako nastaje sastavnica (korak po korak)

- 1. Otvorite artikle (LIT002M001) — Proverite da su u šifarniku artikala otvoreni gotov proizvod, eventualni poluproizvodi i sve sirovine sa ispravnim jedinicama mere (KG, L, KOM).
- 2. Otvorite formu Sastavnice (LIT006M001) — Putanja: PROIZVODNJA -> PROIZVODNA SASTAVNICA.
- 3. Gornji blok — Zaglavlje sastavnice (wx_lit006m001p1) — Unesite šifru gotovog proizvoda ili poluproizvoda u polje Artikal (ITEM, LOV lit002_010) i izaberite Tehnologiju (TECH, LOV lit008_001).
- 4. Donji blok — Komponente sastavnice (wx_lit006m001p2) — Za svaku sirovinu ili poluproizvod unesite šifru u polje Artikal (ITEM_P, LOV lit005_001), količinu nadređenog artikla u Kol.nad.art. (QPAR, npr. 1 KG ili 100 KG) i potrebnu količinu komponente u Kol.art. (QUANT).
- 5. Višenivovske sastavnice (poluproizvodi) — Ako komponenta ima sopstvenu sastavnicu (npr. gotov proizvod 32365 sadrži poluproizvod 31186, a poluproizvod 31186 sadrži mleko 100 i čokoladu 142), sistem automatski gradi hijerarhijsko stablo sastavnice (putanja 32365->31186->100).
- 6. Snimanje — Sačuvajte sastavnicu klikom na dugme diskete ili tasterom F10.

### Ključna polja forme LIT006M001

Blok
 Polje
 Naziv u G5
 LOV
 Opis
 
 
 wx_lit006m001p1
 ITEM
 Artikal
 lit002_010
 Šifra gotovog proizvoda / sklopa za koji se pravi sastavnica
 
 
 wx_lit006m001p1
 UNIT
 Jedinica mere
 —
 Osnovna jedinica mere nadređenog artikla
 
 
 wx_lit006m001p1
 TECH
 Tehnologija
 lit008_001
 Šifra tehnologije iz LIT008M001
 
 
 wx_lit006m001p2
 ITEM_P
 Artikal (komponenta)
 lit005_001
 Šifra sirovine ili poluproizvoda koji ulazi u sastavnicu
 
 
 wx_lit006m001p2
 TECH_P
 Tehnologija podartikla
 —
 Tehnologija poluproizvoda (kod višenivovskih sastavnica)
 
 
 wx_lit006m001p2
 QPAR
 Kol.nad.art.
 —
 Bazna količina nadređenog proizvoda (npr. za 1 KG)
 
 
 wx_lit006m001p2
 QUANT
 Kol.art.
 —
 Normativna količina komponente potrebna za QPAR

### Šta nastaje iz sastavnice u daljem toku G5

Kada se gotov proizvod sa definisanom sastavnicom doda na Nalog za proizvodnju (PR02) i potom preuzme na Radni nalog (PR03), Apollo G5 automatski razvija sastavnicu kroz formu Sklopovi (CDC008M001) i izračunava ukupnu potrebnu količinu svake sirovine (Ukupno za = Količina proizvoda × normativ iz sastavnice). Te razvijene stavke sirovina zatim direktno prelaze u dokument Utrošak po radnom nalogu (PR07 / PR05), sa sačuvanim stablom porekla (kolone Putanja i Proizvođač).

---

## 1. Nalog za proizvodnju (PR02 — CDC006M004)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 1. Nalog za proizvodnju (PR02 — CDC006M004) | Obuhvat: `ALL,G5`*
Proces proizvodnje započinje kreiranjem dokumenta Nalog za proizvodnju (tip dokumenta PR02, forma CDC006M004). Nalogom za proizvodnju definiše se koje gotove proizvode i u kojim količinama planiramo da proizvedemo. Ovaj dokument sam po sebi ne menja stanje zaliha.

### Korak 1 — Otvaranje forme i zaglavlje dokumenta

U stablu menija otvorite: PROIZVODNJA -> DOKUMENTA PROIZVODNJE -> NALOG ZA PROIZVODNJU -> UNOS DOKUMENTA.

Slika 1. Otvaranje novog Naloga za proizvodnju (PR02) u formi CDC006M004

Popunite Datum pr. (datum proizvodnje, npr. 28.06.2022.) i Datum GK (datum knjiženja u glavnu knjigu). Organizaciona jedinica (Za O.J.) i magacin (Iz magacina) popunjavaju se automatski prema podešavanju menija. Kliknite ikonicu diskete ili taster F10 da biste sačuvali zaglavlje i dobili broj dokumenta.

Slika 2. Sačuvano zaglavlje kreiranog Naloga za proizvodnju (PR02)

### Korak 2 — Dodavanje gotovih proizvoda i potvrda dokumenta

Na donjem tabu Stavke Dokumenta kliknite dugme '+' za dodavanje novog reda, izaberite gotov proizvod (Artikal) koji ima definisanu sastavnicu u LIT006M001, unesite planiranu količinu (Količina tr.) i sačuvajte stavke.

Slika 3. Izbor gotovog proizvoda u bloku Stavke Dokumenta

Slika 4. Unete količine proizvoda pre potvrde naloga

Kliknite na dugme Potvrda u gornjem desnom uglu. Nakon potvrde, redni brojevi stavki postaju obojeni zelenom bojom — dokument je aktivan i spreman za preuzimanje u Radni nalog (PR03).

Slika 5. Potvrđen Nalog za proizvodnju (zelene stavke — spreman za PR03)

---

## 2. Radni nalog (PR03) i Sklopovi / Razvijanje sastavnice (CDC008M001)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 2. Radni nalog (PR03) i Sklopovi / Razvijanje sastavnice (CDC008M001) | Obuhvat: `ALL,G5`*
Na osnovu potvrđenog Naloga za proizvodnju (PR02) kreira se Radni nalog (tip dokumenta PR03). Radni nalog preuzima stavke iz naloga za proizvodnju preko forme CDC007D002 (Unos dokumenta preuzimanjem stavki) i automatski razvija sastavnice (BOM) u potrebne poluproizvode i sirovine kroz formu Sklopovi (CDC008M001).

### Korak 1 — Preuzimanje stavki iz Naloga za proizvodnju (CDC007D002)

Otvorite: PROIZVODNJA -> DOKUMENTA PROIZVODNJE -> RADNI NALOZI -> UNOS DOKUMENTA PREUZIMANJEM STAVKI. Unesite kriterijum pretrage — datum proizvodnje i/ili broj naloga PR02 — i pokrenite pretragu.

Slika 1. Pretraga aktivnih stavki Naloga za proizvodnju za preuzimanje u PR03

Označite (čekirajte) željene stavke gotovih proizvoda i kliknite dugme '3. Dodaj na dokument'. Sistem otvara novi Radni nalog PR03 u formi CDC006M004.

Slika 2. Izbor stavki i dodavanje na Radni nalog PR03

### Korak 2 — Pregled i razvijanje sastavnice kroz Sklopove (CDC008M001)

Na otvorenom Radnom nalogu PR03 kliknite na dugme Sklopovi (otvara tab SKLOPOVI — forma CDC008M001). U gornjoj tabeli prikazani su gotovi proizvodi sa kolonom Tehn. (tehnologija iz LIT008M001), Razvijanje (parametar razvijanja, npr. POLUPROIZVODI), Količina, J.M. i Broj šarže/serija. U donjem delu (Detalji -> Sastavnica proizvoda, blok wx_lit006m001p4) prikazano je razvijeno stablo sastavnice sa tačnom putanjom od glavnog proizvoda do svake sirovine (kolona Put od glavnog proizvoda do, npr. 32365->31186->100) i izračunatom ukupnom potrebnom količinom (Ukupno za).

Slika 3. Forma Sklopovi (CDC008M001) — razvijanje višenivovske sastavnice proizvoda za PR03

Ukoliko izmenite količine ili poluproizvode u sastavnici, kliknite dugme 'Ažuriraj stavke' u gornjem desnom uglu forme Sklopovi da bi sistem osvežio proračun stavki na radnom nalogu.

### Korak 3 — Potvrda i štampa Radnog naloga

Vratite se na tab Radnog naloga PR03 i kliknite dugme Potvrda. Potvrđene stavke dobijaju zelenu boju i radni nalog postaje aktivan za unos utroška materijala (PR07).

Slika 4. Potvrda Radnog naloga PR03

Slika 5. Potvrđen Radni nalog PR03 (zelene stavke)

Po potrebi odštampajte Radni nalog za pogon preko opcije za štampu na formi dokumenta.

Slika 6. Pokretanje štampe Radnog naloga

Slika 7. Prikaz izveštaja Radnog naloga

---

## 3. Utrošak materijala po radnom nalogu (PR07 / proces PR05)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 3. Utrošak materijala po radnom nalogu (PR07 / proces PR05) | Obuhvat: `ALL,G5`*
Nakon potvrde Radnog naloga (PR03), stvarni utrošak sirovina i poluproizvoda sa priručnog magacina proizvodnje evidentira se dokumentom Utrošak po radnom nalogu (dokument PR07 / PR051, proces PR05). Ovaj dokument direktno razdužuje (skida) zalihe utrošenih sirovina sa magacina.

### Korak 1 — Preuzimanje razvijenih sirovina sa Radnog naloga PR03

Otvorite: PROIZVODNJA -> DOKUMENTA PROIZVODNJE -> UTROŠAK PO RADNOM NALOGU -> UNOS DOKUMENTA PREUZIMANJEM STAVKI. Pretražite po datumu ili broju Radnog naloga PR03, označite stavke i kliknite '3. Dodaj na dokument'.

Slika 1. Preuzimanje stavki iz Radnog naloga PR03 u Utrošak

### Korak 2 — Korekcija stvarno utrošenih količina i potvrda

Sistem automatski popunjava stavke svim sirovinama razvijenim iz sastavnice (LIT006M001), uz kolone Putanja (npr. 32365->31186->100), Proizvođač (šifra gotovog proizvoda), Lokacija i Lager Na Lok. Ako je stvarno utrošeno tačno po normativu, odmah kliknite Potvrda. Ako je utrošeno više ili manje neke sirovine, unesite stvarnu količinu u kolonu količine, snimite (disketa / F10) i zatim potvrdite dokument.

Slika 2. Pregled razvijenih sirovina iz BOM-a i unos stvarnog utroška (PR07 / PR05)

Slika 3. Potvrđen dokument Utroška po radnom nalogu (zalihe sirovina razdužene)

---

## 4. Prijem iz proizvodnje (PR10) i 5. Evidencija škarta
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 4. Prijem iz proizvodnje (PR10) i 5. Evidencija škarta | Obuhvat: `ALL,G5`*
Završetak proizvodnje evidentira se dokumentom Prijem iz proizvodnje (PR10), kojim se proizvedeni gotovi proizvodi zadužuju na stanje magacina. Ukoliko je u toku proizvodnje došlo do oštećenja ili neispravnih komada, evidentira se i dokument Škart (otpis u proizvodnji).

### 4. Prijem iz proizvodnje (PR10)

Otvorite: PROIZVODNJA -> DOKUMENTA PROIZVODNJE -> PRIJEM IZ PROIZVODNJE -> UNOS DOKUMENTA PREUZIMANJEM STAVKI. Pronađite odgovarajući dokument utroška/radnog naloga, označite proizvedene artikle i kliknite '3. Dodaj na dokument'.

Slika 1. Preuzimanje stavki za Prijem iz proizvodnje (PR10)

Po potrebi korigujte stvarno proizvedenu količinu u odnosu na planiranu, sačuvajte izmene i kliknite Potvrda. Potvrđene stavke dobijaju zelenu boju, a stanje gotovog proizvoda u magacinu je uvećano.

Slika 2. Pregled i potvrda dokumenta Prijem iz proizvodnje (PR10)

Slika 3. Potvrđen Prijem iz proizvodnje (PR10)

### 5. Evidencija škarta (otpis u proizvodnji)

Ako je deo proizvodnje završio kao škart, otvorite: PROIZVODNJA -> DOKUMENTA PROIZVODNJE -> UNOS ŠKARTA - OTPISA U PROIZVODNJI -> UNOS DOKUMENTA PREUZIMANJEM STAVKI. Označite artikal kod kojeg se pojavio škart, dodajte ga na dokument, unesite količinu škarta i potvrdite dokument.

Slika 4. Preuzimanje artikla za evidenciju škarta

Slika 5. Unos količine škarta na dokumentu

Slika 6. Potvrđen dokument škarta

---

## 6. Praćenje realizacije radnih naloga (CDC008D001) i obračun (PR12)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 6. Praćenje realizacije radnih naloga (CDC008D001) i obračun (PR12) | Obuhvat: `ALL,G5`*
Za kontrolu statusa svih otvorenih i završenih radnih naloga u G5 koristi se pregledna forma CDC008D001 (PREGLED REALIZACIJE RADNIH NALOGA PROIZVODNJE), koja na jednom mestu upoređuje planiranu proizvodnju, realni utrošak materijala, stvarno proizvedenu količinu i trenutne zalihe.

### Ključne kolone forme CDC008D001 (blok wx_cdc008d001p1)

Polje (slc001)
 Kolona u G5
 Značenje
 
 
 DOC / DOCNO / FYEAR
 Tip / Broj / Godina
 Identifikacija radnog naloga (PR03)
 
 
 STAT
 Status dokumenta
 Aktivnost i status knjiženja radnog naloga
 
 
 ITEM / ITEM_DSC / SER
 Šifra / Naziv / Šarža
 Gotov proizvod i oznaka serije/šarže
 
 
 PLANNED_QUANT
 Planirano
 Planirana količina proizvodnje sa naloga
 
 
 SPENT_QUANT
 Utrošeno
 Realni utrošak materijala po vezanim dokumentima (PR07)
 
 
 PRODUCED_QUANT
 Proizvedeno
 Realno proizvedena i primljena količina (PR10)
 
 
 QUANT_STOCK
 Zalihe
 Trenutno stanje artikla na zalihama u magacinu
 
 
 STATN_CNT
 Broj neknjiženih
 Broj nepotvrđenih/neknjiženih pratećih dokumenata u toku

### Završni obračun radnog naloga (PR12)

Nakon što su svi utrošci (PR07), prijemi gotovih proizvoda (PR10) i eventualni škart potvrđeni (Broj neknjiženih = 0), sprovodi se završni obračun radnog naloga (dokument PR12 — Obračun radnog naloga) i nivelacija cene koštanja proizvoda ostalim troškovima proizvodnje.

---

## 6.1a Proizvodna sastavnica (LIT006M001) — kreiranje nove (HMC)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 6.1a Proizvodna sastavnica (LIT006M001) — kreiranje nove (HMC) | Obuhvat: `ALL,G5`*
1. Dodavanje nove proizvodne sastavnice

Da dodate novu prozvodnu sastavnicu otvorite formu PROIZVODNA SASTVANICA.

( PROIZVODNJA -> PROIZVODNA SASTVANICA )

[Otvaranje forme Proizvodna Sastavnica]

Kada se otvori forma kliknite + (Add Row) za dodavanje novog osnovnog sredstva, a zatim popunite odgovarajuća polja.

[Dodavanje nove sastavnice]

Odaberite na koji artikal se odnosi sastavnica, kao i tip artikla (1).

[Popunjavanje polja za sastavnicu]

[Popunjena polja za novu sastavnicu]

Kada popunite sva potrebna polja kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme.

*** U delu Nadređene stavke biće prikazani proizvodi u čiji sastav ulazi odabrani artikal iz master (gornjeg) panela. Ovde ne možete dodati novi red, niti obrisati postojeći. Ovaj panel služi samo za pregled. ***

[Dodavanje proizvoda koji ulaze u sastav trenutnog proizvoda]

Kada popunite sva potrebna polja kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme.

Ponovite postupak dok ne unesete sve proizvode koji ulaze u sastav trenutnog proizvoda.

*** U delu Sastavnica proizvoda biće detaljno prikazan do najsitnijih delova svaki proizvod koji je potreban da se proizvede ženjeni prozvod koje pripada sastavnica. ***

[Detaljan prikaz svih potrebnih proizvoda]

[Primer 2 - Detaljan prikaz svih proizvoda potrebnih da se proizvede trenutni]

---

## 6.1b Proizvodna sastavnica (LIT006M001) — kloniranje postojeće (HMC)
*Putanja: 06. Proizvodnja i sastavnice (BOM / PR02-PR03-PR07-PR10) -> 6.1b Proizvodna sastavnica (LIT006M001) — kloniranje postojeće (HMC) | Obuhvat: `ALL,G5`*
1. Kloniranje postojeće sastavnice - dodavanje nove proizvodne sastavnice na osnovu postojeće

Da klonirate postojeću prozvodnu sastavnicu otvorite formu PROIZVODNA SASTVANICA.

( PROIZVODNJA -> PROIZVODNA SASTVANICA )

[Otvaranje forme Proizvodna Sastavnica]

Kada se otvori forma odaberite čiju sastavnicu želite da klonirate (možete pretražiti pomoću šifre ili naziva sastavnicu nekog proizvoda).

Nakon toga iz kontekst menija odaberite opciju NAPRAVITE NOVU SASTAVNICU NA OSNOVU POSTOJEĆE.

[Kloniranje sastavnice]

Otvoriće se prozor u kome je potrebno da uneste šifru i naziv tehnologije u okviru koje ćete dobiti kloniranu sastavnicu.

[Popunjavanje vrednosti za kloniranje]

[Poruka o uspešnom kopiranju sastavnice]

Pritiskom na dugme Uredu ispisaće se poruka "Uspešno ste kopirali sastavnicu!", nakon toga će se zatvoriti prozor za kopiranje i nova sastavnica će biti vidljiva.
