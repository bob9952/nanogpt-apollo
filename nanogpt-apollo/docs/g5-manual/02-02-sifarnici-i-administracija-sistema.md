# 02. Šifarnici i administracija sistema

## 02. Šifarnici i administracija sistema
*Putanja: 02. Šifarnici i administracija sistema | Obuhvat: `ALL,G5`*
Osnovni šifarnici i sistemske postavke predstavljaju temelj rada svih ostalih modula u Apollo G5. Tačno definisanje podataka o kompaniji, organizacionim jedinicama, partnerima, zaposlenima, porezima, brojačima i ovlašćenjima preduslov je za nesmetan unos i knjiženje dokumenata.

### Pregled podcelina i glavnih formi

Podcelina
 Opis
 G5 forme
 
 
 2.1 Kompanija i OJ
 Parametri kompanije, organizacione jedinice, magacini i mesta isporuke
 CCM005M001, CCM006M001, CCM002M001
 
 
 2.2 Partneri
 Šifarnik kupaca, dobavljača, banaka, žiro računa i pregledi partnera
 CCM001M001, CCM011M001, CCM001D006, CCM025M001
 
 
 2.3 Zaposleni i kadrovi
 Radnici, zaposlenja, radna mesta, kvalifikacije i neradni dani
 CCM009M001, CCM010M001, CCM007M001, CCM014M001
 
 
 2.4 Finansijski i opšti šifarnici
 Porezi, periodi, JM, brojači i uslovi plaćanja
 CSS001M001, CSS003M001, CSS004M001, CSS014M001, CSS016M001, CSS018M001, CSS019M001
 
 
 2.4a Valute, kursevi, NBS i carine
 Šifarnik valuta, dnevne kursne liste, uvoz sa NBS servisa i carinske tarife
 CSS010M001, CSS011M001, CSS011D001, CSS029D003, CSS020M001
 
 
 2.5 Korisnici i ovlašćenja
 Korisnički nalozi, uloge, autorizacije po formama i praćenje izmena
 SCM001M001, SCM002U001, CSS023M001, CSS043M001, CSS030M001, CSS031M001
 
 
 2.6 SLC i LOV konfiguracija
 Metapodaci formi, meniji, sistemske poruke, nabrojivi tipovi i LOV upiti
 SLC001M001, SLC002M001, SLC004M001, SLC008M001, LOV001M001, LOV002M001

---

## 2.1 Kompanija, organizacione jedinice i mesta isporuke
*Putanja: 02. Šifarnici i administracija sistema -> 2.1 Kompanija, organizacione jedinice i mesta isporuke | Obuhvat: `ALL,G5`*
Pre početka rada definišu se opšti parametri kompanije u formi CCM005M001 i hijerarhijska struktura organizacionih jedinica (sektor, magacin, maloprodaja, pogon) u formi CCM006M001.

### Osnovni podaci o kompaniji (CCM005M001)

Polje (slc001)
 Naziv u G5
 LOV
 Namena
 
 
 CURR
 Osnovna valuta
 css010_001
 Domaća obračunska valuta kompanije (npr. RSD)
 
 
 TAXTER
 Poreska oblast
 css004_001
 Podrazumevana poreska teritorija kompanije
 
 
 ACTVTY
 Delatnost kompanije
 css008_001
 Šifra delatnosti iz CSS008M001
 
 
 CENTR
 Prva organizaciona jedinica
 ccm006_001
 Korenska organizaciona jedinica kompanije
 
 
 STAT3
 Rasknjižavanje naloga
 —
 Globalna kontrola da li je dozvoljeno vraćanje knjiženja
 
 
 DT1 / DT2
 Datum zabrane / zabrane 2
 —
 Zaključavanje knjiženja dokumenata pre zadatog datuma (sprečava naknadne izmene zatvorenih perioda)

Slika 1. Osnovni parametri kompanije (tabelarni prikaz) u formi CCM005M001

Slika 2. Detaljni prikaz parametara kompanije u režimu forme (GRID_FORM) — CCM005M001

### Organizacione jedinice (CCM006M001) i mesta isporuke (CCM002M001)

1. Otvaranje OJ (CCM006M001) — Unesite jedinstvenu šifru (CENTR), naziv (DSC), delatnost (ACTVTY), adresu, poštanski broj, grad, državu (CTRY) i povezanog partnera (PRTN) kada OJ predstavlja eksternu lokaciju.
2. Parametri zaliha i računovodstva — Za OJ koja je magacin podesite metod obračuna zaliha (prosečna cena, FIFO, LIFO), dozvolu minusa na zalihama, podrazumevanu lokaciju, blagajne i raspodelu konta po OJ.
3. Mesta isporuke (CCM002M001) — Za partnere sa više istovarnih mesta definišu se posebne adrese isporuke i njihova poreska oblast (ako mesto isporuke nije definisano, preuzima se poreska oblast partnera).

Slika 3. Šifarnik organizacionih jedinica (tabelarni prikaz) u formi CCM006M001

Slika 4. Detaljni prikaz organizacione jedinice u režimu forme (GRID_FORM) — CCM006M001

---

## 2.1a Organizacione jedinice i mesta troška — korak po korak (HMC)
*Putanja: 02. Šifarnici i administracija sistema -> 2.1a Organizacione jedinice i mesta troška — korak po korak (HMC) | Obuhvat: `ALL,G5`*
Dodavanje novih podataka, pretraga postojećih, izmena i brisanje funkcioniše isto kao na svim ostalim formama.

1. Organizacione jedinice

Da dodate otvorite formu za rad sa partnerima odaberite iz menija Organizacione jedinice.

( OPŠTI PODACI -> PODACI KOMPANIJE -> ORGANIZACIONE JEDINICE )

[Otvaranje forme Organizacione jedinice]

Kada se otvori forma biće prikazane sve organizacione jedinice u sistemu, dupli klik odabrabi red služi za pregledniji prikaz organizacione jedinice.

[Prikaz svih organizacionih jedinica]

Dodavanje, izmena i brisanje podataka funkcioniše isto kao na svim ostalim formama.

[Detaljni prikaz organizacione jedinice]

---

## 2.2 Partneri, kupci i dobavljači (CCM001M001)
*Putanja: 02. Šifarnici i administracija sistema -> 2.2 Partneri, kupci i dobavljači (CCM001M001) | Obuhvat: `ALL,G5`*
Svi poslovni partneri (kupci, dobavljači, banke, povezana lica i potencijalni kontakti) vode se jedinstveno u formi CCM001M001. Kategorizacija se određuje kroz šifarnik vrsta partnera (CCM011M001), a brza pretraga aktivnih kupaca dostupna je kroz pregled CCM001D006.

### Unos novog partnera (CCM001M001)

1. Otvorite formu CCM001M001 (Partneri) i dodajte novi zapis (F6 ili +).
2. Popunite osnovne podatke: šifra partnera (PRTN), naziv (DSC), odnos (CUST_SUPP — Kupac, Dobavljač, Kupac i dobavljač, Banka) i status (STAT).
3. Za pravna lica obavezno unesite PIB i matični broj (sistem proverava obavezan unos: ALR:CCM001M001-27). Gde je aktiviran NBS servis (CSS029D003), podatke i tekuće račune partnera možete povući direktno po PIB-u.
4. Unesite adresu, poštanski broj (CCM024M001), mesto, opštinu (CCM019M001), državu (CSS006M001) i poresku oblast (CSS004M001).
5. Na podblokovima dodajte bankovne račune partnera (tabela CSS009), mesta isporuke (CCM002), kontakte i telefone/e-poštu (CCM004).
6. Sačuvajte zapis tasterom F10.

Slika 1. Pregled partnera i bankovnih računa u formi CCM001M001

Slika 2. Detaljni prikaz pojedinačnog partnera u režimu forme (GRID_FORM) — CCM001M001

Slika 3. Tab Telefon, Mejl (kanali komunikacije partnera) u formi CCM001M001

### Kontrole statusa partnera i prateće forme

- Zatvoren ili obustavljen partner — Partner sa statusom ZATVOREN ne može se izabrati na dokumentima (ALR:CDC006M001-3). Privremeno obustavljen partner prikazuje upozorenje (APL:CDC028).
- Pregled kupaca (CCM001D006) — Tabelarni pregled kupaca po gradu, opštini, državi, tipu, statusu, odgovornom korisniku i timu.
- Pregled tekućih računa (CSS009D001) — Brza pretraga svih evidentiranih bankovnih računa partnera.
- Izjava o ispravnosti (CCM025M001) — Evidencija izjava partnera (npr. PDV / e-Faktura statusi i saglasnosti).

---

## 2.2a Partneri i bankovni računi — korak po korak (HMC)
*Putanja: 02. Šifarnici i administracija sistema -> 2.2a Partneri i bankovni računi — korak po korak (HMC) | Obuhvat: `ALL,G5`*
Dodavanje novih podataka, pretraga postojećih, izmena i brisanje funkcioniše isto kao na svim ostalim formama.

1. Partneri

Da dodate otvorite formu za rad sa partnerima odaberite iz menija PARTNERI.

( OPŠTI PODACI -> PODACI KOMPANIJE -> PARTNERI )

[Otvaranje forme Partneri]

Kada se otvori forma biće prikazani svi partneri u sistemu, dupli klik odabrabi red služi za pregledniji prikaz samog partnera.

[Izgled forme partneri]

[Prikaz partnera]

2. Banka Nalozi

Ovde se nalaze računi vezani za konkretnog partnera, kao i rad sa njima.

Duplim klikom na određeni račun otvoriće se detaljni prikaz samog računa.

[Detaljan prikaz bankovnog računa]

---

## 2.3 Radnici, zaposlenje i kadrovski šifarnici
*Putanja: 02. Šifarnici i administracija sistema -> 2.3 Radnici, zaposlenje i kadrovski šifarnici | Obuhvat: `ALL,G5`*
Kadrovska evidencija zaposlenih povezuje se sa obračunom zarada (modul SAL), ovlašćenjima u sistemu i mestima troška po organizacionim jedinicama.

### Osnovne forme kadrovske evidencije

Forma
 Naziv
 Ključna polja i namena
 
 
 CCM009M001
 Radnici
 Matični podaci radnika: šifra (EMP), stare šifre, adresa, poštanski broj (LOV ccm024_002), opština (LOV ccm019_002), poreska oblast (LOV css004_002), tekući računi za isplatu (svrha Plata), zanimanje i obrazovanje.
 
 
 CCM010M001
 Zaposlenje
 Raspored radnika po datumu promene (DATE): organizaciona jedinica (CENTR, LOV ccm006_009), radno mesto (POS, LOV ccm007_002), vrsta primanja (SALTYPE, LOV sal002_002), tip zaposlenja (EMPTYPE), koeficijent zarade (COEF) i radni staž (WYEARS/WMONTHS).
 
 
 CCM007M001
 Radna mesta i sistematizacije
 Šifarnik radnih mesta koja se dodeljuju u zaposlenju.
 
 
 CCM013M001
 Kvalifikacije i osnovice
 Stručne spreme i pripadajuće osnovice.
 
 
 CCM014M001
 Neradni dani i praznici
 Kalendar državnih praznika i neradnih dana za obračun radnih sati.
 
 
 CSS012M001
 Zanimanja
 Šifarnik zanimanja zaposlenih.

Slika 1. Matični karton radnika i bankarski računi u formi CCM009M001

Slika 2. Detaljni prikaz matičnog kartona radnika u režimu forme (GRID_FORM) — CCM009M001

Slika 3. Tab Svrha korišćenja računa (vezan na izabrani tekući račun radnika) u CCM009M001

Slika 4. Tab Zaposlenje (istorija zaposlenja izabranog radnika) u formi CCM009M001

### Evidencija promene i prekida radnog odnosa (CCM010M001)

Za razliku od pregleda istorije na tabu Zaposlenje u CCM009M001, forma CCM010M001 je ulazna forma (otvara se prazna dok se ne izabere radnik) namenjena evidentiranju novog rasporeda/promene koeficijenta (gornji blok) ili prekida radnog odnosa (donji tab Prekid radnog odnosa) uz potvrdu dugmetom KNJIŽENJE.

Slika 5. Ulazna forma za unos promene ili prekida radnog odnosa u CCM010M001

---

## 2.4 Porezi, kursevi, periodi, brojači i uslovi plaćanja
*Putanja: 02. Šifarnici i administracija sistema -> 2.4 Porezi, kursevi, periodi, brojači i uslovi plaćanja | Obuhvat: `ALL,G5`*
Pre unosa robnih i finansijskih dokumenata u novoj fiskalnoj godini potrebno je podesiti poreske stope, kursnu listu, periode, jedinice mere i brojače dokumenata.

### Poreski sistem (CSS001M001, CSS003M001, CSS004M001)

1. Poreske tarife i vrste poreza (CSS001M001) — U gornjem bloku definišu se poreske tarife (TAXGRP, npr. opšta 20%, posebna 10%, oslobođeno 0%), a u donjem vrste poreza (TAXTYP, npr. PDV).
2. Poreske oblasti (CSS004M001) — Definišu se geografske ili poreske zone (TAXTER, npr. Srbija, Inostranstvo, AP KiM) i pregled partnera u svakoj oblasti.
3. Poreske stope po datumu (CSS003M001) — Povezuje kombinaciju (Poreska tarifa, Tip poreza, Iz oblasti, U oblast) sa procentom poreza (PRC), datumom početka važenja (STARTDT), uplatnim računom i pozivom na broj.

Slika 1. Definisanje poreskih stopa po oblastima i datumima važenja u CSS003M001

Slika 2. Detaljni prikaz poreske grupe u režimu forme (GRID_FORM) — CSS003M001

### Kursevi valuta, periodi, jedinice mere i brojači

Forma
 Naziv
 Ključne funkcije
 
 
 CSS011M001
 Kursevi valuta
 Unos kupovnog, srednjeg (RATE_MED) i prodajnog kursa po datumu (CURDATE) i paritetu (PARITY), ili automatski uvoz preko dugmeta IMPORT / NBS servisa (CSS029D003).
 
 
 CSS014M001
 Periodi
 Automatsko kreiranje mesečnih i kvartalnih obračunskih perioda za fiskalnu godinu (FYEAR + dugme Kreiranje/Brisanje perioda) i upravljanje statusom perioda.
 
 
 CSS016M001
 Jedinice mere
 Šifarnik osnovnih jedinica mere (UNIT: KOM, KG, L, M, T, ČAS), fizičke veličine i odnosa.
 
 
 CSS018M001
 Brojači dokumenata
 Definisanje numeracije (CNT, STARTNO, CURRNTNO) za fiskalnu godinu i vezivanje brojača za par (OJ, Tip dokumenta) ili (OJ, Finansijski nalog). Bez otvorenog brojača dokument se ne može snimiti (APL:CDC001).
 
 
 CSS019M001 / FCM033M001
 Uslovi i instrumenti plaćanja
 Načini plaćanja (virman, gotovina, kartica, ček) i rokovi dospeća u danima (NO1).
 
 
 CSS013M001
 Vrste finansijskih naloga
 Šifarnik vrsta naloga glavne knjige (IFA, UFA, IZV, JE, IMAG, RPOPIS, PRIJEM, UTR).
 
 
 CSS020M001 / CSS006M001
 Carinske tarife i države
 Carinske stope za uvoz i šifarnik država.

Slika 3. Brojači dokumenata (tab Dokument - Brojač) u formi CSS018M001

Slika 4. Brojači finansijskih naloga (tab Finansijski nalog - Brojač) u formi CSS018M001

---

## 2.4a Valute (CSS010M001), kursevi valuta (CSS011M001), NBS servis i carinske tarife
*Putanja: 02. Šifarnici i administracija sistema -> 2.4a Valute (CSS010M001), kursevi valuta (CSS011M001), NBS servis i carinske tarife | Obuhvat: `ALL,G5`*
Za rad sa deviznim fakturama, uvozom, izvozom i deviznim izvodima neophodno je održavanje šifarnika valuta (CSS010M001) i ažurne kursne liste (CSS011M001), uz mogućnost automatskog preuzimanja zvaničnih podataka i kurseva sa Narodne banke Srbije (CSS029D003).

### 1. Pregled i unos valuta (CSS010M001)

1. Otvorite Opšti podaci -> Finansijski podaci -> Valute (CSS010M001).
2. Za unos nove valute pritisnite F6 (ili +), unesite međunarodnu oznaku valute (npr. EUR, USD, CHF), naziv, broj decimala i paritet, pa snimite tasterom F10.

[Slika 1. Šifarnik valuta u Apollo G5 (forma CSS010M001) | Forma: CSS010M001 | Slika za dopunu: G5_CSS010M001_valute.png]

### 2. Unos kursa i uvoz kursne liste sa NBS (CSS011M001 / CSS029D003)

1. Ručni unos kursa (CSS011M001) — Otvorite Kursevi valuta (CSS011M001), pronađite željenu valutu (F7 -> oznaka valute -> F8), dodajte novi datum važenja (F6), unesite kupovni, srednji (RATE_MED) i prodajni kurs i snimite (F10).
2. Uvoz kursne liste sa nbs.rs — Sa sajta www.nbs.rs preuzmite kursnu listu za željeni datum u ASCII formatu i učitajte fajl preko akcije IMPORT u CSS011M001, ili koristite direktan NBS servis (CSS029D003) za povlačenje podataka partnera i bankovnih računa po PIB-u.
3. Carinske tarife (CSS020M001) — Za uvozne artikle i carinjenje definišite carinske stope u Opšti podaci -> Podaci prodaje i nabavke -> Carinske tarife (CSS020M001).

Slika 2. Održavanje dnevnih kurseva valuta u formi CSS011M001

Slika 3. Integracija sa NBS servisom za preuzimanje podataka (CSS029D003)

Slika 4. Šifarnik carinskih tarifa u formi CSS020M001

---

## 2.5 Korisnici, uloge i autorizacije (SCM / CSS023 / CSS043)
*Putanja: 02. Šifarnici i administracija sistema -> 2.5 Korisnici, uloge i autorizacije (SCM / CSS023 / CSS043) | Obuhvat: `ALL,G5`*
Upravljanje korisničkim nalozima i pravima pristupa obavlja isključivo korisnik sa administratorskim ovlašćenjima. Kontrola pristupa radi na tri nivoa: dodela stabla menija, autorizacije po grupama korisnika (CSS043M001) i fina ograničenja po formi i OJ (CSS023M001).

### Kreiranje korisnika i dodela kompanije

1. Kompanije i korisnici (SCM001M001) — Pregled aktivnih kompanija (COMP), vezanih verzija (VER), korisničkih naloga (USR), jezika (LANG), dodeljenog korenskog menija (MENU) i baza rola.
2. Kreiranje novog korisnika (SCM002U001) — Unesite korisničko ime (NAME), e-mail, ime i prezime, lokaciju i početnu lozinku (najmanje 6 znakova — SCM002:001). Na istoj formi moguće je zaključavanje/otključavanje naloga (LOCKED_USER).
3. Korisnici web portala (SCM007M001 / CRM041M001) — Održavanje spoljnih naloga kupaca za pristup B2B portalu.

Slika 1. Pregled korisničkih naloga (tabelarni prikaz) u SCM002U001

Slika 2. Detaljni prikaz korisničkog naloga u režimu forme (GRID_FORM) — SCM002U001

### Podešavanje prava pristupa po grupama (CSS043M001)

Forma CSS043M001 (Autorizacija po grupama korisnika / Prava pristupa) sastoji se od gornjeg pregleda grupa (rola) i četiri povezana donja taba koji zajedno određuju ko pripada grupi, koje stavke menija vidi i koje operacije sme da izvršava:

Blok / Tab u CSS043M001
 Bind / veza
 Šta se podešava
 
 
 Gornji blok: Grupe (wx_css043m001p1)
 Master (ROLE_ID)
 Kreiranje naziva grupe/role, status Admin i pregled ko je i kada kreirao grupu. Podržano je i kopiranje dozvola iz postojeće role.
 
 
 Tab 1: Korisnici (wx_css043m001p2)
 bind_role_id
 Dodela korisničkih naloga (USR, LOV scm002_002) koji nasleđuju sva prava definisana na izabranoj roli.
 
 
 Tab 2: Meniji (wx_css043m001p5)
 bind_role_id + bind_usr
 Određivanje vidljivosti i pristupa granama/stavkama menija koje su dostupne korisnicima u toj roli.
 
 
 Tab 3: Forme (wx_css043m001p3)
 bind_role_id + bind_menu
 Uključivanje/isključivanje operacija na nivou svake forme i kombinacije parametara (CODE1, CODE2): Vidljiva (STAT6), INSERT (STAT1), UPDATE (STAT2), DELETE (STAT3) i pristup zapisima (STAT4).
 
 
 Tab 4: Dozvole (wx_css043m001p6)
 bind_role_id
 Specifične dodatne dozvole i ograničenja nad objektima i akcijama u sistemu (npr. DMS/CRM/ERP akcije).

Slika 3. Pregled grupa i dodela korisnika roli (tab Korisnici) u CSS043M001

Slika 4. Podešavanje pristupa stavkama menija (tab Meniji) u CSS043M001

Slika 5. Definisanje INSERT/UPDATE/DELETE prava po formama (tab Forme) u CSS043M001

Slika 6. Dodatne sistemske dozvole role (tab Dozvole) u CSS043M001

### Pojedinačne autorizacije (CSS023M001) i revizioni trag (CSS030 / CSS031)

- Pojedinačne autorizacije (CSS023M001) — Za izuzetke na nivou jednog korisnika (npr. zaključavanje forme samo za čitanje ili ograničenje po O.J. i partneru) definišite pravilo za USR, FRM, CODE1, CODE2 i režim dozvole (CSS023_MODE).
- Praćenje promena podataka (CSS030M001 / CSS031M001) — U CSS030M001 definišu se tabele nad kojima sistem beleži revizioni trag (audit), a u CSS031M001 se pregledaju istorijske izmene po korisniku i vremenu.

---

## 2.6 Konfiguracija formi, menija, poruka i LOV upita (SLC / LOV)
*Putanja: 02. Šifarnici i administracija sistema -> 2.6 Konfiguracija formi, menija, poruka i LOV upita (SLC / LOV) | Obuhvat: `ALL,G5`*
Apollo G5 je meta-vođen sistem: raspored polja na formama, vidljivost, natpisi, opisi, struktura menija, poruke grešaka i SQL upiti za liste vrednosti čuvaju se u sistemskim SLC i LOV tabelama i nasleđuju kroz lanac verzija (BASE -> FIX -> korisnička verzija).

### Administratorske forme za konfiguraciju

Forma
 Naziv
 Namena
 
 
 SLC001M001
 Softverske komponente
 Upravljanje poljima i atributima formi (FRM, FIELD, CODE1, CODE2, VALUE, TTIP, HINT, ATTRIB, pozicije X/Y). Izmena u BASE verziji je zabranjena (APL:S001).
 
 
 SLC002M001
 Meniji
 Izgradnja stabla menija po verzijama i jezicima: veza nadređene i podređene stavke (MENU, FRM, CODE1, CODE2) i role sa pravom pristupa (blok p3).
 
 
 SLC004M001
 Poruke
 Šifarnik sistemskih poruka, upozorenja i potvrda (TP, MESS, LANG, VER, DSC).
 
 
 SLC005M001 / SLC007M001
 Forme i izveštaji
 Registar svih formi, Webix tipova i povezanih izveštaja po formama.
 
 
 SLC008M001 / SLC008M002
 Nabrojivi tipovi (Enums)
 Definicije padajućih lista i statusnih vrednosti u ERP-u i CRM-u.
 
 
 LOV001M001
 LOV — Setovanje upita
 Definicija SQL upita (QUERYID, QUERYTEXT) i bind varijabli (BINDNAME, BINDVALUE) za liste vrednosti.
 
 
 LOV002M001
 LOV — Setovanje kolona
 Mapiranje kolona SQL upita (COLUMNID) u polja forme (RETFIELD), širine kolona (WIDTH), redosled (SEQU) i validacija (VALIDATEFIELD).

### Pravilo nasleđivanja SLC001 metapodataka

Prilikom otvaranja forme G5 rešava definiciju polja uz lanac verzija (korisnička verzija -> FIX -> BASE) i po prioritetu parametara: prvo specifična kombinacija dokument/proces (code1, code2), zatim šablon forme (npr. 610/1 za dokumente), pa parcijalni wildcardi i na kraju opšta definicija (!, !).

Slika 1. Pregled definicije komponenti forme u SLC001M001

Slika 2. Pregled kompanija, verzija i korisničkih naloga u SCM001M001

Slika 3. Održavanje hijerarhije stabla menija u formi SLC002M001

Slika 4. Šifarnik sistemskih poruka i upozorenja u SLC004M001
