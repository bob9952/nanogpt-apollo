# 03. Artikli, magacinsko poslovanje i dokument menadžer

## 03. Artikli, magacinsko poslovanje i dokument menadžer
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer | Obuhvat: `ALL,G5`*
Ovaj modul obuhvata vođenje šifarnika artikala i njihovih grupa (LIT), organizaciju magacina, lokacija, konta zaliha i robnih kartica (LIN), kao i rad u Dokument menadžeru (CDC) koji predstavlja centralnu tačku za sve robne i komercijalne transakcije u Apollo G5.

### Struktura modula

Podcelina
 Opis
 G5 forme i dokumenti
 
 
 3.1 Grupe i paneli artikala
 Hijerarhija grupa artikala, stablo prikaza, dodatni atributi i paneli
 LIT001M001, LIT001M002, LIT015M001, LIT023M001
 
 
 3.2 Šifarnik artikala i JM
 Otvaranje artikala, tipovi, šarže, konta izuzetka i alternativne JM
 LIT002M001, LIT003M001
 
 
 3.3 Lokacije i konta zaliha
 Magacinske lokacije i podrazumevana konta zaliha po magacinu i tipu artikla
 LIN002M001, LIN001M001
 
 
 3.4 Stanje zaliha i kartica
 Prikaz tekućeg stanja, robna kartica i magacinski pregled po lokacijama
 LIN003D001, LIN003D003, LIN004D003
 
 
 3.5 Prenos robe
 Međumagacinski prenos, prenos po lokacijama, VP/MP prenos
 I01, I02, I03, I04, I05 / TB (CDC006M004)
 
 
 3.6 Popis i nivelacija
 Nivelacija, periodični popis, razlike sa popisa i početno stanje
 I06, I07, I10 / UA, IG (CDC006M004)
 
 
 3.6a Otpis robe, rashod i ambalaža
 Otpis usled rastura, tehničke neispravnosti, rashod robe i vođenje ambalaže
 O1, O3, O4 (CDC006M004), LIT013M001
 
 
 3.7 Dokument menadžer
 Rad sa dokumentima, statusi, izbor stavki i podešavanje tokova dokumenata
 CDC006D001, CDC006M004, CDC006M005, CDC007D002, CDC001M001, CDC003M001, CDC013M001

---

## 3.1 Grupe (familije) artikala, stablo i paneli (LIT001 / LIT015)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.1 Grupe (familije) artikala, stablo i paneli (LIT001 / LIT015) | Obuhvat: `ALL,G5`*
Artikli se grupišu u hijerarhijsko stablo grupa (familija) u formi LIT001M001 radi lakše pretrage, izveštavanja i dodeljivanja zajedničkih osobina. Gornji blok (wx_lit001m001p1) je GRID_FORM panel: u tabeli se bira nadređena grupa, dvoklikom se otvara detaljna forma za uređivanje opisa i osobina (PROP01–PROP16), a donji blok Podređene grupe (wx_lit001m001p2) automatski prikazuje njene podgrupe.

### Dodavanje nove grupe artikala i rad u LIT001M001

1. Otvorite formu LIT001M001 (Grupe - familije artikala). Dugme Prikaži sve učitava sve nivoe grupa, dok dugme Stablo prikaz otvara hijerarhijski pregled stabla.
2. U gornjem bloku (wx_lit001m001p1) izaberite nadređenu grupu (npr. 000 — SVI ARTIKLI; gornji blok ne dozvoljava direktno ubacivanje korenskih zapisa).
3. Dvoklikom na red nadređene grupe otvorite FORM prikaz (GRID_FORM) kada želite pregledno da uredite naziv grupe ili nazive dodatnih osobina PROP01–PROP16.
4. U donjem bloku Podređene grupe (wx_lit001m001p2) dodajte novi red (F6 / +), unesite šifru podgrupe (FGRP) i naziv (DSC), pa snimite izmene tasterom F10.

Slika 1. Održavanje hijerarhije grupa i podređenih grupa artikala u LIT001M001

Slika 2. Detaljni prikaz grupe artikala i osobina u režimu forme (GRID_FORM) — LIT001M001

### Paneli artikala (LIT015M001) i dodatni atributi (LIT023M001)

- Paneli artikala (LIT015M001) — Služe za grupisanje najčešće korišćenih artikala na order listama, web portalu i pri brzom unosu porudžbina. U gornjem bloku definiše se naziv i redosled panela (PANEL_ID, NO1), a u donjem se dodaju artikli (ITEM, LOV lit002_001) sa jedinicom mere.
- Grupe panela (LIT021M001) i atributi (LIT023M001) — Omogućavaju dodatnu klasifikaciju artikala za komercijalne izveštaje i B2B portal.

---

## 3.2 Šifarnik artikala (LIT002M001) i alternativne JM (LIT003M001)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.2 Šifarnik artikala (LIT002M001) i alternativne JM (LIT003M001) | Obuhvat: `ALL,G5`*
Forma LIT002M001 je centralni šifarnik sve robe, materijala, sirovina, poluproizvoda, gotovih proizvoda, usluga i osnovnih sredstava u sistemu.

Slika 1. Šifarnik artikala u Apollo G5 (tabelarni prikaz, forma LIT002M001)

### Otvaranje novog artikla (LIT002M001)

1. Otvorite formu LIT002M001 i kliknite Novi zapis (F6).
2. Unesite šifru artikla (ITEM) ili upotrebite automatsko numerisanje (unosom tačke ili prefiksa po pravilima instalacije; duplikat šifre odbija se porukom APL:LIT002M001_1).
3. Izaberite tip artikla (ITTYPE — npr. roba, sirovina, gotov proizvod, usluga, osnovno sredstvo), grupu artikla (FGRP), osnovnu jedinicu mere i poresku tarifu.
4. Podesite indikator da li artikal ažurira zalihe (STATC), kontrolu šarže/roka trajanja (LOTCTRL) i odgovornu OJ (CENTR, LOV ccm006_001).
5. Ako konkretan artikal treba da se knjiži na poseban konto zaliha (izuzetak u odnosu na opšte pravilo iz LIN001M001), unesite izuzetak na tabu stanja/konta artikla.
6. Snimite zapis tasterom F10.

Slika 2. Detaljni prikaz pojedinačnog artikla u režimu forme (GRID_FORM) — LIT002M001

Slika 3. Tab Stanja po O.J. za izabrani artikal u formi LIT002M001

Slika 4. Tab Konta zaliha (izuzeci knjiženja artikla) u formi LIT002M001

### Pravila brisanja i alternativne jedinice mere (LIT003M001)

- Zabrana brisanja artikla — Artikal nije moguće obrisati ako ima stanje različito od nule (APL:LIT002M001_2) ili ako postoje robne transakcije (APL:LIT002M001_3). U tom slučaju isključite status Aktivan (STATE).
- Alternativne jedinice mere (LIT003M001) — Definiše odnos između osnovne jedinice mere (MAIN_UNIT) i alternativne jedinice mere (UNIT — npr. PAK, PAL, KUT) preko faktora konverzije (FCT) ka jedinici mere (UNIT_TO).

Slika 5. Definisanje faktora konverzije alternativnih jedinica mere u LIT003M001

---

## 3.2a Unos novog artikla — korak po korak (HMC)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.2a Unos novog artikla — korak po korak (HMC) | Obuhvat: `ALL,G5`*
1. Dodavanje novog artikla u sistem

Da dodate novo osnovno sredstvo otvorite formu ARTIKLI.

( PRODAJA I NABAVKA -> ARTIKLI I STANJA -> ARTIKLI )

[Otvaranje forme Artikli]

Kada se otvori forma kliknite + (Add Row) za dodavanje novog artikla, a zatim dupli klik na novi red, kako biste dobili pregledniji prikaz polja.

[Dodavanje novog artikla]

Nakon duplog klika otvara se detaljni prikaz artikla.

[Popunjavanje vrednosti za novi artikal]

Kada popunite sva potrebna polja kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme.

Imate mogućnost dodavanja slike "upload-ovanjem" slike sa vašeg računara.

*** Nakon što zapamtite artikal, on će automatski dobiti šifru. Vrednosti u Detaljima 'e se automatski popuniti ***

*** AŽURIRANJE ARTIKLA - izmenite vrednosti koje želite, a zatim kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme. ***

---

## 3.2b Ažuriranje deklaracija artikala (HMC)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.2b Ažuriranje deklaracija artikala (HMC) | Obuhvat: `ALL,G5`*
1. Ažuriranje deklaracije

Da ažurirate deklaraciju otvorite formu DEKALRACIJE ARTIKALA.

( U polju za pretragu menija unesite "DEKALRACIJE ARTIKALA" i kliknite dugme za pretragu, otvorite označenu formu - DEKALRACIJE ARTIKALA )

[Otvaranje forme Deklaracije Artikala]

Kada se otvori forma unesite šifru ili naziv za pretragu artikala. Nakon unosa kriterijuma za pretragu pritisnite F8 na tastaturi.

Dupli klik na željeni artikal za izmenu deklaracije.

[Pretraga artikla za izmenu deklaracije]

Nakon duplog klika otvoriće se detaljan prikaz deklaracije za artikal.

[Izmena deklaracije]

Kada popunite sva željena polja kliknite dugme F10 (na tastaturi) ili na disketu pri vrhu forme.

---

## 3.3 Lokacije (LIN002M001) i podrazumevana konta zaliha (LIN001M001)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.3 Lokacije (LIN002M001) i podrazumevana konta zaliha (LIN001M001) | Obuhvat: `ALL,G5`*
Pre prvog prijema robe u magacin potrebno je definisati magacinske lokacije (LIN002M001) i podrazumevana konta zaliha po kombinaciji magacina i tipa artikla (LIN001M001).

### Magacinske lokacije (LIN002M001)

1. Otvorite formu LIN002M001 i u gornjem bloku (wx_lin002m001p1) izaberite magacin (CENTR).
2. U donjem bloku (wx_lin002m001p2) unesite šifru i naziv lokacije (LOC, DSC) i opciono fizičke koordinate: krilo (AISLE), polica (BAY) i nivo (LVL).
3. Snimite izmene tasterom F10.

Slika 1. Definisanje lokacija po magacinima u formi LIN002M001

### Podrazumevana konta zaliha i grupno otvaranje stanja (LIN001M001)

Kada šema knjiženja dokumenta (FDC001M001) ima prazno polje Konto, sistem najpre traži konto sa postojećeg stanja artikla u tom magacinu. Ako stanje još ne postoji, automatski ga otvara na osnovu pravila iz LIN001M001.

Blok
 Polje
 LOV
 Namena
 
 
 wx_lin001m001p1
 CENTR
 ccm006_007
 Šifra magacina / organizacione jedinice
 
 
 wx_lin001m001p1
 ITTYPE
 —
 Tip artikla (roba, sirovina, gotov proizvod...)
 
 
 wx_lin001m001p1
 LACC / LACCTYP
 fcm003_001 / fcm003_008
 Podrazumevani konto zaliha i tip kontnog okvira
 
 
 wx_lin001m001p2
 CB_BALANCE / CB_ITTYPE / CB_CENTR + START
 lin001_001
 Procedura masovnog otvaranja nultih stanja za sve artikle, po tipu artikla ili po opsegu O.J. (potvrda ALR:008, rezultat ALR:011)

Slika 2. Podešavanje podrazumevanih konta zaliha u formi LIN001M001

---

## 3.4 Stanje zaliha i robna kartica (LIN003D001 / LIN003D003 / LIN004D003)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.4 Stanje zaliha i robna kartica (LIN003D001 / LIN003D003 / LIN004D003) | Obuhvat: `ALL,G5`*
Pregled količinskog i vrednosnog stanja zaliha u Apollo G5 obavlja se kroz tri komplementarne forme zavisno od toga da li je potreban finansijsko-robni saldo, knjižna kartica ili magacinsko stanje po lokacijama i šaržama.

Slika 1. Prikaz stanja artikala i robne kartice u Apollo G5 (forma LIN003D001)

### Uporedni pregled formi za kontrolu zaliha

Forma
 Naziv
 Nivo prikaza i ključne kolone
 
 
 LIN003D001
 Prikaz stanja artikala
 Prvi blok prikazuje zbirno stanje po kombinaciji (Artikal, Magacin/O.J., Datum važnosti, Partner): QIN (ulaz), QOUT (izlaz), PRIN/PROUT (vrednost), SALDO i konto (LACC). Drugi tab prikazuje hronološku robnu karticu po dokumentima.
 
 
 LIN003D003
 Robna kartica — knjižni pregled
 Detaljan pregled robnih stavki sa cenom dokumenta (AMUNCURR), cenom zaliha (AMSTCHOME), dokumentom veze (DOC_P/DOCNO_P), partnerom, finansijskim nalogom (FJRN_DSC) i stranom Duguje/Potražuje.
 
 
 LIN004D003
 Magacinski pregled stanja artikala
 Operativni magacinski prikaz po magacinu (CENTR), lokaciji (LOC), šarži (SER), minimalnim zalihama (SFTST), ulazu i izlazu, uz filter Ulaz<>Izlaza i detalj prometa po datumu.

### Kako proveriti karticu konkretnog artikla

1. Otvorite formu LIN003D001.
2. U prostom filteru unesite šifru artikla (ITEM) i po potrebi šifru magacina (CENTR), pa pritisnite F8.
3. U gornjoj tabeli očitajte ukupan ulaz, izlaz, saldo i pripadajući konto zaliha.
4. Prebacite se na tab robne kartice kako biste videli pojedinačne ulazne i izlazne dokumente koji su formirali saldo.

Slika 2. Robna kartica izabranog artikla sa ulaznim i izlaznim dokumentima u LIN003D001

Slika 3. Knjižni pregled robnih transakcija (CARDEX) u formi LIN003D003

Slika 4. Magacinski pregled zaliha po lokacijama i šaržama u LIN004D003

[Slika 5. Pregled robnih i komercijalnih transakcija po partneru i ugovoru u CDC004D001 | Forma: CDC004D001 | Slika za dopunu: G5_CDC004D001_transakcije_partnera.png]

---

## 3.5 Međumagacinski prenos i prenos između lokacija (I01 / I02 / TB)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.5 Međumagacinski prenos i prenos između lokacija (I01 / I02 / TB) | Obuhvat: `ALL,G5`*
Prenos robe između magacina ili između lokacija unutar istog magacina sprovodi se kroz dokumente prenosa u formi CDC006M004. U zavisnosti od instalacije i procesa, koriste se standardni tipovi dokumenata I01–I05 ili interni prenos TB.

### Tipovi dokumenata prenosa

Šifra dokumenta
 Naziv
 Namena
 
 
 I01
 Nalog za prenos
 Zahtev / nalog za prenos robe između dva magacina (ne menja stanje do realizacije prenosa)
 
 
 I02 / TB
 Prenos sa magacina na magacin / lokaciju
 Izvršni dokument prenosa: skida količinu sa otpremnog magacina (CENTR_SRC) i zadužuje prijemni magacin (CENTR_DEST); finansijski nalog IMAG
 
 
 I03
 Prenos iz veleprodaje u maloprodaju
 Interni prenos uz obračun maloprodajne kalkulacije
 
 
 I04
 Prenos iz maloprodaje u veleprodaju
 Povrat robe iz maloprodajnog objekta u veleprodajni magacin
 
 
 I05
 Prenos sa šifre na šifru
 Preknjižavanje zaliha sa jedne šifre artikla na drugu

### Postupak međumagacinskog prenosa (CDC006M004)

1. Iz stabla menija magacina otvorite odgovarajuću stavku prenosa robe (otvara se CDC006M004 sa predefinisanim tipom dokumenta i procesom).
2. U zaglavlju dokumenta (wx_cdc006m004p1) proverite datum dokumenta, unesite otpremni magacin u polje Iz magacina (CENTR_SRC) i prijemni magacin u polje U magacin (CENTR_DEST). Snimite zaglavlje (F10).
3. U donjem bloku stavki unesite artikle, količine i po potrebi lokacije/šarže, pa snimite (F10).
4. Potvrdite dokument (akcija Potvrda). Nakon potvrde proverite umanjenje u otpremnom i uvećanje u prijemnom magacinu kroz LIN003D001.

Slika 1. Unos međumagacinskog prenosa sa poljima CENTR_SRC i CENTR_DEST

### Napomena za eksterne transfere sa potvrdom prijema

Kod procesa sa odvojenom otpremom i prijemom između udaljenih magacina (npr. SP -> OK otpremnica/Pick slip -> OV prijemnica), roba se najpre razdužuje na otpremnom magacinu, a zadužuje na prijemnom tek potvrdom prijemnice. Pokušaj potvrde pick slipa iz pogrešnog magacina sistem blokira porukom APL:CDC074.

---

## 3.6 Popis magacina, razlike sa popisa i nivelacija (I06 / I07 / I10)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.6 Popis magacina, razlike sa popisa i nivelacija (I06 / I07 / I10) | Obuhvat: `ALL,G5`*
Redovan i vanredan popis zaliha, evidentiranje popisnih viškova i manjkova, kao i nivelacija cena i unos početnog stanja magacina rade se kroz standardni lanac magacinskih dokumenata u formi CDC006M004.

### Tok periodičnog popisa zaliha

Korak
 Dokument
 Opis i uticaj na zalihe
 
 
 1
 I05 / Nalog za popis
 Otvaranje popisnog naloga za izabrani magacin (ne menja stanje)
 
 
 2
 I06 / Popisna lista
 Formiranje popisne liste na osnovu knjigovodstvenog stanja (ne menja stanje)
 
 
 3
 I07 / Periodični popis
 Unos stvarno izbrojanih količina po artiklima i lokacijama (za korekciju količina pre knjiženja koristi se i CDC006M005 — APL:CDC006M005-1)
 
 
 4
 I10 / Razlike sa popisa (ili višak UA / manjak IG)
 Automatsko ili pojedinačno knjiženje popisnih razlika (viškovi i manjkovi) u magacin i finansijski nalog RPOPIS

### Koraci za sprovođenje popisa

1. Proverite da su svi prijemni, otpremni i prenosni dokumenti zaključno sa datumom popisa potvrđeni i proknjiženi.
2. Kreirajte popisnu listu za izabrani magacin i odštampajte je za popisnu komisiju.
3. Na dokumentu periodičnog popisa (I07) unesite utvrđene stvarne količine po svakom artiklu i lokaciji i snimite dokument.
4. Generišite i potvrdite dokument razlika sa popisa (I10 — odnosno odvojene dokumente viška UA i manjka IG u instalacijama koje ih razdvajaju).
5. Proverite završno stanje u LIN003D001 i formirani nalog RPOPIS u FCM008M004.

Slika 1. Unos popisnog stanja i obračun razlika sa popisa

### Početno stanje magacina i nivelacija

- Početno stanje magacina — Unosi se na početku rada ili nove poslovne godine kroz popisnu listu (I06) i dokument početnog stanja (I12), čime se formiraju početne količine i nabavne cene po magacinima.
- Nivelacija (I06 / I03 -> I04) — Evidentira promenu prodajnih cena u maloprodajnim objektima uz automatsko knjiženje razlike u ceni i PDV-a.

---

## 3.6a Otpis robe, rashod (O1 / O3 / O4) i ambalaža (LIT013M001)
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.6a Otpis robe, rashod (O1 / O3 / O4) i ambalaža (LIT013M001) | Obuhvat: `ALL,G5`*
Kalo, rastur, lom, tehnička neispravnost i rashodovanje robe u magacinu evidentiraju se posebnim dokumentima otpisa u formi CDC006M004, dok se povratna ambalaža i pakovanja konfigurišu u šifarniku ambalaže (LIT013M001).

### Vrste dokumenata otpisa i rashoda

Šifra dokumenta
 Naziv
 Namena
 
 
 O1
 Otpis robe — rastur (proces OTP)
 Evidencija redovnog rastura, loma ili kvara robe na zalihama
 
 
 O3
 Otpis — tehnička neispravnost
 Otpis gotovih proizvoda usled tehničke neispravnosti ili neusaglašenosti kvaliteta
 
 
 O4
 Rashod / otpis trgovačke robe
 Komisijski rashod i otpis trgovačke robe sa magacina

### Postupak unosa otpisa (O1 / O3 / O4)

1. Iz stabla menija magacina ili proizvodnje otvorite odgovarajući dokument otpisa (O1, O3 ili O4 — otvara se CDC006M004).
2. U zaglavlju proverite datum transakcije, organizacionu jedinicu i izaberite magacin iz kojeg se vrši otpis (F9 ako korisnik ima više magacina), pa snimite zaglavlje (F10).
3. U donjem bloku stavki unesite artikle, otpisane količine i lokacije/šarže, snimite (F10) i potvrdite dokument (Potvrda).
4. Potvrdom dokumenta zalihe se umanjuju i automatski se formira finansijski nalog za knjiženje rashoda/otpisa.

Slika 1. Unos dokumenta otpisa robe — rastur (O1) u formi CDC006M004

Slika 2. Unos dokumenta rashoda robe (O4) u formi CDC006M004

### Šifarnik povratne ambalaže (LIT013M001)

Za artikle koji se isporučuju na paletama, u gajbama ili drugoj povratnoj ambalaži definišu se pravila pakovanja i ambalaže u formi LIT013M001 (Opšti podaci -> Podaci prodaje i nabavke -> Ambalaža), kako bi se pratilo zaduženje, razduženje i kartica ambalaže po kupcima.

[Slika 3. Šifarnik povratne ambalaže i pakovanja u formi LIT013M001 | Forma: LIT013M001 | Slika za dopunu: G5_LIT013M001_ambalaza.png]

---

## 3.7 Dokument menadžer (CDC006D001) i konfiguracija tokova dokumenata
*Putanja: 03. Artikli, magacinsko poslovanje i dokument menadžer -> 3.7 Dokument menadžer (CDC006D001) i konfiguracija tokova dokumenata | Obuhvat: `ALL,G5`*
Dokument menadžer (CDC006D001) je centralni pregled svih dokumenata u organizacionoj jedinici. Svi procesi nabavke, prodaje, magacina i proizvodnje koriste jedinstvenu formu dokumenta (CDC006M004) i zajednički izbor stavki iz prethodnih dokumenata (CDC007D002).

Slika 1. Dokument menadžer u Apollo G5 (forma CDC006D001)

### Rad u Dokument menadžeru (CDC006D001)

- Statusi dokumenta — A — Aktivan (otvoren za naredni dokument u toku), C — Zatvoren (sve stavke realizovane ili ručno zatvoreno), W — Čeka paralelni proces, AA — Ponovo aktiviran.
- Glavne akcije — Novi (kreiranje početnog dokumenta), Prikaži (otvara CDC006M004), Pretraži, Odgovori / Obradi (kreira sledeći dokument u toku preko CDC007D002), Preusmeri, Štampa i Zatvori / Aktiviraj (ako nema narednog dokumenta sistem traži potvrdu ALR:CDC005).
- Kontrola i sledljivost u G5 — Prečica Alt+D na označenom dokumentu otvara formu CDC007D004 (Veze robnih stavki i stepen realizacije), dok prečica Alt+9 otvara formu CDC009D001 (Veze dokumenata — pregled prethodnih i narednih dokumenata u lancu).

### Opšta pravila rada sa dokumentom (CDC006M004, CDC007D002 i CDC006M005)

1. Zaglavlje dokumenta (CDC006M004) — Prvo se popunjavaju i snimaju obavezna polja zaglavlja (O.J., tip dokumenta, proces, datum, partner, magacin, ugovor); unos stavki pre snimanja zaglavlja nije dozvoljen (APL:CDC010).
2. Preuzimanje stavki (CDC007D002) — Kada dokument nastaje iz prethodnog dokumenta (npr. P04 iz P03, PR03 iz PR02, Zbirna faktura iz otpremnica), koristi se forma Izbor stavki: 1. Pretraži -> selekcija stavki i korekcija količine -> 3. Dodaj na dokument.
3. Dodatno ažuriranje (CDC006M005) — Omogućava kontrolisane izmene neknjiženog dokumenta (ugovor, cena, količina, PDV šifra, sufiks e-Fakture, status). Ako je dokument već knjižen, izmena je blokirana (ALR:CDC006M005-1).

Slika 2. Preuzimanje stavki iz prethodnog dokumenta u formi CDC007D002

### Konfiguracija tipova dokumenata i tokova (administracija)

Forma
 Naziv
 Namena
 
 
 CDC001M001
 Vrste dokumenta
 Definiše šifru dokumenta (DOC), tip (L robni / F finansijski / PAY), povezani finansijski nalog (FJRN) i pripadajuće procese (DOCMODE).
 
 
 CDC013M001
 Poslovni procesi
 Šifarnik poslovnih procesa (npr. P01, S1, S2, PR01) i početnih dokumenata (GENPROC).
 
 
 CDC003M001
 Tokovi dokumenata
 Definiše koji podređeni dokument može da se generiše iz kog nadređenog dokumenta u okviru procesa.
 
 
 CDC012M001
 Grupe dokumenata
 Grupisanje dokumenata za prikaz, preuzimanje i prava pristupa.
 
 
 CDC014M001
 Dokumenta u O.J.
 Određuje koje vrste dokumenata su dostupne u konkretnoj organizacionoj jedinici.
 
 
 CDC014D001 / CDC014D002
 Pregled poslovnih procesa (tabela / graf)
 Vizuelni pregled definisanih lanaca dokumenata po poslovnim procesima.
