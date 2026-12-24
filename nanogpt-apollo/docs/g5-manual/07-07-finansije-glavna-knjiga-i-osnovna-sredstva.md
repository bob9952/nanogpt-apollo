# 07. Finansije, glavna knjiga i osnovna sredstva

## 07. Finansije, glavna knjiga i osnovna sredstva — Pregled
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva | Obuhvat: `ALL,G5`*
Finansijski modul u Apollo G5 potpuno je integrisan sa robnim, nabavnim, prodajnim i proizvodnim dokumentima. Svaki potvrđeni robni dokument automatski generiše finansijske stavke prema unapred definisanom modelu (FDC001M001), dok se ručna knjiženja, izvodi, zatvaranje otvorenih stavki, bilansi i amortizacija osnovnih sredstava vode u specijalizovanim FCM i FAS formama.

### Struktura finansijskog modula

Podcelina
 Opis
 Ključne G5 forme
 
 
 7.1 Kontni okvir i finansijski nalozi
 Kontni plan, održavanje, statusi, ravnoteža i knjiženje naloga
 FCM003M001, FCM008M004
 
 
 7.2 Šeme automatskog knjiženja
 Modeli formiranja dokumenata, knjiženje robnih dokumenata i pregled po artiklima
 FDC001M001, FDC007M001, CDC006F003, CDC010D001
 
 
 7.2a Tumačenje i parsiranje modela (FDC001)
 Kako baza čita FDC001–FDC006, funkcija parse_sql i primeri IRN, INV, OG1, OG2, IZV_INT84
 FDC001M001, func_and_proc.parse_sql
 
 
 7.3 Bankovni izvodi i elektronska plaćanja
 Unos/import izvoda i nalozi za prenos (virmani)
 CDC006M200, FCM030M004, FCM030M005
 
 
 7.3a Pregled izvoda, plaćanja po stavkama i ručni virmani
 Pretraga/storno stavki izvoda, dospela plaćanja i štampa ručnih virmana
 FCM028D001, FCM010D002, FCM030P001
 
 
 7.4 Otvorene stavke i uparivanje
 Zatvaranje otvorenih stavki, uparivanje dokumenata i upit u glavnu knjigu
 FCM012M001, FCM029M001, FCM012D003
 
 
 7.5 Glavna knjiga, bilansi i prenos stanja
 Izveštaji glavne knjige, definicija i štampa bilansa, raspodela troškova i početno stanje
 FCM010R001, FCM019M001, FCM020M001, FCM043M002, FCM000U001
 
 
 7.5a Upit u GK i mesečni saldo računa
 Analitički upit u GK, mesečni saldo po kontima i bruto bilans po sintetici
 FCM012D003, FCM012D005, FCM012D010, FCM012D004
 
 
 7.5b Ručni nalozi glavne knjige (JE)
 Unos naloga JE, pregled i izmena, storniranje i import stavki iz Excela
 CDC006M004 (JE), CDC007D002 (JE,D / JE,S)
 
 
 7.5c Knjiženje naloga i izveštaji GK
 Knjiženje finansijskih naloga i definicije/pokretanje izveštaja glavne knjige
 FCM008M004, FCM008M005, FCM010R001, FCM016M001
 
 
 7.5d Kursne razlike, definicije bilansa, likvidnost i konsolidacija
 Obračun kursnih razlika, formule bilansa, tok novca i konsolidovani izveštaji
 CDC006M004 (KR / KRZAT), FCM019M001, FCM016R001, FCM010R011
 
 
 7.6 Osnovna sredstva i amortizacija
 Evidencija OS, konta u pripremi, amortizacione grupe, obračun, podela, rashodovanje i HMC primeri
 LIT002M001, LIT002D002, LIN007M001, FAS004M001, FAS001M001, CDC006M004 (OSR1 / AD)
 
 
 7.7 Ostale isplate (van radnog odnosa)
 Ugovori o delu, autorski ugovori i otpremnine
 FIN009M001

---

## 7.1 Kontni okvir (FCM003M001) i finansijski nalozi (FCM008M004)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.1 Kontni okvir (FCM003M001) i finansijski nalozi (FCM008M004) | Obuhvat: `ALL,G5`*
Kontni okvir (FCM003M001) definiše sintetička i analitička konta i ponašanje polja prilikom knjiženja. Svi finansijski nalozi (automatski formirani iz robnih modula i ručni nalozi poput JE) održavaju se i knjiže u formi FCM008M004.

### Kontni okvir (FCM003M001)

Polje (slc001)
 Naziv u G5
 Namena
 
 
 LACC / DSC
 Konto / Naziv konta
 Šifra i pun naziv konta (brisanje nije dozvoljeno ako postoji podređeni konto — APL:00011)
 
 
 PRTNSGN
 Analitika po partneru?
 Obavezuje ili omogućava unos šifre partnera na stavci knjiženja (npr. kupci 204*, dobavljači 435*)
 
 
 CURRSGN
 Valutni konto?
 Omogućava unos deviznog iznosa i kursa na stavci (npr. ino kupci/dobavljači, devizni računi)
 
 
 MINSGN
 Dozvoljen minusni iznos?
 Dozvoljava ili blokira storno/negativne iznose na kontu
 
 
 STAT2 / SGNPEE
 Zatvaranje / Konto plaćanja
 Upravlja praćenjem otvorenih stavki i statusom konta plaćanja
 
 
 SIDE / GLCLASS
 Strana unosa / GL klasa
 Dozvoljena strana knjiženja i klasifikacija za bilanse

Slika 1. Održavanje kontnog okvira (tabelarni prikaz) u formi FCM003M001

Slika 2. Detaljni prikaz pojedinačnog konta u režimu forme (GRID_FORM) — FCM003M001

### Statusi i obrada finansijskih naloga (FCM008M004)

Svaki finansijski nalog određen je ključem (Fiskalna godina, O.J., Vrsta naloga CSS013, Broj naloga) i prolazi kroz sledeće statuse:

Status
 Šifra
 Značenje i dozvoljene akcije
 
 
 Otvoren (Open)
 O
 Novoformirani nalog bez dokumenata — dozvoljene izmene
 
 
 Aktivan (Active)
 A
 Nalog sadrži jedan ili više dokumenata — dozvoljeno dodavanje/izmena stavki i promena datuma (APL:FCM064)
 
 
 Zatvoren — Ispravan (Correct)
 C
 Zaključan; svi dokumenti su u ravnoteži (duguje = potražuje)
 
 
 Zatvoren — Neispravan (Incorrect)
 N
 Zaključan; postoji dokument van ravnoteže (APL:00005) ili neknjižen dokument
 
 
 Odobren (Verified)
 V
 Nalog je prošao reviziju i spreman je za knjiženje
 
 
 Proknjižen (Posted)
 P
 Stavke su trajno upisane u glavnu knjigu (AUD:00009)

### Rešavanje neravnoteže (APL:00005) i vraćanje naloga

1. Otvorite nalog u formi FCM008M004 i proverite polja ukupno Duguje i Potražuje na nivou naloga i na nivou pojedinačnog dokumenta.
2. Ako dokument ima status Incorrect (APL:00005 — Dokument nije u finansijskoj ravnoteži), kliknite dugme Otvaranje (Opening) kako biste ga vratili u status Active.
3. U tabu finansijskih stavki pronađite nedostajuću ili neusaglašenu stavku (čest uzrok je nepostojanje konta zaliha u LIN001M001 ili pogrešan model u FDC001M001), ispravite stavku i snimite (F10).
4. Zatvorite dokument i nalog (status Correct), a zatim proknjižite nalog.
5. Rasknjižavanje već proknjiženog naloga zavisi od globalnog parametra u CCM005M001 (STAT3) i posebnih korisničkih ovlašćenja (APL:FCM043 / APL:FCM044 / APL:FCM045).

Slika 3. Pregled finansijskih naloga i povezanih dokumenata u FCM008M004

Slika 4. Tab Fin.Stavke (dugovne i potražne stavke izabranog dokumenta) u FCM008M004

---

## 7.2 Šeme automatskog knjiženja (FDC001M001) i robno knjiženje (CDC006F003)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.2 Šeme automatskog knjiženja (FDC001M001) i robno knjiženje (CDC006F003) | Obuhvat: `ALL,G5`*
Automatsko knjiženje svakog robnog i finansijskog dokumenta definisano je modelom formiranja dokumenta u formi FDC001M001. Masovno naknadno knjiženje ili rasknjižavanje robnih dokumenata vrši se kroz proceduru CDC006F003, a kontrola po artiklima kroz CDC010D001.

### Model formiranja dokumenta (FDC001M001)

- Zaglavlje modela — Povezuje Dokument (DOC), Poslovni proces (DOCMODE) i Datum važenja (DTPATTERN) sa smerom promene zaliha (SGNUPDSTOCK — da li ažurira magacin).
- Stavke knjiženja (FDC002–FDC005) — Definišu formule za osnovne finansijske stavke, direktna knjiženja PDV-a, nabavne/prodajne vrednosti i uticaj na prethodne dokumente u lancu.
- Pravilo za prazno polje Konto — Kada je konto u šemi FDC001M001 ostavljen prazan, sistem prvo čita konto sa postojećeg stanja artikla u tom magacinu (LIT002M001 / LIN003), a ako stanje ne postoji koristi podrazumevani konto iz LIN001M001 za kombinaciju (O.J., tip artikla).
- Međusobni uticaji polja (FDC007M001) — Definiše formule preračuna zavisnih polja na formi dokumenta (npr. cena, rabat, osnovica, PDV).

Slika 1. Zaglavlje modela dokumenta u režimu forme (GRID_FORM) — FDC001M001

Slika 2. Tab Osnovne finansijske stavke (FDC002) u FDC001M001

Slika 3. Tab Finansijske stavke (FDC004) u FDC001M001

### Procedura knjiženja robnih dokumenata (CDC006F003) i kontrola (CDC010D001)

1. Masovno knjiženje / rasknjižavanje (CDC006F003) — Unesite opseg datuma (DATEFROM / DATETO), O.J. (CENTR), tip dokumenta (DOC) i po potrebi broj dokumenta ili artikal. Pokrenite obradu (RESTART — rasknjižavanje/knjiženje ili UNPOST — rasknjižavanje naloga).
2. Pregled knjiženja po artiklima (CDC010D001) — Unesite opseg datuma i dokument, kliknite 1. Pretraži i proverite za svaku stavku artikla broj finansijskog naloga (FJRNNO_DSC), stranu knjiženja (SIDE), iznos u valuti i iznos u dinarima (AMHOME).

Slika 4. Procedura grupnog knjiženja robnih dokumenata u CDC006F003

---

## 7.2a Tumačenje i parsiranje modela dokumenta (FDC001 — IRN, INV, OG1, OG2, IZV_INT84)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.2a Tumačenje i parsiranje modela dokumenta (FDC001 — IRN, INV, OG1, OG2, IZV_INT84) | Obuhvat: `ALL,G5`*
Model formiranja dokumenta (FDC001M001) određuje kompletno ponašanje svakog dokumenta u Apollo G5: da li dokument ažurira zalihe, odakle vuče cenu i magacin, kako računa finansijske stavke i kako utiče na prethodne dokumente. Ova tema objašnjava strukturu FDC tabela, tačne PL/pgSQL funkcije koje parsiraju model i konkretne razlike između dokumenata IRN, INV, OG1, OG2 i IZV_INT84.

### 1. Arhitektura FDC tabela (FDC001–FDC007)

Tabela
 Tab u FDC001M001
 Uloga u formiranju dokumenta
 
 
 FDC001
 Zaglavlje + Parametri robnih stavki (p1/p2)
 Opšta pravila dokumenta (zalihe, lokacije, smer TRDIR1/2, rasknjižavanje, formule podrazumevanih vrednosti ST*, indikatori ručnog unosa SGN*, uslovi DSC3/DSC4 i procedure PROC–PROC3).
 
 
 FDC002
 Osnovne finansijske stavke (p4)
 Definiše svaku finansijsku stavku robnog reda (POSFIN, konto LACC, strana SIDE, uslov STIF, formule osnovice STAMBASE i iznosa STAMCURR) koja se upisuje u CDC010.
 
 
 FDC003
 Korisnički parametri (p3)
 Vrednosti na nivou celog dokumenta (tabela CDC011, npr. :CDC011.AMHOME.1 za zbirne troškove ili korekcije).
 
 
 FDC004
 Finansijske stavke (p5)
 Direktne i bezuslovne finansijske stavke na nivou dokumenta (bankovni računi, poziv na broj, dinamika plaćanja).
 
 
 FDC005
 Uticaj na prethodne (p6)
 Kako potvrda tekućeg dokumenta ažurira realizovanu količinu (QUANTR) i status (STATC) prethodnog dokumenta u lancu.
 
 
 FDC006
 Proširenje (p7)
 Veza tekućeg tipa dokumenta sa prethodnim po pozivu na broj na nivou organizacione jedinice (CENTR, DOC_P, strana DEBIT/CREDIT).
 
 
 FDC007
 Forma FDC007M001
 Međusobni uticaji polja na ekranu dokumenta (izračunavanje zavisnih polja u p_wx_cdc006m004p1.fdc007_func).

### 2. Izbor aktivne verzije modela po datumu (DTPATTERN)

Jedan par (DOC, DOCMODE) u tabeli FDC001 često ima više redova sa različitim datumima DTPATTERN (npr. 1999-12-31, 2005-12-31, 2014-12-31). Prilikom otvaranja ili knjiženja dokumenta sistem ne menja stare modele, već poziva funkciju p_wx_cdc006m004p1.dtpattern(xdtdoc, xdoc, xdocmode) (odnosno p_wx_cdc006m200p1.dtpattern za izvode) koja bira najnoviji red gde je DTPATTERN <= COALESCE(dtpru, dtdoc), a zatim učitava sva polja preko fs_lib2.ffdc001 / p_wx_cdc006m004p1.ffdc001.

### 3. Kako funkcioniše parser formula (func_and_proc.parse_sql)

Sve formule upisane u FDC001–FDC004 (npr. :DEFAULT.PRTN, :CDC006.CENTR_SRC, :STOCK.STCPRCALC, :FCM009.AMCURR.SLS, :CDC011.AMHOME.1) parsira centralna funkcija baze func_and_proc.parse_sql. Pozivaju je p_wx_cdc006m004p2.default_values i default_values_db (pri unosu robne stavke), func_and_proc.populate_cdc010_1 (pri generisanju finansijskih stavki u CDC010) i p_wx_cdc006m200p2.populate_fcm010_1 (kod bankovnih izvoda).

1. Prepoznavanje operanda (:PREFIKS.POLJE[.PODKLJUČ]) — Funkcija prolazi kroz ulazni izraz znak po znak i traži svaki operand koji počinje dvotačkom (:).
2. Navigacija kroz lanac dokumenata — Sufiks _P (npr. :CDC007_P.AMUNCURR) čita nadređeni dokument/stavku, sufiks _C podređeni, a ako prefiks nije alias tabele (npr. :P03.CDC007.AMUNCURR), parser hoda uz lanac prethodnih dokumenata dok ne pronađe dokument tipa P03.
3. Poziv specijalizovanog sub-parsera — Na osnovu aliasa prefiksa poziva se namenska funkcija u šemi func_and_proc koja vraća konkretnu vrednost za tekući dokument i stavku.
4. Evaluacija izraza (4 režima) — Za uslove STIF (where_condition=1) izvršava dinamički SELECT 1 WHERE <izraz> (vraća 1 ili 0); za složene matematičke formule sa zagradama izvršava SELECT <izraz>; za jednostavnu aritmetiku (+ - * /) računa direktno u PL/pgSQL; za jedan tekstualni operand vraća string direktno.

Prefiks u formuli
 Tabela
 Sub-parser u bazi
 Primer i značenje
 
 
 :CDC006 / :DOCHEAD
 CDC006
 func_and_proc.parse_cdc006_1
 :CDC006.CENTR_SRC (magacin sa zaglavlja), :CDC006.CURRATE (kurs)
 
 
 :CDC007 / :POS
 CDC007
 func_and_proc.parse_cdc007_1
 Polja tekuće robne stavke (količina, cena, rabat, šifra artikla)
 
 
 :CDC010 / :POSFIN
 CDC010
 func_and_proc.parse_cdc010_1
 Finansijska stavka po POSFIN (npr. SUM:CDC010.AMCURR.10 = zbir stavke 10 u valuti)
 
 
 :CDC011 / :DOCFIN
 CDC011
 func_and_proc.parse_cdc011_1
 :CDC011.AMHOME.1 (korisnički parametar dokumenta redni broj 1)
 
 
 :DEFAULT / :CCM005
 CCM005
 func_and_proc.parse_ccm005_1
 :DEFAULT.PRTN (sopstvena šifra partnera kompanije iz CCM005), :DEFAULT.CURR
 
 
 :STOCK / :LIN003
 LIN003
 func_and_proc.parse_lin003_1
 :STOCK.STCPR (tekuća cena zaliha iz LIN003), :STOCK.STCPRCALC (preračunata cena zaliha)
 
 
 :FCM009
 FCM009
 func_and_proc.parse_fcm009
 :FCM009.AMCURR.SLS (prodajna cena iz cenovnika: prvo partner+artikal, pa opšti cenovnik)
 
 
 :ITEM / :LIT002
 LIT002
 func_and_proc.parse_lit002_1
 Osobine artikla (tip, jedinica mere, poreska grupa)
 
 
 :PARTNER / :CCM001
 CCM001
 func_and_proc.parse_ccm001_1
 Osobine partnera i poreska oblast
 
 
 :TAX / :CSS005
 CSS005
 func_and_proc.parse_css005
 Aktivna poreska stopa po datumu i poreskim oblastima
 
 
 :IZVOD / :FCM028
 FCM028
 func_and_proc.parse_fcm028_1
 Podaci stavke bankovnog izvoda

### 4. Ključne kolone tabele FDC001 — kako čitati red modela

Kolona u FDC001
 Značenje
 
 
 SGNUPDSTOCK / SGNUPDLOC
 YES = dokument menja stanje zaliha u magacinu / na lokaciji; NO = ne menja zalihe (npr. čista faktura ili finansijski dokument).
 
 
 TRDIR1 / TRDIR2
 Smer promene količine za osnovnu (1) i formiranu (2) stavku: ADDIN (ulaz), SUBOUT (izlaz), storno ulaza/izlaza.
 
 
 MINTYPE
 Ponašanje kada zalihe idu u minus (YES dozvoljava/upozorava, NO blokira izlaz u minus).
 
 
 SGNUPDITEM
 Metod formiranja cene zaliha (npr. AVG = ponderisana prosečna cena).
 
 
 SGN*1 / ST*1 (npr. SGNAMCURR1 + STAMCURR1)
 SGN=YES znači da korisnik sme ručno da unese/menja polje; SGN=NO zaključava polje na vrednost iz formule ST*1 (cena STAMCURR1, zaliha STAMSTC1, nabavna STAMHOMEPUR1, partner STPRTN1, magacin STCENTR_POS1).
 
 
 STAMCURR / STAMDEB / STAMCRE
 Formule zbirnih iznosa na zaglavlju dokumenta (u valuti, dugovna strana, potražna strana), npr. SUM:CDC010.AMCURR.10 sabira sve stavke POSFIN=10.
 
 
 SGNBCKPOST / STAT19
 Dozvola rasknjižavanja dokumenta (p_wx_cdc006m004p1.posting_test_db).
 
 
 SGNCDC011 / STAT7
 Tip sastavnice (LIT006.TPCON, npr. BOMSLS prodajna ili proizvodna) za razvijanje sklopova.
 
 
 DSC3 / DSC4
 Dinamički SQL uslovi: DSC3 blokira knjiženje (vraća tekst greške), DSC4 upozorava pri unosu zaglavlja.
 
 
 PROC / PROC1 / PROC2 / PROC3
 Nazivi dodatnih PL/pgSQL procedura (kreiranje stavki, kopiranje, dodatna obrada pri knjiženju, izbor stavki).
 
 
 MAPPINGS_JSON
 Dodatna mapiranja formula u polja CDC007/CDC010 u JSON formatu (npr. CDC007:DSC3, EXPRESSION::LIT002.ITEM).

### 5. Uporedna analiza konkretnih dokumenata: IRN, INV, OG1, OG2 i IZV_INT84

Sledeća tabela pokazuje kako se pet stvarnih tipova dokumenata iz FDC001 razlikuje po najnovijem važećem modelu (DTPATTERN) i zašto se u aplikaciji ponašaju potpuno drugačije:

Dokument / Proces
 Naziv i nalog (CDC001)
 Zalihe (SGNUPDSTOCK / TRDIR1 / MINTYPE)
 Cena i stavke (SGNAMCURR1 / STAMCURR1 / STAMSTC1)
 Zbir zaglavlja (STAMCURR / STAMDEB) i specifičnosti
 
 
 IRN / IRN (DTPATTERN 2014-12-31)
 IZLAZNI RAČUN / FAKTURA (doctyp=L, fjrn=IFA)
 NO / SUBOUT / YES (ne skida magacin — samo fakturisanje)
 SGNAMCURR1=YES, STAMCURR1=:FCM009.AMCURR.SLS (vuče prodajnu cenu iz cenovnika uz dozvolu izmene), STAMSTC1=:STOCK.STCPR
 SUM:CDC010.AMCURR.10 i SUM:CDC010.AMHOME.10 (sabira POSFIN=10); SGNBCKPOST=YES, SGNPRTN1=NO, SGNCENTR1=NO, STAT8=YES.
 
 
 INV / INV (DTPATTERN 2014-12-31)
 INVESTICIJE (doctyp=L, fjrn=IMAG_2)
 YES / SUBOUT / NO (SKIDA zalihe iz magacina i ne dozvoljava minus)
 SGNAMCURR1=NO (zaključana cena!), STAMCURR1=:STOCK.STCPRCALC, STAMSTC1=:STOCK.STCPRCALC (obračunska cena zaliha iz LIN003)
 STAMCURR/STAMDEB prazni (magacinski izlaz po ceni zaliha); SGNCDC009=NO, SGNALOC1=YES, SGNBCKPOST=YES.
 
 
 OG1 / OG1 (DTPATTERN 2014-12-31)
 Obračun grejanja — Fizička lica (doctyp=L, fjrn=IFA)
 NO / SUBOUT / YES (ne menja magacin)
 SGNAMCURR1=YES, STAMCURR1=prazno (cena se ne čita iz FCM009.SLS nego iz obračuna grejanja), STAMSTC1=:STOCK.STCPR
 SUM:CDC010.AMCURR.10 i SUM:CDC010.AMHOME.10; SGNBCKPOST=YES, STAT8=NO.
 
 
 OG2 / OG2 (DTPATTERN 2014-12-31)
 Faktura grejanja — Pravna lica (doctyp=L, fjrn=IFA)
 NO / SUBOUT / YES (ne menja magacin)
 SGNAMCURR1=YES, STAMCURR1=prazno, STPRTN1=:DEFAULT.PRTN (zaključan SGNPRTN1=NO), STCENTR_POS1=:CDC006.CENTR_SRC (SGNCENTR1=NO)
 SUM:CDC010.AMCURR.10 i SUM:CDC010.AMHOME.10; SGNBCKPOST=YES, STAT8=YES (kopiranje stavki po CDC007).
 
 
 IZV_INT84 / FIN (DTPATTERN 2017-12-31)
 Izvod Banke Intesa rn. 84 (finansijski izvod, CDC006M200)
 NO / SUBOUT / YES (finansijski izvod, ne menja magacin)
 SGNQUANT1=NO (bez ručne količine), STAMCURR1=prazno; knjiženje vrši p_wx_cdc006m200p2.populate_fcm010_1
 SUM:CDC010.AMCURR.9 i SUM:CDC010.AMHOME.9 (sabira POSFIN=9 umesto 10!); SGNBCKPOST=NO (rasknjižava se kroz CDC006M200).

### 5a. Stvarne FDC002 šeme knjiženja po POSFIN stavkama (primeri iz baze)

U tabeli FDC002 (tab Osnovne finansijske stavke) definišu se konkretni redovi knjiženja (POSFIN) za svaku robnu stavku. Posebna pravila u koloni Konto (LACC) su: (a) S0, S03, S04, S06, S07, S08, S21, S33 sa stranom BD/BC su pomoćni obračunski redovi (služe za međuzbir rabata i poreske osnovice i ne ulaze u glavnu knjigu); (b) prazno polje LACC (NULL) znači da sistem automatski povlači konto zaliha artikla iz LIN003 / LIN001M001; (c) dinamički izraz poput :LIT002.LACC2 ili :CDC007.STAT2 čita konto sa samog artikla ili stavke dokumenta.

Dokument / Proces
 Ključni POSFIN redovi (SIDE / LACC)
 Uslov (STIF) i formula iznosa (STAMCURR)
 
 
 IF4 / S2 (Izlazna / zbirna faktura)
 POSFIN 1 (D, S06), POSFIN 2–3 (BD, S04/S03 rabati), POSFIN 4 (D, S07 neto osnovica), POSFIN 6 (C, 470000 / 4710 PDV)
 POSFIN 1: :CDC007.AMUNCURR*:CDC007.QUANT; POSFIN 4: :POSFIN.AMCURR.1 - :POSFIN.AMCURR.2 - :POSFIN.AMCURR.3; POSFIN 6: po :LIT002.TAXGRP množi osnovicu sa (:CSS005.PRC.0010/100).
 
 
 UF1 / FIN (Ulazna faktura sa prijemnicom)
 POSFIN 1 (C, S06), POSFIN 2–3 (BC, S03/S04 popusti), POSFIN 4 (D, S07 neto), POSFIN 5 (D, LACC=prazno -> konto zaliha)
 Kada je :LIT002.STATC='YES' (vodi zalihe), POSFIN 5 duguje konto zaliha iz LIN003/LIN001M001 uvećan za srazmerni zavisni trošak.
 
 
 I02 / I01 (Međumagacinski prenos)
 POSFIN 1 (C, LACC=prazno) i POSFIN 1 (D, LACC=prazno)
 STAMCURR = :CDC007.AMSTCHOME * :CDC007.QUANT — potražuje konto zaliha otpremnog magacina (CENTR_SRC), a duguje konto zaliha prijemnog magacina (CENTR_DEST).
 
 
 INV / INV (Investicije iz magacina)
 POSFIN 1 (C, LACC=prazno) -> POSFIN 2 (D, LACC=027310)
 POSFIN 1 razdužuje konto zaliha magacina po :CDC007.AMSTCHOME*:CDC007.QUANT, a POSFIN 2 zadužuje konto investicija u toku 027310 (:POSFIN.AMHOME.1).
 
 
 AD / FIN (Rashodovanje osnovnog sredstva)
 POSFIN 1 (D, :LIT002.LACC3), POSFIN 2 (C, :LIT002.LACC2), POSFIN 3 (D, 57010)
 Zatvara ispravku vrednosti (:LIT002.LACC3) i nabavnu vrednost (:LIT002.LACC2), a neotpisanu razliku (:CDC010.AMCURR.2-:CDC010.AMCURR.1) knjiži na trošak rashoda 57010.
 
 
 OSR1 / OSR1 (Podela osnovnog sredstva)
 POSFIN 1 (D, :LIT002.LACC2), POSFIN 3 (D, S0), POSFIN 4 (C, :LIT002.LACC3)
 Preknjižava srazmerni deo nabavne vrednosti i akumulirane amortizacije sa izvornog na podeljena osnovna sredstva.
 
 
 JE / FIN i KR / FIN (Nalog GK i Kursne razlike)
 POSFIN 1 (D, :CDC007.STAT2) i POSFIN 1 (C, :CDC007.STAT2)
 Konto se čita direktno iz polja stavke (:CDC007.STAT2): kada je AMDEBC!=0 knjiži Duguje, a kada je AMCREC!=0 knjiži Potražuje.

### 6. Kako dijagnostikovati grešku u formiranju dokumenta

1. Proverite koji je red iz FDC001 aktivan za datum dokumenta (najveći DTPATTERN <= DTDOC za taj DOC i DOCMODE).
2. Proverite u FDC001M001 da li SGNUPDSTOCK, TRDIR1 i MINTYPE odgovaraju očekivanom efektu na magacin (npr. INV skida zalihe, IRN/OG1/OG2 ne skidaju).
3. Ako cena ili konto ostaju prazni, proverite formule STAMCURR1 / STAMSTC1 u FDC001 i uslove STIF / LACC u FDC002 (tab Osnovne finansijske stavke) — upravo njih evaluira func_and_proc.parse_sql tokom func_and_proc.populate_cdc010_1.
4. Za bankovne izvode (IZV_*) proverite i CDC001 (povezani finansijski nalog FJRN, npr. IZVN_INT*) i pravila u CDC006M200.

Slika 1. Tab Parametri robnih stavki (FDC001) i formule ST* / SGN* u FDC001M001

Slika 2. Tab Korisnički parametri (FDC003) u formi FDC001M001

---

## 7.3 Bankovni izvodi (CDC006M200) i elektronska plaćanja (FCM030M004)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.3 Bankovni izvodi (CDC006M200) i elektronska plaćanja (FCM030M004) | Obuhvat: `ALL,G5`*
Knjiženje dinarskih i deviznih bankovnih izvoda vrši se u formi CDC006M200 (pregled svih izvoda je u FCM028D001), dok se kreiranje i eksport elektronskih naloga za plaćanje (virmana) sprovodi u formi FCM030M004.

### Unos i knjiženje bankovnog izvoda (CDC006M200)

1. Iz menija Finansije -> Izvodi izaberite odgovarajući tip izvoda (npr. IZV dinarski, IZVDEV / IZV840 devizni — otvara se CDC006M200).
2. U zaglavlju (wx_cdc006m200p1) proverite žiro račun (ACC, LOV css009_005), datum, broj izvoda i kurs (CURRATE za devizne izvode). Za automatski unos uvezite fajl izvoda banke (ELBA, Raiffeisen, Intesa, NBS i dr.).
3. Na stavkama izvoda (wx_cdc006m200p3) dodelite konto (STAT1, LOV fcm003_004) i partnera. U podbloku Dokumenti veze kliknite Povezivanje sa više stavki da odmah zatvorite odgovarajuće otvorene fakture.
4. Proverite zbir Duguje (AMDEB) i Potražuje (AMCRE), pa pokrenite Knjiženje (POSTING — odnosno posebno Knjiž. kupci / Knjiž. dobavljači po procesu).
5. Vraćanje izvoda u neknjiženo stanje (UNPOST) dozvoljeno je samo dok je finansijski nalog otvoren ili aktivan (APL:FCM004) i izvan zabranjenog perioda (APL:CDC026).

Slika 1. Unos stavki bankovnog izvoda u CDC006M200

Slika 2. Tab Dokumenti veze (povezivanje stavke izvoda sa otvorenim fakturama) u CDC006M200

### Elektronska plaćanja i nalozi za prenos (FCM030M004 / FCM030M005)

1. Otvorite formu FCM030M004 (Nalozi za prenos) — dostupnu i za dobavljače i za isplate zarada.
2. Filtrirajte po partneru (PRTN), kontu dobavljača (LACC), datumu dospeća (DATEFROM/DATETO), žiro računu (ACC) i statusu (STAT1: KREIRAN, ZA EKSPORT, EKSPORTOVAN).
3. Prebacite odobrene naloge iz statusa KREIRAN u status ZA EKSPORT, a zatim pokrenite Preuzmi eksport (EXPORT_DL) za generisanje fajla za e-banking ili Štampa Virmana (STAMPA4).
4. Pregled svih naloga za plaćanje po statusima dostupan je i u formi FCM030M005.

Slika 3. Upravljanje elektronskim nalozima za prenos (tabelarni prikaz) u FCM030M004

Slika 4. Detaljni prikaz naloga za prenos u režimu forme (GRID_FORM) — FCM030M004

---

## 7.3a Pregled izvoda (FCM028D001), Plaćanja po stavkama (FCM010D002) i Ručni virmani (FCM030P001)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.3a Pregled izvoda (FCM028D001), Plaćanja po stavkama (FCM010D002) i Ručni virmani (FCM030P001) | Obuhvat: `ALL,G5`*
Za kontrolu i naknadne korekcije već unetih bankovnih izvoda, pregled dospelih obaveza bez kreiranog naloga i štampu pojedinačnih ručnih virmana koriste se forme FCM028D001, FCM010D002 i FCM030P001.

### 1. Pregled i korekcija stavki izvoda (FCM028D001)

1. Otvorite Finansije -> Izvodi -> Pregled izvoda (FCM028D001).
2. U gornjem bloku zadajte filter po partneru, broju izvoda, žiro računu, periodu ili iznosu i pritisnite F8.
3. Nad pronađenom stavkom izvoda u donjem bloku moguće je izvršiti razvezivanje ili povezivanje sa drugim dokumentom, storniranje stavke ili preknjižavanje uplate na drugog kupca.

Slika 1. Pretraga i naknadna obrada stavki izvoda u FCM028D001

### 2. Plaćanja po finansijskim stavkama (FCM010D002)

1. Otvorite Finansije -> Elektronska plaćanja -> Plaćanja po finansijskim stavkama (FCM010D002).
2. Izaberite status stavki: Sa nalogom (već kreiran nalog za plaćanje), Bez naloga (dospela dugovanja bez naloga), Otvorene, Zatvorene ili Sve.
3. Unesite opseg datuma dospeća, partnera ili konto dobavljača i generišite naloge za prenos za izabrane stavke.

[Slika 2. Pregled dospelih obaveza i kreiranje plaćanja u FCM010D002 | Forma: FCM010D002 | Slika za dopunu: G5_FCM010D002_placanja_stavke.png]

### 3. Štampanje ručnih virmana (FCM030P001)

Kroz Finansije -> Elektronska plaćanja -> Ostali nalozi za plaćanje -> Štampanje ručnih virmana (FCM030P001) unose se podaci pojedinačnog naloga za prenos, broj kopija i pokreće se štampa obrasca.

[Slika 3. Unos i štampanje ručnih virmana u formi FCM030P001 | Forma: FCM030P001 | Slika za dopunu: G5_FCM030P001_rucni_virmani.png]

---

## 7.4 Otvorene stavke, zatvaranje (FCM012M001) i upit u GK (FCM012D003)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.4 Otvorene stavke, zatvaranje (FCM012M001) i upit u GK (FCM012D003) | Obuhvat: `ALL,G5`*
Praćenje otvorenih potraživanja kupaca i obaveza prema dobavljačima, naknadno povezivanje uplata sa fakturama i analiza kartica partnera vrše se u formama FCM012M001, FCM029M001 i FCM012D003.

### Ručno i grupno zatvaranje otvorenih stavki (FCM012M001)

1. Otvorite formu FCM012M001 (Zatvaranje finansijskih stavki).
2. Zadajte opseg partnera (FROMPRTN / TOPRTN), opseg konta (FROMLACC / TOLACC) i datum preseka (TODATE), pa pokrenite pretragu (START).
3. Za ručno povezivanje u stablu stavki: levim klikom izaberite uplatu (crvena stavka) -> desni klik Uzmi, zatim levim klikom fakturu (zelena stavka) -> desni klik Spusti.
4. Kod delimične uplate ili preplate sistem automatski deli stavku (SPLIT) na zatvoreni deo i otvoreni ostatak ili avans. Za poništavanje veze koristite desni klik -> Prekini.

Slika 1. Zatvaranje otvorenih stavki partnera u FCM012M001

### Uparivanje dokumenata (FCM029M001) i Upit u glavnu knjigu (FCM012D003)

- Povezivanje - uparivanje dokumenata (FCM029M001) — Omogućava pretragu otvorenih stavki po tipu/broju dokumenta, tipu/broju naloga, datumu i rasponu sume, čekiranje više stavki (CHKBOX_SELECT) i proveru konačne sume uparivanja (SUM_FINAL).
- Upit u glavnu knjigu (FCM012D003) — Interaktivna analitička kartica kupca, dobavljača ili konta sa kolonama Datum, Duguje (AMDEBC), Potražuje (AMCREC), Otvoreno (AMNTH_OPENED), status zatvorenosti, eksterni broj dokumenta, poziv na broj i stavka veze.

Slika 2. Analitička kartica i otvoreni iznosi u formi FCM012D003

---

## 7.5 Glavna knjiga, bilansi, raspodela troškova i prenos stanja
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.5 Glavna knjiga, bilansi, raspodela troškova i prenos stanja | Obuhvat: `ALL,G5`*
Završne računovodstvene operacije, zvanični izveštaji glavne knjige, finansijski bilansi i otvaranje početnog stanja nove fiskalne godine obavljaju se kroz sledeće FCM forme.

### Pregled formi za izveštavanje i zatvaranje godine

Forma
 Naziv
 Namena i ključni parametri
 
 
 FCM010R001
 Izveštaji glavne knjige
 Pokretanje bruto bilansa, dnevnika, analitičkih i sintetičkih kartica sa do 6 nivoa grupisanja (G_1–G_6) i opsegom konta (P_9–P_10). Kod sumarnog valutnog prikaza obavezno je grupisanje ili filtriranje po valuti (APL:FCM087).
 
 
 FCM019M001
 Definicije bilansa
 Definisanje strukture Bilansa stanja, Bilansa uspeha i poreskih obrazaca: redni brojevi, opisi pozicija i formule sabiranja konta (F1–F4).
 
 
 FCM020M001
 Prikaz i štampa bilansa
 Generisanje bilansa za period (DT_FROM / DT_TO), kopiranje prethodne godine (PASTE_PS), štampa i izvoz u XML format (EXPORT_XML).
 
 
 FCM043M002
 Ključ raspodele troška
 Definisanje procenata raspodele indirektnih troškova po mestima troška (organizacionim jedinicama).
 
 
 FCM000U001
 Prenos finansijskog stanja
 Godišnje zatvaranje i otvaranje početnog stanja glavne knjige i otvorenih stavki (OP_TYPE, STARTDT, tip naloga početnog stanja FJRN -> Start_Zatvaranje / Otvaranje_stanja; potvrda ALR:OP5).

Slika 1. Parametri izveštaja glavne knjige u formi FCM010R001

Slika 2. Generisanje i XML eksport bilansa u formi FCM020M001

### PDV evidencija (KIF / KPR)

Knjiga primljenih računa (KPR) i Knjiga izdatih računa (KIF) generišu se iz izveštaja PDV u okviru Glavne knjige. Parametar Finalna verzija (DA/NE) zaključava već izlistane ulazne fakture kako se ne bi ponovo pojavile u narednom poreskom periodu.

---

## 7.5a Upit u glavnu knjigu (FCM012D003) i Saldo računa mesečni (FCM012D005 / FCM012D010)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.5a Upit u glavnu knjigu (FCM012D003) i Saldo računa mesečni (FCM012D005 / FCM012D010) | Obuhvat: `ALL,G5`*
Brza kontrola prometa i salda na kontima glavne knjige u Apollo G5 obavlja se kroz interaktivne preglede bez potrebe za pokretanjem štampe: Upit u glavnu knjigu (FCM012D003), Saldo računa - mesečni (FCM012D005), GK - Sažetak po kontima (FCM012D004) i Bruto bilans po sintetičkom računu (FCM012D010).

### Upit u glavnu knjigu (FCM012D003)

1. Iz stabla menija otvorite Finansije -> Glavna knjiga -> Upit u glavnu knjigu (FCM012D003).
2. Po potrebi u polju Izveštaj (F9) izaberite podskup konta (npr. DOBAVLJACI za dobavljačka konta, KONTAKUPCI za kupce) ili ostavite prazno za sva konta.
3. U polju Grupa 1 izaberite kriterijum grupisanja (npr. Partner ili Konto), unesite šifru partnera/konta (F9 za LOV) i pokrenite pretragu (F8).
4. Za otvaranje izvornog dokumenta direktno sa pronađene stavke izaberite red u tabeli i pokrenite akciju Prikaz tekućeg dokumenta iz kontekstnog/akcionog menija.

Slika 1. Interaktivni upit u glavnu knjigu u Apollo G5 (FCM012D003)

### Saldo računa — mesečni (FCM012D005), Sažetak po kontima (FCM012D004) i Bruto bilans (FCM012D010)

1. Za pregled mesečnih promena otvorite Finansije -> Glavna knjiga -> Saldo računa - mesečni (FCM012D005), unesite mesto troška (O.J.) i konto u prostom filteru i pritisnite F8.
2. Za zbirni pregled po kontima ili sintetičkim računima otvorite GK - Sažetak po kontima (FCM012D004) ili Bruto bilans po sintetičkom računu (FCM012D010).
3. Rezultate možete jednim klikom izvesti u Excel (ikonica Excel na paleti alata tabele) ili analizirati kroz ugrađeni Pivot prikaz.

[Slika 2. Pregled mesečnog salda računa po O.J. i kontima u FCM012D005 | Forma: FCM012D005 | Slika za dopunu: G5_FCM012D005_saldo_mesecni.png]

[Slika 3. Sažetak glavne knjige po kontima u formi FCM012D004 | Forma: FCM012D004 | Slika za dopunu: G5_FCM012D004_sazetak_konta.png]

[Slika 4. Bruto bilans po sintetičkom računu u formi FCM012D010 | Forma: FCM012D010 | Slika za dopunu: G5_FCM012D010_bruto_bilans.png]

---

## 7.5b Ručni nalozi glavne knjige (JE) — unos, pregled, storniranje i Excel import
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.5b Ručni nalozi glavne knjige (JE) — unos, pregled, storniranje i Excel import | Obuhvat: `ALL,G5`*
Ručna knjiženja u glavnoj knjizi (korekcije, obračuni, amortizacija, kompenzacije, razgraničenja i kursne razlike) unose se kao opšti nalozi glavne knjige tipa JE kroz standardne G5 forme CDC006M004 i CDC007D002.

### 1. Unos novog naloga JE (CDC006M004)

1. Otvorite Finansije -> Glavna knjiga -> Glavna knjiga - <O.J.> -> Unos naloga - JE (otvara se CDC006M004).
2. U zaglavlju unesite Datum GK (polja Dokument i Za O.J. popunjavaju se automatski), po potrebi izaberite Valutu (F9) i Kurs valute, pa snimite zaglavlje (F10).
3. U donjem bloku stavki unesite mesto troška (O.J.), konto (F9), partnera (kada konto zahteva analitiku), opis stavke i iznos na dugovnoj ili potražnoj strani.
4. Proverite da je zbir Duguje jednak zbiru Potražuje (ravnoteža naloga), snimite stavke (F10) i kliknite dugme Potvrda kako bi nalog bio spreman za knjiženje u FCM008M004.

Slika 1. Unos ručnog naloga glavne knjige (JE) u formi CDC006M004

### 2. Pregled i izmena naloga JE (CDC007D002)

1. Otvorite Finansije -> Glavna knjiga -> Glavna knjiga - <O.J.> -> Pregled JE (forma CDC007D002).
2. Unesite broj dokumenta (ili datum/partnera) i kliknite 1. Pretraži.
3. Selektujte željeni red i kliknite 4. Pregled/ažur. da otvorite dokument u CDC006M004.
4. Za izmene na potvrđenom (neknjiženom) nalogu prvo vratite potvrdu, izmenite stavke, snimite (F10) i ponovo potvrdite nalog.

Slika 2. Pretraga i otvaranje postojećih naloga JE u CDC007D002

### 3. Storniranje naloga JE (CDC007D002)

1. Otvorite Finansije -> Glavna knjiga -> Glavna knjiga - <O.J.> -> Storniranje - JE (forma CDC007D002).
2. Pronađite dokument unosom broja dokumenta ili datuma i klikom na 1. Pretraži.
3. Selektujte nalog i kliknite Storno 1, u dijalogu unesite Datum GK storno naloga i potvrdite sa OK.
4. Sistem generiše storno dokument sa suprotnim predznakom; završni korak je knjiženje novog naloga u FCM008M004.

Slika 3. Storniranje naloga glavne knjige (JE) u CDC007D002

### 4. Import stavki u nalog JE iz Excel fajla

1. Otvorite Unos naloga - JE (CDC006M004), popunite i snimite zaglavlje (Datum GK, Valuta, Kurs).
2. Pozicionirajte se u donji blok stavki i pokrenite opciju importa iz Excel/CSV fajla sa palete alata bloka (kolone fajla moraju odgovarati rasporedu kolona: O.J., Konto, Partner, Duguje, Potražuje, Opis).
3. Nakon učitavanja proverite ravnotežu (Duguje = Potražuje), snimite (F10) i potvrdite dokument.

---

## 7.5c Knjiženje naloga (FCM008M004 / FCM008M005) i izveštaji GK (FCM010R001 / FCM016M001)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.5c Knjiženje naloga (FCM008M004 / FCM008M005) i izveštaji GK (FCM010R001 / FCM016M001) | Obuhvat: `ALL,G5`*
Potvrđeni dokumenti (JE, fakture, izvodi, amortizacija, magacinski dokumenti) postaju deo glavne knjige tek kada se njihov finansijski nalog proknjiži kroz FCM008M004 ili FCM008M005. Zvanični sintetički i analitički izveštaji glavne knjige definišu se u FCM016M001 i pokreću kroz FCM010R001.

### Knjiženje finansijskih naloga (FCM008M004 / FCM008M005)

1. Otvorite Finansije -> Finansijski nalog -> Pregled svih naloga za knjiženje (FCM008M004) ili Knjiženje i pregled finansijskih naloga (FCM008M005).
2. Pronađite nalog preko prostog filtera (Broj naloga, Vrsta naloga, O.J. ili Status) i pritisnite F8.
3. Proverite da su iznosi Duguje i Potražuje jednaki i da svi dokumenti u tabu Dokumenta imaju status Ispravan (Correct).
4. Kliknite na dugme Knjiženje naloga — status naloga prelazi u Knjižen (Posted).
5. Ako dugme Knjiženje naloga nije aktivno, proverite da li nalog najpre treba zatvoriti (Zatvaranje naloga) ili da li sadrži dokument u statusu Neispravan (APL:00005).

[Slika 1. Knjiženje i pregled finansijskih naloga u formi FCM008M005 | Forma: FCM008M005 | Slika za dopunu: G5_FCM008M005_knjizenje_naloga.png]

### Pokretanje izveštaja glavne knjige (FCM010R001) i definicije izveštaja (FCM016M001)

1. Otvorite Finansije -> Glavna knjiga -> Izveštaji -> Opšti izveštaji (FCM010R001).
2. Popunite obavezna polja označena zvezdicom (*) — period (Datum od / Datum do), opseg konta (F9 za LOV) i nivoe grupisanja (npr. po sintetičkom računu, partneru ili O.J.).
3. Kliknite ikonicu štampača u gornjoj traci za pokretanje izveštaja (PDF / Excel).
4. Za prilagođavanje strukture sintetičkih i robnih izveštaja koristi se forma Definicije izveštaja (FCM016M001).

[Slika 2. Definisanje strukture izveštaja glavne knjige u FCM016M001 | Forma: FCM016M001 | Slika za dopunu: G5_FCM016M001_definicije_izvestaja.png]

---

## 7.5d Kursne razlike (KR / KRZAT), Definicije bilansa (FCM019M001), Likvidnost i Konsolidacija
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.5d Kursne razlike (KR / KRZAT), Definicije bilansa (FCM019M001), Likvidnost i Konsolidacija | Obuhvat: `ALL,G5`*
Napredne finansijske funkcije glavne knjige obuhvataju obračun kursnih razlika po otvorenim i zatvorenim deviznim stavkama, definisanje formula finansijskih bilansa, praćenje novčanog toka (likvidnosti) i konsolidovano izveštavanje na nivou više kompanija.

### 1. Obračun kursnih razlika (KR i KRZAT)

1. Kursne razlike — otvorene stavke (KR) — Otvorite Finansije -> Glavna knjiga -> <O.J.> -> Kursne razlike -> Kursne razlike - otvorene stavke (CDC006M004, code1=KR) za obračun nerealizovanih kursnih razlika na dan bilansa prema srednjem kursu iz CSS011M001.
2. Kursne razlike — zatvorene stavke (KRZAT) — Za realizovane kursne razlike po zatvorenim deviznim fakturama i uplatama koristite stavku Kursne razlike zatvorene stavke (code1=KRZAT).

Slika 1. Obračun kursnih razlika po otvorenim stavkama (KR) u CDC006M004

### 2. Definicije bilansa (FCM019M001)

Forma FCM019M001 sastoji se od zaglavlja (šifra i naziv bilansa) i donjeg bloka koji radi poput tabele sa rednim brojevima pozicija (AOP), redosledom sortiranja, opisima i do 10 kolona formula (A–J) koje sabiraju opsege konta ili druge pozicije bilansa.

Slika 2. Definisanje pozicija i formula finansijskih bilansa u FCM019M001

### 3. Likvidnost — tok novca (FCM016R001) i Konsolidovani izveštaji (FCM010R011)

- Prikaz toka novca (FCM016R001) — U Finansije -> Likvidnost -> Prikaz unosi se vremenski period, referentni datum (vertikalna linija na dijagramu), opseg dana i definicija dijagrama (FCM016M001, code1=CF) za analizu očekivanih priliva i odliva.
- Konsolidovani izveštaji (FCM010R011 / FCM026M001) — U Finansije -> Konsolidovani izveštaji omogućavaju zbirno izveštavanje po do 6 nivoa analitika glavne knjige (konto, O.J., partner, valuta, dokument) preko povezanih kompanija.

[Slika 3. Parametri prikaza dijagrama toka novca i likvidnosti u FCM016R001 | Forma: FCM016R001 | Slika za dopunu: G5_FCM016R001_likvidnost.png]

[Slika 4. Parametri konsolidovanih izveštaja glavne knjige u FCM010R011 | Forma: FCM010R011 | Slika za dopunu: G5_FCM010R011_konsolidovani.png]

---

## 7.6 Osnovna sredstva i obračun amortizacije (FAS001M001)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6 Osnovna sredstva i obračun amortizacije (FAS001M001) | Obuhvat: `ALL,G5`*
Osnovna sredstva se u Apollo G5 vode u šifarniku artikala sa posebnim režimom (LIT002M001, code1=F / AM), dok se konta osnovnih sredstava u pripremi, amortizacione grupe, konta troškova i sam obračun amortizacije vode u LIN007M001 i FAS formama.

### Podešavanja pre obračuna amortizacije

1. Konta OS u pripremi (LIN007M001) — Definišite podrazumevani konto za svaku kombinaciju organizacione jedinice (CENTR) i tipa osnovnog sredstva (ITTYPE1).
2. Amortizacione grupe (FAS004M001) — Unesite amortizacione grupe i podgrupe (GRP), vek trajanja (NO1), godišnju stopu amortizacije (PRC), rezidualnu vrednost (NO2) i metod obračuna (STAT3).
3. Veza konta troškova amortizacije (FAS006M001) — Povežite konto ispravke nabavne vrednosti (LACC1) sa pripadajućim kontom troška amortizacije (LACC2).
4. Karton osnovnog sredstva (LIT002M001, mod F) — Otvorite osnovno sredstvo, dodelite odgovornu O.J. i amortizacionu grupu. Promena O.J. nije dozvoljena za rashodovano sredstvo (APL:LIT3).

### Obračun osnovnih sredstava i amortizacije (FAS001M001)

1. Otvorite formu FAS001M001 (Obračun osnovnih sredstava).
2. U bloku parametara (wx_fas001m001p2) unesite Datum obračuna (STARTDT), Akciju/događaj (EVENT — nabavka/aktiviranje, amortizacija, revalorizacija, rashod), tip amortizacije (fiskalni/računovodstveni), klasu OS (STATB) i po potrebi grupu (AM_GROUP2, LOV fas004_001).
3. Kliknite Start (BUT_EVENT) za pokretanje obračuna i proverite izračunate stavke po osnovnim sredstvima (ITEM).
4. Proknjižite obračun u glavnu knjigu. Važna ograničenja: datum novog događaja ne može biti manji od poslednjeg (APL:FAS011), a otvaranje ili brisanje dozvoljeno je isključivo za poslednji evidentirani događaj (APL:FAS012 / APL:FAS016).

Slika 1. Obračun i knjiženje amortizacije osnovnih sredstava u FAS001M001

---

## 7.6a Osnovna sredstva — unos novog sredstva i aktivacija (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6a Osnovna sredstva — unos novog sredstva i aktivacija (HMC) | Obuhvat: `ALL,G5`*
1. Dodavanje novog osnovnog sredstva u sistem

Da dodate novo osnovno sredstvo otvorite formu ODRŽAVANJE - REGISTAR OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> ODRŽAVANJE - REGISTAR OSNOVNIH SREDSTAVA )

[Otvaranje forme Održavanje - registar osnovnih sredstava]

Kada se otvori forma kliknite + (Add Row) za dodavanje novog osnovnog sredstva, a zatim dupli klik na novi red, kako biste dobili pregledniji prikaz polja.

[Dodavanje novog osnovnog sredstva]

Nakon duplog klika otvara se detaljni prikaz osnovnog sredstva.

[Označena su polja koja je potrebno da popunite]

Kada popunite sva potrebna polja kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme.

*** Nakon što zapamtite osnovno sredstvo, ono će automatski dobiti šifru. ***

2. Aktivacija novog osnovnog sredstva

Da aktivirate novo osvno sredstavo otvorite formu OBRAČUN OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> OBRAČUN OSNOVNIH SREDSTAVA )

[Otvaranje forme pomoću koje se aktivira novo osnovno sredstvo]

Da aktivirate novo osnovno sredstvo prvo ga pronađite pomoću šifre (šifra iz prethodnog koraka).

Zatim kreirajte novi red koji će predstavljati podatak kada je osnovno sredstvo nabaljeno i po kojoj vrednosti, kao i koja vrsta amortizacionog metoda će biti korišćena.

Nakon popunjavanja podataka snimite izmene (F10 na tastaturi).

[Aktivacija osnovnog sredstva]

---

## 7.6b Amortizacija — obračun i knjiženje (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6b Amortizacija — obračun i knjiženje (HMC) | Obuhvat: `ALL,G5`*
Da obračunate stopu i vrstu amortizacije otvorite formu OBRAČUN OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> OBRAČUN OSNOVNIH SREDSTAVA )

[Pridruživanje amortizacije osnovnom sredstvu]

Kada se otvori forma unesite šifru proizvoda kome želite da obračunate amortizaciju i osvežite podatke.

[Pokretanje akcije za dodavanje amortizacije za određeni datum]

Na sredini odaberite:

Tip obračuna - Računovodstveni

Datum obračuna - Datum koji želite (npr. 28.02.2022)

Akcija - Amortizacija

Kliknite dugme Start.

[Pitanje prilikom pokretanja akcije]

Nakon potvrdnog odvora, pojaviće se novi red koji se odnosi na obračunavanje amortizacije.

[Amortizacija - dodat novi red]

Da proknjižite amortizaciju izmenite akciju:

Akcija - Kreiranje naloga amortizacije - 1 nalog

Kliknite dugme Start.

[Pitanje prilikom pokretanja akcije za kreiranje naloga za amortizaciju]

Nakon potrvrdnog odgovora biće kreiran nalog.

[Obeležena polja su potvrda da je nalog kreiran]

Obeležena polja su potvrda da je nalog kreiran.

Takođe možete otvoriti formu za PREGLED SVIH NALOGA ZA KNJIŽENJE i pomoću označenih polja pretražite novokreirani dokument.

---

## 7.6c Amortizacija — izveštaj pregled osnovnih sredstava (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6c Amortizacija — izveštaj pregled osnovnih sredstava (HMC) | Obuhvat: `ALL,G5`*
Da pokrenete izveštaj za pregled osvnih sredstava otvorite formu OBRAČUN OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> OBRAČUN OSNOVNIH SREDSTAVA )

[Otvaranje forme pomoću koje se pokreće izveštaj]

Za pregled osvnih sredstava kliknite na ikonicu za pokretanje izveštaja.

[Ikonica za pokretanje izveštaja]

Od ponuđenih izveštaja odaberite onaj sa šifrom JFAS00100801 - LISTA OSNOVNIH SREDSTAVA PO O.J., NEKRETNINA, POSTROJENJA, OPREME I BIOLOŠKIH SREDSTAVA.

Kliknite na dugme Pokreni izveštaj.

[Pokretanje izveštaja za prikaz osnovnih sredstava]

Izveštaj će biti prikazan u novom tab-u browser-a.

[Prikaz izveštaja]

---

## 7.6d Amortizacija — izveštaj obračuna amortizacije (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6d Amortizacija — izveštaj obračuna amortizacije (HMC) | Obuhvat: `ALL,G5`*
Da pokrenete izveštaj za obračuna amortizacije osvnih sredstava otvorite formu OBRAČUN OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> OBRAČUN OSNOVNIH SREDSTAVA )

[Otvaranje forme pomoću koje se pokreće izveštaj]

Za pregled obračuna amortizacije osvnih sredstava kliknite na ikonicu za pokretanje izveštaja.

[Ikonica za pokretanje izveštaja]

Od ponuđenih izveštaja odaberite onaj sa šifrom JFAS00100400 - OBRAČUN AMORTIZACIJE OSNOVNIH SREDSTAVA.

Kliknite na dugme Pokreni izveštaj.

***NAPOMENA - Potrebno je da unesete datum za koji će biti prikazani obračuni ***

[Pokretanje izveštaja za pregled obračuna amortizacije OS]

Izveštaj će biti prikazan u novom tab-u browser-a.

[Prikazan izveštaj o obračunima amortizacije na zadati datum]

---

## 7.6e Amortizacija — pregled svih naloga za knjiženje (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6e Amortizacija — pregled svih naloga za knjiženje (HMC) | Obuhvat: `ALL,G5`*
Da vidite naloge za knjiženje otvorite formu PREGLED SVIH NALOGA ZA KNJIŽENJE.

( FINANSIJE -> OSNOVNA SREDSTVA -> PREGLED SVIH NALOGA ZA KNJIŽENJE )

[Pregled svih naloga za knjiženje]

Kada se otvori forma pretražite dokument koji Vam je od interesa.

[Pregled svih naloga za knjiženje]

Klikom na Fin.Stavke možete videti koje su sve stavke obuhvaćene ovim dokumentom.

[Pregled finansijkih stavki koje pripadaju odabranom dokumentu]

---

## 7.6f Amortizacija — brisanje naloga i obračuna (HMC)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6f Amortizacija — brisanje naloga i obračuna (HMC) | Obuhvat: `ALL,G5`*
Da obračunate stopu i vrstu amortizacije otvorite formu OBRAČUN OSNOVNIH SREDSTAVA.

( FINANSIJE -> OSNOVNA SREDSTVA -> OBRAČUN OSNOVNIH SREDSTAVA )

[Brisanje naloga za amortizaciju]

Kada se otvori forma unesite šifru proizvoda kome želite da obračunate amortizaciju i osvežite podatke.

Postoje 2 situacije koje u kojima se može naći stavka koju želite da obrišete:

1. Za stavku je vezan dokument - morate prvo obrisati dokument, a zatim željenu stavku

2. Za stavku nije vezan dokument

1. Za stavku je vezan dokument

Prvo je potrebno da pretražite osnovno sredstvo za koje želite da brišete obračun.

[Pretraga obračuna za osnovno sredstvo]

Iskoristite uokvirena polja za pretragu dokumenta prilikom pregleda svih naloga za knjiženje.

Otvorite formu Pregled svih naloga za knjiženje.

Iskoristite vrednosti iz ukvirenih polja za pretragu.

[Pretraga naloga za knjiženje]

Zbog zavisnosti podataka u sistemu bitan je redosled kojim brišete podatke.

Potrebno je prvo obrisati podatke iz taba Fin.Stavke.

Zatim stavke iz taba Dokument.

Nakon toga je potrebno obrisati sam dokument za knjiženje iz glavnog taba.

*** NAPOMENA - nakon što iz jednog taba obrišete stavke potrebno je snimiti izmene (F10 na tastaturi) ***

Za nastavak brisanja obračuna pratite uputstva iz stavke 2.

2. Za stavku nije vezan dokument

Pronađite osnovno sredstvo za koje želite da obrišete obračun.

Zatim popunite podatke na srednjem delu forme.

Nakon toga iz padajućeg menija forme odaberite opciju za brisanje zadatog obračuna.

[Brisanje obračuna za koji nije vezan dokument]

Potvrdnim odgovorom na pitanje obračun će biti obrisan.

[Pitanje prilikom brisanja obračuna]

Možemo primetiti da u donjem tabu ne postoji stavka koju smo obrisali.

[Obrisan obračun]

---

## 7.6g Podela (OSR1), Rashodovanje (AD), Pregled (LIT002D002) i Podešavanja OS (FAS004 / LIN007)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.6g Podela (OSR1), Rashodovanje (AD), Pregled (LIT002D002) i Podešavanja OS (FAS004 / LIN007) | Obuhvat: `ALL,G5`*
Pored osnovnog unosa i mesečne amortizacije (teme 7.6a–7.6f), kompletan životni ciklus osnovnog sredstva u Apollo G5 obuhvata podelu jednog osnovnog sredstva na više delova, rashodovanje (otuđenje/otpis), ponovno aktiviranje rashodovanog sredstva i održavanje amortizacionih grupa i konta u pripremi.

### 1. Pregled / Ažuriranje OS (LIT002D002) i podešavanja (FAS004M001 / LIN007M001)

- Pregled / Ažuriranje OS (LIT002D002) — Brza pretraga osnovnih sredstava po inventarskom broju, amortizacionoj grupi, statusu (u pripremi, aktivno, rashodovano) i odgovornoj organizacionoj jedinici.
- Šifarnik amortizacionih grupa (FAS004M001) — Definisanje računovodstvenih i poreskih amortizacionih grupa, stopa i metoda obračuna.
- Konta OS u pripremi (LIN007M001) — Povezivanje magacina / O.J. i tipa OS sa kontom investicija u toku pre aktivacije.

[Slika 1. Pregled i ažuriranje osnovnih sredstava u formi LIT002D002 | Forma: LIT002D002 | Slika za dopunu: G5_LIT002D002_pregled_os.png]

Slika 2. Šifarnik amortizacionih grupa u formi FAS004M001

Slika 3. Konta osnovnih sredstava u pripremi u formi LIN007M001

### 2. Podela (OSR1) i Rashodovanje osnovnog sredstva (AD)

1. Podela osnovnog sredstva (OSR1) — Otvorite Finansije -> Osnovna sredstva -> Podela, rashod OS -> Podela osnovnog sredstva (CDC006M004, code1=OSR1). Unesite datum prometa, izaberite osnovno sredstvo koje se deli (F9), rasporedite nabavnu vrednost i ispravku vrednosti na nove šifre OS i potvrdite dokument.
2. Rashodovanje osnovnog sredstva (AD) — Otvorite Finansije -> Osnovna sredstva -> Podela, rashod OS -> Rashodovanje OS (CDC006M004, code1=AD). Izaberite magacin OS i sredstvo za rashod, potvrdite dokument i proknjižite formirani nalog u FCM008M004.
3. Aktiviranje rashodovanog OS — Ako je sredstvo potrebno vratiti u upotrebu nakon rashodovanja, sprovodi se korektivnim nalogom glavne knjige (JE) uz promenu statusa u kartonu osnovnog sredstva.

Slika 4. Podela osnovnog sredstva (OSR1) u formi CDC006M004

Slika 5. Rashodovanje osnovnog sredstva (AD) u formi CDC006M004

---

## 7.7 Isplate van radnog odnosa (FIN009M001)
*Putanja: 07. Finansije, glavna knjiga i osnovna sredstva -> 7.7 Isplate van radnog odnosa (FIN009M001) | Obuhvat: `ALL,G5`*
Forma FIN009M001 pokriva obračun, knjiženje i kreiranje virmana za isplate fizičkim licima van radnog odnosa: ugovore o delu, autorske ugovore, privremene i povremene poslove i otpremnine.

### Postupak obrade u FIN009M001

1. U gornjem bloku (wx_fin009m001p2) otvorite novi obračun unosom godine (YEAR), meseca (MONTH), datuma obračuna (DTDOC) i tipa obračuna (TYPE).
2. U donjem bloku (wx_fin009m001p3) unesite primaoce (PRTN), organizacionu jedinicu (CENTR), datum dospeća (DTEFF) i ugovorene iznose uz definisane stope poreza i doprinosa (PIO, ZDR iz SAL005).
3. Generišite naloge za prenos klikom na VIRMANI (po potrebi BRISANJE VIR. briše neeksportovane virmane).
4. Nakon kontrole zatvorite obračun klikom na ZATVORI (CLOSE_ATTNO).

Slika 1. Obračun ugovora o delu i autorskih ugovora (tab Dokumenta) u FIN009M001

Slika 2. Generisani virmani za isplatu (tab Virmani) u FIN009M001
