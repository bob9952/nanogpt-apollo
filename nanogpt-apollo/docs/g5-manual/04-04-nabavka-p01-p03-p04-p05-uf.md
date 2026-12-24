# 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF)

## 04. Nabavka — Pregled procesa u Apollo G5
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) | Obuhvat: `ALL,G5`*
Modul Nabavka u Apollo G5 pokriva kompletan proces snabdevanja — od evidencije ugovora i provere budžeta, preko zahteva za nabavku (P01) i porudžbenice dobavljaču (P03), do naloga za prijem (P04), prijemnice robe (P05), zavisnih troškova, ulazne fakture dobavljača (UF1 / PV) i praćenja nerealizovanih količina.

### Standardni tok dokumenata u nabavci (proces P01)

Korak
 Dokument
 Opis
 G5 forma
 Uticaj na zalihe i GK
 
 
 0
 Ugovor / Budžet
 Okvirni ugovor nabavke i provera raspoloživog budžeta
 CDC004M001, BDG001D001
 Ne menja zalihe
 
 
 1
 P01 (ili P02 ino)
 Nalog / zahtev za nabavku
 CDC006M004
 Ne menja zalihe — inicira nabavku
 
 
 2
 P03
 Porudžbenica dobavljaču
 CDC007D002 -> CDC006M004
 Ne menja zalihe — obavezuje naručenu količinu
 
 
 3
 P04
 Nalog za prijem robe
 CDC007D002 -> CDC006M004
 Najava prijema u magacin
 
 
 4
 P05 (ili OV)
 Prijemnica robe u magacin
 CDC007D002 -> CDC006M004
 Uvećava zalihe u magacinu po nabavnoj ceni
 
 
 5
 P06 / P07
 Nalog za povraćaj i povraćaj dobavljaču
 CDC007D002 -> CDC006M004
 Razdužuje zalihe pri povratu robe dobavljaču
 
 
 6
 UF1 (ili PV)
 Ulazna faktura dobavljača
 CDC007D002 -> CDC006M004
 Knjiži obavezu prema dobavljaču i PDV u nalog UFA

Slika 1. Graf toka dokumenata nabavke (CDC014D002)

---

## 4.1 Ugovori (CDC004M001), budžet (BDG001D001) i odobravanje
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.1 Ugovori (CDC004M001), budžet (BDG001D001) i odobravanje | Obuhvat: `ALL,G5`*
Pre izdavanja porudžbenice u sistemu se po potrebi evidentira ugovor sa dobavljačem (CDC004M001), proverava raspoloživost budžetskih sredstava (BDG001D001) i sprovodi elektronsko odobravanje zahteva kroz BPM-DMS tok (DMS001M007).

### Evidencija ugovora (CDC004M001)

Polje (slc001)
 Naziv u G5
 Namena
 
 
 EXTNO1
 Eksterni broj JN / ugovora
 Spoljna oznaka javne nabavke ili ugovora
 
 
 DSC1
 Predmet ugovora
 Kratak opis predmeta nabavke
 
 
 STARTDT / ENDDT
 Datum početka / završetka
 Period važenja ugovora
 
 
 CURR / RATETYPE
 Valuta i tip kursa
 Ugovorena valuta za automatsko preračunavanje stavki
 
 
 NOOFFER / DTOFFER
 Broj i datum ponude
 Referenca na prihvaćenu ponudu dobavljača
 
 
 NOTE
 Napomena
 Dodatni uslovi isporuke i plaćanja

Slika 1. Pregled ugovora i povezanih aneksa (tab ANEKSI) u formi CDC004M001

Slika 2. Detaljni unos i pregled ugovora u režimu forme (GRID_FORM) — CDC004M001

### Evidencija aneksa ugovora (blok ANEKSI)

Svaka izmena roka važenja, vrednosti ili predmeta osnovnog ugovora evidentira se u donjem bloku ANEKSI (wx_cdc004m001p2, povezan preko bind_cdc006_contrct), čime se čuva kompletna istorija izmena uz osnovni ugovor.

### Kontrola budžeta (BDG001D001) i odobravanje nabavke (DMS001M007)

- Pregled budžeta (BDG001D001) — Po ugovoru (CONTRCT), artiklu (ITEM) i organizacionoj jedinici (CENTR_SRC) prikazuje rezervisani budžet, traženi iznos, iznos u odobravanju, odobrena, neodobrena i preostala sredstva i količine.
- Potvrđivanje dokumenata (DMS001M007) — U instalacijama sa aktiviranim BPM-DMS tokom zahtevi nabavke prolaze korake elektronskog odobravanja pre kreiranja porudžbenice.

---

## 4.2 Zahtev za nabavku (P01) i Porudžbenica dobavljaču (P03)
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.2 Zahtev za nabavku (P01) i Porudžbenica dobavljaču (P03) | Obuhvat: `ALL,G5`*
Nabavka započinje unosom zahteva za nabavku (P01, ili P02 za ino tržište) ili direktnim kreiranjem porudžbenice dobavljaču (P03) u formi CDC006M004.

### Kreiranje porudžbenice P03 (CDC006M004)

1. Otvorite stavku menija Porudžbenica (P03) ili u Dokument menadžeru (CDC006D001) pokrenite novi dokument P03 (ili preuzmite stavke iz odobrenog zahteva P01 preko CDC007D002).
2. U zaglavlju (wx_cdc006m004p1) popunite O.J. (CENTR), datum dokumenta (DTDOC), datum dospeća/isporuke (DTEFF), dobavljača (PRTN), prijemni magacin (CENTR_SRC / CENTR_DEST po šablonu), ugovor (CONTRCT) i uslove plaćanja, pa snimite zaglavlje (F10).
3. U bloku stavki dodajte artikle (ITEM), naručene količine (QUANT), jedinice mere i ugovorene cene (AMUNCURR). Snimite stavke (F10).
4. Potvrdite porudžbenicu. Odštampajte obrazac porudžbenice za slanje dobavljaču klikom na ikonicu štampača.

Slika 1. Unos zaglavlja i stavki porudžbenice P03 u CDC006M004

### Specifični procesi nabavke

- Domaća nabavka (P01) — Standardni lanac P01 -> P03 -> P04 -> P05 -> UF1.
- Uvoz (P8 / P02) — Porudžbenica u stranoj valuti uz definisan kurs; po prijemu robe unose se zavisni troškovi uvoza (carina, špedicija, prevoz) kroz odgovarajući dokument zavisnih troškova.
- Nabavka osnovnih sredstava (P7 / N4) — Porudžbenica artikala tipa osnovnog sredstva (ITTYPE = F/AM) koja se nakon prijema aktivira u modulu Osnovna sredstva (FAS001M001).

---

## 4.3 Nalog za prijem (P04), Prijemnica (P05) i povraćaj (P06)
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.3 Nalog za prijem (P04), Prijemnica (P05) i povraćaj (P06) | Obuhvat: `ALL,G5`*
Fizički prijem robe u magacin sprovodi se na osnovu aktivne porudžbenice (P03) preko naloga za prijem (P04) i prijemnice (P05 / OV). Na ovaj način obezbeđuje se kontrola isporučenih u odnosu na naručene količine.

### Kreiranje naloga za prijem (P04) i prijemnice (P05)

1. Iz menija otvorite Nalog za prijem (P04) ili Prijemnica (P05) — otvara se forma za preuzimanje stavki CDC007D002.
2. Unesite filter po dobavljaču, broju porudžbenice ili periodu i kliknite 1. Pretraži.
3. Označite stavke koje se primaju (ili kliknite Izaberi sve). Ako je isporučena delimična količina, izmenite količinu u koloni za realizaciju; ostatak ostaje otvoren na P03/P04 za narednu isporuku.
4. Kliknite 3. Dodaj na dokument da se formira dokument u CDC006M004.
5. Proverite datum dokumenta, datum GK, broj otpremnice dobavljača, magacin, lokaciju i po potrebi šaržu/rok trajanja na stavkama.
6. Snimite (F10) i izvršite Potvrdu (9. Potvrda). Potvrda prijemnice P05 uvećava zalihe artikala u magacinu.

Slika 1. Preuzimanje stavki iz porudžbenice u prijemnicu P05

Slika 2. Potvrđena prijemnica P05 u formi CDC006M004

### Povraćaj robe dobavljaču (P06 / P07)

Ako se utvrdi neispravnost ili višak isporučene robe, kreira se Nalog za povraćaj dobavljaču (P06) i dokument povraćaja (P07) pozivom na prijemnicu kroz CDC007D002. Potvrdom povraćaja zalihe se umanjuju i evidentira se osnov za knjižno odobrenje dobavljača.

---

## 4.4 Ulazna faktura dobavljača (UF1), zavisni troškovi i storno
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.4 Ulazna faktura dobavljača (UF1), zavisni troškovi i storno | Obuhvat: `ALL,G5`*
Ulazna faktura dobavljača (UF1 / PV) finansijski zatvara nabavku: povezuje jednu ili više prijemnica, obračunava prethodni PDV i automatski generiše stavke u finansijskom nalogu UFA.

### Unos ulazne fakture dobavljača

1. Otvorite stavku menija za unos ulazne fakture (robna faktura povezana sa prijemnicom ili finansijska faktura za usluge/troškove).
2. U zaglavlju unesite dobavljača, eksterni broj fakture dobavljača, datum fakture, datum prometa i datum dospeća, pa snimite zaglavlje (F10).
3. Za robnu fakturu kliknite 1. Izbor stavki (CDC007D002), pronađite odgovarajuću prijemnicu/prijemnice i dodajte stavke na fakturu.
4. Uporedite fakturne cene i ukupnu vrednost sa prijemnicom. Kod odstupanja fakturne od prijemne cene (PV kontrola): odstupanje do 5% koriguje vrednost zaliha, dok sistem za odstupanje preko 5% upozorava korisnika i razliku iznad 5% knjiži na trošak.
5. Proverite blok finansijskih stavki (duguje = potražuje) i potvrdite dokument.

Slika 1. Unos ulazne fakture dobavljača povezane sa prijemnicom

### Brisanje i storniranje prijemnice ili fakture

1. Pre knjiženja — Vratite potvrdu dokumenta (9. Potvrda -> poništi potvrdu), a zatim iz menija dokumenta pokrenite Brisanje kompletnog dokumenta.
2. Posle knjiženja (storno) — Otvorite formu za storniranje prijemnice/fakture, filtrirajte po partneru ili broju dokumenta, kliknite 1. Pretraži, selektujte dokument i pokrenite Storno 1 -> OK.

---

## 4.4a Uvoz, devizne ulazne fakture i zavisni troškovi nabavke (PUR81 / Carina / ZT)
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.4a Uvoz, devizne ulazne fakture i zavisni troškovi nabavke (PUR81 / Carina / ZT) | Obuhvat: `ALL,G5`*
Uvozna nabavka u Apollo G5 obuhvata deviznu porudžbenicu i prijemnicu, unos devizne ulazne fakture dobavljača (ino faktura sa prijemnicom / nabavni račun PUR81) i povezivanje faktura zavisnih troškova nabavke (carina, špedicija, međunarodni transport) koji ulaze u nabavnu vrednost zaliha.

### 1. Unos devizne ulazne fakture (uvoz)

1. Otvorite stavku menija za unos uvozne fakture / nabavnog računa (npr. Prodaja i nabavka -> Uvoz -> Nabavni račun ili Finansije -> Dobavljači -> Fakture sa prijemnicom -> Unos ulaznih faktura uvoz — forma CDC006M004).
2. U zaglavlju unesite datum prometa, broj računa ino dobavljača, dobavljača (F9), valutu i kurs iz kursne liste (CSS011M001), pa snimite zaglavlje (F10).
3. Preuzmite stavke sa uvozne prijemnice (CDC007D002), proverite jedinične cene u devizama i dinarsku protivvrednost i potvrdite dokument.
4. Ako fakturna cena odstupa od cene na prijemnici: razlika do 5% automatski koriguje vrednost zaliha, dok se za odstupanje preko 5% razlika iznad praga evidentira na posebnom kontu troška.

Slika 1. Unos uvoznog nabavnog računa (PUR81) u formi CDC006M004

### 2. Zavisni troškovi nabavke (carina, špedicija, prevoz — P8ZT / P8ZT1)

1. Zavisni trošak po porudžbenici ili prijemnici — Otvorite stavku Zavisni trošak po porudžbenici (OV P8ZT) ili Zavisni trošak po prijemnici (OV P8ZT1), izaberite dobavljača usluge (npr. Uprava carina, špediter, prevoznik) i povežite ga sa osnovnim uvoznim dokumentom.
2. Raspodela na artikle i status WAIT — Unesite iznos carine/usluge i poresku tarifu. Sistem raspoređuje zavisni trošak na stavke primljenih artikala u magacinu. Dokument ZT čeka potvrdu osnovne prijemnice (status WAIT).
3. Korekcija valutnog zaokruživanja (0,01 din) — Ako usled preračuna valute nastane neravnoteža za 0,01 din, korekcija se unosi u bloku parametara dokumenta pre knjiženja finansijskog naloga.

---

## 4.4b Avansi dobavljačima (PP / PN / PN1) i ulazne fakture usluga (PV)
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.4b Avansi dobavljačima (PP / PN / PN1) i ulazne fakture usluga (PV) | Obuhvat: `ALL,G5`*
Pored robnih faktura sa prijemnicom, modul Nabavka i finansije dobavljača pokriva kompletan ciklus domaćih i ino avansa (avansni račun -> plaćanje -> konačna faktura -> zatvaranje/uparivanje avansa) i direktne ulazne fakture za usluge bez magacinskog prijema.

### 1. Ciklus domaćeg i INO avansa dobavljaču

Korak
 Dokument
 Opis i efekat u sistemu
 
 
 1
 PP — Avans (domaći / INO)
 Evidencija izdatog zahteva/predračuna za avans dobavljaču (datum, partner F9, valuta, iznos, poziv na broj).
 
 
 2
 PN — Plaćanje avansa
 Knjiženje isplate avansa po izvodu banke na konto datih avansa (uz unos konta tekućeg računa i partnera).
 
 
 3
 PV — Konačna faktura
 Po isporuci robe ili izvršenju usluge unosi se konačna ulazna faktura dobavljača.
 
 
 4
 PN1 — Uparivanje dokumenata
 Povezivanje plaćenog avansa (PN) sa konačnom fakturom (PV) i zatvaranje otvorenih stavki dobavljača.
 
 
 5
 PD — Knjižno odobrenje dobavljača
 Umanjenje obaveze po fakturi dobavljača (naknadni rabat ili korekcija cene) i uparivanje sa fakturom.

### 2. Ulazne fakture usluga (bez prijemnice)

1. Za nabavku usluga koje ne idu kroz magacin otvorite zahtev za nabavku usluga (P02U) ili direktno Finansije -> Dobavljači -> Ulazne fakture usluga (PV — forma CDC006M004).
2. U zaglavlju unesite datum fakture, broj računa dobavljača, šifru dobavljača (F9), datum GK i bruto iznos.
3. U donjem bloku stavki potvrdite ili izaberite GL klasu / konto troška, mesto troška (O.J.), PDV tarifu i pravo na odbitak prethodnog poreza (F9), snimite (F10) i potvrdite dokument.
4. U slučaju pogrešnog uparivanja avansa ili fakture, koristite opciju storniranja uparivanja/avansa pre brisanja ili novog povezivanja.

Slika 1. Unos zahteva za nabavku usluga (P02U) u formi CDC006M004

---

## 4.5 Praćenje realizacije narudžbina i otvorene količine
*Putanja: 04. Nabavka (P01 -> P03 -> P04 -> P05 -> UF) -> 4.5 Praćenje realizacije narudžbina i otvorene količine | Obuhvat: `ALL,G5`*
Kontrola otvorenih porudžbenica (P03), naloga za prijem (P04) i nerealizovanih količina dostupna je kroz pregled veza robnih stavki (CDC007D004), sumarni pregled (CDC007D005) i izveštaje realizacije.

### Forme i izveštaji za praćenje realizacije

Forma / Izveštaj
 Naziv
 Šta prikazuje
 
 
 CDC007D004
 Veze robnih stavki
 Za svaku stavku dokumenta (ITEM, QUANTTR, QUANTRTR) prikazuje tačnu vezu sa stavkama prethodnog (FYEAR_P, CENTR_P, DOC_P, DOCNO_P, POSBOM_P) i narednog dokumenta.
 
 
 CDC007D005
 Sumarni pregled u periodu
 Pregled prometa i vaga/količina po periodu (DTDOC_FROM / DTDOC_TO), partneru, magacinu i tipu dokumenta.
 
 
 CDC006D001 (Alt+D)
 Realizacija iz Dokument menadžera
 Brzi uvid u naručenu, realizovanu i preostalu količinu za aktivni dokument.
 
 
 Izveštaji aktivnih dokumenata (npr. JCDC00700316)
 Izveštaj aktivnih dokumenata sa realizovanim količinama
 Prikazuje sve stavke aktivnog P03/P04 dokumenta, naručenu količinu, realizovanu količinu, razliku i nerealizovanu vrednost (izvoz u PDF i Excel).

[Slika 1. Pregled veza robnih stavki i stepena realizacije u CDC007D004 | Forma: CDC007D004 | Slika za dopunu: G5_CDC007D004_veze_stavki.png]
