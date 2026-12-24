# 08. Plate i kadrovi (SAL)

## 08. Plate i kadrovi (SAL) — Pregled modula
*Putanja: 08. Plate i kadrovi (SAL) | Obuhvat: `ALL,G5`*
Modul Plate i kadrovi (SAL) oslanja se na matičnu evidenciju radnika i zaposlenja (CCM009M001 i CCM010M001) i omogućava definisanje vrsta primanja, poreza i doprinosa, obustava i kredita, sprovođenje mesečnog obračuna zarada (akontacija i konačna isplata), generisanje virmana i automatsko knjiženje u glavnu knjigu.

### Mapa koraka obračuna zarada

Korak
 Opis
 G5 forma
 
 
 0a
 Radnici, tekući računi i zaposlenje
 CCM009M001, CCM010M001
 
 
 0b
 Vrste primanja, vrste obračuna, porezi/doprinosi i fond sati
 SAL002M003, SAL035M001, SAL005M001, SAL026M001, SAL017M001
 
 
 0c
 Obustave i krediti radnika
 SAL008M002, SAL009M002, SAL009M003
 
 
 0d
 Model automatskog knjiženja plate
 SAL013M001
 
 
 1
 Parametri obračuna i evidencija prisustva (sati)
 SAL001M002
 
 
 2
 Obračun zarada, isplata, knjiženje i virmani
 SAL014M001 -> FCM030M004

---

## 8.1 Vrste primanja, porezi, doprinosi i radni sati
*Putanja: 08. Plate i kadrovi (SAL) -> 8.1 Vrste primanja, porezi, doprinosi i radni sati | Obuhvat: `ALL,G5`*
Pre prvog obračuna podešavaju se šifarnici primanja, stope poreza i doprinosa po poreskim oblastima i mesečni fond radnih sati za kalendarsku godinu.

### Šifarnici podešavanja modula SAL

Forma
 Naziv
 Ključna polja i namena
 
 
 SAL002M003
 Vrste primanja
 Definiše sve stavke zarade (redovan rad, prekovremeni rad, noćni rad, godišnji odmor, bolovanja, topli obrok, regres): opis (DSC), osnov primanja (SGNWORK), referentna vrednost (RATE), bruto obračun (STAT1), JM sati/dani/iznos (STAT3) i isplata (STAT4).
 
 
 SAL035M001
 Vrste obračuna zarade
 Povezuje tip obračuna (SAL001_STAT2 — npr. akontacija, konačna plata, naknade) sa vrstom primanja (SALTYPE) i osnovnim iznosom.
 
 
 SAL005M001
 Porezi i doprinosi na plate
 Za svaku vrstu primanja (SALTYPE) definiše šifru poreza/doprinosa (SALTAX), osnovicu (STAT5), teret (radnik/poslodavac), konta knjiženja (LACC1/LACC2), opis na virmanu (DSC1) i po poreskoj oblasti (TAXTER) datum važenja stopa i uplatne račune.
 
 
 SAL026M001
 Broj radnih sati u godini
 Mesečni fond radnih sati za tekuću godinu (koristi se pri izračunavanju cene radnog sata).
 
 
 SAL017M001
 Linije prevoza
 Šifarnik linija i iznosa naknade prevoza zaposlenih.

Slika 1. Podešavanje poreza i doprinosa po vrstama primanja u SAL005M001

---

## 8.2 Obustave i krediti zaposlenih (SAL008M002 / SAL009M002)
*Putanja: 08. Plate i kadrovi (SAL) -> 8.2 Obustave i krediti zaposlenih (SAL008M002 / SAL009M002) | Obuhvat: `ALL,G5`*
Administrativne zabrane, bankarski krediti, sindikalne članarine i ostale obustave od neto zarade definišu se kao vrste u SAL008M002, a dodeljuju pojedinačnim radnicima u SAL009M002 (ili grupno po obustavi u SAL009M003).

### Unos obustave za radnika

1. Vrsta obustave (SAL008M002) — Definišite šifru obustave (CREDIT), naziv (DSC), tip obustave (CREDTYPE — fiksna rata, procenat, broj rata), primaoca/partnera (STAT2), tekući račun uplate (STAT4), poziv na broj (STAT7) i indikator kreiranja virmana (STAT5).
2. Dodela radniku (SAL009M002) — U gornjem bloku pronađite radnika (EMP), u srednjem dodajte vrstu obustave (CREDIT, LOV sal008_001), ukupnu vrednost (AMOUNT), datum od/do (DTSTART/DT1) i broj rata (NO3).
3. Plan rata — U donjem bloku (wx_sal009m002p3) proverite pojedinačne rate (POS, RATE). Obustave se automatski povlače u obračun zarade u SAL014M001.

Slika 1. Evidencija kredita i obustava po radniku (tab Obustave) u SAL009M002

Slika 2. Plan rata i vrednosti obustava (tab Vrednosti obustava) u SAL009M002

---

## 8.3 Parametri obračuna (SAL001M002) i Obračun zarada (SAL014M001)
*Putanja: 08. Plate i kadrovi (SAL) -> 8.3 Parametri obračuna (SAL001M002) i Obračun zarada (SAL014M001) | Obuhvat: `ALL,G5`*
Mesečni obračun zarada sprovodi se u dva koraka: priprema parametara i evidencije sati u SAL001M002, a zatim sam obračun, knjiženje i generisanje virmana u SAL014M001.

### Korak 1: Parametri obračuna i prisustvo (SAL001M002)

1. Otvorite SAL001M002 i kreirajte novi zapis obračuna za O.J. (CENTR), fiskalnu godinu (FYEAR), mesec (NO8), datum početka/kraja perioda (DTSTART/DTEND), vrstu obračuna (STAT2 — npr. akontacija ili konačna plata) i redni broj isplate (NO7).
2. Pokrenite proračun kako bi sistem učitao aktivne radnike i podrazumevane radne sate za period.
3. Unesite odstupanja po radnicima (bolovanja, godišnji odmor, prekovremeni rad, stimulacije, prosek sati).
4. Proverite i potvrdite/proknjižite parametre obračuna. Parametri se ne mogu obrisati ni vratiti ako već postoji formirana isplata (APL:SAL_001 / APL:SAL_004).

Slika 1. Priprema parametara obračuna i sati rada (tabelarni prikaz) u SAL001M002

Slika 2. Detaljni prikaz zaglavlja obračuna u režimu forme (GRID_FORM) — SAL001M002

Slika 3. Tab Obračun (evidencija sati i dodataka po radnicima) u SAL001M002

### Korak 2: Obračun zarada, knjiženje i virmani (SAL014M001)

1. Otvorite SAL014M001 (Obračun zarada i isplate), izaberite obračun iz SAL001M002 (CENTR, LOV sal014_001) i datum isplate (PAYDT).
2. Pokrenite akciju Kompletan obračun bez knjiženja i pregledajte tabove: Isplate, Porezi, Obustave i Glavna knjiga.
3. Ako su iznosi ispravni, pokrenite Knjiženje (sistem formira finansijski nalog i proverava ravnotežu — APL:00005). Proknjiženi obračun se ne može obrisati bez prethodnog rasknjižavanja (ALR:SAL0142).
4. Pokrenite Kreiranje virmana za isplatu (isplatni tekući račun kompanije podešen je na sopstvenom partneru 0 u CCM001M001 sa svrhom Plata). Zatim eksportujte virmane kroz FCM030M004.

Slika 4. Pregled obračuna zarada i isplata u SAL014M001

Slika 5. Detaljni prikaz obračuna zarade u režimu forme (GRID_FORM) — SAL014M001

Slika 6. Tab Glavna knjiga (stavke knjiženja zarada) u SAL014M001

---

## 8.4 Model knjiženja plate (SAL013M001)
*Putanja: 08. Plate i kadrovi (SAL) -> 8.4 Model knjiženja plate (SAL013M001) | Obuhvat: `ALL,G5`*
Automatsko formiranje naloga glavne knjige za zarade definiše se u formi SAL013M001 (Model knjiženja plate), čime se obezbeđuje tačna raspodela troškova bruto zarada, poreza, doprinosa i obustava po kontima i organizacionim jedinicama.

### Struktura modela knjiženja (SAL013M001)

Blok
 Ključna polja
 Namena
 
 
 wx_sal013m001p1
 POS, STIF (Uslov), LACC (Konto), SIDE (Strana), STPRC, STAMBASE, STAMOUNT
 Osnovne stavke knjiženja neto/bruto zarada i obaveza
 
 
 wx_sal013m001p2
 POS, STIF, LACC, STAT1 (Pr_centr), SIDE, STAMOUNT
 Stavke knjiženja sa raspodelom po organizacionoj jedinici / mestu troška radnika
 
 
 wx_sal013m001p3
 POS (Porez-Doprinos), STIF, STPRC, STAMBASE
 Povezivanje stavki poreza i doprinosa iz SAL005M001 sa odgovarajućim kontima troška i obaveza

Slika 1. Definisanje pravila knjiženja zarada (tabelarni prikaz) u formi SAL013M001

Slika 2. Detaljni prikaz modela knjiženja plate u režimu forme (GRID_FORM) — SAL013M001

Slika 3. Tab Porezi i doprinosi u modelu knjiženja zarada SAL013M001
