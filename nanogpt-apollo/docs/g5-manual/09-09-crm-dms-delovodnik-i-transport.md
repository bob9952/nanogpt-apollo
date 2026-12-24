# 09. CRM, DMS, Delovodnik i Transport

## 09. CRM, DMS, Delovodnik i Transport — Pregled
*Putanja: 09. CRM, DMS, Delovodnik i Transport | Obuhvat: `ALL,G5`*
Pored osnovnih ERP modula, Apollo G5 obuhvata integrisane module za upravljanje odnosima sa kupcima (CRM), upravljanje dokumentima i tokovima odobravanja (DMS / BPM), kancelarijsko poslovanje (Delovodnik) i distribuciju i transport (LTR).

### Pregled proširenih modula

Podcelina
 Modul
 Ključne G5 forme
 
 
 9.1 CRM i Web portal
 Leadovi, poslovne prilike, pozivi, kampanje, kvote, pogodbe, utuženja, B2B portal
 CRM001M001, CRM003M001, CRM003M002, CRM004M001, CRM008M001, CRM009M001, CRM016M001, CRM020D001, CRM034M001
 
 
 9.2 DMS i BPM tokovi
 Arhiva fajlova, verzije, obrasci, skener, tokovi odobravanja
 DMS001M002, DMS001M003, DMS001M007, DMS014M001, DMS022M001
 
 
 9.3 Delovodnik
 Knjiga primljenih faktura, odobrenja i arhivska knjiga
 UKA003M002
 
 
 9.4 Transport i rute
 Linije transporta, vozila, vozači i planirane ture
 LTR001M001, LTR004M001, LTR005M001, LTR008M001

---

## 9.1 CRM, utuženja i Web portal (CRM)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1 CRM, utuženja i Web portal (CRM) | Obuhvat: `ALL,G5`*
CRM modul vodi prodajni proces od prvog potencijalnog kontakta do zaključene pogodbe i prati naplatu potraživanja od kupaca u kašnjenju.

### Tok prodajnih aktivnosti i podešavanja

Forma
 Naziv
 Namena
 
 
 CRM004M001 / CRM004D001
 Podešavanje / pregled toka CRM procesa
 Definisanje faza prodajnog toka (code1=CRM) i toka utuženja (code1=LAWSUIT) sa redosledom koraka.
 
 
 CRM001M001 / CRM001D001
 Poslovne prilike
 Praćenje aktivnih, uspešnih i neuspešnih prodajnih prilika, verovatnoće realizacije (POW), tima, vezanih poziva i kreiranja pogodbe.
 
 
 CRM016M001
 Pogodbe
 Kreiranje ponude/pogodbe iz poslovne prilike i konverzija potvrđene pogodbe u ERP prodajni dokument (CRM016:0011).
 
 
 CRM008M001 / CRM009M001
 Pozivi i Kampanje
 Evidencija obavljenih poziva sa partnerima (datum, trajanje, svrha) i marketinških/prodajnih kampanja.
 
 
 CRM020M001 / CRM020M002 / CRM011M001
 Kvote i timovi
 Definisanje prodajnih timova i ciljanih kvota po zaposlenima i timovima.
 
 
 CRM003M001 / CRM003M002
 Partneri u kašnjenju / po statusu naplate
 Praćenje dužnika po visini duga i broju dana kašnjenja, prebacivanje kroz faze opomena i utuženja (FROM_PHASE -> TO_PHASE) i prateća dokumentacija.
 
 
 CRM034M001 / CRM034M003
 Web portal — Porudžbina / Kasa
 B2B portal za unos i potvrdu porudžbina kupaca (korpa, ponavljanje porudžbine) i maloprodajna kasa.

Slika 1. Pregled poslovnih prilika i prodajnih faza u CRM001M001

Slika 2. Detaljni prikaz poslovne prilike u režimu forme (GRID_FORM) — CRM001M001

Slika 3. Praćenje partnera u kašnjenju i faza naplate u CRM003M001

Slika 4. Detaljni prikaz predmeta kašnjenja / utuženja u režimu forme (GRID_FORM) — CRM003M001

---

## 9.1a CRM — Aktivni potencijalni kontakti / Leadovi (CCM001M005)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1a CRM — Aktivni potencijalni kontakti / Leadovi (CCM001M005) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za unos i evidenciju lead-ova. Lead-ovi predstavljaju potencijalne partnere u sistemu.

Prilikom otvaranja forme, na ekranu je vidljiv prikaz svih lead-ova koji se trenutno nalaze u sistemu.

Jednostrukim klikom na neki od njih, u detaljnom prikazu se vide i kontakt informacije izabranog lead-a.

DETALJNI PREGLED I UNOS

Dvostrukim klikom na neki od zapisa otvara se detaljan pregled izabranog lead-a.

Klikom na dugme + koje se nalazi u gornjem levom uglu, otvara se forma za unos novog lead-a.

Vrednosti koje sadrži lead:

Osnovne informacije

1. Šifra lead – ovo polje ne možete izmeniti, šifru automatski dodeljuje sistem
2. Ime
3. Prezime
4. Lead status – je status koji možete definisati sami na formi Podešavanje lead statusa. U ovom slučaju lead ima status Otvoren – kontaktiran što znači da je lead aktivan i da ste ostvarili kontakt sa njim. U zavisnosti kako se komunikacija između Vas i lead-a odvija status lead-a se može menjati u vremenu. Vaša je odgovornost da status redovno beležite. Detaljnije objašnjenje kako da dodate, promenite ili obrišete neki status možete pronaći ovde.
5. Odgovorni korisnik – ovde podešavate koji korisnik(zaposleni) iz Vaše kompanije će biti odgovoran i zadužen za datog lead-a. Na ovom polju se vidi naziv korisničkog naloga.
6. Ime i prezime odgovornog korisnika – ovde se vidi puno ime i prezime odgovornog korisnika
7. Zvanje – pozicija lead-a u kompaniji za koju radi

Adresa lead

1. Adresa – na kojoj lead živi (ulica, broj ulaza, sprat, broj stana)
2. Poštanski broj – koji možete odabrati iz liste poštanskih brojeva ili ga uneti ručno
3. Grad – naziv mesta koje je vezano za poštanski broj
4. Opština – šifra opštine na kojoj se lead nalazi
5. Naziv opštine
6. Šifra države
7. Naziv države

Koordinate

1. Gps lat – geografska dužina
2. Gps long – geografska širina
3. Pronađi GPS koordinate – Klik na dugme postavlja pin na mapi (označava tačku na mapi) koji se dobija na osnovu unetih koordinata
4. Adresa sa mape – prikazuje ime i broj ulice, grad i držav na osnovu pin-a sa mape
5. Mapa – grafički prikaz google mape, ako pin postoji na mapi možete ga pomerati mišem, možete približiti ili udaljiti mapu

Osnovne informacije o kompaniji

1. Naziv – naziv kompanije koju lead predstavlja
2. Matični broj – matični broj kompanije
3. PIB – PIB kompanije
4. Poreska oblast – šifra poreske oblasti
5. Naziv poreske oblasti
6. Delatnost – šifra delatnosti kojom se kompanija bavi
7. Naziv delatnosti
8. Tim – šifra tima koji je zadužen za lead-a
9. Naziv tima
10. Napomena – mesto za unos dodatnih karakteristika, informacija, beleški o lead-u
11. Kreirao – sistem automatski beleži koji je korisnik dodao lead-a u sistem
12. Datum – trenutak kada je lead unet u sistem

Slika lead

1. Slika
2. Upload slike – Vam omogućava da postavite sliku kotakta iz vašeg računara
3. Obriši – briše postavljenu sliku

D-1. Fajlovi – Rad sa fajlovima vezanim za lead-a. Detaljnije objašnjenje možete naći ovde Rad sa fajlovima

D-2. Dodaj događaj – Klik na dugme otvara novi prozor za rad sa događajima. Detaljnije objašnjenje možete naći ovde Rad sa događajima

D-3. Dodaj zadatak – Klik na dugme otvara novi prozor za rad sa zadacima. Detaljnije objašnjenje možete naći ovde Rad sa zadacima

D-4. Dodaj poziv - Klik na dugme otvara novi prozor za rad sa pozivima. Detaljnije objašnjenje možete naći ovde Rad sa pozivima

Kada unesete željene vrednosti za lead-a pritisnite dugme disketu u gornjem levom uglu ili pritisnite "F10" za čuvanje unetih/izmenjenoih podataka.

DODAJ DOGAĐAJ

Klikom na dugme "Dodaj događaj" otvara se prozor za dodavanje novog događaja. Prozor je isti onaj koji se pojavi kada iz tab-a Događaji uradite dupliklik na neki događaj.

Vrednosti koje sadrži događaj:

- Naziv - ime događaja
- Opis - dotne informacije vezane za događaj
- Tip događaja - birate iz padajuće liste ponuđene vrednosti za tip događaja
- Vreme početka - kada događaj počinje
- Vremene završetka - kada se događaj završava
- Kampanja - šifra kampanje u kojoj se dešava događaj (ako se dešava u okviru kampanje)
- Naziv kampanje - naziv kampanje u kojoj se dešava događaj (ako se dešava u okviru kampanje)
- Korisnici - spisak korisnika koji učestvuju u događaju. Korisnici se biraju štikliranjem iz padajuće liste
- Sačuvaj - klik na dugme čuva novi događaj
- Obriši - briše dati događaj

Detalji novog događaja

Veze

Ovde se nalaze veze datog lead-a sa drugim lead-ovima, kontaktima i kupcima. Ako veze između njih postoje sistem ih automatski generiše. Ako veze ne postoje možete ih kreirati.

Vrednosti koje sadrže veze:

- Šifra partnera
- Naziv partnera
- Opis - dodatne informacije uz partnera

Poslovne prilike

Ovaj tab služi za povezivanje događaja i poslovne prilike (ako je odgovarajuća poslovna prilika kreirana).

Vrednosti koje sadrže poslovne prilike:

- R.b. poslovne prilike - redni broj poslovne prilike (možete ga koristi za pretragu poslovnih prilika)
- Poslovna prilika - naziv poslovne prilike koji se automatski popunjava u odnosu na odabranu šifru
- Opis - dodatne informacije uz poslovnu priliku

Komentari

Ovaj tab služi za ostavljanje komentara vezanih za dati događaj.

DODAJ ZADATAK

Klikom na dugme "Dodaj zadatak" otvara se prozor za dodavanje novog zadatka. Prozor je isti onaj koji se pojavi kada iz tab-a Zadaci uradite dupliklik na neki zadatak.

Vrednosti koje sadrži zadatak:

Osnovni podaci

- Naziv - naziv zadatka
- Korisnik - korisničko ime zaposlenog kome se dodeljuje zadatak
- Ime i prezime korisnika kome je dodeljen zadatak
- Kategorija - birate kategoriju kojoj zadatak pridapa iz padajuće liste: e-mail, poziv, sastanak, itd.
- Status - status izvrešenja zadatka, birate iz padajuće liste: nije započet, odložen, u toku, itd.
- Lead - šifra lead-a na koga se zadatak odnosi (u ovom slučaju Igor piše e-mail Aci)
- Ime i prezime lead-a

Dodatne informacije

- Prioritet - birate prioritet iz padajuće liste: nizak, srednji i visoki
- Vidljivost - vmože biti privatna(zadatak vide samo onaj ko ga je napravio i onaj kome je dodeljen) i javna (svi mogu da vide zadatak).
- Vreme početka - kada zadatak treba da počne da se izvršava
- Rok završetka - kada zadatak mora biti završen
- Podsetnik - u koje vreme da stigne podsetnik korisniku kome je zadatak dodeljen, o datom zadatku
- Opis - dodatne informacije uz zadatak
- Kreirao - korisničko ime zaposlenog koji je kreirao zadatak
- Ime i prezime korisnika koji je kreirao zadatak

DODAJ POZIV

Klikom na dugme "Dodaj poziv" otvara se prozor za dodavanje novog poziva. Prozor je isti onaj koji se pojavi kada iz tab-a Pozivi uradite dupliklik na neki poziv.

Vrednosti koje sadrži poziv:

Infromacije o pozivu

- Naziv - ime poziva
- Tip poziva - birate tip poziva iz padajuće liste, poziv može biti dolazni (Vas su zvali) i odlazni (Vi ste zvali). Više o podešavanju tipa poziva pogledajte ovde.
- Svrha poziva - iz dapajuće liste birate svrhu poziva, na primer: administrativni, istraživanje, pregovori, itd. . Više o podešavanju tipa poziva pogledajte ovde.
- Vreme početka poziva - vreme kada je poziv počeo
- Trajanje poziva (min) - Trajanje poziva u minutima

Ostale informacije

- Korisnik - ime korisničkog naloga zaposlenog
- Ime i prezime korisnika (zaposlenog)
- Partner - Lead/kontakt
- Ime i prezime (naziv) partnera
- Beleške - posebna napomena zaposlenima. Dodatne napomene vezane za poziv
- Rezultat -
- Kampanja - ako se poziv desio u toku kampanje, to zabeležite ovde.

U delu komentari zaposleni mogu ostavljati komentare, beleške, napomene, itd. vezane za poziv koji se dogodio.

DETALJI

U detalju se nalaze tab-ovi:

1. Kanali komunikacije – (tab) služi da zabeležite različite opcije za kontaktiranje lead-a. Duplim klikom na neko polje možete izmeniti vrednosti
2. Zadaci – služi za pregled dodeljenih zadataka vezanih za kupca. Duplim klikom na bilo koji red otvoriće se novi prozor za detaljniji pregled i izmenu datog zadatka. U ovakvom prikazu možete videti komentare, ako postoje, takođe možete ostaviti i Vaš komentar.
3. Pozivi – služi za pregled zabelenižih poziva koji sa lead-om. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje
4. Događaji – služi za pregled događaja koji su vezani za lead-a. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog događaja. Ovde možemo videti tab-ove:

5.1. Veze – ovde se nalaze veze datog lead-a sa drugim lead-ovima, kontaktima i kupcima. Ako veze između njih postoje sistem ih automatski generiše

5.2. Poslovne prilike – pregled poslovnih prilika vezanih za događaj i odabranog lead-a

5.3. Komentari – komentari vezani za događaje

1. Komentari – ovde se vide komentari koje su korisnici ostavljali za nekog lead-a.

Napomena: ovo nisu isti komentari koji su vezani za zadatke, pozive i događaje. Komentar koji ostavite nije moguće menjati

1. Kanali komunikacije

Vrednosti koje sadrže kanali komunikacije:

1. Kanal - može biti: e-mail, facebook, fax, fiksni telefon, kućni telefon, linked in, mobilni telefon, twitter
2. Broj / Adresa / Korisničko ime - u zavisnoti od odabranog kanala komunikacije ovde unesite vrednost kanala.

Na primer: kanal = email, adresa = petar.petrovic@xy.com ili kanal = mobilni telefon, broj = 060/123-456

3. Opis - dodatne informacije

4. Napomena - Posebna napomena zaposlenima. Na primer: kontakt ne prima pozive nakon 18:00 h radnim danima i vikendom, zvati na privatni broj

2. Zadaci

Ovaj tab služi za pregled zadataka koji se odnose na lead-a. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog zadatka gde je moguća izmena detalja o zadatku. U ovakvom prikazu možete videti komentare, ako postoje.

Dvoklik na red iz zadataka otvara prozor za izmenu tog zadatka koji izgleda isto kao prozor za dodavanje zadatka.

3. Pozivi

Ovaj tab služi za pregled zabelenižih poziva sa lead-om. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje.

Dvoklik na red iz poziva otvara prozor za izmenu tog poziva koji izgleda isto kao prozor za dodavanje poziva.

4. Događaji

Ovaj tab služi za pregled zabelenižih poziva koji sa lead-om. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje.

5. Komentari

Ovaj tab služi za pregled dosadašnjih komentara i ostavljanje novih za dati red (za odabranog lead-a).

Napomena: Ovi komentari nisu isti kao komentari pokazani u pozivima, zadacima i događajima.

KONTEKST MENI

U gornjem levom uglu iznad tabova sa formom nalazi se dugme (tri vertikalne tačke) za kontekst meni vezan za ovu formu. Ukoliko je prethodno izabran neki lead iz liste ili je otvoren detaljni prikaz nekog lead-a opcija koju odaberete iz kontekst menija će se odnositi baš na njega.

Unutar kontekst menija postoje dve opcije:

1. Zatvarnje lead-a – Vam omogućava da zatvorite lead-a, da ga prebacite u neaktivne lead-ove. Dobićete poruku „Da li želite da zatvorite lead-a?“ pre zatvaranja. Ako kliknete dugme „Yes“ lead-a više nećete naći među aktivnim lead-ovima, već će biti prebačen u Zatvorene lead-ove

1. Prebacivanje lead-a u kontakt – Vam omogućava da prebacite lead-a u kontakt, ako procenite da je to kontakt veće značajnosti od lead-a. Dobićete poruku „Da li želite konvertujete LEAD (naziv kompanije) u KONTAKT?“ pre prebacivanja. Ako kliknete dugme „Yes“ lead-a će biti prebačen u kontakte i više se neće naći među aktivnim lead-ovima

Slika 1. Aktivni potencijalni kontakti (Leadovi) u Apollo G5 — CCM001M005

---

## 9.1b CRM — Kontakti (CCM001M007)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1b CRM — Kontakti (CCM001M007) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za unos i evidenciju kontakata, koji nose kontaktne informacije o partnerima.

Prilikom otvaranja forme, na ekranu je vidljiv prikaz svih kontakata koji se trenutno nalaze u sistemu.

Jednostrukim klikom na neki od njih, u detaljnom prikazu se vide i dodatne informacije izabranog kontakta.

DETALJNI PREGLED I UNOS

Dvostrukim klikom na neki od zapisa otvara se detaljan pregled izabranog kontakta.

Vrednosti koje sadrži kontakt:

Osnovni podaci

1. Šifra partnera – ovo polje ne možete izmeniti, šifru automatski dodeljuje sistem
2. Zvanje – pozicija lead-a u kompaniji za koju radi
3. Ime
4. Prezime
5. Odgovorni korisnik – ovde podešavate koji korisnik(zaposleni) iz Vaše kompanije će biti odgovoran i zadužen za datog lead-a. Na ovom polju se vidi naziv korisničkog naloga.
6. Ime i prezime odgovornog korisnika – ovde se vidi puno ime i prezime odgovornog korisnika

Adresa

1. Adresa – na kojoj lead živi (ulica, broj ulaza, sprat, broj stana)
2. Poštanski broj – koji možete odabrati iz liste poštanskih brojeva ili ga uneti ručno
3. Grad – naziv mesta koje je vezano za poštanski broj
4. Opština – šifra opštine na kojoj se lead nalazi
5. Naziv opštine
6. Šifra države
7. Naziv države

Koordinate

1. Gps lat – geografska dužina
2. Gps long – geografska širina
3. Pronađi GPS koordinate – Klik na dugme postavlja pin na mapi (označava tačku na mapi) koji se dobija na osnovu unetih koordinata
4. Adresa sa mape – prikazuje ime i broj ulice, grad i držav na osnovu pin-a sa mape
5. Mapa – grafički prikaz google mape, ako pin postoji na mapi možete ga pomerati mišem, možete približiti ili udaljiti mapu

Dodatne informacije

1. Tim – šifra tima koji je zadužen za lead-a
2. Naziv tima
3. Napomena – mesto za unos dodatnih karakteristika, informacija, beleški o lead-u
4. Kvalifikovan iz lead-a – polje označava da li je kontakt prvo bio lead pa postao kontakt (Da) ili je odmah kreiran kao kontakt (polje ima vrednost - Ne)
5. Kreirao – sistem automatski beleži koji je korisnik dodao lead-a u sistem
6. Datum – trenutak kada je lead unet u sistem

Slika kontakta

1. Slika
2. Upload slike – Vam omogućava da postavite sliku kotakta iz vašeg računara
3. Obriši – briše postavljenu sliku

D-1. Fajlovi – Rad sa fajlovima vezanim za lead-a. Detaljnije objašnjenje možete naći ovde Rad sa fajlovima

D-2. Dodaj događaj – Klik na dugme otvara novi prozor za rad sa događajima. Detaljnije objašnjenje možete naći ovde Rad sa događajima

D-3. Dodaj zadatak – Klik na dugme otvara novi prozor za rad sa zadacima. Detaljnije objašnjenje možete naći ovde Rad sa zadacima

D-4. Dodaj poziv - Klik na dugme otvara novi prozor za rad sa pozivima. Detaljnije objašnjenje možete naći ovde Rad sa pozivima

DETALJI

U detaljima se nalaze tab-ovi:

1. Kanali komunikacije – (tab) služi da zabeležite različite opcije za kontaktiranje lead-a. Duplim klikom na neko polje možete izmeniti vrednosti
2. Veze ka kupcima – ovaj tab služi da napravite veze između kontakata i kupaca ako postoje. Iz spiska kupaca odaberite kupca po šifri ili nazivu i dodajte ga kao vezu sa kontaktom. Ovo će Vam omogućiti da se brže snalazite sa podacima i ponudama koje ćete slati. Možda će isti kupac imati više kontakta za različite vrsta komunikacija (jedan će biti iz pravne službe, drugi iz finansija, treći iz logistike, ...) Možete i dodati napomenu na svakoj vezi, ako je potrebno.

Napomena: Ako dodate novu vezu ka kupcima, kada otvorite formu Kupci i odaberete kupca kog ste dodali kao vezu u tabu Veze ka kontaktima ćete naći kontakta na kome ste napravili vezu.

1. Zadaci – služi za pregled dodeljenih zadataka vezanih za kupca. Duplim klikom na bilo koji red otvoriće se novi prozor za detaljniji pregled i izmenu datog zadatka. U ovakvom prikazu možete videti komentare, ako postoje, takođe možete ostaviti i Vaš komentar.
2. Pozivi – služi za pregled zabelenižih poziva koji su se odigrali sa kupcem. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje
3. Događaji – služi za pregled događaja koji su vezani za lead-a. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog događaja. Ovde možemo videti tab-ove:

5.1. Veze – ovde se nalaze veze datog lead-a sa drugim lead-ovima, kontaktima i kupcima. Ako vezre između njih postoje sistem ih automatski generiše

5.2. Poslovne prilike – pregled poslovnih prilika vezanih za događaj i odabranog lead-a

5.3. Komentari – komentari vezani za događaje

1. Komentari – ovde se vide komentari koje su korisnici ostavljali za nekog lead-a.

Napomena: ovo nisu isti komentari koji su vezani za zadatke, pozive i događaje. Komentar koji ostavite nije moguće menjati

1. Kanali komunikacije

Vrednosti koje sadrže kanali komunikacije:

1. Kanal - može biti: e-mail, facebook, fax, fiksni telefon, kućni telefon, linked in, mobilni telefon, twitter
2. Broj / Adresa / Korisničko ime - u zavisnoti od odabranog kanala komunikacije ovde unesite vrednost kanala.

Na primer: kanal = email, adresa = petar.petrovic@xy.com; kanal = mobilni telefon, broj = 060/123-456

3. Opis - dodatne informacije

4. Napomena - vezana za kanal komunikacije

2. Veze ka kupcima

Vrednosti koje sadrže veze ka kupcima:

1. Šifra kupca - birate šifru od ponuđenih šifara
2. Naziv kupca - unosi se automatski kada odaberete kupca
3. Napomena - napomena vezana za kupca

3. Zadaci

Tab vezan za zadatke, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz zadataka i njihove vrednosti su objašnjeni ovde.

4. Pozivi

Tab vezan za pozive, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz poziva i njihovih vrednosti su objašnjeni ovde.

5.Događaji

Tab vezan za događaje, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz događaja i njihovih vrednosti poziva su objašnjeni ovde.

6. Komentari

Tab vezan za komentare, njihov pregled i dodavanje objašnjen je ovde.

Slika 1. Pregled i održavanje CRM kontakata u Apollo G5 — CCM001M007

---

## 9.1c CRM — Poslovne prilike (CRM001M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1c CRM — Poslovne prilike (CRM001M001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za pregled, unos, izmenu i brisanje aktivnih poslovnih prilika koje se nalaze u sistemu.

Prilikom otvaranja forme, na ekranu je vidljiv prikaz svih aktivnih poslovnih prilika.

Jednostrukim klikom na neki od njih, u detaljnom prikazu se vide i dodatne informacije vezane za poslovnu priliku:

DETALJNI PREGLED I UNOS

Dvostrukim klikom na neki od zapisa otvara se detaljan pregled poslovne prilike.

Vrednosti koje sadrže poslovne prilike su:

Osnovne informacije

1. Naziv - obavezno polje koje predstavlja naziv poslovne prilike

2. Opis - opciono opisno polje koje predstavlja detaljniji opis poslovne prilike

3. Kreirao - korisničko ime zaposlenog koji je kreirao zapis

4. Ime i prezime - korisnika koji je kreirao zapis

5. Vreme kreiranja

6. Redni broj - automatski ga generiše sistem

Dodatne informacije

7. Datum početka - početak pregovora

8. Datum završetka - procenjeni datum završetka pregovora

9. Verovatnoća uspešnosti - predstavlja verovatnoću uspešnosti u procentima za unteu poslovnu priliku

10. Tim - tim koji je odgovoran za datu poslovnu priliku

11. Naziv tima

Tok crm procesa

12. Pipeline - protočna obrada za datu poslovnu priliku, bira se iz predefinisane liste CRM procesa. U slučaju da kod ovog polja ne postoji nijedna opcija za unos, potrebno je prvo uneti CRM proces sa fazama u formi Podešavanje toka CRM procesa.

13. Faza - faza predstavlja fazu protočne obrade u kojoj se poslovna prilika trenutno nalazi. Ne unosi se već se generiše sama u odnosu na izabrani pipeline.

Prihodi

14. Tip ponude - se odnosi na način plaćanja i isporuke Vaših proizvoda/usluga. Može biti: fiksna ponuda, ponuda po satu, ponuda po danu, ponuda po nedelji, ponuda po mesecu, ponuda po godini

15. Procenjeni prihod - prihod koji mislite da ćete ostvariti

15.1. Stvarni prihod - prihod koji je zaista ostvaren, na osnovu ugovorenih artikala, odnosno suma njihovih količina i cena iz tab-a artikli

Troškovi

16. Procenjeni trošak - trošak koji mislite da će se napraviti prilikom realizovanja poslovne prilike

16.1. Stvarni trošak - trošak koji je zaista ostvaren, odnosno zbir iznosa pojedinačnih troškova iz tab-a troškovi

Profit

17. Procenjeni profit - razlika procenjenong prihoda i procenjenog troška

17.1. Stvarni profit - profit koji je rezultat razlike stvarnog prihoda i stvarnog troška

Vremenski troškovi

18. Procenjeni vremenski trošak (h) - predviđeno vreme, izraženo u satima, za realizaciju poslovne prilike i njeno prevođenje u pogodbu

18.1. Stvarni vremenski trošak (h) - stvarno utrošeno vreme, izraženo u satima, zbir vremenskih troškova iz tab-a vremenski troškovi

18.2. Događaji (h) - stvarno utrošeno vreme, izraženo u satima, zbir vremena trajanja događaja

18.3. Pozivi (min) - stvarno utrošeno vreme, izraženo u minutima, zbir vremenskih trajanja poziva

Odgovorni korisnici

19. Korisnici - ovde definišete sve zaposlene za koje želite da učestvuju u ovoj poslovnoj prilici. Kada kliknete na polje za korisnike, pojaviće se padajuća lista iz koje birate korisnike. Odabrani korisnici ce imati pored svog imena štikliran kvadratić

D-1. Fajlovi – Rad sa fajlovima vezanim za lead-a. Detaljnije objašnjenje možete naći ovde Rad sa fajlovima

D-2. Dodaj događaj – Klik na dugme otvara novi prozor za rad sa događajima. Detaljnije objašnjenje možete naći ovde Rad sa događajima

D-3. Dodaj poziv - Klik na dugme otvara novi prozor za rad sa pozivima. Detaljnije objašnjenje možete naći ovde Rad sa pozivima

DETALJI POSLOVNIH PRILIKA

U detalju se nalaze tab-ovi:

1. Istorija izmena
2. Veze – služi da napravite veze između kontakata i kupaca ako postoje. Iz spiska kupaca odaberite kupca po šifri ili nazivu i dodajte ga kao vezu sa kontaktom. Ovo će Vam omogućiti da se brže snalazite sa podacima i ponudama koje ćete slati. Možda će isti kupac imati više kontakta za različite vrsta komunikacija (jedan će biti iz pravne službe, drugi iz finansija, treći iz logistike, ...) Možete i dodati napomenu na svakoj vezi, ako je potrebno.

Napomena: Ako dodate novu vezu ka kupcima, kada otvorite formu Kupci i odaberete kupca kog ste dodali kao vezu u tabu Veze ka kontaktima ćete naći kontakta na kome ste napravili vezu.

1. Artikli - detaljni pregled artikala koji učestvuju u poslovnoj prilici
2. Troškovi - služi za evidenciju troškova koji se mogu izraziti novcem
3. Vremenski troškovi - služi za evidenciju troškova koji se izražavaju u vremenu (sati i minuti)
4. Pozivi – služi za pregled zabelenižih poziva koji su se odigrali sa kupcem. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje
5. Događaji – služi za pregled događaja koji su vezani za poslovnu priliku. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog događaja
6. Komentari – ovde se vide komentari koje su korisnici ostavljali

Napomena: ovo nisu isti komentari koji su vezani za zadatke, pozive i događaje. Komentar koji ostavite nije moguće menjati

Sve poslovne prilike sa sobom nose dodatne informacije vezane za partnere, artikle, troškove (novčane), vremenske troškove kao i same poslovne prilike.

1.ISTORIJA IZMENA

Istorija izmena predstavlja listing promena faza unutar crm procesa vezanih za izabranu poslovnu priliku. Na ovoj formi nije dozvoljen unos podataka.

Vrednosti koje sadrži istorija izmena:

- Stara faza - prethodna faza u kojoj se nalazila poslovna prilika
- Nova faza - nova (trenutna) faza u kojoj se nalazi poslovna prilika
- Info - napomena koju ste uneli prilikom promene faze
- Datum promene - datum kada je faza izmenjena

2. VEZE

Veze predstavljaju partnere (kupce) sa kojima se sarađuje na poslovnoj prilici.

Vrednosti koje sadrže veze su:

- Šifra partnera - obavezan podatak, bira se iz liste vrednosti postojećih partnera u sistemu
- Naziv partnera - polje naziva partnera se automatski popunjava prilikom izbora šifre partnera
- Info - opciono polje koje nosi dodatne inforamcije o vezi partnera i poslovne prilike
- Pogodba - automatski dodeljena vrednost od strane sistema, na osnovu toga da li je od poslovne prilike nastala pogodba = Da ili nije napravljena pogodba = Ne

3. ARTIKLI

Detaljni pregled artikala u sebi sadrži artikle koji učestvuju u poslovnoj prilici i dodatne inforamcije o njima.

Vrednosti koje sadrže artikli:

- Šifra - Obavezan podatak. Predstavlja jedinstveni identifikator artikla unutar sistama. Bira se iz liste vrednosti postojećih artikala u sistemu
- Naziv artikla - Polje naziva artikla se automatski popunjava prilikom izbora šifre artikla
- Valuta - Opcioni podatak. Predstavlja šifru valute koja se koristi za dati artikal u poslovnoj prilici. Bira se iz liste vrednosti postojećih valuta u sistemu
- Naziv valute - Polje naziv valute se automatski popunjava u odnosu na iyabranu šifru valute
- Iznos - Predstavlja cenu za jedinicu mere datog artikla. Takođe zavisi i od polja tip
- Tip - Tip predstavlja vrstu ponude vezanu za artikal u određenoj poslovnoj prilici. Bira se jedna od ponuđenih opcija iz sistema
- Info - Opciono polje koje nosi dodatne inforamcije o vezi artikla i poslovne prilike

Napomena: zbir svih iznosa pomnoženih sa svojim količinama sa ovog taba se prikazuje kao stvarni trošak na poslovnoj prilici.

4. TROŠKOVI

Na ovom tabu možete evidentirati sve troškove koji su nastali tokom realizacije ove poslovne prilike. Na kraju ćete videti koliko je novca je utrošeno na ovu poslovnu priliku.

Vrednosti koje sadrže troškovi:

- Tip troška - iz padajuće liste birate kom tipu pripada trošak, na primer: gorivo, službeni put, smeštaj, itd.
- Iznos troška - vrednost troška u novcu
- Opis - služi kao podsetnik
- Vreme troška - datum kada je trošak nastao
- Vreme zapisa - datum kada je trošak evidentrian u sistemu (automatski se dodaje prilikom unosa novog troška)

Napomena: zbir svih troškova sa ovog taba se prikazuje kao stvarni trošak na poslovnoj prilici.

5. VREMENSKI TROŠKOVI

Na ovom tabu možete evidentirati sve vremenske troškove koji su nastali tokom realizacije ove poslovne prilike. Na kraju ćete videti koliko je vremena utrošeno na ovu poslovnu priliku.

Vrednosti koje sadrže vremenski troškovi:

- Tip troška - iz padajuće liste birate kom tipu pripada trošak
- Iznos troška u satima - vrednost troška u satima
- Opis - služi kao podsetnik
- Vreme troška - datum kada je trošak nastao
- Vreme zapisa - datum kada je trošak evidentrian u sistemu (automatski se dodaje prilikom unosa novog troška)

Napomena: zbir svih vremenskih troškova sa ovog taba se prikazuje kao stvarni vremenski trošak na poslovnoj prilici.

6. DOGAĐAJI

Tab služi za prikaz događaja vezanih za poslovnu priliku.

O vrednostima i radu sa događajima pogledajte ovde.

7. POZIVI

Tab služi za prikaz poziva vezanih za poslovnu priliku.

O vrednostima i radu sa pozivima pogledajte ovde.

8. KOMENTARI

Tab služi za prikaz poziva komentara za poslovnu priliku.

O vrednostima i radu sa komentarima pogledajte ovde.

KONTEKST MENI

Kontekst meni sadrži sledeće funckionalnosti:

1. Promena faze toka procesa
2. Uspešno zatvaranje poslovne prilike
3. Neuspešno zatvranje poslovne prilike
4. Konvertuj poslovnu priliku u pogodbu

1. PROMENA FAZE TOKA PROCESA

Kao što je rečeno, poslovna prilika može imati neki predefinisani tok, i njegove faze. Faze označavaju logičke celine u celom procesu (njegovom toku). Ako želite da promenite fazu projekta to radite iz kontekst menija.

Detaljnije o radu sa tokovima crm procesa pogledajte ovde.

Nakon klika otvoriće Vam se novi prozor sa vrednostima:

- Izaberite fazu - birate neku od ponuđenih faza iz padajuće liste, na primer: istraživanje, prototip, sastanak, ...
- Info - napomena koja će stajati uz promenu, na primer kada i zašto se promena dogodila, ili na šta da se obrati pažnja (dodatne informacije koje će biti zapamćene uz promenu faze)

Ako kliknete "Potvrdi" faza poslovne prilike će se promeniti, a promenu ćete moći da vidite u tab-u Istorija izmena

- Potvrdi - Klikom na ovo dugme primenjuje se izabrana promena faze.
- Odustani - Klikom na ovo dugme napušta se otvoreni dijalog i ništa se ne menja.

2. USPEŠNO ZATVARANJE POSLOVNE PRILIKE

Ako poslovnu priliku konvertujete u pogodbu ona će automatski postati uspešno završena poslovna prilika.

Možda će postojati situacije u kojima želite da poslovnu priliku označite kao uspešnu, a da pritom niste napravili pogodbu od nje ili to ne želite. Ovo Vam omogućava funkcionalnost "Uspešno zatvaranje poslovne prilike". Nakon klika poslovnu priliku više nećete naći u meniju na formi Poslovne prilike (prikazuje novokreirane poslovne prilike), već ćete je pronaći u Poslovne prilike - uspešne.

3. NEUSPEŠNO ZATVARANJE POSLOVNE PRILIKE

Ova funkcionalnost Vam omogućava da zatvorite poslovnu priliku koja se nije upešno završila. Da ne biste brisali poslovne prilike, ili bilo kakve podatke iz sistema (što nije dobra praksa), imate mogućnost da označite ovakvu poslovnu prilku (princip je isti kao kod neaktivnih lead-ova).

4. KONVERTUJ POSLOVNU PRILIKU U POGODBU

Jedan od krajnjih ciljeva u CRM-u je postizanje pogodbe sa kupcima. Nakon klika poslovnu priliku više nećete naći u meniju na formi Poslovne prilike, već ćete je pronaći u Poslovne prilike - uspešne i u Pogodbama.

Slika 1. Poslovne prilike u Apollo G5 — CRM001M001

Slika 2. Detaljni prikaz poslovne prilike (GRID_FORM) — CRM001M001

---

## 9.1d CRM — Pogodbe / Porudžbine (CRM016M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1d CRM — Pogodbe / Porudžbine (CRM016M001) | Obuhvat: `ALL,G5`*
PREGLED

Željeni rezultat nakon komunikacije sa lead-ovima, kontaktima i kupcima, proizašao iz poslovnih prilika, je pogodba. Pogodbe predstavljaju sklopljene poslove između Vaše kompanije i kupca.

Ova forma služi za pregled, dodavanje, izmenu i brisanje pogodbi.

DETALJNI PREGLED I UNOS

Vrednosti koje sadrži pogodba:

Osnovne informacije

1. Naziv – naziv pogodbe
2. Opis – dodatne informacije vezane za pogodbu
3. Kupac – šifra kupca
4. Naziv kupca
5. Kreirao – korisnik
6. Ime i prezime - korisnika koji je kreirao pogodbu
7. Vreme kreiranja
8. Redni broj – automatski dodeljuje sistem

Dodatne informacije

1. Tip pogodbe – određuje način isporuke Vaših proizvoda/usluga. Moguće vrednosti su: Fiksna ponuda, Pogodba po satu, Pogodba po danu, Pogodba po mesecu, Pogodba po godini.

Fiksna ponuda – isporuka se vrši jedanput

Pogodba po satu – isporuka se vrši svakog sata

Pogodba po danu – isporuka se vrši svakog dana

Pogodba po mesecu – isporuka se vrši svakog meseca

Pogodba po godini - isporuka se vrši svake godine

1. Datum početka – datum kada počinje isporuka Vaših proizvoda/usluga
2. Datum završetka - datum kada se završava isporuka Vaših proizvoda/usluga
3. Vrednost pogodbe – iznos pogodbe u novcu – Vaš profit
4. Poslovna prilika – govori o tome da li je pogodba prethodno bila poslovna prilika ili ne. Ovde stoji broj 64, to znači da je pogodba proistekla iz poslovne prilike sa rednim brojem 64

Mesto pogodbe

1. Mapa - ako je mesto pogodbe uneto na mapi će se videti pin (google oznaka za obeleženo mesto)

DETALJI

U detaljima se nalaze tab-ovi:

1. Artikli - detaljni pregled artikala koji učestvuju u pogodbi
2. Kontakti - detaljni pregled kontakata koji učestvuju u pogodbi

1. Artikli

Ovaj tab sadrži detaljni pregled artikala koji učestvuju u poslovnoj prilici i dodatne inforamcije o njima.

Možete dodavati, menjati i brisati artikle.

Vrednosti koje sadrže artikli:

- Šifra artikla
- Naziv artikla - popunjava se automatski nakon odabira artikla (na osnovu šifre)
- Količina - količina artikala koja je zahtevana
- Iznos u osnovnoj valuti - jedinična cena artikla
- Prihod - količina * iznos
- Org. jed - šifra organizacione jedinice iz koje dolazi artikal
- Naziv org.jed. - naziv organizacione jedinice (popunjava se automatski na osnovu šifre organizacione jedinice)
- Lokacija - Lokacija na kojoj će se odigrati pogodba
- Serija - serija artikla iz koje dolazi artikal
- Info - dodatne informacije vezane za artikal

2. Kontakti

Ovaj tab sadrži detaljan pregled kontakta i dodatne informacije.

Možete dodavati, brisati ili menjati kontakte vezane za odabranu pogodbu.

Vrednosti koje sadrže kontakti:

- Šifra partnera - šifra kontakta koji je vezan za pogodbu
- Naziv partnera - naziv (ime i prezime) kontakta, popunjava se automatski na osnovu šifre partnera/kontakta
- Info - dodatne informacije vezane za kontakt

Slika 1. Pregled pogodbi i CRM porudžbina u Apollo G5 — CRM016M001

---

## 9.1e CRM — Kampanje (CRM009M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1e CRM — Kampanje (CRM009M001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za pregled postojećih kampanja u sistemu. Putem ove forme dodatno mogu i da se unose, menjaju i brišu kampanje.

Prilikom otvaranja forme na ekranu je vidljiva lista kampanja koje se trenutno nalaze u sistemu. Jednostruki klik na neku od kampanja,

u tabu sa detaljima prikazuje dodatne informacije vezane za kampanju kao što su povezani događaji, pozivi, i zadaci.

Kamapanje u ovom smisli predtavljaju marketinške kampanje. Možete praviti nove kampanje za različite svrhe, tako što ćete definisati vremenski rok trajanja kampanje (datum početka i završetka), očekivani trošak i dobitak u skadu sa zadatim budžetom.

Pored ovoga ćete definisati i Tip kampanje: e-mail kampanja, reklamiranje, ... Objašnjenje kako da menjate tipove kampanje (dodavanje, brisanje, menjanje) pogledajte Podešavanja tipova kampanje.

Takođe možete postavljati Status kampanje, trenutni statusi su: Aktivan, Neaktivan, Planiran, Završen. Objašnjenje kako da menjate status kampanje (dodavanje, brisanje, menjanje) pogledajte Podešavanja statusa kampanje.

Na primer: U okviru kampanju reklamiranja na otvorenom tokom letnjeg meseci gde na štandovima plasirate svoj proizvod, upoznajete ljude sa njim i pružate detaljnije informacije o proizvodima, nekoj osobi se naročito dopao Vaš proizvod. Nakon čega vi razmenjujete kontakte da biste nastavili komunikaciju.

Zarad boljeg praćenja tokova informacija u Vašoj firmi, Vi ćete reći da je ovaj lead generisan (napravljen, kreiran) u okviru kampanje reklamiranja.

Kasnije lakše možete pratiti u okviru koje kampanje su generisani lead-ovi i videti koje kampanje donose više leadova i kontakta a koje manje, pa na osnovu toga planirati neke buduće kampanje.

DETALJNI PREGLED I UNOS

Dvostrukim klikom na neki od zapisa otvara se detaljan pregled izabrane kampanje.

Vrednosti koje sadrži kampanja:

Informacije o kampanji

1. Naziv – naziv kampanje
2. Tip kampanje – birate iz padajuće liste vrednosti. O podešavanjima kampanje pogledajte Podešavanja tipova kampanje
3. Status – birate iz padajuće liste vrednosti: Aktivan, Neaktivan,Planiran, Završen.

Aktivan – kampanja je u toku

Nekativan – kampanja nije aktivna trenutno, možda je odložena ili se odustalo od nje

Planiran – status govori da je kampanja u fazi planiranja i da se i dalje razrađuje. Kada se planiranje završi status će se promeniti u Aktivan

Zatvoren – kampanja je završena

O podešavanjima statusa kampanje pogledajte Podešavanja statusa kampanje

1. Redni broj – sistem automatski dodeljuje redni broj kampanje
2. Kreirao – koji korisnik je kreirao kampanju
3. Ime i prezime korisnika – koji je kreirao kampanju
4. Očekivani dobitak – nakon evaluacije kampanje unes
5. Cena kampanje – procenjeni trošak kampanje
6. Datum početka
7. Datum završetka
8. Budžet – novčana sredstva namenjena relalizaciji kampanje
9. Očekivani odziv – birate iz liste vrednosti: Nizak, Srednji, Visok. O podešavanjima očekivanog odziva pogledajte Podešavanja očekivanog odziva

Ostale informacije

1. Opis – dodatni opis koji bolje objašnjava kampanju

D-1. Fajlovi – Rad sa fajlovima vezanim za lead-a. Detaljnije objašnjenje možete naći ovde Rad sa fajlovima

DETALJI

U detalju se nalaze tab-ovi:

1. Zadaci – služi za pregled dodeljenih zadataka vezanih za kupca. Duplim klikom na bilo koji red otvoriće se novi prozor za detaljniji pregled i izmenu datog zadatka. U ovakvom prikazu možete videti komentare, ako postoje, takođe možete ostaviti i Vaš komentar
2. Pozivi – služi za pregled zabelenižih poziva koji sa lead-om. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog poziva gde je moguća izmena detalja o pozivu. U ovakvom prikazu možete videti komentare, ako postoje
3. Događaji – služi za pregled događaja koji su vezani za lead-a. Duplim klikom se otvara novi prozor sa detaljnijim prikazom odabranog događaja. Ovde možemo videti tab-ove:

3.1. Veze – ovde se nalaze veze datog lead-a sa drugim lead-ovima, kontaktima i kupcima. Ako vezre između njih postoje sistem ih automatski generiše

3.2. Poslovne prilike – pregled poslovnih prilika vezanih za događaj i odabranog lead-a

3.3. Komentari – komentari vezani za događaje

1. Komentari – ovde se vide komentari koje su korisnici ostavljali za nekog lead-a

Napomena: ovo nisu isti komentari koji su vezani za zadatke, pozive i događaje. Komentar koji ostavite nije moguće menjati

1. Zadaci

Tab vezan za zadatke, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz zadataka i njihove vrednosti su objašnjeni ovde.

2. Pozivi

Tab vezan za pozive, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz poziva i njihovih vrednosti su objašnjeni ovde.

3.Događaji

Tab vezan za događaje, njihovo dodavanje, izmenu i brisanje objašnjen je ovde.

Prikaz događaja i njihovih vrednosti poziva su objašnjeni ovde.

4. Komentari

Tab vezan za komentare, njihov pregled i dodavanje objašnjen je ovde.

Slika 1. Upravljanje prodajnim kampanjama u Apollo G5 — CRM009M001

---

## 9.1f CRM — Evidencija poziva (CRM008M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1f CRM — Evidencija poziva (CRM008M001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za pregled svih obavljenih poziva u sistemu i njihovih komentara.

Možete dodavati, menjati ili brisati pozive.

DETALJNI PREGLED I UNOS

Duplim klikom na određeni poziv otvara se nova forma sa podacima o tom pozivu.

Vrednosti koje sadrže pozivi:

Informacije o pozivu

1. Naziv – naziv poziva
2. Tip poziva – birate iz padajuće liste dolazni poziv ili odlazni poziv. Ako ste vi zvali to je za Vas odlazni poziv, i obrnuto, ako su Vas zvali to je dolazni poziv.
3. Svrha poziva – birate iz padajuće liste koja je svhra poziva bila. Kako da dodate, izmenite ili obrišete neku svrhu poziva pogledajte ovde.
4. Vreme početka poziva - kada je poziv počeo
5. Trajanje poziva (min)

Ostale informacije

1. Partner – sa kojim je poziv obavljen
2. Ime i prezime partnera - popunjava se automatski nakon odabira šifre partnera
3. Beleške - dodatne informacije vezane za poziv
4. Rezultat - tekstualni opis ishoda poziva
5. Kampanja - šifra kampanje
6. Naziv kampanje - popunjava se automatski nakon odabira šifre kampanje
7. Poslovna prilika - šifra poslovne prilike
8. Naziv poslovne prilike - popunjava se automatski nakon odabira šifre poslovne prilike

DETALJI

U detalju se nalazi tab:

1. Komentari - komentari zaposlenih vezani za dati poziv

1. Komentari

Svi dosadašnji komentari vezani za poziv biće prikazani ovde.

Da ostavite komentar, na dnu prozora postoji polje za unos teksta. Kada završite sa unosom kliknite na strelicu desno i Vaš komentar će biti postavljen.

Kako da Vam stižu obaveštenja svaki put kada neko ostavi komentar pogledajte ovde.

Slika 1. Evidencija CRM poziva u Apollo G5 — CRM008M001

---

## 9.1g CRM — Partneri u kašnjenju i utuženja (CRM003M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1g CRM — Partneri u kašnjenju i utuženja (CRM003M001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za upis i evidenciju partnera koji su u kašnjenju.

Nakon otvaranja forme, prikazuje se lista sa korisnicima koji su u zaduženju i nekim njihovim informacijama.

Klikom na nekog od ponuđenih partnera iz liste, na tabu ,,Istorija izmena faza" otvaraju se hronološki poređane informacije o svim promenama faza vezanim za izabranog partnera u kašnjenju.

Dvostrukim klikom na nekog od ponuđenih partnera iz liste, otvara se detaljan prikaz tog partnera, sa mogućnošću izmene nekih od polja.

### Partneri u kašnjenju

Vidljiva polja na formi su

- Partner - Polje predstavlja šifru partnera, koja se bira iz ponuđene liste postojećih partnera kompanije). Na ovom polju nije dozvoljena izmena podataka već samo inicijalni unos.
- Naziv partnera - Polje predstavlja naziv izabranog partnera i dinamički se popunjava. Nad ovim poljem nisu dozvoljene nikakve akcije.
- Tip partnera - Polje predstavlja tip izabranog partnera i dinamički se popunjava. Nad ovim poljem nisu dozvoljene nikakve akcije.
- Status - Predstavlja status izabranog partnera. Ovaj status se bira iz liste predefinisanih vrednosti sa forme. Nad ovim poljem dozvoljena je i izmena i inicijalni unos podataka.
- Pipeline - Polje se dinamički popunjava, nisu dozvoljene nikakve akcije nad njim. Polje predstavlja informacije o procesu utuženja
- Faza - Polje se dinamički popunjava, nisu dozvoljene nikakve akcije nad njim. Polje predstavlja trenutnu fazu u utuženja u kome se izabrani partner nalazi
- Dugovanje - Predstavlja dugovanje izabranog partnera. Nad ovim poljem su omogučene akcije unosa i izmene.
- Šalji opomene - Predstavlja informaciju da li se izabranom partneru šalju opomene. Nad ovim poljem su omogućene akcije unosa i izmene.
- FIle manager - Klikom na ovo dugme otvara se nova povezana forma. Uputsvo za korišćenje ove forme se nalazi ovde.
- Poruke - Klikom na ovo dugme otvara se nova povezana forma. Uputsvo za korišćenje ove funkcionalnosti se nalazi ovde.

Istorija izmena faza

Na panelu istorija izmena faza omogućen je samo hronološki pregled promena faza utuženja za izabranog partnera. Unos, izmena i brisanje nisu dozvoljeni.

Slika 1. Partneri u kašnjenju u Apollo G5 — CRM003M001

Slika 2. Detaljni prikaz predmeta kašnjenja (GRID_FORM) — CRM003M001

---

## 9.1h CRM — Tokovi CRM procesa i utuženja (CRM004D001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1h CRM — Tokovi CRM procesa i utuženja (CRM004D001) | Obuhvat: `ALL,G5`*
Nakon otvaranja forme, prikazuje se sledeće:

Ova forma služi za prikaz klijenata i projekata kroz proizvoljan broj faza nekog predefinisanog poslovnog procesa. Kao što će se videti na narednom primeru, u ovom poslovnom procesu postoji 5 faza: Istraživanje, Kvalifikacija, Sastanak, Predlog i Zatvaranje.

Duplim klikom na Novi klijent ili Novi projekat, otvara se nova kartica(u okviru iste forme) koja prikazuje sve klijente ili projekte kroz proizvoljan broj faza procesa(5, u našem slučaju).

Prikaz koji se dobije ukoliko se klikne na Novi klijent je:

Može se videti kako su klijenti raspoređeni, u odnosu na to u kojoj su fazi izvršavanja poslovnog procesa. Ovakav prikaz podataka se naziva kanban. Takođe, na samom dnu forme se može videti otvorena nova kartica Tok CRM procesa Novi klijent, a klikom na Tokovi procesa je moguće vratiti se na glavnu formu.

U okviru ove kartice, moguće je minimizirati i proširivati faze procesa preko strelice koja se nalazi sa desne strane imena faza(u plavom pravougaoniku); Takođe, klikom na klijenta i pomeranjem miša, klijenti se mogu prebaciti iz jedne faze u drugu; Klikom na olovku koja se nalazi u okviru svakog klijenta mogu se menjati podaci o klijentu, tako što će se otvoriti nova forma pod nazivom POSLOVNI PROCESI sa učitanim podacima o klijentu(npr. kliknuli smo na korisnika TEST):

Polja i dugmići u okviru ove forme su:

- Naziv: Ime klijenta.
- Opis: Dodatne informacije o klijentu.
- Predviđeni datum zatvaranja: Datum završetka procesa.
- Korisnik: Trenutno ulogovani korisnik.
- Verovatnoća uspešnosti: Predviđeni procenat uspeha.
- Pipeline: Novi klijent ili Novi projekat.
- Faza: Trenutna faza u kojoj se nalazi klijent ili projekat.
- File manager: Možete videti ovde.
- Poruke: Možete videti ovde.

Nakon popunjavanja podataka, forma će izgledati ovako:

U donjem panelu, Detalji, postoje 3 kartice: Veze, Artikli i Istorija Izmena. Veze predstavljaju veze sa drugim partnerima, Artikli su proizvodi vezani za tog klijenta, a Istorija izmena prikazuje sve dosadašnje izmene vezane za tog klijenta. Nakon završetka unosa podataka mogu se sačuvati izmene, ili klikom na F10, ili klikom na ikonicu u gornjem levom uglu, pored zvezdice. Klikom na ikonicu u gornjem desnom uglu forme(koja podseća na ruku), forma se vraća na prikaz klijenta kojeg ste menjali.

Prikaz koji se dobije ukoliko se klikne na Novi projekat je:

Sve operacije manipulacije podacima se izvršavaju na isti način kao kod klijenta. Prikazi podataka su isti u oba slučaja. Primer prikaza jednog projekta(npr. Beogradska Arena):

Slika 7. Pregled tokova CRM / utuženja u Apollo G5 — CRM004D001

---

## 9.1i CRM — Kvote po zaposlenima i timovima (CRM020D001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1i CRM — Kvote po zaposlenima i timovima (CRM020D001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi isključivo za pregled kvota koje se odnose na pojedince u firmi kao i za pregled ostvarivanja kvota po danu. Da definišete, izmenite ili obrišete kvote za zaposlene pogledajte ovde.

Vrednosti koje sadrže kvote - zaposleni:

1. Tip metrike – iz padajuće liste birate neku od ponuđenih metrika. Na primer: iznos pogodbi, broj leadova, broj kontakta, itd.
2. Naziv kvote – smileni naziv koji povezuje metriku, zaposlenog i veličinu kvote
3. Zaposleni - korisničko ime zaposlenog
4. Ime i prezime zaposlenog
5. Početak – datum početka kvote
6. Završetak – datum do kojeg kvota treba biti ispunjena
7. Kvota - cilj koji zaposleni treba da ostvari u navedenom periodu (početak-završetak). Na primer da sklobi pogodbu u vrednosti od 20,000; ili da ubaci 5 novih leadova u narednih nedelju dana, itd.
8. Ostvarena kvota - ispunjena kvota do danas, ukupno ostvareni rezultat do danas
9. Kreirao - korisničko ime zaposlenog koji je kreirao kvotu
10. Datum kreiranja kvote

DETALJI

U detalju se nalaze tab:

Istorijat – prikazuje ostvarenu kvotu svakoga dana između datuma početka i roka završetka. Omogućava da po danu vidite rezultat zaposlenog.

Vrednosti koje sadrži istorijat:

- Na dan - datum beleženja ostvarene kvote
- Ostvarena kvota - ostvareni učinak zaposlenog na dan (datum)

KONTEKST MENI

Kontekst meni sadrži funkcionalnost:

1. Ponovo izračunaj - u slučaju da ne želite da sačekate sutrašnji dan da biste videli rezultate koje ste danas uneli, kliknite na stavku kontekst menija "Ponovo izračunaj" i videćete da su današnji rezultati (današnja ostvarena kvota) uračunati kao deo sume ukupno ostvarene kvote zaposlenog

Slika 1. Pregled ostvarenja prodajnih kvota po zaposlenima u CRM020D001

---

## 9.1j CRM — Partneri po statusu naplate (CRM003M002)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1j CRM — Partneri po statusu naplate (CRM003M002) | Obuhvat: `ALL,G5`*
Ova forma služi za pregled partnera po fazama utuženja u kojima se nalaze.

Informacije o svim partnerima u kašnjenju nalaze se u vidu kartica raspoređenih po odgovarajućim fazama.

U nastavku je dat pregled forme, sa zatvorenim glavnim menijem i sa zatvorene poslednje dve faze (Izvršenje, Otkazano/Prekinuto).

DETALJAN PREGLED PARTNERA I PROMENA FAZE

Crvena ivica na karticama označava partnere kojima se šalju opomene, dok sa druge strane zelenom ivicom su označeni partneri kojima se opomene ne šalju.

Na ovoj formi, prevlačenjem kartica sa jedne faze na drugu moguće je izmeniti trenutnu fazu partnera.

Klikom na dugme(ikonica olovke) koje se nalazi u donjem desnom uglu kartice otvara se detaljan prikaz izabrano partnera u zaduženju kao na formi za pregled partnera u kašnjenju.

Na ovoj formi omogućene su još i dodatne akcije klikom na odgovarajuće dugme za pretragu, promene statusa i pregleda detalja.

PRETRAGA

Klikom na dugme "Pretraga" koje se nalazi u krajnjem levom uglu forme otvara se dijalog za definisanje parametara pretrage.

Vidljiva polja na dijalogu:

- Naziv - U ovo polje se unosi deo ili celi naziv partnera po kome se pretražuje.
- Tip partnera - Iz padajućeg menija bira se željeni tip partnera po kome se pretražuje.
- Status - Iz padajućeg menija bira se željeni status partnera po kome se pretražuje.
- Dugovanje od - do - U ova dva polja unuose se donja i gornja granica dugovanja partnera.
- Datum od - od - U ova dva polja unosi se donja i gornja granica datuma u kome je partner poslednji put promenio fazu.

Klikom na dugme "Pretraži" pokreće se pretraga po unešenim parametrima.

PROMENA STATUSA

Klikom na dugme "Promena statusa" koje se nalazi u krajnjem desnom uglu forme otvara se dijalog za promenu statusa(faze).

Na dijalogu su vidljivi sledeća polja:

- Iz faze - Padajući meni sa ponuđenim fazama utuženja koji označava fazu čiji se zapisi menjaju.
- U fazu - Padajući meni sa ponuđenim fazama utuženja koji označava fazu u koju se prebacuju zapisi.
- Beleške - Tekstualno polje u koje se unosi beleška koja će biti sačuvana kao informacija u istoriji izmena.

NAPOMENA: Ukoliko je pre promene faze odrađena pretraga, samo rezultati pretrage će biti podložni promeni faze.

Klikom na dugme "Promeni fazu", pojavljuje se dijalog sa obaveštenjem koliko zapisa će biti izmenjeno promenom faze.

Akcija se potvrđije i izvršava ukoliko se na datom dijalogu klikne na dugme "Yes" u suprotnom klikom na dugme "No", započeta akcija se prekida.

Slika 1. Pregled partnera po statusu naplate u Apollo G5 — CRM003M002

---

## 9.1k CRM — Podešavanje toka CRM procesa (CRM004M001) i timova (CRM011M001)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1k CRM — Podešavanje toka CRM procesa (CRM004M001) i timova (CRM011M001) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma služi za pregled, unos, izmenu i brisanje tokova crm procesa, kao i podešavane i definisanje koraka koji čine sastavni deo jednog poslovng procesa.

Na formi se nalaze dva panela jedan za pregled i definisanje poslovnih procesa, drugi za pregled i podešavanje koraka unutar nekog izabranog poslovnog procesa.

Tok CRM procesa Vam služi da definišete faze procesa u sistemu, odnostno da definišete njegove korake i moguća stanja kako biste kasnije precizno rekli gde.

DETALJNI PREGLED

Vrednosti koje sadrži tok crm procesa su:

- Naziv - Predstavlja naziv toka CRM procesa. Ovaj naziv će biti vidljiv u listama na drugim formama koje koriste poslovne procese. Ovo polje je obavezno.
- Opis - Predstavlja opisno polje za poslovni proces

DETALJI

U detalju se nalazi tab:

- Koraci - služe da definišu korake (faze) u procesu

Vrednosti koje sadrže koraci su:

- Redosled - predstavlja željeni redosled koraka unutar CRM procesa
- Naziv - predstavlja naziv koraka unutar CRM procesa. Ovo polje je obavezno i biće vidljivo u drugim formama koje koriste poslovne procese.
- Default - predstavlja početni korak izabranog CRM procesa. U okviru jednog CRM procesa samo jedan korak može da bude izabran kao početan. Ukoliko se ne izabere prvi unešen korak postaje početni korak.
- Opis - predstavlja opisno polje za korak.

Slika 1. Definisanje faza i redosleda CRM procesa u CRM004M001

Slika 2. Podešavanje prodajnih timova u CRM011M001

---

## 9.1l CRM — Pregledi kontakata (CCM001D004) i kupaca (CCM001D006)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1l CRM — Pregledi kontakata (CCM001D004) i kupaca (CCM001D006) | Obuhvat: `ALL,G5`*
PREGLED

Ova forma ima samo tabelarni prikaz podataka. Na formi nije moguće dodavati, menjati ili brisati podatke.

Ovde možete videti sve kupce. Forma omogućava lakšu pretragu i pregled kupaca.

Detaljnije o unosu, izmeni i brisanju kupaca pogledajte ovde.

Vrednosti koje sadrži kupac:

1. Šifra partnera – ovo polje ne možete izmeniti, šifru automatski dodeljuje sistem
2. Naziv partnera
3. Adresa – na kojoj lead živi (ulica, broj ulaza, sprat, broj stana)
4. Poštanski broj – koji možete odabrati iz liste poštanskih brojeva ili ga uneti ručno
5. Grad – naziv mesta koje je vezano za poštanski broj
6. Opština – šifra opštine na kojoj se lead nalazi
7. Naziv opštine
8. Šifra države
9. Naziv države
10. Tip - bira se iz padajuće liste, na primer: pravno lice
11. Status kupca – može imati vrednosti: AKTIVAN, BLOKIRAN, ZATVOREN. Vaša je odgovornost da status kupca redovno beležite.

Aktivan – kupac je aktivan, sa njim poslujete

Blokiran – kupac je blokiran jer nije izmirio račune nakon dužeg vremenskog perioda

Zatvoren – nekada ste sa kupcem poslovali, duži vremenski period ne poslujete (ugasili su im firmu, pronašli su drugog dobavljača, prekinuta je saradnja iz nekog razloga)

1. Odgovorni korisnik - korisnik koji je zadužen za kupca
2. Tim - šifra tima koji je zadužen za partnera
3. Naziv tima
4. Napomena - dodatne informacije vezane za kupca
5. Kreirao - korisnik koji je kreirao kupca
6. Datum kreiranja - datum kada je kupac kreiran

Slika 1. Pregled kontakata i potencijalnih kontakata u CCM001D004

Slika 2. Pregled kupaca u CRM modulu — CCM001D006

---

## 9.1m CRM Primer — Lead -> Kontakt -> Poslovna prilika -> Pogodba
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.1m CRM Primer — Lead -> Kontakt -> Poslovna prilika -> Pogodba | Obuhvat: `ALL,G5`*
Ovde će biti ilustrovan primer dodavanja lead-a.

Zamislimo situaciju da ste prijavili tim da učestvuje na sajmu proizvoda i tamo ste zakupili štand na kome će se izlagati Vaši proizvodi. Tokom trajanja sajma Vaši zaposleni će reklamirati Vaš proizvod i kompaniju, daće ljudima vizit karte i adresu sajta kompanije i uputiće ih bliže u ono što firma predstavlja i čime se bavi. Pored toga upoznajući druge učenike i posetioce sajma oni će i prikupljti njihove kontakte.

Od procene Vaših zaposlenih će zavisiti koje će od prikupljenih informacija o ljudima i njihovim kontaktima otići u lead-ove ili u kontakte. Procena će zavisiti od zainteresovanosti osobe (čije se informacije uzimaju) za proizvod o kome su upravo čuli prezentaciju Vaših predstavnika.

Na primer tokom sajma ste predstavili Zorani Vaše proizvode i kompaniju. Pošto je Zorana saslušala prezentaciju i postavila neko pitanje, odlučili ste da uzmete njen kontakt. Primetili ste da je Zorana zainteresovana, ali i da ne bi u ovom trenutku ostvarila saradnju. Tada ste odlučili da je u sistem zavedete kao lead-a a ne kao kontakt.

Da kreirate novog lead-a otvorate formu AKTIVNI LEADOVI. Kliknite na + kao što je prikazano na slici.

Dupliklik bilo gde na novom praznom (sva polja su prazna, označen je zelenom bojom) redu otvara novi pregled gde ćete uneti podatke o lead-u.

Pitali ste Zoranu gde radi, koga predstvalja, koja je njena pozicija. Zabeležili ste informacije u odgvorajaća polja. Zbog Zoranine zainteresovanosti rekli ste da ćete je kontaktirati u toku naredne nedelje, s toga ste uneli da je lead status otvoren - nije kontaktiran.

Pitali ste Zoranu gde živi i uneliste informacije o njenoj adresi stanovanja.

Nakon odabira grada iz liste vrednosti, automatski se popune i poštanski broj i ime grada. Ovde je pretraga vrednosti bila pomoću poštanskog broja.

Pitali ste je na kojoj se opštini nalazi njena adresa. Odgovor je bio Stari Grad.

Pošto ste hteli da imate i prikazanu adresu na mapi, iskopirali ste unetu adresu sa polja adresa na mesto za unos adrese na mapi i kliknuli ste "Dodaj pin".

Nakon klika pojavio se pin na mapi i automatksi su se popunila polja GPS lat i GPS long.

Uneli ste informacije o kompaniji koje Vam je Zorana rekla. Odlučili ste odgovorni korisnik bude Filip koji je i ostvario kontakt sa lead-om Zoranom.

Nakon popunjavanja podataka kliknite "F10" dugme na tastaturi (ili oznaku za disketu) da sačuvate unete podatke.

Takođe ste od Zorane uzeli njene kontakt podatke i njih unosite u kanale komunikacije.

Napomena: dodajte kanale komunikacije jedan po jedan. Dodajte jedan kanal komunikacije, snimite, pa dodajte drugi, snimite, itd.

Nakon popunjavanja podataka kliknite "F10" dugme na tastaturi (ili oznaku za disketu) da sačuvate unete podatke o kanalima komunikacije.

Pošto ste rekli Zorani da očekuje poziv naredne nedelje, a kao odgovornog korisnika postavili Filipa, kreiraćete zadatak za Filipa. Njegov zadak će biti da pozove Zoranu.

To ćete uraditi tako što ćete kliknuti na dugme "Dodaj zadatak".

Otvoriće se novi prozor za dodavanje zadatka.

Napomena: ako zadatak pokuša da doda korisnik koji nema administratorska prava, neće moći da dodeli zadatak drugim korisnicima, već samo sebi.

Nakon što ste uneli informacije vezane za zadatak kliknite na dugme "Sačuvaj".

Zadatak će biti vidljiv u tabu Zadaci iz detalja.

Pošto ste Zoranu upoznali na događaju prezentacije proizvoda, u okviru kampanje reklamiranja novih proizvoda, to možete i evidentirati u sistemu.

Kliknite na dugme "Dodaj događaj" i otvoriće se novi prozor za dodavanje novog događaja.

Nakon unosa podataka o događaju kliknite dugme "Sačuvaj".

Napomena: nakon čuvanja događaja automatski će se kreirati veza sa lead-om Zoranom.

Događaj će se prikazati u tabu detalja Događaji.

Zamislimo da je došao period kada Filip (kome smo dodeli zadatak) treba da pozove Zoranu, što je i učinio. Predstavio joj je proizvode (filtere za klimu), na šta je Zorana rekla da želi 8 filtera za klimu. Filip treba da upiše novo stanje u sistemu. zaključio je da nakon ovog razgovora Zorana više ne treba da bude lead, već će je prebaciti u kontakt i kreirati poslovnu priliku.

Filip će otvoriti formu Aktivni leadovi i pronaći Zoranu kao lead-a.

Promeniće joj status iz "OTVOREN - Nije kontaktiran" u "OTVOREN - Kontaktiran". I snimiće izmene (F10 ili disketa).

Pošto je obavio svoj zadatak, to takođe treba da zabeleži, tako da će u detaljima otvoriti tab Zadaci i uraditi dupliklik na zadatak koji mu je dodeljen (Pozvati Zoranu u sredu 03.03). Nakon toga otvoriće se prozor za izmenu zadatka gde će promeniti status zadatka iz "Nije započet" u "Završen".

Nakon upisanog komentara Filip mora kliknuti na strelicu da komentar ostane sačuvan.

Nakon izmena Filip mora kliknuti dugme "Sačuvaj" da bi se promenio status zadatka.

Kada se prozor zatvorio opet je rekao sistemu da sačuva izmene (klik na disketu ili F10 na tastaturi).

Nakon obavljenog poziva Filip klikće dugme "Dodaj poziv".

Postupak za čuvanje poziva je isti kao za zadatak.

Pošto je evidentirao zadatak kao završen i evidentirao je poziv u sistemu ostalo je da prebaci lead-a u kontakt i da kreira poslovnu priliku.

Da prebaci lead-a u kontakt, Filip će otvoriti kontekst meni i odabrati "PREBACIVANJE LEAD-A U KONTAKT".

Dobio je poruku "Da li želite da konvertujete LEAD Ružica D.O.O. u KONTAKT?" na šta je odgovorio sa "Da".

Nakon što je ovo urađeno, Zorana se više neće nalaziti u lead-ovima već će se naći u kontaktima (forma kontakti).

Filipu je ostalo još da kreira poslovnu priliku, tako da otvara formu POSLOVNE PRILIKE.

Nakon otvaranja forme ponovio je postupak za dodavanje novog reda (isti postupak kao kod dodavanja novog lead-a).

Dodao je sebe kao odgovornog korisnika.

U detaljima u tabu ARKTILI je dodao tražene artikle i njihovu količinu i cenu.

Pošto je u ovo uspešan scenario koji pokazuje putanju od lead-a do ostvarene pogodbe, Filip je ponovo pozvao Zoranu i dogovorili su se o saradnji.

Kompanija u kojoj Zorana radi još uvek nije zavedena u sistem, ali je Filip zamolio Zoranu da mu da sve potrebne informacije o kompaniji kako bi mogao da fakturiše robu.

Iz forme kontakti gde se Zorana nalazi u detaljima na tabu VEZE KA KUPCIMA vidimo da je kreiran kupac koji nema ime, ali ima šifru. Iskoristićemo tu šifru da kompaniji dodamo informacije vezane za kompaniju.

U formi kupci pretražićemo kupce po šifri (800263) da ne bi manuelno tražili sve kupce.

Dvoklik na pronađeni red otvara pregled za izmenu podataka o kompaniji (kupcu).

Nakon unetih podataka potrebno ih je sačuvati.

Dodaćemo i račun u banci sa kojeg očekujemo uplatu.

Da bismo konvertovali poslovnu priliku u pogodbu potrebno je da vežemo kupca za tu poslovnu priliku.

Povezivanje ćemo izvršiti na formi poslovne prilike u tabu detalja VEZE.

Nakon dodavanja veze videćemo da polje Pogodba sadrži vrednost Ne, to znači da još uvek nije kreirana pogodba na osnovu ove poslovne prilike.

Vraćamo se na formu poslovne prilike gde se nalazi naša poslovna prilika i iz kontekst menija biramo opciju KONVERTUJ POSLOVNU PRILIKU U POGODBU.

Poslovna prilika će postati pogodba, može se naći na formi POGODBE.

Takođe je ista poslovna prilika evidentirana u sistemu kao USPEŠNA POSLOVNA PRILIKA, i u vezama ćemo videti promenu na polju Pogodba da je sada upisana vrednost Da (što znači da je od poslovne prilike kreirana pogodba).

---

## 9.2 DMS arhiva i BPM tokovi rada (DMS)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2 DMS arhiva i BPM tokovi rada (DMS) | Obuhvat: `ALL,G5`*
Sistem za upravljanje dokumentima (DMS) obezbeđuje centralizovano skladištenje fajlova, verzionisanje, indeksiranje preko prilagodljivih obrazaca, direktno skeniranje i automatizovane tokove odobravanja (BPM).

### Rad u DMS-u (DMS001M002 i DMS001M003)

- Paneli DMS forme (DMS001M002) — Fajlovi (stablo foldera i otprema fajlova), Osobine (jezik, zaključavanje Zaključan / Nepromenljiv — DMS:0002 / DMS:0005), Tagovi (do 32 znaka), Beleške, Obrasci (veza sa ERP dokumentima), Tok rada, Verzije, Filter i Skener.
- Verzionisanje fajlova — Izmena dokumenta vrši se u dva koraka: Odjava fajla (check-out, DMS:0047) -> otprema nove verzije (Objava, DMS:0049).
- Apollo lokalni servis — Za direktno skeniranje dokumenata i verifikaciju digitalnog potpisa potrebno je da je pokrenut Apollo lokalni servis (indikator u donjoj traci aplikacije).
- DMS Filter i povraćaj (DMS001M003) — Napredna pretraga dokumenata i vraćanje obrisanih dokumenata u izabrani folder (NID -> Vrati).

Slika 1. Upravljanje dokumentima i osobinama u DMS001M002

Slika 2. Tab Tok rada (istorija odobravanja dokumenta) u formi DMS001M002

Slika 3. Tab Verzije (evidencija izmena i objava fajla) u formi DMS001M002

### Definisanje obrazaca i BPM tokova rada (DMS014M001 / DMS022M001 / DMS001M007)

1. Obrasci (DMS014M001) — Definišite metapodatke dokumenta (polja obrasca, tipove podataka, formate i liste vrednosti) i aktivirajte obrazac.
2. Tokovi rada (DMS022M001 / DMS022M002) — Povežite tok rada sa obrascem, definišite stanja, rokove trajanja i prelaze, proverite dizajn (CONFIRM_WKF) i aktivirajte tok (ACTIVATE_WKF).
3. Izvršavanje odobravanja (DMS001M007) — Korisnici preuzimaju zadatke odobravanja (nabavka, zahtevi podrške, fakture), dodaju komentare i odobravaju ili odbijaju prelazak u sledeću fazu.

Slika 4. Konfiguracija DMS/BPM toka rada i stanja u formi DMS022M001

Slika 5. Detaljni prikaz definicije toka rada u režimu forme (GRID_FORM) — DMS022M001

Slika 6. Definisanje prelaza između stanja (tab Tranzicije) u DMS022M001

---

## 9.2a DMS — Osnovni pojmovi
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2a DMS — Osnovni pojmovi | Obuhvat: `ALL,G5`*
### Forme DMS tipa

U Apollo sistemu, interakcija sa fajlovima na serveru se sprovodi kroz forme DMS tipa. Na slici DMS1 je predstavljena forma DMS tipa na kojoj su označeni bitni elementi sistema.

[Slika DMS1 - Forma DMS tipa]

U glavnom panelu forme su predstavljeni dokumenti i folderi. Pomoćni paneli su vezani za izabran dokument ili folder, i podaci na njima zavise od izabranog objekta na glavnom panelu. Svaki panel DMS forme je detaljno opisan u poglavlju Paneli.

### Folderi i dokumenti

Osnovni objekti sa kojima korisnik manipulipše u DMS-u su folderi i fajlovi.

Objava (otpremanje) fajla

Dokument se u sistemu može kreirati sa i bez otpremljenog fajla. Tokom svog životnog veka, više fajlova može da bude vezano za jedan dokument, ali uvek je jedan fajl aktuelan i to je fajl poslednje (najveće) verzije. Najčešće je nova verzija fajla izmenjena prethodna verzija, ali to ne mora uvek biti slučaj, pa se nova verzija fajla čuva kao poseban fajl na serveru. Odgovornost korisnika je da postoji smisao između nove i stare verzije fajla. Zbog toga, otpremanje (upload) nove verzije fajla se obavlja u dva koraka:

1. Odjava fajla - Otpremanje nove verzije fajla na server podrazumeva da prethodno odjavite fajl. Dok je fajl odjavljen, dokument je nepromenljiv za sve korisnike. Novu verziju fajla može otpremiti samo korisnik koji je odjavio prethodnu.
2. Objava fajla - je otpremanje novog fajla.

Navedenim mehaniznom se postiže da postoji samo jedan, jasno definisan, niz verzija fajla jednog dokumenta. Sve verzije fajla se mogu preuzeti. Verzije jednog dokumenta se prate kroz dve osobine:

Proces otpremanja novog fajla detaljno je opisan u poglavlju Paneli -> Fajlovi.

### Objava dokumenta

Kada se dokument kreira, on je vidljiv samo kreatoru i administratorima. Objava dokumenta podrazumeva izbor perioda u kom će dokument biti vidljiv ostalim korisnicima i potvrdu objave. Taj period ne mora biti ograničen, tj. ako se ne definiše vreme završetka, dokument će biti vidljiv od početnog datuma do daljeg. Ovaj mehanizam je koristan ako formiranje dokumenta duže traje i želite da ga sačuvate serveru. Kada je dokument spreman za obradu od strane drugih korisnika, objavom ga činite dostupnim ostalim korisnicima. Detaljan opis ovog postupka dat je u poglavlju Paneli -> Osobine.

### Prava pristupa

Pošto svi dokumenti u sistemu nisu od interesa, ili ne treba da budu dostupni, svim članovima neke oranizacije, DMS može korisniku da dozvoli ili zabrani određene akcije. Pravila koja određuju koje akcije korisnik može da izvrši se formiraju pomoću: grupa korisnika, foldera i dozvola.

Treba naglasiti da se prava pristupa u nekom folderu odnose i na sam taj folder. Na primer, ako korisnik nema pravo premeštanja u folderu Naslednik koji je u folderu Roditelj gde ima pravo premeštanja, tada će korisnik moći da premesti sve dokumente iz foldera Roditelj, dok folder Naslednik neće moći da premesti (kao ni sve dokumente i foldere iz Naslednika). Prava pristupa koja se ovako ponašaju su: čitanje, brisanje, premeštanje, izmena naziva.

Pored prava pristupa na nivou foldera, administrator može definisati i prava pristupa na nivou DMS sistema. Pod ovim se smatra da administrator može korisničkim grupama ukloniti neke od pregleda dokumenata. Više reči o pregledima biće u poglavlju Pregledi dokumenata.

### Obrasci

Pored osnovnih podataka vezanih za dokument, poput: naziva, jezika, tagova i sl, administrator DMS-a može definisati obrasce pomoću kojih se dokumentu pridružuje poseban skup podataka. Administrator definiše obrazac kao skup polja kojima daje naziv, tip vrednosti i moguće vrednosti (po potrebi). Polja mogu biti tekstualnog, numeričkog i datumskog tipa. Korisnik može da dodeli obrazac dokumentu i popuni konkretne vrednosti polja. Jednom dokumentu može biti pridruženo više obrazaca. Bitno je naglasiti da se veza DMS-a sa ERP-om ostvaruje pomoću obrazaca. Ako je fajl otpremljen u DMS kao prilog dokumentu iz ERP-a, adekvatan obrazac će mu automatski biti dodeljen kao i vrednosti koje ga povezuju sa ERP-om. Detaljniji opis obrazaca je dat u poglavlju Paneli -> Obrasci.

### Tokovi rada

Većina dokumenata u nekoj organizaciji su deo određenog poslovnog procesa. Poslovni procesi mogu da zahtevaju dokumente čije formiranje nije prosto štampanje obrasca, već podrazumeva saradnju više radnika koji učestvuju u njegovom formiranju. Često dokument prolazi kroz nekoliko faza pripreme, potvrde ili overe pre nego što poslovni proces može da se nastavi. Otprema i preuzimanje fajlova sa jednog servera olakšava logistiku distribucije dokumenata između radnika. Svi korisnici koji imaju pravo čitanja i preuzimanja dokumenta mogu u svakom trenutku da preuzmu i pregledaju fajl. S druge strane, tok rada određuje proces formiranja samog dokumenta. Tokove rada definiše administrator za konkretne potrebe organizacije.

Uopšteno govoreći, tok rada se sastoji od niza zadataka koje treba izvršti na jednom dokumentu određenim redosledom. Svaki zadatak je dodeljen jednom ili grupi korisnika. Kada korisnik obavi zadatak, taj zadatak se označava kao završen. Naredni zadatak u toku rada postaje aktivan, a korisniku ili grupi kojoj je taj zadatak dodeljen automatski se šalje notifikacija o novom zadatku. Koji zadatak će biti sledeći u toku rada, zavisi od rezultata prethodnog. Kada se poslednji zadatak izvrši, smatra se da je tok rada završen, a dokument spreman za narednu fazu poslovnog procesa. Jedan primer toka rada je prikazan na slici DMS2. Detaljniji opis mehanizma tokova rada je dat u poglavljima Paneli -> Osobine (gde je opisan postupak pokretanja toka rada) i Paneli -> Tok rada (gde je opisana interakcija korisnika i toka rada na dokumentu).

[Slika DMS2 - Primer toka rada]

### Arhiva

Arhiva je skup dokumenata koji su završili svoj životni vek. Arhiviranjem dokument činite nepromenljivim, uklanjate ga iz pregleda aktivnih dokumenata i smeštate ga u poseban folder - arhivu. Arhivu mogu pregledati samo korisnici koji imaju pravo pregleda arhive. Dokument se može vratiti iz arhive u aktivne dokumente po potrebi.

### Lokalni servis

Apollo lokalni servis je program koji mora biti uključen na Vašem računaru da biste koristili sledeće mogućnosti DMS-a:

Prilikom otvaranja Apollo aplikacije, u donjem desnom uglu biće prikazana poruka da li je aplikacija povezana sa lokalnim servisom. Pored ove poruke, indikator da li je Apollo aplikacija povezana sa lokalnim servisom se nalazi u donjem desnom uglu aplikacije prikazanom na slici DMS1. Indikator konekcije je ujedno i dugme, a levim klikom možete zahtevati ponovno povezivanje sa lokalnim servisom. Uputstvo za korišćenje lokalnog servisa dato je u poglavlju Dodatak 1: Uputstvo za lokalni servis.

---

## 9.2b DMS — Paneli DMS forme
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2b DMS — Paneli DMS forme | Obuhvat: `ALL,G5`*
Apollo DMS sistem se sastoji od nekoliko formi DMS tipa koje imaju različite poglede na dokumente. Primer forme DMS tipa je prikazan na slici DMS1 u poglavlju Osnovni pojmovi. U nastavku će biti posvećeno po jedno poglavlje svakom panelu DMS forme.

---

## 9.2c DMS — Panel Fajlovi
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2c DMS — Panel Fajlovi | Obuhvat: `ALL,G5`*
Panel Fajlovi je glavni panel DMS forme. Redovi predstavljeni u njemu su folderi i dokumenti sa kojima korisnik manipuliše. Podaci i akcije na svim ostalim panelima se odnose na izabran dokument ili folder u ovom panelu. Ovaj panel se sastoji iz tri dela, koji su navedeni u nastavku, i liči na File Manager program u Windows operativnom sistemu. Na slici DMS3 su označene sve komponente navedene u nastavku.

1. Zaglavlje - Sadrži nekoliko korisnih opcija vezanih za izmenu pregleda

2. Pregled stabla foldera

3. Pregled otvorenog foldera

[Slika DMS3 - Panel Fajlovi]

Podaci na panelu

Akcije na panelu

U pregledu stabla foldera levim klikom otvarate željeni folder. U pregledu otvorenog foldera dvostrukim levim klikom na dokument preuzimate njegovu najnoviju verziju, a dvostrukim levim klikom na folder taj folder otvarate.

Desnim klikom na dokument otvara se meni sa sledećim akcijama:

Napomena: Ako je lokalni servis aktivan, download i otvaranje digitalno potpisanog dokumenta automatski pokreću njegovu verifikaciju nakon preuzimanja. Rezultat verifikacije je prikazan porukom u donjem desnom uglu aplikacije.

Klikom na dugme Akcije u preglede stabla foldera, otvara se meni sa sledećim akcijama:

---

## 9.2d DMS — Panel Osobine
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2d DMS — Panel Osobine | Obuhvat: `ALL,G5`*
Na panelu Osobine se nalaze osnovne osobine i statusi dokumenata i foldera.

[Slika DMS4 - Panel Osobine]

Podaci na panelu

Za izabran dokument ili folder, na ovom panelu su predstavljene sledeće osobine:

Za izabran dokument, na ovom panelu su predstavljene sledeće osobine:

Akcije na panelu

Za izabran dokument ili folder, na ovom panelu je moguće:

Napomena o tokovima rada: Neki tokovi rada se možda neće pojaviti u ovoj listi vrednosti. To su tokovi rada koji zahtevaju da dokument ima pridružen određen obrazac ili otpremljen fajl, i neće se pojaviti u listi ako izabran dokument ne ispunjava uslove.

---

## 9.2e DMS — Panel Tagovi
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2e DMS — Panel Tagovi | Obuhvat: `ALL,G5`*
Panel Tagovi je tabelarni panel sistema i za njega važe sve standardne komande i prečice. Tagovi služe za grupisanje dokumenata u logičke celine i tako olakšavaju pretragu dokumenata. Jedan dokument može imati proizvoljan broj tagova.

[Slika DMS5 - Panel Tagovi]

Podaci na panelu

Folderi ne mogu imati tagove. Za izabran dokument, na ovom panelu su predstavljeni svi tagovi koji su mu dodeljeni. Maksimalna dužina taga je 32 karaktera.

Akcije na panelu

Za izabran dokument, na ovom panelu je moguće:

---

## 9.2f DMS — Panel Beleške
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2f DMS — Panel Beleške | Obuhvat: `ALL,G5`*
Panel Beleške je tabelarni panel sistema i za njega važe sve standardne komande i prečice. Beleške služe kao dodatni komentari vezani za dokument. Jedan dokument može imati proizvoljan broj beleški.

[Slika DMS6 - Panel Beleške]

Podaci na panelu

Folderi ne mogu imati beleške. Za izabran dokument, na ovom panelu su predstavljeni:

Akcije na panelu

Za izabran dokument, na ovom panelu je moguće:

---

## 9.2g DMS — Panel Obrasci
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2g DMS — Panel Obrasci | Obuhvat: `ALL,G5`*
Panel Obrasci se sastoji iz dve sekcije: Zaglavlje i Vrednosti. Jednom dokumentu može biti pridruženo više obrazaca. Izborom željenog obrasca u zaglavlju prikazujete polja tog obrasca i njihove vrednosti u sekciji vrednosti. Tekstualna polja mogu imati pridružene liste vrednosti i nepromenljive opise. Sva tekstualna polja su maksimale dužine 256 karaktera. Klikom na dugme Sačuvaj, dokumentu se dodeljuje izabran obrazac (ako već nije) i čuvaju se sve vrednosti sa panela.

[Slika DMS7 - Panel Obrasci]

Podaci na panelu

Folderi ne mogu imati obrasce. Za izabran dokument, na ovom panelu su predstavljeni:

Akcije na panelu

Za izabran dokument, na ovom panelu je moguće:

---

## 9.2h DMS — Panel Tok rada
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2h DMS — Panel Tok rada | Obuhvat: `ALL,G5`*
Panel Tok rada je tabelarni panel sistema, na kome nije dozvoljena izmena podataka već samo pregled. U ovoj tabeli, obavljeni zadaci toka rada su hronološki sortirani sa aktivnim zadatkom na vrhu tabele. Dvostrukim klikom na red pokreće se forma u kojoj se:

Preuzimanje zadatka podrazumeva da se jedan član grupe, kojoj je zadatak dodeljen, obaveže da će taj zadatak obaviti. Nakon preuzimanja zadatka, samo taj korisnik može obaviti zadatak i unaprediti tok rada. Unapređenje toka rada podrazumeva da se trenutni aktivni zadatak ozmači kao završen, a sledeći zadatak u toku rada kao aktivan.

Postoje dve vrste zadataka u tokovima rada Apollo sistema:

Poslovni zadaci preslikavaju poslovnu logiku organizacije u DMS-s sistem. Jedan primer poslovnog zadatka je potvrda dokumenta, iz primera toka rada Odobrenje tendera (poglavlje Osnovni pojmovi, slika DMS2). U zadacima 2, 3 i 4, zaposleni treba da pregleda dokument i da ga odobri, odbije ili vrati referentu na reviziju. U ovakvom slučaju, odobren, odbijen i potrebna revizija će u DMS sistemu biti ponuđeni kao mogući rezultati zadatka potvrda dokumenta.

[Slika DMS8 - Panel Tok rada]

[Slika DMS9 - Forma pokrenuta dvostrukim klikom na red u panelu Tok rada]

Podaci na panelu

Svi podaci u jednom redu su vidjivi i na panelu koji se otvara dvostrukim klikom na red. Za izabran dokument, prikazani podaci o jednom zadatku su:

Akcije na panelu

U tabelarnom prikazu ne možete izvršiti nijednu akciju. Dvostrukim klikom na red tabele pokrećete formu u kojoj je moguće:

---

## 9.2i DMS — Panel Verzije
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2i DMS — Panel Verzije | Obuhvat: `ALL,G5`*
Panel Verzije je tabelarni panel sistema, na kome nije dozvoljena izmena podataka već samo pregled. U ovoj tabeli, akcije koje su okinule promenu verzije dokumenta su hronološki sortirane, sa poslednjom akcijom na vrhu tabele. Dvostrukim klikom na red pokreće se forma iz koje se:

[Slika DMS10 - Panel Verzije]

[Slika DMS11 - Forma pokrenuta dvostrukim klikom na red u panelu Verzije]

Vraćanje dokumenta na prethodnu verziju se obavlja u dva koraka

Dokument se ne može vratiti na prethodnu verziju ako je trenutno aktivan tok rada. Nakon što se tok rada završi, dokument možete vratiti samo na verzije nakon završenog toka rada.

Podaci na panelu

Za izabran dokument, prikazani podaci o jednoj akciji su:

Akcije na panelu

U tabelarnom prikazu ne možete izvršiti nijednu akciju. Dvostrukim klikom na red tabele pokrećete formu u kojoj je moguće:

---

## 9.2j DMS — Panel Filter
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2j DMS — Panel Filter | Obuhvat: `ALL,G5`*
Panel filter se nalazi samo u pregledu Pretraga dokumenata. Kroz ovu formu se obavlja formiranje, čuvanje, učitavanje i primena filtera. Filteri se formiraju definisanjem parametara filtriranja. Parametri se mogu sačuvati i kasnije ponovo učitati i primeniti. Primenom filtera u panelu Fajlovi biće predstavljeni samo dokumenti koji zadovoljavaju kriterijum pretrage. Korisnik može videti samo dokumente iz foldera za koje ima prava pristupa da vidi. Za razliku od ostalih panela, ovde se ne obavlja pregled i izmena podataka dokumenta, već isključivo pregled i izmena parametara filtera.

[Slika DMS12 - Panel Filter]

Podaci na panelu

Akcije na panelu

---

## 9.2k DMS — Panel Skener
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2k DMS — Panel Skener | Obuhvat: `ALL,G5`*
Preduslovi za korišćenje skenera iz aplikacije

Da biste skenirali dokumente iz Apollo aplikacije, potrebno je da Apollo lokalni servis bude pokrenut na Vašem računaru. Indikator da li je lokalni servis povezan se nalazi u donjem desnom uglu. Lokalni servis je neophodan da bi pretraživač mogao da komunicira sa skenerom. Pre upotrebe skenera, potrebno je podesiti njegova osnovna podešavanja. Panel Podešavanje skenera se pokreće iz menija u donjem levom uglu aplikacije (dugme u kome piše Vaše korisničko ime) i prikazan je na Slici DMS13.

Slika DMS13 - Meni za pokretanje podešavanja skenera i panel za podešavanje skenera

Na panelu Podešavanje skenera postoje sledeća polja koja treba popuniti (sva polja sem Direktorijum za skenove imaju liste vrednosti):

Nakon podešavanja skenera, biće Vam dostupno skeniranje direktno iz aplikacije. Akcije koje pokreću panel za skeniranje su prikazane u odeljku Paneli -> Fajlovi, dok je panel prikazan na slici DMS14.

[Slika DMS14 - Panel za upotrebu skenera]

Podaci na panelu

Na levoj strani ovog panela se nalazi lista umanjenih skenova, koja u početku ima jedan prazan element. Pravljenjem dodatnih skenova, možete proširi ovu listu ili zameniti neki od postojećih skenova novim. Levim klikom na element liste označavate sken koji se prikazuje u punoj veličini.

Akcije na panelu

U gornjem delu panela se nalazi nekoliko dugmića koji pokreću izvršavanje akcija:

- Skeniraj pravi sken i čuva ga na označeno mesto u listi
- Sledeća strana pravi sken i dodaje ga na kraj liste
- Obriši izabranu sliku briše označeni sken iz liste
- PNG/PDF – Izbor formata u kome želite da sačuvate sken
- Sačuvaj označenu sliku (zahteva pravo pisanja) čuva označeni sken na Vašem računaru i automatski ga otprema u DMS. Ako dokument nije izabran, kreira novi dokument sa pridruženim fajlom u trenutno otvorenom folderu; Ako je dokument izabran objavljuje novu verziju fajla izabranog dokumenta
- Sačuvaj sve kao jedan fajl (zahteva pravo pisanja) čuva sve skenove iz liste u jedan fajl sa više stranica na Vašem računaru i automatski ga otprema. Ako dokument nije izabran, kreira novi dokument sa pridruženim fajlom u trenutno otvorenom folderu; Ako je dokument izabran objavljuje novu verziju fajla izabranog dokumenta
- Digitalni potpis (zahteva pravo pisanja) - Ako je ovaj check-box štikliran, sekenovi napravljeni akcijama Sačuvaj označenu sliku ili Sačuvaj sve kao jedan fajl će automatski biti digitalno potpisani pre otpremanja u DMS

Oba načina čuvanja skena će sačuvati fajlove na Vašem računaru u folderu na putanji koju ste naveli u panelu Podešavanja skenera. Podrazumevana putanja za čuvanje skeniranih slika je putanja_do_lokalnog_servisa/ApolloLocalService/Scans.

---

## 9.2l DMS — Pregledi dokumenata
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2l DMS — Pregledi dokumenata | Obuhvat: `ALL,G5`*
Apollo DMS ima 6 raličitih pregleda dokumenata. Svi pregledi su dostupni korisniku kao stavke menija sa leve strane aplikacije. U nastavku će biti posvećena po jedna sekcija svakoj vrsti pregleda dokumenata. Neki od pregleda Vam potencijalno nisu dostupni, zavisno od prava pristupa koja su dodeljena Vašoj korisničkoj grupi.

### Aktivni dokumenti

Podaci u pregledu:

Dozvoljene akcije:

### Arhivirani dokumenti

Podaci u pregledu:

Dozvoljene akcije:

### Obrisani dokumenti

Podaci u pregledu:

Dozvoljene akcije:

### Moji zadaci

Podaci u pregledu:

Dozvoljene akcije:

### Moji favoriti

Podaci u pregledu:

Dozvoljene akcije:

### Pretraga dokumenata

Podaci u pregledu:

Dozvoljene akcije:

---

## 9.2m DMS — Dodatak: Upotreba Apollo lokalnog servisa
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2m DMS — Dodatak: Upotreba Apollo lokalnog servisa | Obuhvat: `ALL,G5`*
Apollo lokalni servis može se preuzeti iz menija DMS forme, označenog na slici DMS15.

[Slika DMS15 - Preuzimanje lokalnog servisa]

Preuzimanje se izvršava u pozadini, a pretraživač će prikazati notifikaciju kada se preuzimanje završi. Lokalkni servis je upakovan u .zip fajl, i treba ga otpakovati. Nakon što otpakujete ApolloLocalService folder, možete taj folder smestiti gde god želite na Vašem računaru. U folderu ApolloLocalService nalazi se ApolloLocalService.exe, čijim pokretanjem omogućujete upotrebu skenera, digitalnih potpisa i verifikaciju digitalnih potpisa iz pretraživača. Da biste izbegli ručno pokretanje servisa, preporučeno je da dodate ovaj program u Startup Vašeg računara, tj. da omogućite pokretanje ovog programa zajedno sa pokretanjem Windows-a. Koraci celokupnog postupka su:

---

## 9.2n DMS Primer — Grupa korisnika -> Prava pristupa -> Rad sa dokumentima
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.2n DMS Primer — Grupa korisnika -> Prava pristupa -> Rad sa dokumentima | Obuhvat: `ALL,G5`*
U ovom primeru će biti pokazano kako se formiraju grupe korisnika, kako se dodeljuju prava pristupa korisnicima, kao i rad sa dokumentima i njihovo povezivanje u logičke celine.

U ovom primeru će biti pokazano kako se kreiraju folderi u DMS-u, šta oni predstavljaju, rad sa dokumentima, kao i kako se formiraju grupe korisnika, kako se dodeljuju prava pristupa korisnicima.

Folderi će ovde predstavljati sektore u firmi ili poslovne procese koji su Vam od značaja. Na primer možete napraviti folder koji se odnosi na sektro finansija i u njemu smeštati dokumente, skenirane uplatnice, tekstualni dokumenti, slike, sve što procenite da Vam je od značaja i da je u elektronskom formatu a želite da ga sačuvate u sistemu.

Na primer: možete podeliti po folderima sektore u sistemu, folder za finansije, folder za CRM, folder vezan za dobavljače, kupce, itd.

Da dodate novi folder otvorite formu AKTIVNI DOKUMENTI . U našem primeru, gde je ulogovan korisnik koji pripada referentima, kreiraćemo podfolder u finansijala koji će se zvati 2021 i označavaće da se u delu vezanom za finansije baš tu nalaze svi dokumenti (ugovori, slike uplatinica/priznanica, zakoni) vezani za finansije u 2021. godini. U folderu Finansije ćemo napraviti podfolder vezan za 2021, gde će se dodavati dokumenti iz tekuće godine.

Naredne slike pokazuju postupak kreiranja foldera.

Kliknite na folder Finansije (označeno zelenom bojom na slici ispod). Otvoriće se prikaz foldera.

Zatim kliknite na Akcije i pojaviće se padajuća lista sa mogućim opcijama. Odaberite Dodaj nov folder za kreiranje novog foldera u okviru finansija.

Otvoriće se prozor za upis naziva foldera.

Klikom na dugme Dodaj pojaviće se novi folder, čija će putanja biti Folderi/2021 (videće se u podešavanjima putanja, kao i kod aktivnih dokumenata).

Ovde ćemo dodavati sve vezano za finansije u 2021-oj godini.

Recimo da želimo da dodamo skenirani ugovor u folderu koji smo upravo napravili. To ćemo uraditi tako što ćemo kliknuti na zeleno dugme Akcije, a zatimkliknuti na Upload fajla.

Otvoriće se novi prozor za odabir fajla sa Vašeg računara. Nakon što odaberete fajl kliknite na Open da dodate fajl u sistem.

Fajl je dodat u DMS.

Ako žeite da promenite ime ili obrišete fajl kliknite desni klik za

Po istom principu možete praviti foldere vezane za nabavku, kupce, pisarnicu, bilo koji deo sistema koji Vam je potreban i tu dodavati dokumente vezane za taj deo sistema ili proces u kompaniji.

Po istom principu možete dodeljivati vidljivost grupama korisnika zadužene za određene procese u kompaniji (nabavka, odnos sa klijentima, kupci, referenti, ...) kao i njihova prava pristupa koja imaju.

Napomena: dodavanje privilegija može vršiti samo onaj ko ima administratorska privilegije, nalog koji se koristi u primeru za kreiranje grupe i dodeljivanje prava ima administratorske privilegije.

Otvorite formu Prava pristupa kako biste kreirali novu grupu korisnika.

Zarad našeg primera kreirana je grupa Referenti sa korisnicima EJOVIC, IGOR i MAZA. Grupa nije administratorska grupa.

Napomena: kako se dodajunovi redovi u bazi pogledajte u Sistemskim funkcionalnostima.

U tabu Meniji ćemo oduzeti vidljivost za podešavanja ovoj grupi, jer ne želimo da refenti imaju pristup podešavanjima. To znači da referenti neće moći da vide Podešavanja u meniju.

Meni koji vide referenti se razlikuje od menija koji vide administratori što se može videti u nastavku teksta (napomene su uokvirene na slici).

Naredni tab Forme sadrži forme koje su vezane za DMS. Ako je prethodno odabrana stavka menija DMS onda će ovde biti prikazana kolona vidljiva (forma) gde će grupi biti vidljive sve forme koje su štiklirane.

Napomena: Ako je prethodno odabrana stavka menija Podešavanja pored kolone vidljiva biće prikazane kolone INSERT(dodavanje novog reda), UPDATE(promena reda) i DELETE(brisanje reda) koje označavaju akcije na formama koje nisu DMS tipa, to su forme koje imaju tabelarni pregled ili pored tabelarnog i detaljni pregled jednog reda. Tab dozvole služi za podešavanje ovij i dodatnih akcija na formama koje su tipa DMS.

Tab Dozvole služi za podešavanje akcija koje će moći da izvršavaju korisnici date grupe. Tu se mogu podesiti folderi koje će videti korisnici, da li mogu da skidaju dokumenta, postavljaju nova, menjaju i brišu postojeća. Sve akcije i dozvole su predstavljene u vidu kolona, odnose se na datu putanju (dati folder) i nazivi su usko povezani sa akcijama.

Napomena: Putanja početnog foldera predstavljena je sa "/".

U našem primeru ne želimo da refernti vide sve

Ne želimo da referenti vide sve u sistemu s toga ćemo im dodeliti putanje i foldere kojima će oni imati pristup i odabraćemo takođe koje aktivnosti mogu da izvrše sa dokumentima i folderima.

Stavićemo da su za referente vidljivi dokumenti vezani za finasije i dozvolićemo im da mogu da čitaju dokumente, da ih skidaju, ... (sve dozvole se vide na slici). Takođe će videti sve u vezi CRM dokumenata i tu će imati sva prava.

Naredne 2 slike pokazuju razliku između definisanih stavki menija i foldera koje mogu da vide različite grupe korisnika, prva slika se odnosi na korisnike koji imaju sva prava i privilegije, a druga se odnosi na referente koji nemaju sva prava i ukinuta im je vidljivost podešavanja u meniju i određenih foldera i njihovog sadržaja.

Na slici iznad možemo videti prikaz aktivnih dokumenata iz ugla administratora (može da vidi sve i ima sva prava), dok na slici ispod vidimo prikaz iz ugla korisnika koji pridada grupi referenti

Nastavićemo primer sa korisnikom koji pripada grupi referenti. Pokazaćemo kako se kreira folder, kako se dodaju i brišu dokumenti (fajlovi).

Kao što možete primetiti u menijima nema podešavanja (ukinuli smo vidljivost referentima) a kada se otvore AKTIVNI DOKUMENTI, refenti mogu videte samo Finansije i CRM (kao što im prava pristupa nalažu).

---

## 9.3 Delovodnik i arhivska knjiga (UKA003M002)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.3 Delovodnik i arhivska knjiga (UKA003M002) | Obuhvat: `ALL,G5`*
Forma UKA003M002 pokriva kancelarijsko poslovanje i prijemnu evidenciju dokumentacije: knjigu primljenih ulaznih faktura (code1=1), knjigu primljenih odobrenja (code1=2) i arhivsku knjigu (code1=3).

### Evidencija dokumenta u delovodniku (UKA003M002)

1. Otvorite odgovarajuću knjigu delovodnika (UKA003M002) i dodajte novi zapis.
2. Unesite godinu (FYEAR), datum prijema (DATE1), organizacionu jedinicu (CENTR, LOV ccm006_005), broj saglasnosti (CONSENT), rok čuvanja (STORPERIOD), bruto iznos (NO1), naknadu bez PDV-a (NO2) i količinu dokumentovanog materijala.
3. Po potrebi priložite skenirani dokument kroz DMS vezu i povežite stavku delovodnika sa odgovarajućom ERP ulaznom fakturom.
4. Stavku koja je povezana sa fakturom sistem štiti od brisanja porukom APL:UKA001.

Slika 1. Pregled zapisa u delovodniku (tabelarni prikaz) — UKA003M002

Slika 2. Detaljni unos zapisa delovodnika u režimu forme (GRID_FORM) — UKA003M002

---

## 9.4 Transport, rute i vozila (LTR)
*Putanja: 09. CRM, DMS, Delovodnik i Transport -> 9.4 Transport, rute i vozila (LTR) | Obuhvat: `ALL,G5`*
Transportni modul organizuje distribuciju robe po rutama, vozilima i vozačima i povezuje se sa izlaznim dokumentima prodaje i magacina.

### Forme modula Transport

Forma
 Naziv
 Ključna polja i namena
 
 
 LTR001M001
 Linije transporta
 Šifra i naziv linije (LINE, DSC), redosled štampe (NO1) i podblok stanica — partneri i mesta isporuke (PRTN, ALOC) po redosledu obilaska.
 
 
 LTR004M001
 Vozila u transportu
 Šifarnik transportnih vozila (VEHICLE, DSC).
 
 
 LTR008M001
 Podaci o vozačima
 Šifarnik vozača povezanih sa transportnim turama.
 
 
 LTR005M001
 Isplanirane instance transporta
 Dnevni raspored tura: datum transporta (DTDOC), linija (LINE), tura (CYCLE), vozilo (VEHICLE), vozač (DRIVER) i ukupna težina u kg (WEIGHT).

Slika 1. Planiranje dnevnih tura transporta u LTR005M001
