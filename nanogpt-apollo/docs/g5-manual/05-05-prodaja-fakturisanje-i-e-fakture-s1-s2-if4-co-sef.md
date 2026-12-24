# 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF)

## 05. Prodaja, fakturisanje i e-Fakture — Pregled procesa
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) | Obuhvat: `ALL,G5`*
Modul Prodaja pokriva upravljanje cenovnicima i rabatima, unos porudžbina kupaca, izdavanje otpremnica i pick-slip lista, kreiranje pojedinačnih i zbirnih izlaznih faktura (IF1, IF2, IF4), knjižnih odobrenja (CO, C3, KO), fiskalizaciju i razmenu elektronskih faktura sa SEF sistemom.

### Najčešći prodajni procesi

Proces
 Opis
 Tipičan lanac dokumenata
 Finansijski nalog
 
 
 S1
 Veleprodaja robe sa otpremnicom
 Ponuda/Predračun (S01) -> Nalog za isporuku (S04) -> Otpremnica (S06) -> Izlazna faktura (IF1 / S02)
 IFA
 
 
 S2
 Prodaja sopstvenih proizvoda i usluga
 Nalog/Otpremnica -> Izlazna faktura (IF4) ili Zbirna faktura (IF4) ili Direktna faktura bez otpremnice (IF4)
 IFA
 
 
 S7 / IF2
 Otpremnica-faktura (jednokoračno)
 Jedan dokument istovremeno razdužuje magacin i knjiži izlaznu fakturu (IF2 / S12)
 IFA
 
 
 S3
 Izvoz robe
 Nalog za izvoz -> Izvozna faktura (IFD1 / IFD2) bez obračuna domaćeg PDV-a
 IFA
 
 
 CO / C3 / KO
 Knjižna odobrenja i povrat kupca
 Poziv na originalnu fakturu preko CDC007D002 (sa povratom robe CO/C3 ili finansijsko KO1)
 KON

[Slika 1. Pregled prodajnog toka dokumenata u Apollo G5 | Slika za dopunu: G5_05_tok_prodaje.png]

---

## 5.1 Cenovnici, rabati i uslovi prodaje (FCM009M001)
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.1 Cenovnici, rabati i uslovi prodaje (FCM009M001) | Obuhvat: `ALL,G5`*
Prodajne cene i popusti definišu se u formi FCM009M001 (Cenovnik). Sistem automatski povlači važeću cenu i rabat na stavku porudžbenice, otpremnice ili fakture na osnovu datuma dokumenta, artikla, valute i kupca.

### Unos i ažuriranje cena (FCM009M001)

Polje (slc001)
 Naziv u G5
 LOV
 Namena
 
 
 ITEM
 Artikal
 lit002_004
 Šifra artikla za koji se unosi cena
 
 
 PRTN
 Partner (opciono)
 ccm001_001
 Prazno za opšti cenovnik, ili šifra kupca za specifičnu ugovorenu cenu
 
 
 PRICETP / STAT2
 Tip cene / Tip cenovnika
 —
 Veleprodajni, maloprodajni, planski ili akcijski cenovnik
 
 
 DTEFF / DTEND
 Datum od / Do datuma
 —
 Period važenja cene (unos za datum u prošlosti može biti blokiran: APL:FCM080 / APL:FCM081)
 
 
 AMCURR
 Cena
 —
 Jedinična cena u valuti cenovnika
 
 
 NO1 / NO2
 Rok plaćanja / Popust (%)
 —
 Podrazumevani broj dana valute i procenat rabata

Slika 1. Održavanje prodajnih cenovnika i popusta u FCM009M001

---

## 5.1a Rabati (FCM009M003) i Kredit kontrola kupaca (LPK001D002)
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.1a Rabati (FCM009M003) i Kredit kontrola kupaca (LPK001D002) | Obuhvat: `ALL,G5`*
Pored osnovnih cenovnika (FCM009M001), komercijalna politika prodaje uređuje se kroz posebne šeme rabata po kupcu i artiklu (FCM009M003) i aktivnu kontrolu kreditnog limita kupaca pri obradi porudžbina (LPK001D002).

### 1. Definisanje i uvoz rabata (FCM009M003 / IMP001M001)

1. Otvorite Prodaja i nabavka -> Cenovnici i rabati -> Rabati (FCM009M003).
2. Pritisnite F6 za novi red, unesite šifru kupca ili grupe kupaca, šifru artikla/grupe artikala, period važenja (Datum od / Datum do), tip rabata i procenat popusta, pa snimite (F10).
3. Za istorijski pregled ranijih uslova otvorite stavku Rabat - istorija (FCM009M003, code1=HISTORY).
4. Za masovno učitavanje ugovorenih rabata iz CSV fajla koristite formu Import rabata (IMP001M001, code1=IMPORT_RABATA).

[Slika 1. Održavanje prodajnih rabata po kupcima i artiklima u FCM009M003 | Forma: FCM009M003 | Slika za dopunu: G5_FCM009M003_rabati.png]

### 2. Kredit kontrola i kreditni limiti kupaca (LPK001D002)

1. Otvorite Prodaja i nabavka -> Prodaja -> <O.J.> -> Kredit kontrola (LPK001D002).
2. Pregledajte kupce čiji su nalozi zaustavljeni zbog prekoračenja kreditnog limita ili dospelih neplaćenih potraživanja.
3. Desnim klikom na red kupca pokrenite Starosnu strukturu potraživanja radi provere dospelih dugovanja po intervalima kašnjenja.
4. Na osnovu odluke finansija odobrite isporuku pojedinačnog naloga ili zadržite blokadu do evidentiranja uplate.

[Slika 2. Kontrola kreditnih limita i blokiranih porudžbina kupaca u LPK001D002 | Forma: LPK001D002 | Slika za dopunu: G5_LPK001D002_kredit_kontrola.png]

---

## 5.2 Prodajni nalog i otpremnica kupcu (S04 / S06)
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.2 Prodajni nalog i otpremnica kupcu (S04 / S06) | Obuhvat: `ALL,G5`*
Isporuka robe kupcu počinje unosom prodajnog naloga / porudžbenice kupca (CDC006M004), nastavlja se kreiranjem otpremnice po nalogu za prodaju (S06 preko CDC007D002) i završava potvrdom izlaza robe iz magacina.

### Koraci od prodajnog naloga do potvrđene otpremnice

1. Unesite prodajni nalog / porudžbenicu kupca (S04) u CDC006M004 (kupac, mesto isporuke, otpremni magacin CENTR_SRC, datum isporuke, ugovor, artikli i količine), snimite (F10) i potvrdite dokument.
2. Magacin otvara stavku Otpremnica po nalogu za prodaju (S06 — forma CDC007D002), filtrira po kupcu ili broju naloga i klikne 1. Pretraži.
3. Označite stavke koje se otpremaju, po potrebi prilagodite otpremljenu količinu i kliknite 3. Dodaj na dokument da se formira otpremnica u CDC006M004.
4. U kreiranoj otpremnici proverite izdate količine, cene, šarže i lokacije, snimite (F10) i potvrdite otpremnicu. Potvrdom otpremnice zalihe se umanjuju na otpremnom magacinu, a otpremnica postaje raspoloživa za fakturisanje.

Slika 1. Unos prodajnog naloga kupca (S04) u formi CDC006M004

Slika 2. Kreiranje otpremnice po nalogu za prodaju (S06) u formi CDC007D002

Slika 3. Pregled i kontrola kreiranih otpremnica kupcima (S06) u CDC007D002

---

## 5.3 Izlazna faktura (IF4 / IF1) i Zbirna faktura
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.3 Izlazna faktura (IF4 / IF1) i Zbirna faktura | Obuhvat: `ALL,G5`*
Apollo G5 podržava tri osnovna scenarija fakturisanja kupcima: pojedinačnu fakturu po jednoj otpremnici, zbirnu fakturu koja objedinjuje više otpremnica i direktnu izlaznu fakturu bez prethodne otpremnice (za usluge, opremu ili direktnu prodaju).

### Izlazna faktura bez otpremnice (IF4)

1. Iz stabla menija otvorite Finansije / Kupci / Fakture - <O.J.> / Izlazne fakture bez otpremnice (otvara se CDC006M004).
2. Popunite zaglavlje (kupac, datum dokumenta, datum prometa, valuta plaćanja, ugovor) i snimite zaglavlje (F10).
3. U donjem bloku unesite artikle/usluge, količine, cene, rabate i poreske tarife. Snimite (F10).
4. Proverite obračun PDV-a i finansijske stavke, potvrdite fakturu i odštampajte dokument.

Slika 1. Unos izlazne fakture bez otpremnice (IF4) u CDC006M004

### Zbirna faktura (IF4) — objedinjavanje više otpremnica

1. Iz stabla menija otvorite Finansije / Kupci / Fakture - <O.J. magacina> / Zbirna faktura (otvara se CDC007D002).
2. Unesite filter po kupcu, periodu ili tipu dokumenta (ili ostavite prazno za sve otvorene otpremnice) i kliknite 1. Pretraži.
3. Označite checkbox polja ispred svih otpremnica koje ulaze u zbirnu fakturu i kliknite 3. Dodaj na dokument (ili 2. Kreiraj fakturu za automatsko grupno kreiranje po tipu dokumenta, npr. SK).
4. U kreiranom dokumentu proverite zaglavlje, zbirne iznose i stavke, potvrdite fakturu i pokrenite izveštaj Zbirna izlazna faktura (F9 -> Enter -> Štampa).

Slika 2. Selekcija otpremnica za kreiranje zbirne fakture u CDC007D002

---

## 5.3a Avansne fakture kupcima (IFAFIN / KODAFIN) i finansijska dokumenta kupaca (RI / RM / RN / RC)
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.3a Avansne fakture kupcima (IFAFIN / KODAFIN) i finansijska dokumenta kupaca (RI / RM / RN / RC) | Obuhvat: `ALL,G5`*
Kada kupac vrši avansnu uplatu pre isporuke robe ili kada se obračunavaju čisto finansijske fakture, naknadni rabati i zaduženja bez robnog kretanja, koriste se finansijski tipovi dokumenata u CDC006M004 i CDC007D002.

### 1. Avansne fakture i knjižna odobrenja za avans (IFAFIN / KODAFIN)

1. Avansna faktura (IFAFIN) — Otvorite Finansije -> Kupci -> Fakture -> Avansna faktura (CDC006M004, code1=IFAFIN), unesite kupca, datum uplate/prometa, osnovicu i PDV stopu za primljeni avans, snimite (F10) i potvrdite dokument.
2. Konačna faktura i zatvaranje avansa — Po izvršenoj isporuci kreira se konačna faktura (IF4/IF1) i knjiži se zatvaranje primljenog avansa / knjižno odobrenje za avans (KODAFIN), čime se izbegava dvostruki obračun PDV-a.

Slika 1. Unos avansne fakture kupcu (IFAFIN) u formi CDC006M004

Slika 2. Unos knjižnog odobrenja za avans (KODAFIN) u formi CDC006M004

### 2. Finansijske fakture (RI FIN), odobrenja/zaduženja (RM / RN) i uplate (RC)

Šifra dokumenta
 Naziv
 Namena
 
 
 RI FIN
 Finansijska izlazna faktura
 Fakturisanje usluga, kamata ili naknada bez robnih stavki (unosi se konto prihoda, PDV i poziv na broj)
 
 
 RM FIN
 Finansijsko knjižno odobrenje / zaduženje
 Naknadna korekcija potraživanja kupca (super-rabat, kasa-skonto, naknadno zaduženje); podržan i masovni import (IMP001M001 IMPORT_ODOBRENJA_RM)
 
 
 RN
 Ručni dokument / povrat novca kupcu
 Povrat više uplaćenih sredstava kupcu ili posebna korekcija (podržan i IMP001M001 IMPORT_ODOBRENJA_RN)
 
 
 RC
 Unos pojedinačne uplate
 Ručna evidencija uplate kupca sa unosom konta tekućeg računa i partnera kada se ne knjiži kroz zbirni izvod

---

## 5.4 Knjižna odobrenja (CO / C3 / KO) i storniranje faktura
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.4 Knjižna odobrenja (CO / C3 / KO) i storniranje faktura | Obuhvat: `ALL,G5`*
Umanjenje potraživanja prema kupcu (povrat robe, naknadni rabat, korekcija cene ili greška na fakturi) evidentira se kroz knjižno odobrenje ili storno dokument pozivom na originalnu fakturu.

### Vrste knjižnih odobrenja

Šifra dokumenta
 Naziv
 Uticaj na magacin
 Finansijski nalog
 
 
 CO
 Knjižno odobrenje sa povratom robe (domaće)
 Da — vraća količinu na zalihe nakon potvrde magacina (status PS)
 KON
 
 
 C3
 Knjižno odobrenje — izvoz
 Da (kod povrata izvozne robe)
 KON
 
 
 KO / KO1
 Knjižno odobrenje — finansijsko (bez povrata robe)
 Ne — samo finansijsko umanjenje i PDV korekcija
 KON

### Unos knjižnog odobrenja po pozivu na broj fakture (CDC007D002)

1. Otvorite stavku menija Unos knjižnih odobrenja po pozivu na broj fakture (CDC007D002).
2. Filtrirajte po kupcu i broju originalne fakture, pa kliknite 1. Pretraži.
3. Selektujte stavke koje se odobravaju (i po potrebi korigujte količinu ili iznos odobrenja), pa kliknite 3. Dodaj na dokument.
4. Proverite datum i razlog odobrenja u CDC006M004 i potvrdite dokument. Kod odobrenja sa povratom robe (CO), magacin vrši konačnu potvrdu prijema povrata.

Slika 1. Kreiranje knjižnog odobrenja CO pozivom na fakturu u CDC007D002

Slika 2. Unos i potvrda knjižnog odobrenja (povrat proizvoda KOD4) u CDC006M004

### Storniranje knjižnih odobrenja i napomena za datum na štampi storno računa

Ako je knjižno odobrenje pogrešno uneto, poništava se preko stavke Storniranje knjižnih odobrenja (CDC007D002). Pre štampe storno fakture proverite da su u zaglavlju dokumenta (CDC006M004) ispravno upisani datum dokumenta i datum prometa. Ako su datumi u formi tačni, a PDF izveštaj prikazuje stari datum sa originalne fakture, korekcija se vrši na šablonu izveštaja.

Slika 3. Pretraga i storniranje knjižnih odobrenja u CDC007D002

---

## 5.5 Fiskalizacija (CDC006D002), SEF e-Fakture (CDC006D003) i KIF
*Putanja: 05. Prodaja, fakturisanje i e-Fakture (S1 / S2 / IF4 / CO / SEF) -> 5.5 Fiskalizacija (CDC006D002), SEF e-Fakture (CDC006D003) i KIF | Obuhvat: `ALL,G5`*
Apollo G5 objedinjuje izdavanje fiskalnih računa, slanje i prijem elektronskih faktura putem Sistema elektronskih faktura (SEF) i podešavanje datuma za poresku evidenciju KIF.

### Štampa fiskalnih isečaka (CDC006D002)

1. Otvorite formu CDC006D002 (Štampa fiskalnih isečaka za fakture).
2. U bloku filtera izaberite datum od (DOC_DTDOC), način plaćanja (DOC_PAYMODE), status dokumenta i status fiskalizacije (DOC_FISSTAT), pa kliknite Osveži (DOCS_REFRESH).
3. Selektujte fakturu i kliknite dugme FISKALNI (RECEIPT) za izdavanje fiskalnog računa.
4. Po potrebi broj isečka se koriguje u bloku Promena broja fiskalnog isečka (FISNUM -> Izmeni broj isečka).

Slika 1. Pregled faktura i štampa fiskalnih isečaka u CDC006D002

### Sinhronizacija e-Faktura i e-Fiskalizacija (CDC006D003)

Forma CDC006D003 služi kao jedinstvena konzola za razmenu podataka sa SEF servisom (code1=EFAKTURA) i e-fiskalizacijom (code1=EFISKALIZACIJA).

Element / Akcija
 Namena
 
 
 Datum obrade (DTDOC) i Servis za sinhronizaciju (SERVICE1)
 Izbor perioda i konkretnog servisa (slanje izlaznih e-Faktura, preuzimanje ulaznih e-Faktura, provera promena statusa)
 
 
 Izaberi sve (SELECTALL1) / pojedinačni izbor (SEL)
 Obeležavanje dokumenata za slanje ili sinhronizaciju
 
 
 Pokreni servis (START)
 Izvršava slanje izlazne e-Fakture, storno/otkazivanje, preuzimanje ulaznih e-Faktura, prihvatanje/odbijanje ili ažuriranje statusa sa SEF-a
 
 
 PDF dokument / XML pregled
 Pregled vizuelnog PDF prikaza i preuzetog XML fajla e-Fakture
 
 
 FISKALIZUJ / Gotovina / Kartica
 Pokretanje e-fiskalizacije za izabrane račune uz zadati način plaćanja

Slika 2. Slanje i sinhronizacija e-Faktura (SEF) u formi CDC006D003

### Podešavanje datuma za KIF (CDC006M007)

Kada je potrebno uskladiti datum evidentiranja izlazne fakture u Knjizi izlaznih faktura (KIF) u skladu sa datumom poreske obaveze ili e-Fakture, koristi se forma CDC006M007 (polje Datum za KIF — DTKIFKUF).
